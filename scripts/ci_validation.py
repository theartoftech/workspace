#!/usr/bin/env python3
"""Run validation-only gates and retain one closed sanitized success report."""
from __future__ import annotations
import argparse
from collections.abc import Callable, Mapping, Sequence
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time
from typing import NoReturn, Protocol, cast
import uuid

ROOT = Path(__file__).resolve().parents[1]
# Disposable fault evidence only; original refusals remain below.
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

from scripts.hosted_negative_general import (observer_command, observer_read_json, observer_test_count, observer_evidence, fault_created_at)
REQUIRED_GATES = ("tool-identities", "workflow-policy", "locked-install", "application-tests", "server-coverage", "python-tests", "lint", "types", "browser-build", "server-build", "helm-lint", "helm-render-policy", "portal-image", "api-image", "security")
METRICS = {"statements", "branches", "functions", "lines"}
CHECKOUT = "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1"
UPLOAD = "actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9"
PUBLIC_REPORT = "${{ runner.temp }}/wm-ci-public/validation.json"
SOURCE_DIRECTORIES = {".github", "web", "server", "shared", "src", "scripts", "tests", "deploy", "deployment", "catalog", "probes", "security"}
BUILDKIT_IMAGE = "moby/buildkit:v0.35.1@sha256:baf6138eb8c37644800c7c913fba051e840ebb9ba13eaf92d92ef9a1712d0b4c"
MINIMUM_BUILD_FREE_BYTES = 10 * 1024 ** 3
SECURITY_COUNT_KEYS = {"packages", "licensesAllowed", "licensesReviewed", "licensesReviewRequired", "licensesBlocked", "critical", "high", "highExcepted", "moderate", "low", "info", "secretFindings"}

class CIError(Exception):
    """Fixed reason codes are the only public tool-failure diagnostics."""

class GateError(CIError):
    """Expose only an allowlisted gate name, never an underlying exception."""
    def __init__(self, gate: str) -> None:
        self.gate = gate if gate in REQUIRED_GATES else "validation"
        super().__init__("CI_GATE_BLOCKED")

class SafeArgumentParser(argparse.ArgumentParser):
    def error(self, message: str) -> NoReturn:
        raise CIError("CI_ARGUMENTS_INVALID")

class CommandRunner(Protocol):
    def __call__(self, arguments: tuple[str, ...], *, cwd: Path, timeout: int = 900) -> subprocess.CompletedProcess[str]: ...

def run_command(arguments: tuple[str, ...], *, cwd: Path, timeout: int = 900) -> subprocess.CompletedProcess[str]:
    try:
        result = subprocess.run(arguments, cwd=cwd, check=False, capture_output=True, stdin=subprocess.DEVNULL, text=True, timeout=timeout)
    except (OSError, UnicodeError, subprocess.SubprocessError):
        raise CIError("CI_COMMAND_UNAVAILABLE") from None
    observer_command(arguments, result, cwd)
    if result.returncode != 0:
        raise CIError("CI_COMMAND_FAILED")
    return result

def _object(value: object, keys: set[str]) -> dict[str, object]:
    if not isinstance(value, dict) or set(cast(dict[object, object], value)) != keys:
        raise CIError("CI_EVIDENCE_MALFORMED")
    return cast(dict[str, object], value)

def _integer(value: object, minimum: int = 0) -> int:
    if type(value) is not int or value < minimum:
        raise CIError("CI_EVIDENCE_MALFORMED")
    return value

def _sha(value: object) -> str:
    if not isinstance(value, str) or re.fullmatch(r"[0-9a-f]{64}", value) is None:
        raise CIError("CI_EVIDENCE_MALFORMED")
    return value

def _protected_source(path: Path) -> bool:
    name = path.name.lower()
    if name == ".gitkeep":
        return False
    if name.startswith(".env") and not name.endswith((".example", ".sample")):
        return True
    if name.endswith((".sqlite", ".sqlite-wal", ".sqlite-shm", ".db", ".db-wal", ".db-shm", ".key", ".pem", ".p12", ".pfx", ".tsbuildinfo", ".pyc")):
        return True
    parts = set(path.parts)
    if parts & {"node_modules", "dist", "dist-server", "coverage", "__pycache__", "runtime", "secrets"}:
        return True
    return "data" in parts and path.parts[:3] != ("web", "src", "data")

