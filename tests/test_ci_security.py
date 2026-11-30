from __future__ import annotations

import hashlib
import io
import json
import os
import sys
import subprocess
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable, Mapping, Sequence, cast
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from lab_observability.ci_security import (  # noqa: E402
    CommandResult,
    SecurityError,
    classify_license,
    evaluate_audit,
    load_dependencies,
    load_policy,
    run_security,
)


def lock_document() -> dict[str, object]:
    return {
        "lockfileVersion": 3,
        "packages": {
            "": {"name": "generated-fixture", "version": "1.0.0"},
            "node_modules/fixture-runtime": {"version": "1.0.0", "license": "MIT", "resolved": "https://registry.npmjs.org/fixture-runtime/-/fixture-runtime-1.0.0.tgz", "integrity": "sha512-" + "A" * 86 + "=="},
            "node_modules/fixture-dev": {"version": "2.0.0", "license": "Apache-2.0", "dev": True, "resolved": "https://registry.npmjs.org/fixture-dev/-/fixture-dev-2.0.0.tgz", "integrity": "sha512-" + "B" * 86 + "=="},
            "node_modules/fixture-peer": {"version": "3.0.0", "license": "MIT AND ISC", "peer": True, "optional": True, "resolved": "https://registry.npmjs.org/fixture-peer/-/fixture-peer-3.0.0.tgz", "integrity": "sha512-" + "C" * 86 + "=="},
        },
    }


def audit_document(severity: str | None = None) -> dict[str, object]:
    counts = {level: 0 for level in ("info", "low", "moderate", "high", "critical")}
    findings: dict[str, object] = {}
    if severity is not None:
        counts[severity] = 1
        findings["fixture-runtime"] = {
            "name": "fixture-runtime", "severity": severity, "isDirect": True,
            "via": [{"source": 12345, "name": "fixture-runtime", "dependency": "fixture-runtime", "title": "generated finding", "url": "https://github.com/advisories/GHSA-aaaa-bbbb-cccc", "severity": severity, "range": "<2.0.0"}],
            "effects": [], "range": "<2.0.0", "nodes": ["node_modules/fixture-runtime"], "fixAvailable": False,
        }
    return {"auditReportVersion": 2, "vulnerabilities": findings,
            "metadata": {"vulnerabilities": {**counts, "total": len(findings)},
                         "dependencies": {"prod": 2, "dev": 1, "optional": 1, "peer": 1, "peerOptional": 0, "total": 3}}}


class FakeRunner:
    def __init__(self, audit: dict[str, object] | None = None) -> None:
        self.audit = audit_document() if audit is None else audit
        self.audit_exit = 0
        self.secret_exit = 0
        self.secret_findings: object = []
        self.version = "8.30.1\n"
        self.stderr = ""
        self.calls: list[tuple[str, ...]] = []
        self.environments: list[dict[str, str]] = []
        self.failure: Exception | None = None
        self.after_audit: Callable[[], object] = lambda: None

    def run(self, arguments: Sequence[str], cwd: Path, environment: Mapping[str, str]) -> CommandResult:
        self.calls.append(tuple(arguments))
        self.environments.append(dict(environment))
        if self.failure is not None:
            raise self.failure
        if arguments[0] == "git":
            return CommandResult(0, "package.json\0package-lock.json\0src/example.ts\0security/gitleaks.toml\0", "")
        if "audit" in arguments:
            self.after_audit()
            return CommandResult(self.audit_exit, json.dumps(self.audit), self.stderr)
        if "version" in arguments:
            return CommandResult(0, self.version, "")
        report = Path(arguments[arguments.index("--report-path") + 1])
        report.write_text(json.dumps(self.secret_findings), encoding="utf-8")
        return CommandResult(self.secret_exit, self.stderr, self.stderr)


