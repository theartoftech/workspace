"""Test-only process faults for an explicitly approved disposable negative-check branch.

Install as scripts/hosted_negative_fixture.py only in the reviewed fault bundle.
Never install this adapter in the normal validation path.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import secrets
import stat
import subprocess
import sys
import tempfile
from typing import cast

from lab_observability import ci_security as security

CASE_ID = 'audit-unclassified'
CASES = frozenset({"critical", "high", "license-block", "license-review", "audit-unavailable", "audit-malformed", "audit-incomplete", "audit-unclassified", "secret"})
INJECTED_AUDIT_CASES = frozenset({"critical", "high", "audit-unavailable", "audit-malformed", "audit-incomplete", "audit-unclassified"})
EXPECTED_REASONS = {
    "critical": "vulnerability-policy-blocked", "high": "vulnerability-policy-blocked",
    "license-block": "license-policy-blocked", "license-review": "license-review-required",
    "audit-unavailable": "audit-scanner-failed", "audit-malformed": "evidence-duplicate",
    "audit-incomplete": "audit-incomplete", "audit-unclassified": "audit-unclassified",
    "secret": "secret-policy-blocked",
}
AUDIT_ARGUMENTS = ("npm", "audit", "--json", "--package-lock-only", "--audit-level=high", "--include=prod", "--include=dev", "--include=optional", "--include=peer", "--ignore-scripts", "--registry=https://registry.npmjs.org")
_CHILD = "from pathlib import Path; import sys; sys.stdout.write(Path(sys.argv[1]).read_text(encoding='utf-8')); raise SystemExit(int(sys.argv[2]))"


class ObservationError(ValueError):
    """Fixed diagnostic only; generated values and supplied evidence stay private."""


class FaultError(ObservationError):
    """The fixture or its proof could not be verified."""


def _case() -> str:
    if CASE_ID not in CASES:
        raise FaultError("WM_NEGATIVE_CASE_REFUSED")
    return CASE_ID


def _audit_payload(root: Path, case: str) -> str:
    dependencies = security.load_dependencies((root / "package-lock.json").read_text(encoding="utf-8"))
    counts = dict.fromkeys(("info", "low", "moderate", "high", "critical"), 0)
    findings: dict[str, object] = {}
    if case in ("critical", "high", "audit-unclassified"):
        dependency = dependencies[0]
        severity = "unknown" if case == "audit-unclassified" else case
        counts["info" if case == "audit-unclassified" else case] = 1
        findings[dependency.name] = {
            "name": dependency.name, "severity": severity, "isDirect": False,
            "via": [{"source": 99999901, "name": dependency.name, "dependency": dependency.name,
                     "title": "Generated denial fixture; no actual advisory assertion",
                     "url": "https://example.invalid/generated-denial", "severity": severity, "range": dependency.version}],
            "effects": [], "range": dependency.version, "nodes": [dependency.path], "fixAvailable": False,
        }
    inventory = {
        "prod": 1 + sum(not any((item.dev, item.optional, item.peer, item.peer_optional)) for item in dependencies),
        "dev": sum(item.dev for item in dependencies), "optional": sum(item.optional for item in dependencies),
        "peer": sum(item.peer for item in dependencies), "peerOptional": sum(item.peer_optional for item in dependencies),
        "total": len(dependencies),
    }
    if case == "audit-incomplete":
        del inventory["total"]
    payload = json.dumps({"auditReportVersion": 2, "vulnerabilities": findings,
                          "metadata": {"vulnerabilities": {**counts, "total": len(findings)}, "dependencies": inventory}})
    if case == "audit-malformed":
        payload = payload.replace('"auditReportVersion": 2', '"auditReportVersion": 2, "auditReportVersion": 2', 1)
    return payload


class FaultRunner(security.SubprocessRunner):
    def run(self, arguments: Sequence[str], cwd: Path, environment: Mapping[str, str]) -> security.CommandResult:
        case = _case()
        if tuple(arguments) != AUDIT_ARGUMENTS or case not in INJECTED_AUDIT_CASES:
            return super().run(arguments, cwd, environment)
        # Actual child-process execution exercises the unchanged production capture,
        # return-code handling and parser; this is labeled scanner-response injection.
        with tempfile.TemporaryDirectory(prefix="wm-negative-audit-") as directory:
            payload = Path(directory) / "response.json"
            payload.write_text(_audit_payload(cwd, case), encoding="utf-8")
            payload.chmod(0o600)
            code = 2 if case == "audit-unavailable" else 1 if case in {"critical", "high"} else 0
            return super().run((sys.executable, "-c", _CHILD, str(payload), str(code)), cwd, environment)


@dataclass(frozen=True)
class _Seed:
    root: Path
    path: Path
    device: int
    inode: int
    value: str = field(repr=False)


_seed: _Seed | None = None


def prepare_runtime_case(root: Path) -> None:
    """Call only immediately before the security CLI, after disposable builds."""
    global _seed
    if _case() != "secret":
        return
    if _seed is not None:
        raise FaultError("WM_NEGATIVE_SEED_COLLISION")
    root = root.resolve(strict=True)
    directory = root / "scripts"
    if directory.is_symlink() or not directory.is_dir():
        raise FaultError("WM_NEGATIVE_SEED_PATH_REFUSED")
    value = "ghp_" + "".join(secrets.choice("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789") for _ in range(36))
    path = directory / (".wm-negative-seed-" + secrets.token_hex(12) + ".txt")
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
        stream.write(value + "\n")
    observed = path.stat()
    _seed = _Seed(root, path, observed.st_dev, observed.st_ino, value)


def cleanup_runtime_case(root: Path) -> None:
    """Remove only the generated file whose exact ownership and bytes still match."""
    global _seed
    seed = _seed
    if seed is None:
        return
    _seed = None
    try:
        observed = seed.path.lstat()
        if root.resolve(strict=True) != seed.root or not stat.S_ISREG(observed.st_mode) or (observed.st_dev, observed.st_ino) != (seed.device, seed.inode) or seed.path.read_bytes() != (seed.value + "\n").encode("utf-8"):
            raise FaultError("WM_NEGATIVE_SEED_OWNERSHIP_CHANGED")
        seed.path.unlink()
    except (OSError, ValueError):
        raise FaultError("WM_NEGATIVE_SEED_CLEANUP_REFUSED") from None


def _object(value: object, keys: set[str]) -> dict[str, object]:
    if not isinstance(value, dict) or set(cast(dict[object, object], value)) != keys:
        raise FaultError("WM_NEGATIVE_ATTRIBUTION_REFUSED")
    return cast(dict[str, object], value)


def _license_counts(root: Path) -> dict[str, int]:
    dependencies = security.load_dependencies((root / "package-lock.json").read_text(encoding="utf-8"))
    policy = security.load_policy((root / "security/ci-policy.json").read_text(encoding="utf-8"), datetime.now(timezone.utc))
    counts = dict.fromkeys(("licensesAllowed", "licensesReviewed", "licensesReviewRequired", "licensesBlocked"), 0)
    for dependency in dependencies:
        category = security.classify_license(dependency.license)
        if category == "allowed":
            counts["licensesAllowed"] += 1
        elif category == "review" and any(record["dependency"] == dependency.name and record["version"] == dependency.version for record in policy.license_reviews):
            counts["licensesReviewed"] += 1
        else:
            counts["licensesReviewRequired" if category == "review" else "licensesBlocked"] += 1
    return {"packages": len(dependencies), **counts}


def observer_security(arguments: Sequence[str], result: subprocess.CompletedProcess[str], cwd: Path) -> None:
    """Observe a real CLI denial before the caller preserves its nonzero failure."""
    # Lazy import avoids a cycle when the outer production CI CLI imports this hook.
    from scripts.ci_validation import source_identity

    case = _case()
    seed = _seed
    try:
        if len(arguments) != 4 or arguments[0] not in {"python3", sys.executable} or tuple(arguments[1:3]) != ("scripts/check_ci_security.py", "--report") or result.returncode != 1:
            raise FaultError("WM_NEGATIVE_ATTRIBUTION_REFUSED")
        path = Path(arguments[3])
        if not path.is_absolute() or path.is_symlink() or any(parent.is_symlink() for parent in path.parents) or not path.is_file() or path.stat().st_size > security.MAX_INPUT or path.stat().st_nlink != 1 or path.stat().st_mode & 0o077:
            raise FaultError("WM_NEGATIVE_REPORT_REFUSED")
        raw = path.read_text(encoding="utf-8")
        report = _object(security.parse_json(raw), {"schemaVersion", "gate", "status", "sourceSha256", "lockSha256", "counts", "reasons"})
        counts = _object(report["counts"], set(security.COUNT_KEYS))
        if any(type(value) is not int or value < 0 for value in counts.values()):
            raise FaultError("WM_NEGATIVE_ATTRIBUTION_REFUSED")
        expected_license = _license_counts(cwd)
        if type(report["schemaVersion"]) is not int or report["schemaVersion"] != 1 or report["gate"] != "security" or report["status"] != "blocked" or report["sourceSha256"] != source_identity(cwd) or report["lockSha256"] != hashlib.sha256((cwd / "package-lock.json").read_bytes()).hexdigest() or report["reasons"] != [EXPECTED_REASONS[case]] or any(counts[key] != value for key, value in expected_license.items()):
            raise FaultError("WM_NEGATIVE_ATTRIBUTION_REFUSED")
        if counts["critical"] != (1 if case == "critical" else 0) or counts["high"] != (1 if case == "high" else 0) or counts["highExcepted"] != 0 or counts["secretFindings"] != (1 if case == "secret" else 0):
            raise FaultError("WM_NEGATIVE_ATTRIBUTION_REFUSED")
        if counts["licensesBlocked"] != (1 if case == "license-block" else 0) or counts["licensesReviewRequired"] != (1 if case == "license-review" else 0):
            raise FaultError("WM_NEGATIVE_ATTRIBUTION_REFUSED")
        if case in INJECTED_AUDIT_CASES and any(counts[key] != 0 for key in ("moderate", "low", "info")):
            raise FaultError("WM_NEGATIVE_ATTRIBUTION_REFUSED")
        if case == "secret" and (seed is None or seed.root != cwd.resolve(strict=True) or seed.value in raw + result.stdout + result.stderr):
            raise FaultError("WM_NEGATIVE_CANARY_DISCLOSURE_OR_OWNERSHIP_REFUSED")
    except Exception:
        raise FaultError("WM_NEGATIVE_ATTRIBUTION_REFUSED") from None
    finally:
        cleanup_runtime_case(cwd)
    sys.stdout.write("WM_NEGATIVE_DENIAL_OBSERVED case=" + case + " reason=" + EXPECTED_REASONS[case] + "\n")