def source_files(root: Path) -> tuple[Path, ...]:
    root = root.resolve()
    tracked = set(run_command(("git", "ls-files", "--cached", "-z"), cwd=root).stdout.split("\0")) - {""}
    inventory = set(run_command(("git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"), cwd=root).stdout.split("\0")) - {""}
    files: list[Path] = []
    for relative in sorted(inventory):
        path = Path(relative)
        if path.is_absolute() or ".." in path.parts:
            raise CIError("CI_SOURCE_INVALID")
        if _protected_source(path):
            if relative in tracked:
                raise CIError("CI_PROTECTED_TRACKED_INPUT")
            continue
        if len(path.parts) > 1 and path.parts[0] not in SOURCE_DIRECTORIES:
            continue
        if len(path.parts) == 1 and not (path.suffix in (".json", ".ts", ".js", ".toml", ".html") or path.name in (".dockerignore", ".gitignore")):
            continue
        absolute = root / path
        if absolute.is_symlink() or any(parent.is_symlink() for parent in absolute.parents) or not absolute.is_file():
            raise CIError("CI_SOURCE_INVALID")
        files.append(absolute)
    if not files:
        raise CIError("CI_SOURCE_UNAVAILABLE")
    return tuple(files)

def source_identity(root: Path) -> str:
    root = root.resolve()
    digest = hashlib.sha256()
    for path in source_files(root):
        name = path.relative_to(root).as_posix().encode("utf-8")
        digest.update(len(name).to_bytes(8, "big")); digest.update(name)
        digest.update((path.stat().st_mode & 0o111).to_bytes(2, "big"))
        with path.open("rb") as stream:
            digest.update(hashlib.file_digest(stream, "sha256").digest())
    return digest.hexdigest()

def load_workflow(path: Path) -> dict[str, object]:
    modules = Path(os.environ.get("WM_TEST_NODE_MODULES", str(ROOT / "node_modules"))) / "js-yaml"
    output = run_command(("node", "-e", "process.stdout.write(JSON.stringify(require(process.argv[1]).load(require('fs').readFileSync(process.argv[2], 'utf8'))))", str(modules), str(path)), cwd=ROOT, timeout=30).stdout
    try:
        return cast(dict[str, object], json.loads(output))
    except (ValueError, TypeError):
        raise CIError("CI_WORKFLOW_MALFORMED") from None

def validate_workflow(workflow: Mapping[str, object]) -> None:
    document = _object(workflow, {"name", "on", "permissions", "concurrency", "jobs"})
    if document["on"] != {"pull_request": {"branches": ["main"]}, "push": {"branches": ["main"]}, "workflow_dispatch": {}} or document["permissions"] != {"contents": "read"}:
        raise CIError("CI_WORKFLOW_AUTHORITY_INVALID")
    if document["concurrency"] != {"group": "wm-validation-${{ github.workflow }}-${{ github.event.pull_request.number || github.ref }}", "cancel-in-progress": True}:
        raise CIError("CI_WORKFLOW_CONCURRENCY_INVALID")
    job = _object(_object(document["jobs"], {"validate"})["validate"], {"name", "runs-on", "timeout-minutes", "steps"})
    if job["runs-on"] != "ubuntu-24.04" or job["timeout-minutes"] != 45:
        raise CIError("CI_WORKFLOW_RUNNER_INVALID")
    expected: list[dict[str, object]] = [
        {"name": "Check out tested source", "uses": CHECKOUT, "with": {"persist-credentials": False, "fetch-depth": 1, "submodules": False, "lfs": False}},
        {"name": "Install verified validation tools", "run": 'python3 scripts/install_ci_tools.py --directory "$RUNNER_TEMP/wm-ci-tools"'},
        {"name": "Run every required validation gate", "env": {"WM_CI_TOOLS": "${{ runner.temp }}/wm-ci-tools"}, "run": 'python3 scripts/ci_validation.py --hosted --report "$RUNNER_TEMP/wm-ci-public/validation.json"'},
        {"name": "Retain approved sanitized evidence", "uses": UPLOAD, "with": {"name": "validation-${{ github.run_id }}-${{ github.run_attempt }}", "path": PUBLIC_REPORT, "retention-days": 30, "if-no-files-found": "error", "include-hidden-files": False}},
    ]
    if job["steps"] != expected:
        raise CIError("CI_WORKFLOW_STEPS_INVALID")
    source = (ROOT / ".github/workflows/validate.yml").read_text(encoding="utf-8")
    if not all(re.search(re.escape(action) + r"\s+# v[0-9]+\.[0-9]+\.[0-9]+", source) for action in (CHECKOUT, UPLOAD)):
        raise CIError("CI_WORKFLOW_RELEASE_COMMENT_MISSING")

