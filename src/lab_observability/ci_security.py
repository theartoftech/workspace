"""Fail-closed dependency/license and repository-signature validation."""
from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import tempfile
import tomllib
from typing import Literal, Protocol, cast

LicenseClass = Literal["allowed", "review", "blocked"]
COUNT_KEYS = ("packages", "licensesAllowed", "licensesReviewed", "licensesReviewRequired", "licensesBlocked", "critical", "high", "highExcepted", "moderate", "low", "info", "secretFindings")
ALLOWED = {"MIT", "MIT-0", "ISC", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "0BSD", "BlueOak-1.0.0", "Python-2.0", "CC0-1.0", "Unlicense", "CC-BY-4.0"}
MAX_INPUT = 32 * 1024 * 1024


class SecurityError(Exception):
    """Only fixed reason codes can cross the diagnostic boundary."""
    def __init__(self, code: str, counts: Mapping[str, int] | None = None) -> None:
        super().__init__(code)
        self.code = code
        self.counts = dict(counts or {})


@dataclass(frozen=True)
class CommandResult:
    returncode: int
    stdout: str
    stderr: str


class Runner(Protocol):
    def run(self, arguments: Sequence[str], cwd: Path, environment: Mapping[str, str]) -> CommandResult: ...


class SubprocessRunner:
    def run(self, arguments: Sequence[str], cwd: Path, environment: Mapping[str, str]) -> CommandResult:
        try:
            with tempfile.TemporaryFile() as stdout, tempfile.TemporaryFile() as stderr:
                result = subprocess.run(arguments, cwd=cwd, env=dict(environment), check=False,
                                        stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr, timeout=180)
                if stdout.tell() > MAX_INPUT or stderr.tell() > MAX_INPUT:
                    raise SecurityError("scanner-evidence-oversized")
                stdout.seek(0)
                stderr.seek(0)
                return CommandResult(result.returncode, stdout.read().decode("utf-8"), stderr.read().decode("utf-8"))
        except (OSError, UnicodeError, subprocess.SubprocessError):
            raise SecurityError("scanner-unavailable") from None


@dataclass(frozen=True)
class Dependency:
    path: str
    name: str
    version: str
    license: str
    dev: bool = False
    optional: bool = False
    peer: bool = False
    peer_optional: bool = False


@dataclass(frozen=True)
class Policy:
    license_reviews: tuple[dict[str, object], ...]
    high_exceptions: tuple[dict[str, object], ...]


def _object(value: object) -> dict[str, object]:
    if not isinstance(value, dict):
        raise SecurityError("evidence-malformed")
    return cast(dict[str, object], value)


def _text(value: object) -> str:
    if not isinstance(value, str) or not value or len(value) > 2000 or any(ord(character) < 32 for character in value):
        raise SecurityError("evidence-malformed")
    return value


def _integer(value: object) -> int:
    if type(value) is not int or value < 0:
        raise SecurityError("evidence-malformed")
    return value


def _sha(value: object) -> str:
    if not isinstance(value, str) or re.fullmatch(r"[0-9a-f]{64}", value) is None:
        raise SecurityError("source-identity-unavailable")
    return value


