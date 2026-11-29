"""WM-27 policy, safe execution, evidence and disposable-build acceptance cases."""
from __future__ import annotations
import copy
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import traceback
from typing import Any, NamedTuple
import unittest
from unittest.mock import patch
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import ci_validation as ci
from scripts import install_ci_tools as installer

class DiskObservation(NamedTuple):
    total: int
    used: int
    free: int

class WorkflowPolicyTests(unittest.TestCase):
    def setUp(self) -> None:
        self.workflow: dict[str, Any] = ci.load_workflow(ROOT / ".github/workflows/validate.yml")

    def test_actual_workflow_obeys_accepted_policy(self) -> None:
        ci.validate_workflow(self.workflow)

    def test_unapproved_triggers_permissions_and_execution_surfaces_fail(self) -> None:
        cases: list[tuple[str, object]] = [("on", {"schedule": []}), ("on", {"pull_request_target": {}}), ("on", {"pull_request": {"branches": ["*"]}}), ("on", {"push": {"branches": ["feature"]}}), ("permissions", {"contents": "write"}), ("permissions", {"contents": "read", "packages": "write"}), ("runner", "self-hosted"), ("runner", ["ubuntu-24.04", "self-hosted"])]
        for kind, value in cases:
            with self.subTest(kind=kind):
                value_copy = copy.deepcopy(self.workflow)
                if kind == "runner":
                    value_copy["jobs"]["validate"]["runs-on"] = value
                else:
                    value_copy[kind] = value
                with self.assertRaises(ci.CIError):
                    ci.validate_workflow(value_copy)

    def test_unpinned_unknown_actions_and_hidden_failure_options_fail(self) -> None:
        for mutation in ("floating", "unknown", "continue", "step-if", "job-if", "extra-job", "extra-step", "secret", "cache"):
            with self.subTest(mutation=mutation):
                document = copy.deepcopy(self.workflow)
                job = document["jobs"]["validate"]
                steps = job["steps"]
                if mutation == "floating": steps[0]["uses"] = "actions/checkout@v7"
                elif mutation == "unknown": steps[0]["uses"] = "unknown/action@" + "a" * 40
                elif mutation == "continue": steps[-2]["continue-on-error"] = True
                elif mutation == "step-if": steps[-2]["if"] = "false"
                elif mutation == "job-if": job["if"] = "false"
                elif mutation == "extra-job": document["jobs"]["deploy"] = copy.deepcopy(job)
                elif mutation == "extra-step": steps.append({"run": "curl https://unapproved.invalid"})
                elif mutation == "secret": job["env"] = {"TOKEN": "${{ secrets.LAB_TOKEN }}"}
                else: steps.append({"uses": "actions/cache@" + "a" * 40})
                with self.assertRaises(ci.CIError): ci.validate_workflow(document)

    def test_upload_is_only_successful_allowlisted_report_with_exact_retention(self) -> None:
        for key, value in (("path", "."), ("path", "**/*"), ("path", "raw.log"), ("retention-days", 90), ("if-no-files-found", "warn"), ("include-hidden-files", True), ("if", "always()")):
            with self.subTest(key=key, value=value):
                document = copy.deepcopy(self.workflow)
                upload = document["jobs"]["validate"]["steps"][-1]
                if key == "if": upload[key] = value
                else: upload["with"][key] = value
                with self.assertRaises(ci.CIError): ci.validate_workflow(document)