def validate_evidence(value: object, *, source_sha256: str, commit_sha: str, lock_sha256: str, run_id: str, now: int) -> None:
    report = _object(value, {"schemaVersion", "status", "sourceSha256", "commitSha", "lockSha256", "runId", "createdAt", "gates", "tests", "coverage", "securityCounts"})
    created = _integer(report["createdAt"])
    if type(report["schemaVersion"]) is not int or report["schemaVersion"] != 1 or report["status"] != "passed" or _sha(report["sourceSha256"]) != source_sha256 or report["commitSha"] != commit_sha or re.fullmatch(r"[0-9a-f]{40}", commit_sha) is None or _sha(report["lockSha256"]) != lock_sha256 or report["runId"] != run_id or not re.fullmatch(r"[a-zA-Z0-9-]{1,100}", run_id) or not 0 <= now - created <= 900:
        observer_evidence(report, source_sha256=source_sha256, commit_sha=commit_sha, lock_sha256=lock_sha256, run_id=run_id, now=now)
        raise CIError("CI_EVIDENCE_NOT_CURRENT_SUCCESS")
    gates = report["gates"]
    if not isinstance(gates, list) or len(cast(list[object], gates)) != len(REQUIRED_GATES):
        raise CIError("CI_REQUIRED_RESULTS_INCOMPLETE")
    names: list[str] = []
    for value in cast(list[object], gates):
        gate = _object(value, {"name", "status"})
        if not isinstance(gate["name"], str) or gate["status"] != "passed":
            raise CIError("CI_REQUIRED_RESULT_FAILED")
        names.append(gate["name"])
    if set(names) != set(REQUIRED_GATES) or len(set(names)) != len(names):
        raise CIError("CI_REQUIRED_RESULTS_INCOMPLETE")
    security_counts(report["securityCounts"])
    for count in _object(report["tests"], {"application", "server", "python"}).values():
        _integer(count, 1)
    for metric in _object(report["coverage"], METRICS).values():
        if type(metric) not in (int, float) or not math.isfinite(cast(float, metric)) or not 90 <= cast(float, metric) <= 100:
            raise CIError("CI_COVERAGE_FAILED")

def validate_security_report(value: object, *, source_sha256: str, lock_sha256: str) -> None:
    report = _object(value, {"schemaVersion", "gate", "status", "sourceSha256", "lockSha256", "counts", "reasons"})
    security_counts(report["counts"])
    if type(report["schemaVersion"]) is not int or report["schemaVersion"] != 1 or report["gate"] != "security" or report["status"] != "passed" or report["sourceSha256"] != source_sha256 or report["lockSha256"] != lock_sha256 or report["reasons"] != []:
        raise CIError("CI_SECURITY_BLOCKED")

def security_counts(value: object) -> dict[str, int]:
    counts = {key: _integer(count) for key, count in _object(value, SECURITY_COUNT_KEYS).items()}
    if _integer(counts["packages"], 1) != counts["licensesAllowed"] + counts["licensesReviewed"] or counts["high"] != counts["highExcepted"] or any(counts[key] != 0 for key in ("licensesReviewRequired", "licensesBlocked", "critical", "secretFindings")):
        raise CIError("CI_SECURITY_BLOCKED")
    return counts


def write_report(path: Path, report: dict[str, object]) -> None:
    validate_evidence(report, source_sha256=_sha(report["sourceSha256"]), commit_sha=cast(str, report["commitSha"]), lock_sha256=_sha(report["lockSha256"]), run_id=cast(str, report["runId"]), now=_integer(report["createdAt"]))
    if path.is_symlink() or any(parent.is_symlink() for parent in path.parents):
        raise CIError("CI_REPORT_PATH_INVALID")
    try:
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            json.dump(report, stream, sort_keys=True, allow_nan=False); stream.write("\n")
    except (OSError, ValueError):
        raise CIError("CI_REPORT_WRITE_FAILED") from None