def _pairs(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise SecurityError("evidence-duplicate")
        result[key] = value
    return result


def _constant(value: str) -> object:
    raise SecurityError("evidence-malformed")


def parse_json(source: str) -> object:
    if not source or len(source.encode("utf-8")) > MAX_INPUT:
        raise SecurityError("evidence-unavailable")
    try:
        return cast(object, json.loads(source, object_pairs_hook=_pairs, parse_constant=_constant))
    except (ValueError, RecursionError, TypeError):
        raise SecurityError("evidence-malformed") from None


def classify_license(value: str) -> LicenseClass:
    if value in ALLOWED:
        return "allowed"
    if " AND " in value:
        classes = [classify_license(item) for item in value.split(" AND ")]
        return "blocked" if "blocked" in classes else "review" if "review" in classes else "allowed"
    if re.search(r"(?:AGPL|SSPL|BUSL|NonCommercial|non-commercial|source-available|CC-[A-Z-]*NC)", value, re.IGNORECASE):
        return "blocked"
    if " OR " in value:
        return "blocked" if any(classify_license(item) == "blocked" for item in value.split(" OR ")) else "review"
    if re.fullmatch(r"(?:GPL|LGPL|MPL)-[A-Za-z0-9.+-]+|LicenseRef-[A-Za-z0-9.-]+", value):
        return "review"
    return "blocked"


def load_dependencies(source: str) -> tuple[Dependency, ...]:
    document = _object(parse_json(source))
    if type(document.get("lockfileVersion")) is not int or document["lockfileVersion"] != 3:
        raise SecurityError("lock-invalid")
    packages = _object(document.get("packages"))
    if "" not in packages or len(packages) < 2:
        raise SecurityError("lock-incomplete")
    dependencies: list[Dependency] = []
    for path, raw in packages.items():
        if not path:
            continue
        if re.fullmatch(r"(?:node_modules/(?:@[a-zA-Z0-9._-]+/)?[a-zA-Z0-9._-]+)(?:/node_modules/(?:@[a-zA-Z0-9._-]+/)?[a-zA-Z0-9._-]+)*", path) is None or ".." in PurePosixPath(path).parts:
            raise SecurityError("lock-identity-invalid")
        package = _object(raw)
        version = _text(package.get("version"))
        if re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+(?:[-+][A-Za-z0-9.+-]+)?", version) is None:
            raise SecurityError("lock-identity-invalid")
        integrity, resolved = _text(package.get("integrity")), _text(package.get("resolved"))
        if re.fullmatch(r"sha512-[A-Za-z0-9+/]{86}==", integrity) is None or not resolved.startswith("https://registry.npmjs.org/") or any(character in resolved for character in ("?", "#")):
            raise SecurityError("lock-identity-invalid")
        for flag in ("dev", "optional", "peer", "peerOptional"):
            if flag in package and type(package[flag]) is not bool:
                raise SecurityError("lock-identity-invalid")
        dependencies.append(Dependency(path, path.rsplit("node_modules/", 1)[1], version, _text(package.get("license")),
                                       package.get("dev") is True, package.get("optional") is True,
                                       package.get("peer") is True, package.get("peerOptional") is True))
    return tuple(dependencies)


def _date(value: object, now: datetime) -> None:
    try:
        date = datetime.strptime(_text(value), "%Y-%m-%d").replace(tzinfo=timezone.utc)
    except ValueError:
        raise SecurityError("policy-malformed") from None
    if date.date() > now.date():
        raise SecurityError("policy-malformed")


def load_policy(source: str, now: datetime) -> Policy:
    document = _object(parse_json(source))
    if set(document) != {"schemaVersion", "licenseReviews", "highExceptions"} or type(document["schemaVersion"]) is not int or document["schemaVersion"] != 1:
        raise SecurityError("policy-malformed")
    collections: list[tuple[dict[str, object], ...]] = []
    for kind, keys in (("licenseReviews", {"dependency", "version", "usage", "conclusion", "reviewer", "date"}),
                       ("highExceptions", {"dependency", "version", "advisory", "owner", "ownerAccepted", "acceptedOn", "exposure", "compensatingControl", "expiresAt", "knownExploited", "credentialExposure", "remotelyExploitableApplication"})):
        values = document[kind]
        if not isinstance(values, list):
            raise SecurityError("policy-malformed")
        records: list[dict[str, object]] = []
        identities: set[tuple[str, ...]] = set()
        for raw in cast(list[object], values):
            record = _object(raw)
            if set(record) != keys:
                raise SecurityError("policy-malformed")
            for key in keys - {"ownerAccepted", "knownExploited", "credentialExposure", "remotelyExploitableApplication"}:
                _text(record[key])
            identity = (_text(record["dependency"]), _text(record["version"]))
            if kind == "licenseReviews":
                _date(record["date"], now)
                if record["conclusion"] != "approved":
                    raise SecurityError("policy-unapproved")
            else:
                identity += (_text(record["advisory"]),)
                _date(record["acceptedOn"], now)
                if record["ownerAccepted"] is not True or any(record[key] is not False for key in ("knownExploited", "credentialExposure", "remotelyExploitableApplication")):
                    raise SecurityError("high-exception-forbidden")
                try:
                    expiry = datetime.fromisoformat(_text(record["expiresAt"]).replace("Z", "+00:00"))
                except ValueError:
                    raise SecurityError("policy-malformed") from None
                if expiry.tzinfo is None or expiry <= now:
                    raise SecurityError("high-exception-expired")
            if identity in identities:
                raise SecurityError("policy-duplicate")
            identities.add(identity)
            records.append(record)
        collections.append(tuple(records))
    return Policy(collections[0], collections[1])


def evaluate_audit(dependencies: tuple[Dependency, ...], result: CommandResult, policy: Policy = Policy((), ())) -> dict[str, int]:
    document = _object(parse_json(result.stdout))
    if set(document) != {"auditReportVersion", "vulnerabilities", "metadata"} or type(document["auditReportVersion"]) is not int or document["auditReportVersion"] != 2:
        raise SecurityError("audit-malformed")
    metadata = _object(document["metadata"])
    totals = _object(metadata.get("vulnerabilities"))
    inventory = _object(metadata.get("dependencies"))
    levels = {"critical", "high", "moderate", "low", "info"}
    if set(totals) != levels | {"total"} or set(inventory) != {"prod", "dev", "optional", "peer", "peerOptional", "total"}:
        raise SecurityError("audit-incomplete")
    for value in [*totals.values(), *inventory.values()]:
        _integer(value)
    expected_inventory = {"prod": 1 + sum(not any((item.dev, item.optional, item.peer, item.peer_optional)) for item in dependencies),
                          "dev": sum(item.dev for item in dependencies), "optional": sum(item.optional for item in dependencies),
                          "peer": sum(item.peer for item in dependencies), "peerOptional": sum(item.peer_optional for item in dependencies), "total": len(dependencies)}
    if inventory != expected_inventory:
        raise SecurityError("audit-incomplete")
    findings = _object(document["vulnerabilities"])
    counts = {level: 0 for level in levels}
    counts["highExcepted"] = 0
    by_path = {dependency.path: dependency for dependency in dependencies}
    for name, raw in findings.items():
        finding = _object(raw)
        severity = _text(finding.get("severity"))
        if severity not in levels or finding.get("name") != name:
            raise SecurityError("audit-unclassified")
        nodes, via = finding.get("nodes"), finding.get("via")
        if not isinstance(nodes, list) or not nodes or not isinstance(via, list) or not via:
            raise SecurityError("audit-incomplete")
        if type(finding.get("isDirect")) is not bool or not isinstance(finding.get("range"), str) or not isinstance(finding.get("effects"), list) or not isinstance(finding.get("fixAvailable"), (dict, bool)):
            raise SecurityError("audit-incomplete")
        sources: set[int | str] = set()
        via_severities: list[str] = []
        direct_severities: list[str] = []
        for raw_advisory in cast(list[object], via):
            if isinstance(raw_advisory, str):
                if raw_advisory not in findings or raw_advisory == name:
                    raise SecurityError("audit-incomplete")
                advisory_identity: int | str = raw_advisory
                linked_severity = _object(findings[raw_advisory]).get("severity")
                if linked_severity not in levels:
                    raise SecurityError("audit-unclassified")
                via_severities.append(cast(str, linked_severity))
            else:
                advisory = _object(raw_advisory)
                advisory_identity = _integer(advisory.get("source"))
                if advisory_identity == 0 or advisory.get("severity") not in levels or advisory.get("dependency") != name or advisory.get("name") != name:
                    raise SecurityError("audit-unclassified")
                for field in ("range", "url", "title"):
                    _text(advisory.get(field))
                via_severities.append(_text(advisory.get("severity")))
                direct_severities.append(_text(advisory.get("severity")))
                if severity == "high" and any(advisory.get(field) is True for field in ("knownExploited", "credentialExposure", "remotelyExploitableApplication")):
                    raise SecurityError("high-exception-forbidden")
            if advisory_identity in sources:
                raise SecurityError("audit-duplicate")
            sources.add(advisory_identity)
        ranks = {"info": 0, "low": 1, "moderate": 2, "high": 3, "critical": 4}
        # npm removes contributing advisory identities/severities when it emits a
        # metavulnerability as a dependency-name string. That dependency can also
        # aggregate unrelated higher advisories. Direct objects supply a strict
        # lower bound; referenced aggregates supply only an upper bound. Every
        # referenced finding is still classified and gated independently.
        if not max((ranks[level] for level in direct_severities), default=0) <= ranks[severity] <= max(ranks[level] for level in via_severities):
            raise SecurityError("audit-unclassified")
        paths = [_text(value) for value in cast(list[object], nodes)]
        if len(set(paths)) != len(paths) or any(path not in by_path or by_path[path].name != name for path in paths):
            raise SecurityError("audit-incomplete")
        counts[severity] += 1
        if severity == "high":
            approved = True
            for path in paths:
                for advisory in cast(list[object], via):
                    if not isinstance(advisory, dict):
                        approved = False
                        continue
                    source = _integer(_object(cast(object, advisory)).get("source"))
                    if not any(record["dependency"] == name and record["version"] == by_path[path].version and record["advisory"] == str(source) for record in policy.high_exceptions):
                        approved = False
            if approved:
                counts["highExcepted"] += 1
    def has_advisory(name: str, visited: frozenset[str]) -> bool:
        if name in visited:
            return False
        links = cast(list[object], _object(findings[name])["via"])
        return any(not isinstance(link, str) or has_advisory(link, visited | {name}) for link in links)

    if any(not has_advisory(name, frozenset()) for name in findings):
        raise SecurityError("audit-incomplete")
    if any(counts[level] != totals[level] for level in levels) or totals["total"] != len(findings) or sum(counts[level] for level in levels) != len(findings):
        raise SecurityError("audit-incomplete")
    expected_exit = 1 if counts["critical"] or counts["high"] else 0
    if result.returncode != expected_exit:
        raise SecurityError("audit-scanner-failed", counts)
    if counts["critical"] > 0 or counts["high"] != counts["highExcepted"]:
        raise SecurityError("vulnerability-policy-blocked", counts)
    return counts


def _read(path: Path) -> str:
    if path.is_symlink() or not path.is_file() or path.stat().st_size > MAX_INPUT:
        raise SecurityError("evidence-unavailable")
    return path.read_text(encoding="utf-8")


def _inventory(root: Path, runner: Runner, environment: Mapping[str, str]) -> tuple[Path, ...]:
    cached = runner.run(("git", "ls-files", "--cached", "-z"), root, environment)
    if cached.returncode != 0 or (cached.stdout and not cached.stdout.endswith("\0")):
        raise SecurityError("secret-inventory-unavailable")
    tracked = set(cached.stdout.split("\0")) - {""}
    result = runner.run(("git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"), root, environment)
    if result.returncode != 0 or not result.stdout.endswith("\0"):
        raise SecurityError("secret-inventory-unavailable")
    names = result.stdout[:-1].split("\0")
    if not names or len(names) != len(set(names)) or len(names) > 20000:
        raise SecurityError("secret-inventory-invalid")
    files: list[Path] = []
    size = 0
    for name in names:
        path = Path(name)
        absolute = root / path
        if not name or path.is_absolute() or ".." in path.parts or "\\" in name:
            raise SecurityError("secret-inventory-invalid")
        # Signature coverage is repository text/source, including documentation. Binary
        # media and Word documents/owner locks are explicitly outside that contract.
        lower_name = path.name.lower()
        parts = {part.lower() for part in path.parts}
        protected = (bool(parts & {"node_modules", ".git", "runtime-secrets", "runtime", "secrets", "dist", "dist-server", "coverage", "__pycache__"})
                     or ("data" in parts and path.parts[:3] != ("web", "src", "data"))
                     or (lower_name.startswith(".env") and not lower_name.endswith((".example", ".sample")))
                     or lower_name.endswith((".sqlite", ".sqlite-wal", ".sqlite-shm", ".db", ".db-wal", ".db-shm", ".key", ".pem", ".p12", ".pfx", ".tsbuildinfo", ".pyc")))
        if protected:
            if name not in tracked:
                continue
            # Tracked sentinels are source inputs, including their contents.
            if path.name != ".gitkeep":
                raise SecurityError("secret-inventory-protected")
        if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".webp", ".pdf", ".docx"}:
            continue
        if absolute.is_symlink() or any(parent.is_symlink() for parent in absolute.parents) or not absolute.is_file():
            raise SecurityError("secret-inventory-invalid")
        size += absolute.stat().st_size
        if absolute.stat().st_size > MAX_INPUT or size > 256 * 1024 * 1024:
            raise SecurityError("secret-inventory-oversized")
        files.append(absolute)
    if not files:
        raise SecurityError("secret-inventory-unavailable")
    return tuple(sorted(files))