class SecurityPolicyTests(unittest.TestCase):
    def test_inventory_covers_runtime_dev_optional_and_peer_entries(self) -> None:
        dependencies = load_dependencies(json.dumps(lock_document()))
        self.assertEqual(len(dependencies), 3)
        self.assertEqual({item.path for item in dependencies}, {"node_modules/fixture-runtime", "node_modules/fixture-dev", "node_modules/fixture-peer"})

    def test_licenses_follow_accepted_classes_and_conjunctions(self) -> None:
        for license_name in ("MIT", "MIT-0", "ISC", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "0BSD", "BlueOak-1.0.0", "Python-2.0", "CC0-1.0", "Unlicense", "CC-BY-4.0", "MIT AND ISC"):
            with self.subTest(license_name=license_name):
                self.assertEqual(classify_license(license_name), "allowed")
        for license_name in ("GPL-2.0-only", "LGPL-3.0-only", "MPL-2.0", "MIT OR GPL-2.0-only", "LicenseRef-custom"):
            with self.subTest(license_name=license_name):
                self.assertEqual(classify_license(license_name), "review")
        for license_name in ("", "UNKNOWN", "SSPL-1.0", "AGPL-3.0-only", "CC-BY-NC-4.0", "BUSL-1.1", "unrecognized-license", "MIT AND AGPL-3.0-only"):
            with self.subTest(license_name=license_name):
                self.assertEqual(classify_license(license_name), "blocked")

    def test_missing_malformed_duplicate_or_partial_inventory_is_refused(self) -> None:
        for payload in ("{}", "[]", '{"lockfileVersion":3,"packages":{},"packages":{}}', '{"lockfileVersion":NaN}', json.dumps({"lockfileVersion": 2, "packages": {}})):
            with self.subTest(payload=payload), self.assertRaises(SecurityError):
                load_dependencies(payload)
        for field in ("version", "integrity", "resolved", "license"):
            document = lock_document()
            packages = cast(dict[str, dict[str, object]], document["packages"])
            del packages["node_modules/fixture-runtime"][field]
            with self.subTest(field=field), self.assertRaises(SecurityError):
                load_dependencies(json.dumps(document))

    def test_unsafe_dependency_identity_is_refused_without_echo(self) -> None:
        canary = "generated-credential-" + os.urandom(12).hex()
        for path in ("../" + canary, "node_modules/../" + canary, "/" + canary, "node_modules/" + canary + "\n"):
            document = lock_document()
            packages = cast(dict[str, dict[str, object]], document["packages"])
            packages[path] = packages.pop("node_modules/fixture-runtime")
            with self.subTest(path=path), self.assertRaises(SecurityError) as error:
                load_dependencies(json.dumps(document))
            self.assertNotIn(canary, str(error.exception))

    def test_complete_clean_audit_and_reported_lower_severity_pass(self) -> None:
        dependencies = load_dependencies(json.dumps(lock_document()))
        for severity in (None, "info", "low", "moderate"):
            with self.subTest(severity=severity):
                counts = evaluate_audit(dependencies, CommandResult(0, json.dumps(audit_document(severity)), ""))
                self.assertEqual(counts[severity] if severity else counts["critical"], 1 if severity else 0)

    def test_critical_high_and_unavailable_scans_block(self) -> None:
        dependencies = load_dependencies(json.dumps(lock_document()))
        for severity in ("critical", "high"):
            with self.subTest(severity=severity), self.assertRaises(SecurityError):
                evaluate_audit(dependencies, CommandResult(1, json.dumps(audit_document(severity)), ""))
        for result in (CommandResult(1, json.dumps(audit_document()), ""), CommandResult(2, json.dumps(audit_document()), ""), CommandResult(0, "", ""), CommandResult(0, "{}", ""), CommandResult(0, '{"error":{}}', ""), CommandResult(0, "null", "")):
            with self.subTest(result=result), self.assertRaises(SecurityError):
                evaluate_audit(dependencies, result)

    def test_inconsistent_unknown_duplicate_partial_and_unclassified_audit_blocks(self) -> None:
        dependencies = load_dependencies(json.dumps(lock_document()))
        mutations: tuple[Callable[[dict[str, object]], None], ...] = (
            lambda d: d.update(auditReportVersion=1),
            lambda d: cast(dict[str, object], cast(dict[str, object], d["metadata"])["dependencies"]).update(total=2),
            lambda d: cast(dict[str, object], cast(dict[str, object], d["metadata"])["vulnerabilities"]).update(total=1),
            lambda d: cast(dict[str, object], d["vulnerabilities"]).update({"wrong": {"severity": "unknown"}}),
            lambda d: d.update(vulnerabilities=[]),
        )
        for mutate in mutations:
            document = audit_document()
            mutate(document)
            with self.subTest(document=document), self.assertRaises(SecurityError):
                evaluate_audit(dependencies, CommandResult(0, json.dumps(document), ""))
        document = audit_document("low")
        finding = cast(dict[str, dict[str, object]], document["vulnerabilities"])["fixture-runtime"]
        for nodes in (["node_modules/not-in-lock"], [], ["node_modules/fixture-runtime", "node_modules/fixture-runtime"]):
            finding["nodes"] = nodes
            with self.subTest(nodes=nodes), self.assertRaises(SecurityError):
                evaluate_audit(dependencies, CommandResult(0, json.dumps(document), ""))
        duplicate = json.dumps(audit_document()).replace('"auditReportVersion": 2', '"auditReportVersion": 2, "auditReportVersion": 2')
        with self.assertRaises(SecurityError):
            evaluate_audit(dependencies, CommandResult(0, duplicate, ""))

    def test_explicit_high_exception_is_exact_owned_current_and_fully_classified(self) -> None:
        now = datetime(2026, 11, 26, tzinfo=timezone.utc)
        exception: dict[str, object] = {"dependency": "fixture-runtime", "version": "1.0.0", "advisory": "12345", "owner": "generated owner", "ownerAccepted": True, "acceptedOn": "2026-11-25", "exposure": "Generated unreachable test path", "compensatingControl": "Generated bounded isolation", "expiresAt": "2026-11-27T00:00:00Z", "knownExploited": False, "credentialExposure": False, "remotelyExploitableApplication": False}
        document: dict[str, object] = {"schemaVersion": 1, "licenseReviews": [], "highExceptions": [exception]}
        policy = load_policy(json.dumps(document), now)
        dependencies = load_dependencies(json.dumps(lock_document()))
        result = CommandResult(1, json.dumps(audit_document("high")), "")
        self.assertEqual(evaluate_audit(dependencies, result, policy)["highExcepted"], 1)
        for field, value in (("ownerAccepted", False), ("ownerAccepted", 1), ("expiresAt", "2026-11-25T00:00:00Z"), ("knownExploited", True), ("credentialExposure", True), ("remotelyExploitableApplication", True), ("knownExploited", "unknown"), ("owner", ""), ("exposure", ""), ("compensatingControl", "")):
            changed = {**exception, field: value}
            with self.subTest(field=field, value=value), self.assertRaises(SecurityError):
                load_policy(json.dumps({**document, "highExceptions": [changed]}), now)
        for field, value in (("dependency", "other"), ("version", "2.0.0"), ("advisory", "99999")):
            policy = load_policy(json.dumps({**document, "highExceptions": [{**exception, field: value}]}), now)
            with self.subTest(field=field), self.assertRaises(SecurityError):
                evaluate_audit(dependencies, result, policy)
        with self.assertRaises(SecurityError):
            evaluate_audit(dependencies, CommandResult(1, json.dumps(audit_document("critical")), ""), load_policy(json.dumps(document), now))

    def test_every_advisory_is_classified_and_duplicate_or_inconsistent_evidence_blocks(self) -> None:
        dependencies = load_dependencies(json.dumps(lock_document()))
        for level in ("info", "low", "moderate", "high", "critical"):
            for field, value in (("severity", "unknown"), ("source", True), ("range", ""), ("dependency", "other")):
                document = audit_document(level)
                finding = cast(dict[str, dict[str, object]], document["vulnerabilities"])["fixture-runtime"]
                advisory = cast(list[dict[str, object]], finding["via"])[0]
                advisory[field] = value
                with self.subTest(level=level, field=field), self.assertRaises(SecurityError):
                    evaluate_audit(dependencies, CommandResult(1 if level in ("high", "critical") else 0, json.dumps(document), ""))
        document = audit_document("low")
        finding = cast(dict[str, dict[str, object]], document["vulnerabilities"])["fixture-runtime"]
        finding["via"] = cast(list[object], finding["via"]) * 2
        with self.assertRaises(SecurityError):
            evaluate_audit(dependencies, CommandResult(0, json.dumps(document), ""))

    def test_cyclic_metadata_without_an_actual_advisory_cannot_claim_complete_scan_evidence(self) -> None:
        dependencies = load_dependencies(json.dumps(lock_document()))
        document = audit_document("low")
        findings = cast(dict[str, dict[str, object]], document["vulnerabilities"])
        findings["fixture-runtime"]["via"] = ["fixture-dev"]
        findings["fixture-dev"] = {**findings["fixture-runtime"], "name": "fixture-dev", "nodes": ["node_modules/fixture-dev"], "via": ["fixture-runtime"]}
        totals = cast(dict[str, object], cast(dict[str, object], document["metadata"])["vulnerabilities"])
        totals.update(low=2, total=2)
        with self.assertRaises(SecurityError):
            evaluate_audit(load_dependencies(json.dumps(lock_document())), CommandResult(0, json.dumps(document), ""))
        document = audit_document("low")
        finding = cast(dict[str, dict[str, object]], document["vulnerabilities"])["fixture-runtime"]
        cast(list[dict[str, object]], finding["via"])[0]["severity"] = "critical"
        with self.assertRaises(SecurityError):
            evaluate_audit(dependencies, CommandResult(0, json.dumps(document), ""))

    def test_metavulnerability_severity_does_not_inherit_unrelated_higher_advisory(self) -> None:
        # npm serializes meta advisory identities as dependency names, so a parent
        # may inherit only a moderate advisory from a dependency aggregating High.
        document = audit_document("high")
        findings = cast(dict[str, dict[str, object]], document["vulnerabilities"])
        advisories = cast(list[dict[str, object]], findings["fixture-runtime"]["via"])
        advisories.append({**advisories[0], "source": 12346, "severity": "moderate"})
        findings["fixture-dev"] = {"name": "fixture-dev", "severity": "moderate", "isDirect": True, "via": ["fixture-runtime"], "effects": [], "range": "*", "nodes": ["node_modules/fixture-dev"], "fixAvailable": False}
        totals = cast(dict[str, object], cast(dict[str, object], document["metadata"])["vulnerabilities"])
        totals.update(moderate=1, total=2)
        with self.assertRaises(SecurityError) as error:
            evaluate_audit(load_dependencies(json.dumps(lock_document())), CommandResult(1, json.dumps(document), ""))
        self.assertEqual(error.exception.code, "vulnerability-policy-blocked")
        self.assertEqual(error.exception.counts["high"], 1)
        self.assertEqual(error.exception.counts["moderate"], 1)


class SecurityExecutionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(prefix="wm-security-test-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        (self.root / "src").mkdir()
        (self.root / "security").mkdir()
        (self.root / "package.json").write_text('{"name":"generated-fixture","private":true}')
        (self.root / "package-lock.json").write_text(json.dumps(lock_document()))
        (self.root / "src/example.ts").write_text("export const value: number = 1;\n")
        (self.root / "security/gitleaks.toml").write_text('title = "Workspace Monitor repository signatures"\n[extend]\nuseDefault = true\n')
        (self.root / "security/ci-policy.json").write_text('{"schemaVersion":1,"licenseReviews":[],"highExceptions":[]}')
        self.source = "a" * 64

    def check(self, runner: FakeRunner) -> dict[str, object]:
        return run_security(self.root, runner, lambda: self.source)

    def test_actual_scanners_are_invoked_with_complete_scope_and_isolated_configuration(self) -> None:
        runner = FakeRunner()
        with patch.dict(os.environ, {"NODE_ENV": "production", "NPM_CONFIG_OMIT": "dev", "NPM_TOKEN": "generated-" + os.urandom(12).hex(), "GITLEAKS_CONFIG": "/untrusted"}):
            report = self.check(runner)
        self.assertEqual(report["status"], "passed")
        self.assertEqual(report["gate"], "security")
        self.assertEqual(report["schemaVersion"], 1)
        self.assertEqual(report["sourceSha256"], self.source)
        self.assertEqual(report["lockSha256"], hashlib.sha256((self.root / "package-lock.json").read_bytes()).hexdigest())
        self.assertEqual(report["reasons"], [])
        counts = cast(dict[str, int], report["counts"])
        self.assertEqual(counts["packages"], 3)
        self.assertEqual(counts["licensesAllowed"], 3)
        audit = next(call for call in runner.calls if "audit" in call)
        for argument in ("--package-lock-only", "--include=prod", "--include=dev", "--include=optional", "--include=peer", "--ignore-scripts", "--registry=https://registry.npmjs.org"):
            self.assertIn(argument, audit)
        scanner = next(call for call in runner.calls if "dir" in call)
        self.assertIn("--redact=100", scanner)
        self.assertIn("--ignore-gitleaks-allow", scanner)
        for environment in runner.environments:
            self.assertNotIn("NPM_TOKEN", environment)
            self.assertNotIn("NPM_CONFIG_OMIT", environment)
            self.assertNotIn("GITLEAKS_CONFIG", environment)

    def test_real_mpl_review_requirement_blocks_without_fabricating_acceptance(self) -> None:
        document = lock_document()
        cast(dict[str, dict[str, object]], document["packages"])["node_modules/fixture-dev"]["license"] = "MPL-2.0"
        (self.root / "package-lock.json").write_text(json.dumps(document))
        report = self.check(FakeRunner())
        self.assertEqual(report["status"], "blocked")
        self.assertEqual(cast(dict[str, int], report["counts"])["licensesReviewRequired"], 1)
        self.assertIn("license-review-required", cast(list[str], report["reasons"]))

    def test_explicit_license_review_permits_only_exact_reviewable_dependency(self) -> None:
        document = lock_document()
        package = cast(dict[str, dict[str, object]], document["packages"])["node_modules/fixture-dev"]
        package["license"] = "MPL-2.0"
        (self.root / "package-lock.json").write_text(json.dumps(document))
        review: dict[str, object] = {"dependency": "fixture-dev", "version": "2.0.0", "usage": "Generated test-only example", "conclusion": "approved", "reviewer": "Generated human", "date": "2026-11-25"}
        policy: dict[str, object] = {"schemaVersion": 1, "licenseReviews": [review], "highExceptions": []}
        (self.root / "security/ci-policy.json").write_text(json.dumps(policy))
        report = self.check(FakeRunner())
        self.assertEqual(report["status"], "passed")
        self.assertEqual(cast(dict[str, int], report["counts"])["licensesReviewed"], 1)
        for field, value in (("dependency", "other"), ("version", "1.0.0"), ("usage", ""), ("conclusion", "pending"), ("reviewer", ""), ("date", "2999-01-01")):
            (self.root / "security/ci-policy.json").write_text(json.dumps({**policy, "licenseReviews": [{**review, field: value}]}))
            with self.subTest(field=field):
                self.assertEqual(self.check(FakeRunner())["status"], "blocked")
        (self.root / "security/ci-policy.json").write_text(json.dumps(policy))
        package["license"] = "AGPL-3.0-only"
        (self.root / "package-lock.json").write_text(json.dumps(document))
        self.assertEqual(self.check(FakeRunner())["status"], "blocked")

    def test_secret_policy_cannot_disable_rules_add_allowlists_or_supply_an_alternate_config(self) -> None:
        for content in ('title="Workspace Monitor repository signatures"\n[extend]\nuseDefault=false',
                        'title="Workspace Monitor repository signatures"\n[extend]\nuseDefault=1',
                        'title="Workspace Monitor repository signatures"\n[extend]\nuseDefault=true\ndisabledRules=["generic-api-key"]',
                        'title="Workspace Monitor repository signatures"\n[extend]\nuseDefault=true\n[[allowlists]]\nregexes=[".*"]'):
            (self.root / "security/gitleaks.toml").write_text(content)
            with self.subTest(content=content):
                self.assertEqual(self.check(FakeRunner())["status"], "blocked")

    def test_repository_documentation_is_scanned_and_unsupported_protected_files_are_not_read(self) -> None:
        class DocumentationRunner(FakeRunner):
            def run(self, arguments: Sequence[str], cwd: Path, environment: Mapping[str, str]) -> CommandResult:
                result = super().run(arguments, cwd, environment)
                if arguments[0] == "git":
                    return CommandResult(0, result.stdout + "documentation/example.md\0documentation/~$owner.docx\0web/src/data/fixture.ts\0", "")
                if "dir" in arguments:
                    snapshot = Path(arguments[arguments.index("dir") + 1])
                    if not (snapshot / "documentation/example.md").is_file():
                        raise SecurityError("secret-inventory-incomplete")
                return result

        (self.root / "documentation").mkdir()
        (self.root / "documentation/example.md").write_text("Generated documentation text\n")
        (self.root / "web/src/data").mkdir(parents=True)
        (self.root / "web/src/data/fixture.ts").write_text("export const generated: number = 1;\n")
        self.assertEqual(self.check(DocumentationRunner())["status"], "passed")

    def test_secret_canaries_never_reach_reports_or_output(self) -> None:
        canary = "generated-credential-" + os.urandom(18).hex()
        runner = FakeRunner()
        runner.stderr = canary
        runner.secret_exit = 1
        runner.secret_findings = [{"Secret": canary, "Match": canary, "File": canary, "RuleID": "generated-test"}]
        with patch("sys.stdout", new_callable=io.StringIO) as stdout, patch("sys.stderr", new_callable=io.StringIO) as stderr:
            report = self.check(runner)
        self.assertEqual(report["status"], "blocked")
        self.assertEqual(cast(dict[str, int], report["counts"])["secretFindings"], 1)
        self.assertNotIn(canary, json.dumps(report) + stdout.getvalue() + stderr.getvalue())
        self.assertEqual(set(report), {"schemaVersion", "gate", "status", "sourceSha256", "lockSha256", "counts", "reasons"})

    def test_missing_wrong_version_nonzero_and_malformed_secret_evidence_block(self) -> None:
        cases: tuple[tuple[str, int, object], ...] = (("8.0.0", 0, []), ("8.30.1", 1, []), ("8.30.1", 2, []), ("8.30.1", 0, {}), ("8.30.1", 0, [{"Secret": "x"}]))
        for version, exit_code, findings in cases:
            runner = FakeRunner()
            runner.version, runner.secret_exit, runner.secret_findings = version, exit_code, findings
            with self.subTest(version=version, exit_code=exit_code, findings=findings):
                self.assertEqual(self.check(runner)["status"], "blocked")
        runner = FakeRunner()
        runner.failure = OSError("generated private diagnostic")
        report = self.check(runner)
        self.assertEqual(report["status"], "blocked")
        self.assertNotIn("generated private diagnostic", json.dumps(report))

    def test_identity_drift_and_dependency_changes_during_scan_block(self) -> None:
        for change in (lambda: (self.root / "package-lock.json").write_text(json.dumps(lock_document()) + "\n"), lambda: setattr(self, "source", "b" * 64)):
            runner = FakeRunner()
            runner.after_audit = change
            with self.subTest(change=change):
                self.assertEqual(self.check(runner)["status"], "blocked")

    def test_invalid_source_identity_cannot_be_used_as_fresh_provenance(self) -> None:
        self.source = "unavailable"
        self.assertEqual(self.check(FakeRunner())["status"], "blocked")

    def test_unsafe_or_unreadable_inventory_blocks(self) -> None:
        class UnsafeRunner(FakeRunner):
            def run(self, arguments: Sequence[str], cwd: Path, environment: Mapping[str, str]) -> CommandResult:
                if arguments[0] == "git":
                    return CommandResult(0, "../outside\0", "")
                return super().run(arguments, cwd, environment)

        self.assertEqual(self.check(UnsafeRunner())["status"], "blocked")
        (self.root / "src/example.ts").unlink()
        (self.root / "src/example.ts").symlink_to(self.root / "package.json")
        self.assertEqual(self.check(FakeRunner())["status"], "blocked")

    def test_nested_private_inputs_are_skipped_before_stat_or_read(self) -> None:
        paths = ("server/secrets/token", "server/runtime/token", "server/client.pem", "server/.ENV.local", "server/SECRETS/token", "server/keys/client.P12", "server/secrets/.gitkeep")
        class PrivateRunner(FakeRunner):
            tracked_private: bool = False
            def run(self, arguments: Sequence[str], cwd: Path, environment: Mapping[str, str]) -> CommandResult:
                result = super().run(arguments, cwd, environment)
                if arguments[0] == "git" and ("--others" in arguments or self.tracked_private):
                    return CommandResult(0, result.stdout + "\0".join(paths) + "\0", "")
                return result
        # These paths deliberately do not exist: touching stat/content would fail.
        self.assertEqual(self.check(PrivateRunner())["status"], "passed")
        from scripts import ci_validation as ci
        def command(arguments: tuple[str, ...], *, cwd: Path, timeout: int = 900) -> subprocess.CompletedProcess[str]:
            result = PrivateRunner().run(arguments, cwd, {})
            return subprocess.CompletedProcess(arguments, result.returncode, result.stdout, result.stderr)
        with patch.object(ci, "run_command", side_effect=command):
            selected = {item.relative_to(self.root.resolve()).as_posix() for item in ci.source_files(self.root)}
        self.assertFalse(set(paths) & selected)
        runner = PrivateRunner(); runner.tracked_private = True
        self.assertIn("secret-inventory-protected", cast(list[str], self.check(runner)["reasons"]))

    def test_tracked_sentinel_content_reaches_the_signature_scanner(self) -> None:
        name = "probes/internal/data/.gitkeep"
        path = self.root / name; path.parent.mkdir(parents=True)
        canary = "generated-private-sentinel-" + os.urandom(12).hex()
        class SentinelRunner(FakeRunner):
            def run(self, arguments: Sequence[str], cwd: Path, environment: Mapping[str, str]) -> CommandResult:
                if arguments[0] == "git":
                    result = super().run(arguments, cwd, environment)
                    return CommandResult(0, result.stdout + name + "\0", "")
                if "dir" in arguments:
                    snapshot = Path(arguments[arguments.index("dir") + 1]) / name
                    if not snapshot.is_file():
                        raise SecurityError("sentinel-not-scanned")
                    if snapshot.read_text() == canary:
                        self.secret_findings = [{"Secret": canary, "Match": canary, "File": name, "RuleID": "generated"}]
                        self.secret_exit = 1
                return super().run(arguments, cwd, environment)
        for value in ("", "\n", canary):
            path.write_text(value)
            report = self.check(SentinelRunner())
            self.assertEqual(report["status"], "blocked" if value == canary else "passed")
            if value == canary:
                self.assertIn("secret-policy-blocked", cast(list[str], report["reasons"]))
            self.assertNotIn(canary, json.dumps(report))

    def test_exception_must_remain_valid_until_completion(self) -> None:
        start = datetime(2026, 11, 29, tzinfo=timezone.utc)
        exception: dict[str, object] = {"dependency": "fixture-runtime", "version": "1.0.0", "advisory": "12345", "owner": "generated owner", "ownerAccepted": True, "acceptedOn": "2026-11-25", "exposure": "Generated test", "compensatingControl": "Generated isolation", "expiresAt": (start + timedelta(seconds=30)).isoformat(), "knownExploited": False, "credentialExposure": False, "remotelyExploitableApplication": False}
        (self.root / "security/ci-policy.json").write_text(json.dumps({"schemaVersion": 1, "licenseReviews": [], "highExceptions": [exception]}))
        for elapsed in (10, 30, 60, -1):
            runner = FakeRunner(audit_document("high")); runner.audit_exit = 1
            with self.subTest(elapsed=elapsed), patch("lab_observability.ci_security.datetime", wraps=datetime) as clock:
                clock.now.side_effect = [start, start + timedelta(seconds=elapsed)]
                report = self.check(runner)
            self.assertEqual(report["status"], "passed" if elapsed == 10 else "blocked")
        runner = FakeRunner(audit_document("high")); runner.audit_exit = 1
        with patch("lab_observability.ci_security.datetime", wraps=datetime) as clock:
            clock.now.side_effect = [start + timedelta(days=1), start + timedelta(days=1, seconds=60)]
            report = run_security(self.root, runner, lambda: self.source, now=start)
        self.assertEqual(report["status"], "blocked")
        self.assertIn("high-exception-expired", cast(list[str], report["reasons"]))

    def test_untracked_protected_runtime_is_excluded_before_any_content_read(self) -> None:
        class RuntimeRunner(FakeRunner):
            def run(self, arguments: Sequence[str], cwd: Path, environment: Mapping[str, str]) -> CommandResult:
                result = super().run(arguments, cwd, environment)
                if arguments[0] == "git" and "--others" in arguments:
                    return CommandResult(0, result.stdout + "runtime/generated.sqlite\0node_modules\0.env.local\0", "")
                return result

        self.assertEqual(self.check(RuntimeRunner())["status"], "passed")


class SecurityCliTests(unittest.TestCase):
    def test_failed_rerun_replaces_a_stale_success_with_only_sanitized_blocked_evidence(self) -> None:
        from scripts import check_ci_security as cli
        with tempfile.TemporaryDirectory(prefix="wm-security-cli-") as directory:
            report = Path(directory).resolve() / "security.json"
            report.write_text('{"status":"passed","stale":true}')
            canary = "generated-private-" + os.urandom(12).hex()
            with patch.object(cli, "run_security", side_effect=RuntimeError(canary)), patch("sys.stdout", new_callable=io.StringIO) as stdout, patch("sys.stderr", new_callable=io.StringIO) as stderr:
                self.assertEqual(cli.main(["--report", str(report)]), 1)
            retained = report.read_text()
            self.assertEqual(json.loads(retained)["status"], "blocked")
            self.assertNotIn(canary, retained + stdout.getvalue() + stderr.getvalue())
            self.assertNotIn("stale", retained)
            self.assertEqual(report.stat().st_mode & 0o777, 0o600)

    def test_invalid_arguments_and_symlink_output_do_not_echo_or_change_the_target(self) -> None:
        from scripts import check_ci_security as cli
        canary = "generated-private-" + os.urandom(12).hex()
        with patch("sys.stdout", new_callable=io.StringIO) as stdout, patch("sys.stderr", new_callable=io.StringIO) as stderr:
            self.assertEqual(cli.main(["--invalid", canary]), 1)
        self.assertNotIn(canary, stdout.getvalue() + stderr.getvalue())
        with tempfile.TemporaryDirectory(prefix="wm-security-cli-") as directory:
            target, report = Path(directory) / "owned", Path(directory) / "report.json"
            target.write_text("unrelated user data")
            report.symlink_to(target)
            with patch("sys.stderr", new_callable=io.StringIO):
                self.assertEqual(cli.main(["--report", str(report)]), 1)
            self.assertEqual(target.read_text(), "unrelated user data")


if __name__ == "__main__":
    unittest.main()