def build_images(root: Path, private: Path, *, revision: str, runner: CommandRunner = run_command) -> None:
    _sha(revision)
    if private.is_symlink() or not private.is_dir(): raise CIError("CI_PRIVATE_DIRECTORY_INVALID")
    try:
        if min(shutil.disk_usage(root).free, shutil.disk_usage(private).free) < MINIMUM_BUILD_FREE_BYTES:
            raise CIError("CI_IMAGE_CAPACITY_UNAVAILABLE")
    except OSError:
        raise CIError("CI_IMAGE_CAPACITY_UNAVAILABLE") from None
    builder = "wm-ci-" + uuid.uuid4().hex
    def builders() -> set[str]:
        result = runner(("docker", "buildx", "ls", "--format", "{{.Name}}"), cwd=root, timeout=30)
        return {line.strip() for line in result.stdout.splitlines() if line.strip()}
    if builder in builders(): raise CIError("CI_BUILDER_COLLISION")
    try:
        # Never select --use or change the user's default builder.
        runner(("docker", "buildx", "create", "--name", builder, "--driver", "docker-container", "--driver-opt", "image=" + BUILDKIT_IMAGE), cwd=root, timeout=60)
        runner(("docker", "buildx", "inspect", builder, "--bootstrap"), cwd=root, timeout=120)
        for dockerfile in ("deploy/portal/Dockerfile", "deploy/inventory-api/Dockerfile"):
            # Export no image, archive or deployable bundle; discard exact-run cache.
            runner(("docker", "buildx", "build", "--builder", builder, "--no-cache", "--pull", "--output", "type=cacheonly", "--provenance=false", "--sbom=false", "--build-arg", "PORTAL_BUILD_REVISION=" + revision, "--file", dockerfile, "."), cwd=root, timeout=1200)
    finally:
        # Creation can fail after registration; the random name was collision checked.
        try:
            if builder in builders(): runner(("docker", "buildx", "rm", "--force", builder), cwd=root, timeout=120)
            if builder in builders(): raise CIError("CI_BUILDER_CLEANUP_FAILED")
        except CIError:
            raise CIError("CI_BUILDER_CLEANUP_FAILED") from None

def verify_hosted_context(root: Path) -> str:
    event, ref, commit = (os.environ.get(key, "") for key in ("GITHUB_EVENT_NAME", "GITHUB_REF", "GITHUB_SHA"))
    if re.fullmatch(r"[1-9][0-9]*", os.environ.get("GITHUB_RUN_ID", "")) is None or re.fullmatch(r"[1-9][0-9]*", os.environ.get("GITHUB_RUN_ATTEMPT", "")) is None or os.environ.get("GITHUB_ACTIONS") != "true" or os.environ.get("RUNNER_ENVIRONMENT") != "github-hosted" or os.environ.get("GITHUB_REPOSITORY") != "theartoftech/workspace" or event not in ("pull_request", "push", "workflow_dispatch"):
        raise CIError("CI_HOSTED_CONTEXT_INVALID")
    valid_ref = (event == "push" and ref == "refs/heads/main") or (event == "pull_request" and re.fullmatch(r"refs/pull/[1-9][0-9]*/merge", ref) is not None) or (event == "workflow_dispatch" and re.fullmatch(r"refs/heads/[a-zA-Z0-9._/-]+", ref) is not None)
    if not valid_ref or re.fullmatch(r"[0-9a-f]{40}", commit) is None or run_command(("git", "rev-parse", "HEAD"), cwd=root, timeout=15).stdout.strip() != commit:
        raise CIError("CI_CHECKOUT_IDENTITY_MISMATCH")
    return commit