class RequiredEvidenceTests(unittest.TestCase):
    def evidence(self) -> dict[str, Any]:
        return {"schemaVersion": 1, "status": "passed", "sourceSha256": "a" * 64, "commitSha": "c" * 40, "lockSha256": "b" * 64, "runId": "12345-1", "createdAt": 1000,
                "gates": [{"name": name, "status": "passed"} for name in ci.REQUIRED_GATES],
                "securityCounts": {"packages": 1, "licensesAllowed": 1, "licensesReviewed": 0, "licensesReviewRequired": 0, "licensesBlocked": 0, "critical": 0, "high": 0, "highExcepted": 0, "moderate": 2, "low": 1, "info": 0, "secretFindings": 0},
                "tests": {"application": 219, "server": 164, "python": 117},
                "coverage": {name: 91.0 for name in ("statements", "branches", "functions", "lines")}}

    def validate(self, evidence: dict[str, Any]) -> None:
        ci.validate_evidence(evidence, source_sha256="a" * 64, commit_sha="c" * 40, lock_sha256="b" * 64, run_id="12345-1", now=1010)

    def test_complete_current_success_is_accepted(self) -> None:
        self.assertEqual(set(ci.REQUIRED_GATES), {"tool-identities", "workflow-policy", "locked-install", "application-tests", "server-coverage", "python-tests", "lint", "types", "browser-build", "server-build", "helm-lint", "helm-render-policy", "portal-image", "api-image", "security"})
        self.validate(self.evidence())

    def test_missing_duplicate_unknown_skipped_cancelled_pending_and_failed_block(self) -> None:
        for mutation in ("missing", "duplicate", "unknown", "skipped", "cancelled", "pending", "failed"):
            with self.subTest(mutation=mutation):
                report = self.evidence()
                if mutation == "missing": report["gates"].pop()
                elif mutation == "duplicate": report["gates"].append(report["gates"][0])
                elif mutation == "unknown": report["gates"][0]["name"] = "unknown"
                else: report["gates"][0]["status"] = mutation
                with self.assertRaises(ci.CIError): self.validate(report)

    def test_source_commit_lock_run_freshness_and_schema_are_exact(self) -> None:
        for key, value in (("sourceSha256", "b" * 64), ("commitSha", "d" * 40), ("lockSha256", "d" * 64), ("runId", "old-1"), ("createdAt", 0), ("createdAt", 1020), ("schemaVersion", 2), ("schemaVersion", True), ("securityCounts", {"raw": "unsafe"}), ("status", "skipped"), ("rawOutput", "unsafe")):
            with self.subTest(key=key, value=value):
                report = self.evidence(); report[key] = value
                with self.assertRaises(ci.CIError): self.validate(report)

    def test_all_four_coverage_metrics_and_positive_counts_are_required(self) -> None:
        for metric in ("statements", "branches", "functions", "lines"):
            for value in (89.99, -1, 101, float("nan"), True, "99", None):
                report = self.evidence(); report["coverage"][metric] = value
                with self.assertRaises(ci.CIError): self.validate(report)
        for key in ("coverage", "tests"):
            report = self.evidence(); report[key].pop(next(iter(report[key])))
            with self.assertRaises(ci.CIError): self.validate(report)
        report = self.evidence(); report["tests"]["python"] = 0
        with self.assertRaises(ci.CIError): self.validate(report)

    def test_free_text_and_generated_canaries_cannot_be_retained(self) -> None:
        canary = "WM_GENERATED_SECRET_" + os.urandom(12).hex()
        for where in ("top", "gate", "coverage"):
            report = self.evidence()
            if where == "top": report["logs"] = canary
            elif where == "gate": report["gates"][0]["diagnostic"] = canary
            else: report["coverage"]["details"] = canary
            with self.assertRaises(ci.CIError) as caught: self.validate(report)
            self.assertFalse(canary in str(caught.exception), "Generated canary escaped")

    def test_report_is_private_exclusive_and_refuses_symlink(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve(); path = root / "validation.json"
            ci.write_report(path, self.evidence())
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
            with self.assertRaises(ci.CIError): ci.write_report(path, self.evidence())
            link = root / "link.json"; link.symlink_to(path)
            with self.assertRaises(ci.CIError): ci.write_report(link, self.evidence())

class SafeCommandAndSourceTests(unittest.TestCase):
    def test_failure_timeout_and_oserror_suppress_canary_even_in_traceback(self) -> None:
        canary = "WM_GENERATED_SECRET_" + os.urandom(12).hex()
        failures: list[object] = [subprocess.CompletedProcess([canary], 17, canary, canary), subprocess.TimeoutExpired([canary], 1, canary, canary), OSError(canary)]
        for failure in failures:
            options: dict[str, Any] = {"side_effect": failure} if isinstance(failure, BaseException) else {"return_value": failure}
            with patch.object(ci.subprocess, "run", **options) as command, patch("sys.stdout", new_callable=io.StringIO) as output, patch("sys.stderr", new_callable=io.StringIO) as errors:
                with self.assertRaises(ci.CIError) as caught: ci.run_command(("fake", canary), cwd=ROOT, timeout=1)
            self.assertFalse(canary in "".join(traceback.format_exception(caught.exception)) + output.getvalue() + errors.getvalue(), "Generated canary escaped")
            self.assertTrue(command.call_args.kwargs["capture_output"])
            self.assertIs(command.call_args.kwargs["stdin"], subprocess.DEVNULL)
            self.assertEqual(command.call_args.kwargs["timeout"], 1)

    def test_strict_json_rejects_duplicate_nonfinite_partial_and_deep_results(self) -> None:
        for payload in ('{"status":"passed","status":"failed"}', '{"value":NaN}', '{"value":Infinity}', '{"value":1e999}', '{"value":', '[' * 1200 + '0' + ']' * 1200):
            with tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "evidence.json"; path.write_text(payload, encoding="utf-8")
                with self.assertRaises(ci.CIError): ci.read_json(path)

    def test_invalid_cli_arguments_do_not_echo_canary(self) -> None:
        canary = "WM_GENERATED_SECRET_" + os.urandom(12).hex()
        for main in (ci.main, installer.main):
            with patch("sys.stdout", new_callable=io.StringIO) as output, patch("sys.stderr", new_callable=io.StringIO) as errors:
                result = main(["--unknown", canary])
            self.assertEqual(result, 1)
            self.assertFalse(canary in output.getvalue() + errors.getvalue(), "Generated canary escaped")

    def test_hosted_context_requires_actual_environment_event_repo_ref_and_commit(self) -> None:
        environment = {"GITHUB_ACTIONS": "true", "RUNNER_ENVIRONMENT": "github-hosted", "GITHUB_EVENT_NAME": "push", "GITHUB_REPOSITORY": "theartoftech/workspace", "GITHUB_REF": "refs/heads/main", "GITHUB_SHA": "c" * 40, "GITHUB_RUN_ID": "12345", "GITHUB_RUN_ATTEMPT": "1"}
        result = subprocess.CompletedProcess(["git"], 0, "c" * 40 + "\n", "")
        with patch.dict(os.environ, environment, clear=True), patch.object(ci, "run_command", return_value=result):
            self.assertEqual(ci.verify_hosted_context(ROOT), "c" * 40)
        for key, value in (("GITHUB_ACTIONS", "false"), ("RUNNER_ENVIRONMENT", "self-hosted"), ("GITHUB_EVENT_NAME", "pull_request_target"), ("GITHUB_REPOSITORY", "other/repo"), ("GITHUB_REF", "refs/heads/feature"), ("GITHUB_SHA", "d" * 40), ("GITHUB_RUN_ID", ""), ("GITHUB_RUN_ATTEMPT", "old")):
            with patch.dict(os.environ, {**environment, key: value}, clear=True), patch.object(ci, "run_command", return_value=result):
                with self.assertRaises(ci.CIError): ci.verify_hosted_context(ROOT)
        for event, ref in (("pull_request", "refs/pull/1/merge"), ("workflow_dispatch", "refs/heads/codex/verify")):
            with patch.dict(os.environ, {**environment, "GITHUB_EVENT_NAME": event, "GITHUB_REF": ref}, clear=True), patch.object(ci, "run_command", return_value=result):
                self.assertEqual(ci.verify_hosted_context(ROOT), "c" * 40)

    def test_exact_hosted_tool_versions_include_git_and_refuse_drift(self) -> None:
        versions: dict[tuple[str, ...], str] = {("python3", "--version"): "Python 3.12.3", ("node", "--version"): "v24.16.0", ("npm", "--version"): "11.13.0", ("gitleaks", "version"): "8.30.1", ("git", "--version"): "git version 2.56.1", ("helm", "version", "--template", "{{.Version}}"): "v4.3.2", ("docker", "version", "--format", "{{.Client.Version}}/{{.Server.Version}}"): "28.0.4/28.0.4", ("docker", "buildx", "version"): "github.com/docker/buildx v0.39.0 abc123"}
        for drift in ("none", "git", "runner-buildx"):
            calls: list[tuple[str, ...]] = []
            def runner(arguments: tuple[str, ...], *, cwd: Path, timeout: int = 900) -> subprocess.CompletedProcess[str]:
                calls.append(arguments)
                output = versions[arguments]
                if drift == "git" and arguments == ("git", "--version"): output = "git version 2.99.0"
                if drift == "runner-buildx" and arguments == ("docker", "buildx", "version"): output = "github.com/docker/buildx v0.39.1 abc123"
                return subprocess.CompletedProcess(list(arguments), 0, output, "")
            with patch.object(ci, "run_command", side_effect=runner):
                if drift != "none":
                    with self.assertRaises(ci.CIError): ci.verify_hosted_tools(ROOT)
                else:
                    ci.verify_hosted_tools(ROOT); self.assertIn(("git", "--version"), calls)

    def test_source_identity_binds_dirty_new_source_and_executable_mode(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve(); subprocess.run(["git", "init", "-q", str(root)], check=True, capture_output=True)
            (root / "scripts").mkdir(); path = root / "scripts/check.py"; path.write_text("original", encoding="utf-8")
            subprocess.run(["git", "-C", str(root), "add", "scripts/check.py"], check=True, capture_output=True)
            first = ci.source_identity(root); path.write_text("modified", encoding="utf-8")
            self.assertNotEqual(ci.source_identity(root), first)
            second = ci.source_identity(root); (root / "scripts/new.py").write_text("new", encoding="utf-8")
            self.assertNotEqual(ci.source_identity(root), second)
            third = ci.source_identity(root); path.chmod(0o755)
            self.assertNotEqual(ci.source_identity(root), third)
            (root / "security").mkdir(); policy = root / "security/ci-policy.json"; policy.write_text("{}", encoding="utf-8")
            policy_before = ci.source_identity(root); policy.write_text('{"changed":true}', encoding="utf-8")
            self.assertNotEqual(ci.source_identity(root), policy_before)
            (root / "scripts/escape.py").symlink_to(path)
            with self.assertRaises(ci.CIError): ci.source_identity(root)

    def test_protected_runtime_env_and_sqlite_are_excluded_without_reads(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve(); subprocess.run(["git", "init", "-q", str(root)], check=True, capture_output=True)
            (root / "scripts").mkdir(); (root / "scripts/safe.py").write_text("pass", encoding="utf-8")
            before = ci.source_identity(root)
            for name in ("server/.env.local", "server/runtime/private.key", "server/data/incidents.sqlite", "scripts/cache.tsbuildinfo"):
                path = root / name; path.parent.mkdir(parents=True, exist_ok=True); path.write_text("WM_GENERATED_SECRET", encoding="utf-8")
            self.assertEqual(ci.source_identity(root), before)
            subprocess.run(["git", "-C", str(root), "add", "server/.env.local"], check=True, capture_output=True)
            with self.assertRaises(ci.CIError): ci.source_identity(root)

    def test_low_disk_capacity_refuses_before_docker_mutation(self) -> None:
        with tempfile.TemporaryDirectory() as directory, patch.object(ci.shutil, "disk_usage", return_value=DiskObservation(100, 99, 1)):
            calls: list[tuple[str, ...]] = []
            def runner(arguments: tuple[str, ...], *, cwd: Path, timeout: int = 900) -> subprocess.CompletedProcess[str]:
                calls.append(arguments); return subprocess.CompletedProcess(list(arguments), 0, "", "")
            with self.assertRaises(ci.CIError): ci.build_images(ROOT, Path(directory), revision="a" * 64, runner=runner)
            self.assertEqual(calls, [])

    def test_builder_cleanup_handles_success_build_failure_partial_create_and_cleanup_failure(self) -> None:
        for failure in ("none", "build", "partial-create", "cleanup"):
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as directory, patch.object(ci.shutil, "disk_usage", return_value=DiskObservation(100 << 30, 10 << 30, 90 << 30)):
                commands: list[tuple[str, ...]] = []; builder = ""; present = False; builds = 0
                def runner(arguments: tuple[str, ...], *, cwd: Path, timeout: int = 900) -> subprocess.CompletedProcess[str]:
                    nonlocal builder, present, builds
                    commands.append(arguments); output = ""
                    if arguments[:3] == ("docker", "buildx", "ls"): output = builder + "\n" if present else "default\n"
                    elif arguments[:3] == ("docker", "buildx", "create"):
                        builder = arguments[arguments.index("--name") + 1]; present = True
                        if failure == "partial-create": raise ci.CIError("CI_COMMAND_FAILED")
                    elif arguments[:3] == ("docker", "buildx", "build"):
                        builds += 1
                        if failure == "build" and builds == 2: raise ci.CIError("CI_COMMAND_FAILED")
                    elif arguments[:3] == ("docker", "buildx", "rm"):
                        if failure == "cleanup": raise ci.CIError("CI_COMMAND_FAILED")
                        present = False
                    return subprocess.CompletedProcess(list(arguments), 0, output, "")
                if failure == "none": ci.build_images(ROOT, Path(directory), revision="a" * 64, runner=runner)
                else:
                    with self.assertRaises(ci.CIError): ci.build_images(ROOT, Path(directory), revision="a" * 64, runner=runner)
                self.assertEqual([c for c in commands if c[:3] == ("docker", "buildx", "rm")], [("docker", "buildx", "rm", "--force", builder)])
                self.assertRegex(builder, r"^wm-ci-[0-9a-f]{32}$")
                self.assertFalse(any("--use" in c or "push" in c or "prune" in c for c in commands))
                builds_commands = [c for c in commands if c[:3] == ("docker", "buildx", "build")]
                self.assertEqual(len(builds_commands), 0 if failure == "partial-create" else 2)
                for command in builds_commands:
                    self.assertIn("--no-cache", command); self.assertIn("type=cacheonly", command); self.assertIn(builder, command)
                if failure != "cleanup": self.assertFalse(present)

    def test_security_report_is_closed_and_current_with_reviewed_policy_support(self) -> None:
        report: dict[str, Any] = {"schemaVersion": 1, "gate": "security", "status": "passed", "sourceSha256": "a" * 64, "lockSha256": "b" * 64, "counts": {"packages": 408, "licensesAllowed": 407, "licensesReviewed": 1, "licensesReviewRequired": 0, "licensesBlocked": 0, "critical": 0, "high": 1, "highExcepted": 1, "moderate": 2, "low": 0, "info": 0, "secretFindings": 0}, "reasons": []}
        ci.validate_security_report(report, source_sha256="a" * 64, lock_sha256="b" * 64)
        for mutation in ("missing", "blocked", "review", "high", "secret", "source", "unclassified", "leak", "bool"):
            value = copy.deepcopy(report)
            if mutation == "missing": value["counts"].pop("packages")
            elif mutation == "blocked": value["status"] = "blocked"
            elif mutation == "review": value["counts"]["licensesReviewRequired"] = 1
            elif mutation == "high": value["counts"]["highExcepted"] = 0
            elif mutation == "secret": value["counts"]["secretFindings"] = 1
            elif mutation == "source": value["sourceSha256"] = "c" * 64
            elif mutation == "unclassified": value["counts"]["licensesAllowed"] = 400
            elif mutation == "bool": value["schemaVersion"] = True
            else: value["raw"] = "WM_GENERATED_SECRET"
            with self.assertRaises(ci.CIError): ci.validate_security_report(value, source_sha256="a" * 64, lock_sha256="b" * 64)

class RunnerIntegrationTests(unittest.TestCase):
    def test_unknown_gate_name_cannot_disclose_a_generated_canary(self) -> None:
        canary = "WM_GENERATED_SECRET_" + os.urandom(12).hex()
        with tempfile.TemporaryDirectory() as directory, patch.object(ci, "run_validation", side_effect=ci.GateError(canary)), patch("sys.stderr", new_callable=io.StringIO) as errors:
            self.assertEqual(ci.main(["--hosted", "--report", str(Path(directory) / "report.json")]), 1)
        self.assertEqual(errors.getvalue(), "CI_VALIDATION_BLOCKED gate=validation; raw tool diagnostics withheld.\n")

    def test_tool_gate_failure_names_only_fixed_gate_and_retains_no_report(self) -> None:
        canary = "WM_GENERATED_SECRET_" + os.urandom(12).hex()
        with tempfile.TemporaryDirectory() as directory:
            report = Path(directory) / "validation.json"
            with patch.object(ci, "source_identity", return_value="a" * 64), patch.object(ci, "verify_hosted_context", return_value="c" * 40), patch.object(ci, "verify_hosted_tools", side_effect=ci.CIError(canary)), patch("sys.stderr", new_callable=io.StringIO) as errors:
                result = ci.main(["--hosted", "--report", str(report)])
            self.assertEqual(result, 1)
            self.assertEqual(errors.getvalue(), "CI_VALIDATION_BLOCKED gate=tool-identities; raw tool diagnostics withheld.\n")
            self.assertFalse(report.exists())
            self.assertNotIn(canary, errors.getvalue())

    def test_hosted_tools_select_private_buildx_without_changing_user_config(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            tools, user_config = root / "tools", root / "user-docker"
            user_config.mkdir(); config = user_config / "config.json"
            config.write_text('{"credsStore":"preserve"}', encoding="utf-8")
            selected: list[str] = []
            def blocked(*arguments: object, **options: object) -> dict[str, object]:
                selected.append(os.environ["DOCKER_CONFIG"])
                raise ci.CIError("CI_HOSTED_CONTEXT_INVALID")
            with patch.dict(os.environ, {"WM_CI_TOOLS": str(tools), "DOCKER_CONFIG": str(user_config)}), patch.object(ci, "run_validation", side_effect=blocked), patch("sys.stderr", new_callable=io.StringIO):
                self.assertEqual(ci.main(["--hosted", "--report", str(root / "report.json")]), 1)
            self.assertEqual(selected, [str(tools / "buildx")])
            self.assertEqual(config.read_text(encoding="utf-8"), '{"credsStore":"preserve"}')

    def test_generated_complete_run_passes_and_skipped_tests_block_before_builds(self) -> None:
        workflow = ci.load_workflow(ROOT / ".github/workflows/validate.yml")
        for skipped in (False, True):
            with self.subTest(skipped=skipped), tempfile.TemporaryDirectory() as directory:
                root = Path(directory); (root / "package-lock.json").write_text("{}", encoding="utf-8")
                private = root / "private"; private.mkdir()
                def runner(arguments: tuple[str, ...], *, cwd: Path, timeout: int = 900) -> subprocess.CompletedProcess[str]:
                    stderr = ""
                    if "--reporter=json" in arguments:
                        path = Path(next(a.split("=", 1)[1] for a in arguments if a.startswith("--outputFile=")))
                        path.write_text(json.dumps({"numTotalTests": 2, "numPassedTests": 1 if skipped else 2, "numPendingTests": 1 if skipped else 0, "numFailedTests": 0, "numTodoTests": 0, "success": True}), encoding="utf-8")
                        for argument in arguments:
                            if argument.startswith("--coverage.reportsDirectory="):
                                coverage = Path(argument.split("=", 1)[1]); coverage.mkdir()
                                (coverage / "coverage-summary.json").write_text(json.dumps({"total": {key: {"pct": 95} for key in ci.METRICS}}), encoding="utf-8")
                    elif "unittest" in arguments:
                        stderr = "\nRan 23 tests in 1.0s\n\nOK\n"
                    elif "scripts/check_ci_security.py" in arguments:
                        Path(arguments[-1]).write_text(json.dumps({"schemaVersion": 1, "gate": "security", "status": "passed", "sourceSha256": "a" * 64, "lockSha256": hashlib.sha256(b"{}").hexdigest(), "counts": {"packages": 1, "licensesAllowed": 1, "licensesReviewed": 0, "licensesReviewRequired": 0, "licensesBlocked": 0, "critical": 0, "high": 0, "highExcepted": 0, "moderate": 0, "low": 0, "info": 0, "secretFindings": 0}, "reasons": []}), encoding="utf-8")
                    return subprocess.CompletedProcess(list(arguments), 0, "", stderr)
                with patch.object(ci, "source_identity", return_value="a" * 64), patch.object(ci, "verify_hosted_context", return_value="c" * 40), patch.object(ci, "verify_hosted_tools"), patch.object(ci, "load_workflow", return_value=workflow), patch.object(ci, "run_command", side_effect=runner), patch.object(ci, "build_images") as images:
                    if skipped:
                        with self.assertRaises(ci.CIError): ci.run_validation(root, private, run_id="12345-1", hosted=True)
                        images.assert_not_called()
                    else:
                        report = ci.run_validation(root, private, run_id="12345-1", hosted=True)
                        self.assertEqual(report["status"], "passed"); images.assert_called_once()

class ToolInstallationTests(unittest.TestCase):
    def test_bad_checksum_fails_before_extraction(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tool.tar.gz"; path.write_bytes(b"wrong")
            with self.assertRaises(installer.ToolError): installer.verify_archive(path, "a" * 64)
            installer.verify_archive(path, hashlib.sha256(b"wrong").hexdigest())

    def test_only_fixed_https_tools_are_accepted(self) -> None:
        self.assertEqual(set(installer.TOOLS), {"node", "helm", "gitleaks", "buildx"})
        for tool in installer.TOOLS.values():
            self.assertRegex(tool.sha256, r"^[0-9a-f]{64}$"); self.assertTrue(tool.url.startswith("https://")); self.assertNotIn("latest", tool.url)

    def test_private_buildx_binary_requires_checksum_before_execution(self) -> None:
        binary = b"verified binary fixture"
        for failure in ("none", "checksum", "version"):
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as directory:
                target = Path(directory).resolve() / "tools"
                tool = installer.Tool("0.39.0", "https://github.com/docker/buildx/releases/download/v0.39.0/buildx-v0.39.0.linux-amd64", hashlib.sha256(binary).hexdigest(), "cli-plugins/docker-buildx", archive=False)
                response = io.BytesIO(b"corrupt" if failure == "checksum" else binary)
                output = subprocess.CompletedProcess([], 0, "github.com/docker/buildx v" + ("0.39.1" if failure == "version" else "0.39.0") + " abc123\n", "")
                with patch.object(installer.platform, "system", return_value="Linux"), patch.object(installer.platform, "machine", return_value="x86_64"), patch.object(installer.sys, "version_info", (3, 12, 3)), patch.object(installer, "TOOLS", {"buildx": tool}), patch.object(installer.urllib.request, "urlopen", return_value=response), patch.object(installer.subprocess, "run", return_value=output) as execute:
                    if failure == "checksum":
                        with self.assertRaises(installer.ToolError): installer.install_tools(target)
                        execute.assert_not_called()
                        self.assertFalse((target / "buildx/cli-plugins/docker-buildx").exists())
                    elif failure == "version":
                        with self.assertRaises(installer.ToolError): installer.install_tools(target)
                        execute.assert_called_once()
                    else:
                        installer.install_tools(target)
                        plugin = target / "buildx/cli-plugins/docker-buildx"
                        self.assertEqual(plugin.read_bytes(), binary)
                        self.assertEqual(plugin.stat().st_mode & 0o777, 0o700)
                        self.assertEqual(execute.call_args.args[0], [str(plugin), "version"])
                self.assertFalse((target / "buildx.archive").exists())

    def test_internal_npm_style_symlinks_can_extract(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); archive = root / "node.tar.gz"
            with tarfile.open(archive, "w:gz") as tar:
                tar.addfile(tarfile.TarInfo("node/lib/npm.js"))
                link = tarfile.TarInfo("node/bin/npm"); link.type = tarfile.SYMTYPE; link.linkname = "../lib/npm.js"; tar.addfile(link)
            installer.extract_archive(archive, root / "unpacked")
            self.assertTrue((root / "unpacked/node/bin/npm").is_file())

    def test_traversal_and_escaping_symlinks_cannot_extract(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name, kind in (("../escape", tarfile.REGTYPE), ("link", tarfile.SYMTYPE)):
                archive = root / "unsafe.tar.gz"
                with tarfile.open(archive, "w:gz") as tar:
                    member = tarfile.TarInfo(name); member.type = kind; member.linkname = "../escape"; tar.addfile(member)
                with self.assertRaises(installer.ToolError): installer.extract_archive(archive, root / "target")

if __name__ == "__main__": unittest.main()