def _inventory_digest(files: tuple[Path, ...], root: Path) -> str:
    digest = hashlib.sha256()
    for file in files:
        name = file.relative_to(root).as_posix().encode("utf-8")
        digest.update(len(name).to_bytes(8, "big"))
        digest.update(name)
        digest.update(hashlib.sha256(file.read_bytes()).digest())
    return digest.hexdigest()


def run_security(root: Path, runner: Runner, source_identity: Callable[[], str], *, now: datetime | None = None) -> dict[str, object]:
    counts: dict[str, int] = dict.fromkeys(COUNT_KEYS, 0)
    reasons: list[str] = []
    source_sha, lock_sha = "0" * 64, "0" * 64
    try:
        root = root.resolve(strict=True)
        source_sha = _sha(source_identity())
        lock_source = _read(root / "package-lock.json")
        lock_sha = hashlib.sha256(lock_source.encode("utf-8")).hexdigest()
        dependencies = load_dependencies(lock_source)
        counts["packages"] = len(dependencies)
        policy_source = _read(root / "security/ci-policy.json")
        started_at = datetime.now(timezone.utc)
        policy = load_policy(policy_source, now or started_at)
        configuration = tomllib.loads(_read(root / "security/gitleaks.toml"))
        if set(configuration) != {"title", "extend"} or configuration["title"] != "Workspace Monitor repository signatures" or _object(cast(object, configuration["extend"])) != {"useDefault": True} or _object(cast(object, configuration["extend"])).get("useDefault") is not True:
            raise SecurityError("secret-policy-invalid")
        for dependency in dependencies:
            category = classify_license(dependency.license)
            if category == "allowed":
                counts["licensesAllowed"] += 1
            elif category == "review" and any(record["dependency"] == dependency.name and record["version"] == dependency.version for record in policy.license_reviews):
                counts["licensesReviewed"] += 1
            else:
                counts["licensesReviewRequired" if category == "review" else "licensesBlocked"] += 1
        if counts["licensesReviewRequired"]:
            reasons.append("license-review-required")
        if counts["licensesBlocked"]:
            reasons.append("license-policy-blocked")
        with tempfile.TemporaryDirectory(prefix="wm-security-private-") as directory:
            private = Path(directory)
            environment = {key: value for key, value in os.environ.items() if key in {"PATH", "SYSTEMROOT", "SystemRoot", "TMPDIR", "GIT_DIR", "GIT_WORK_TREE"}}
            environment.update({"HOME": str(private), "NPM_CONFIG_USERCONFIG": str(private / "npmrc"), "NPM_CONFIG_GLOBALCONFIG": str(private / "global-npmrc"), "NPM_CONFIG_CACHE": str(private / "npm-cache"), "NPM_CONFIG_AUDIT": "true"})
            audit_root = private / "audit"
            audit_root.mkdir(mode=0o700)
            shutil.copyfile(root / "package.json", audit_root / "package.json")
            (audit_root / "package-lock.json").write_text(lock_source, encoding="utf-8")
            try:
                audit = runner.run(("npm", "audit", "--json", "--package-lock-only", "--audit-level=high", "--include=prod", "--include=dev", "--include=optional", "--include=peer", "--ignore-scripts", "--registry=https://registry.npmjs.org"), audit_root, environment)
                counts.update(evaluate_audit(dependencies, audit, policy))
            except SecurityError as error:
                reasons.append(error.code)
                counts.update(error.counts)
            files = _inventory(root, runner, environment)
            inventory_sha = _inventory_digest(files, root)
            snapshot = private / "source"
            snapshot.mkdir(mode=0o700)
            for file in files:
                target = snapshot / file.relative_to(root)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(file.read_bytes())
            version = runner.run(("gitleaks", "version"), private, environment)
            if version.returncode != 0 or version.stdout.strip() != "8.30.1":
                raise SecurityError("secret-tool-identity-invalid")
            secret_report = private / "secrets.json"
            empty_ignore = private / "empty-ignore"
            empty_ignore.write_text("", encoding="utf-8")
            result = runner.run(("gitleaks", "dir", str(snapshot), "--config", str(snapshot / "security/gitleaks.toml"), "--gitleaks-ignore-path", str(empty_ignore), "--redact=100", "--ignore-gitleaks-allow", "--no-banner", "--no-color", "--max-archive-depth=3", "--max-decode-depth=5", "--report-format=json", "--report-path", str(secret_report)), private, environment)
            findings = parse_json(_read(secret_report))
            if not isinstance(findings, list):
                raise SecurityError("secret-evidence-malformed")
            entries = cast(list[object], findings)
            if entries:
                for entry in entries:
                    finding = _object(entry)
                    if not all(isinstance(finding.get(key), str) for key in ("RuleID", "Secret", "Match", "File")):
                        raise SecurityError("secret-evidence-malformed")
                counts["secretFindings"] = len(entries)
                reasons.append("secret-policy-blocked")
            if result.returncode != (1 if entries else 0):
                raise SecurityError("secret-scanner-failed")
            if _inventory(root, runner, environment) != files or _inventory_digest(files, root) != inventory_sha:
                raise SecurityError("source-identity-drift")
        if _sha(source_identity()) != source_sha or hashlib.sha256(_read(root / "package-lock.json").encode("utf-8")).hexdigest() != lock_sha or _read(root / "security/ci-policy.json") != policy_source:
            raise SecurityError("source-identity-drift")
        finished_at = datetime.now(timezone.utc)
        if finished_at < started_at:
            raise SecurityError("policy-clock-invalid")
        # Preserve the optional reference-time override while advancing it by
        # actual elapsed time; it must not freeze expiry for a long scan.
        load_policy(policy_source, now + (finished_at - started_at) if now is not None else finished_at)
    except SecurityError as error:
        reasons.append(error.code)
    except (OSError, ValueError, UnicodeError, RecursionError):
        reasons.append("security-evidence-unavailable")
    return {"schemaVersion": 1, "gate": "security", "status": "blocked" if reasons else "passed", "sourceSha256": source_sha,
            "lockSha256": lock_sha, "counts": counts, "reasons": sorted(set(reasons))}