def verify_hosted_tools(root: Path) -> None:
    for executable, argument, version in (("python3", "--version", "Python 3.12.3"), ("node", "--version", "v24.16.0"), ("npm", "--version", "11.13.0"), ("gitleaks", "version", "8.30.1"), ("git", "--version", "git version 2.56.1")):
        if run_command((executable, argument), cwd=root, timeout=15).stdout.strip() != version:
            raise CIError("CI_TOOL_IDENTITY_MISMATCH")
    helm = run_command(("helm", "version", "--template", "{{.Version}}"), cwd=root, timeout=15).stdout.strip()
    docker = run_command(("docker", "version", "--format", "{{.Client.Version}}/{{.Server.Version}}"), cwd=root, timeout=30).stdout.strip()
    buildx = run_command(("docker", "buildx", "version"), cwd=root, timeout=15).stdout.strip()
    if helm != "v4.3.2" or docker != "28.0.4/28.0.4" or re.fullmatch(r"github.com/docker/buildx v0\.39\.0 [0-9a-f]+", buildx) is None:
        raise CIError("CI_TOOL_IDENTITY_MISMATCH")

def _pairs(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result: raise CIError("CI_EVIDENCE_DUPLICATE_KEY")
        result[key] = value
    return result

def _constant(value: str) -> NoReturn:
    raise CIError("CI_EVIDENCE_NONFINITE")

def _bounded_json(value: object) -> object:
    pending: list[tuple[object, int]] = [(value, 0)]; nodes = 0
    while pending:
        item, depth = pending.pop(); nodes += 1
        if depth > 64 or nodes > 500000: raise CIError("CI_EVIDENCE_TOO_COMPLEX")
        if isinstance(item, dict): pending.extend((entry, depth + 1) for entry in cast(dict[str, object], item).values())
        elif isinstance(item, list): pending.extend((entry, depth + 1) for entry in cast(list[object], item))
        elif isinstance(item, float) and not math.isfinite(item): raise CIError("CI_EVIDENCE_NONFINITE")
    return value

def read_json(path: Path) -> object:
    observer_read_json(path)
    try:
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 32 * 1024 * 1024:
            raise CIError("CI_EVIDENCE_UNAVAILABLE")
        return _bounded_json(cast(object, json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_pairs, parse_constant=_constant)))
    except (OSError, ValueError, RecursionError):
        raise CIError("CI_EVIDENCE_MALFORMED") from None

def _test_count(path: Path) -> int:
    value = read_json(path)
    observer_test_count(path, value)
    if not isinstance(value, dict): raise CIError("CI_TEST_EVIDENCE_INVALID")
    data = cast(dict[str, object], value); total = _integer(data.get("numTotalTests"), 1)
    if data.get("success") is not True or data.get("numPassedTests") != total or any(data.get(key) != 0 for key in ("numFailedTests", "numPendingTests", "numTodoTests")):
        raise CIError("CI_TEST_EVIDENCE_INVALID")
    return total

def run_validation(root: Path, private: Path, *, run_id: str, hosted: bool) -> dict[str, object]:
    original = source_identity(root); gates: list[dict[str, str]] = []
    def gate(name: str, operation: Callable[[], object]) -> None:
        try:
            operation()
        except (CIError, OSError, ValueError, TypeError):
            raise GateError(name) from None
        gates.append({"name": name, "status": "passed"})
    if not hosted: raise CIError("CI_HOSTED_IDENTITY_REQUIRED")
    commit = verify_hosted_context(root)
    gate("tool-identities", lambda: verify_hosted_tools(root))
    gate("locked-install", lambda: run_command(("npm", "ci", "--ignore-scripts"), cwd=root))
    gate("workflow-policy", lambda: validate_workflow(load_workflow(root / ".github/workflows/validate.yml")))
    app_report, server_report = private / "application.json", private / "server.json"
    gate("application-tests", lambda: run_command(("npm", "test", "--", "--maxWorkers=2", "--reporter=json", "--outputFile=" + str(app_report)), cwd=root))
    application_count = _test_count(app_report)
    gate("server-coverage", lambda: run_command(("npm", "run", "test:server:coverage", "--", "--maxWorkers=2", "--reporter=json", "--outputFile=" + str(server_report), "--coverage.reportsDirectory=" + str(private / "coverage")), cwd=root))
    server_count = _test_count(server_report)
    python = run_command(("python3", "-m", "unittest", "discover", "-s", "tests"), cwd=root)
    match = re.search(r"\nRan ([1-9][0-9]*) tests? in [0-9.]+s\n\nOK\n?\Z", python.stderr)
    if match is None: raise CIError("CI_PYTHON_EVIDENCE_INVALID")
    gates.append({"name": "python-tests", "status": "passed"})
    for name, command in (("lint", "lint"), ("types", "typecheck"), ("browser-build", "build"), ("server-build", "build:server")):
        gate(name, lambda command=command: run_command(("npm", "run", command), cwd=root))
    for name, action in (("helm-lint", "lint"), ("helm-render-policy", "template")):
        gate(name, lambda action=action: run_command(("python3", "scripts/check_application_helm.py", action, "--values", "deploy/helm/workspace-monitor/values-local.yaml"), cwd=root))
    build_images(root, private, revision=original)
    gates.extend({"name": name, "status": "passed"} for name in ("portal-image", "api-image"))
    security_path = private / "security.json"
    gate("security", lambda: run_command(("python3", "scripts/check_ci_security.py", "--report", str(security_path)), cwd=root))
    lock_sha = hashlib.sha256((root / "package-lock.json").read_bytes()).hexdigest()
    security_value = read_json(security_path)
    validate_security_report(security_value, source_sha256=original, lock_sha256=lock_sha)
    safe_security_counts = security_counts(cast(dict[str, object], security_value)["counts"])
    if source_identity(root) != original: raise CIError("CI_TESTED_SOURCE_CHANGED")
    coverage_value = read_json(private / "coverage/coverage-summary.json")
    if not isinstance(coverage_value, dict): raise CIError("CI_COVERAGE_FAILED")
    summary = cast(dict[str, object], coverage_value).get("total")
    if not isinstance(summary, dict): raise CIError("CI_COVERAGE_FAILED")
    total = cast(dict[str, object], summary); coverage: dict[str, object] = {}
    for metric in METRICS:
        item = total.get(metric)
        if not isinstance(item, dict): raise CIError("CI_COVERAGE_FAILED")
        coverage[metric] = cast(dict[str, object], item).get("pct")
    report: dict[str, object] = {"schemaVersion": 1, "status": "passed", "sourceSha256": original, "commitSha": commit, "lockSha256": lock_sha, "runId": run_id, "createdAt": fault_created_at(int(time.time()), run_id), "gates": gates, "securityCounts": safe_security_counts, "tests": {"application": application_count, "server": server_count, "python": int(match.group(1))}, "coverage": coverage}
    validate_evidence(report, source_sha256=original, commit_sha=commit, lock_sha256=lock_sha, run_id=run_id, now=int(time.time()))
    return report

def main(arguments: Sequence[str]) -> int:
    parser = SafeArgumentParser(description=__doc__)
    parser.add_argument("--report", required=True); parser.add_argument("--hosted", action="store_true")
    try:
        options = parser.parse_args(arguments)
        if os.environ.get("WM_CI_TOOLS"):
            tools = Path(os.environ["WM_CI_TOOLS"])
            os.environ["PATH"] = os.pathsep.join((str(tools / "node/node-v24.16.0-linux-x64/bin"), str(tools / "helm/linux-amd64"), str(tools / "gitleaks"), os.environ.get("PATH", "")))
            # Docker searches this private cli-plugins directory before system plugins.
            os.environ["DOCKER_CONFIG"] = str(tools / "buildx")
        run_id = os.environ.get("GITHUB_RUN_ID", "local") + "-" + os.environ.get("GITHUB_RUN_ATTEMPT", uuid.uuid4().hex)
        os.umask(0o077)
        with tempfile.TemporaryDirectory(prefix="wm-ci-private-") as directory:
            report = run_validation(ROOT, Path(directory), run_id=run_id, hosted=bool(options.hosted))
        write_report(Path(options.report).absolute(), report)
    except GateError as error:
        sys.stderr.write("CI_VALIDATION_BLOCKED gate=" + error.gate + "; raw tool diagnostics withheld.\n"); return 1
    except (CIError, OSError, ValueError, TypeError):
        sys.stderr.write("CI_VALIDATION_BLOCKED; raw tool diagnostics withheld.\n"); return 1
    sys.stdout.write("All required CI validation gates passed.\n"); return 0

if __name__ == "__main__": raise SystemExit(main(sys.argv[1:]))
