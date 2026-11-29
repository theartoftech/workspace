"""Read-only proof observers for explicitly approved disposable hosted fault cases.

Copy as scripts/hosted_negative_general.py only in a reviewed fault candidate.
The ordinary validators, refusal predicates and success-only upload stay intact.
No command is executed here. Markers contain fixed allowlisted words only.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
from typing import NoReturn, cast

CASE_ID = 'application'
ROOT = Path(__file__).resolve().parents[1]
TEST_TITLE = "WM Sprint 2 deliberate hosted negative test"
OWNED_TEST = "web/src/ci-negative.test.ts"
COVERAGE_CONFIG_SHA256 = "1093aa9c3911e9ccef87755ae44148f2713c3d7a5f3220d19663d86430096854"
REQUIRED_GATES = ("tool-identities", "workflow-policy", "locked-install", "application-tests", "server-coverage", "python-tests", "lint", "types", "browser-build", "server-build", "helm-lint", "helm-render-policy", "portal-image", "api-image", "security")
METRICS = {"statements", "branches", "functions", "lines"}
COUNT_KEYS = {"packages", "licensesAllowed", "licensesReviewed", "licensesReviewRequired", "licensesBlocked", "critical", "high", "highExcepted", "moderate", "low", "info", "secretFindings"}
MARKERS = {
    "application": "WM_CI_NEGATIVE_PROVED case=application reason=owned-test-failed\n",
    "coverage": "WM_CI_NEGATIVE_PROVED case=coverage reason=real-coverage-below-90\n",
    "missing": "WM_CI_NEGATIVE_PROVED case=missing reason=private-application-report-absent\n",
    "skipped": "WM_CI_NEGATIVE_PROVED case=skipped reason=single-owned-pending-test\n",
    "stale": "WM_CI_NEGATIVE_PROVED case=stale reason=complete-current-run-evidence-aged-901\n",
}
_missing_command_succeeded = False
MAX_REPORT_BYTES = 32 * 1024 * 1024
JsonObject = dict[str, object]


class ObservationError(ValueError):
    """A selected boundary lacked the complete evidence needed for its marker."""


def _case() -> str:
    return CASE_ID


def _invalid() -> NoReturn:
    raise ObservationError("WM_CI_NEGATIVE_OBSERVATION_INVALID") from None


def _object(value: object, keys: set[str] | None = None) -> JsonObject:
    if type(value) is not dict:
        _invalid()
    result = cast(JsonObject, value)
    if keys is not None and set(result) != keys:
        _invalid()
    return result


def _integer(value: object, minimum: int = 0) -> int:
    if type(value) is not int or value < minimum:
        _invalid()
    return value


def _pairs(items: list[tuple[str, object]]) -> JsonObject:
    result: JsonObject = {}
    for key, value in items:
        if key in result:
            _invalid()
        result[key] = value
    return result


def _constant(value: str) -> NoReturn:
    _invalid()


def _read_json(path: Path) -> object:
    try:
        if path.is_symlink() or any(parent.is_symlink() for parent in path.parents):
            _invalid()
        info = path.stat()
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > MAX_REPORT_BYTES:
            _invalid()
        value = cast(object, json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_pairs, parse_constant=_constant))
        pending: list[tuple[object, int]] = [(value, 0)]
        nodes = 0
        while pending:
            item, depth = pending.pop()
            nodes += 1
            if depth > 64 or nodes > 500000:
                _invalid()
            if isinstance(item, dict):
                pending.extend((child, depth + 1) for child in cast(JsonObject, item).values())
            elif isinstance(item, list):
                pending.extend((child, depth + 1) for child in cast(list[object], item))
            elif isinstance(item, float) and not math.isfinite(item):
                _invalid()
        return value
    except (OSError, UnicodeError, ValueError, TypeError, RecursionError):
        _invalid()


def _private_target(path: Path, filename: str) -> bool:
    return path.is_absolute() and path.name == filename and re.fullmatch(r"wm-ci-private-[A-Za-z0-9_-]{6,64}", path.parent.name) is not None


def _private_path(path: Path, filename: str) -> None:
    try:
        if not _private_target(path, filename) or ".." in path.parts or path.is_symlink() or any(parent.is_symlink() for parent in path.parents) or not path.parent.is_dir():
            _invalid()
    except (OSError, ValueError, RuntimeError):
        _invalid()


def _test_report(value: object, root: Path, mode: str) -> None:
    document = _object(value)
    total = _integer(document.get("numTotalTests"), 1)
    passed = _integer(document.get("numPassedTests"))
    failed = _integer(document.get("numFailedTests"))
    pending = _integer(document.get("numPendingTests"))
    todo = _integer(document.get("numTodoTests"))
    expected = (0, 0, 0) if mode == "coverage" else (1, 0, 0) if mode == "application" else (0, 1, 0)
    if (failed, pending, todo) != expected or passed < 1 or total != passed + failed + pending + todo:
        _invalid()
    if mode == "coverage":
        if total != 164 or type(document.get("success")) is not bool:
            _invalid()
    elif total != 220 or passed != 219 or document.get("success") is not (mode == "skipped"):
        _invalid()
    suites = document.get("testResults")
    if not isinstance(suites, list) or not suites:
        _invalid()
    statuses = {"passed": 0, "failed": 0, "pending": 0, "todo": 0}
    owned = 0
    names: set[str] = set()
    try:
        resolved_root = root.resolve()
    except (OSError, ValueError, RuntimeError):
        _invalid()
    for raw in cast(list[object], suites):
        suite = _object(raw)
        name = suite.get("name")
        if not isinstance(name, str) or name in names:
            _invalid()
        names.add(name)
        filename = Path(name)
        try:
            resolved_name = filename.resolve()
        except (OSError, ValueError, RuntimeError):
            _invalid()
        if not filename.is_absolute() or ".." in filename.parts or not resolved_name.is_relative_to(resolved_root):
            _invalid()
        is_owned = resolved_name == resolved_root / OWNED_TEST
        assertions = suite.get("assertionResults")
        if not isinstance(assertions, list) or not assertions:
            _invalid()
        checked_assertions = cast(list[object], assertions)
        if suite.get("status") not in (("failed",) if is_owned and mode == "application" else ("passed", "pending") if is_owned and mode == "skipped" else ("passed",)):
            _invalid()
        for raw_assertion in checked_assertions:
            assertion = _object(raw_assertion)
            status = assertion.get("status")
            # Vitest 4 reports owned skipped assertions as "skipped" while its
            # aggregate JSON counter remains numPendingTests.
            if status == "skipped" and is_owned and mode == "skipped":
                status = "pending"
            if not isinstance(status, str) or status not in statuses:
                _invalid()
            statuses[status] += 1
            if status != "passed":
                if not is_owned or mode == "coverage" or len(checked_assertions) != 1 or assertion.get("fullName") != TEST_TITLE or assertion.get("title") != TEST_TITLE:
                    _invalid()
                owned += 1
        if is_owned and mode != "coverage" and len(checked_assertions) != 1:
            _invalid()
    if statuses != {"passed": passed, "failed": failed, "pending": pending, "todo": todo} or owned != (0 if mode == "coverage" else 1):
        _invalid()


def _coverage_report(path: Path) -> None:
    summary = _object(_object(_read_json(path)).get("total"))
    if not METRICS <= set(summary):
        _invalid()
    low = False
    for metric in METRICS:
        item = _object(summary[metric])
        total = _integer(item.get("total"), 1)
        covered = _integer(item.get("covered"))
        _integer(item.get("skipped"))
        percentage = item.get("pct")
        if type(percentage) not in (int, float) or not math.isfinite(cast(float, percentage)) or not 0 <= cast(float, percentage) <= 100 or covered > total or abs(cast(float, percentage) - 100 * covered / total) > 0.011:
            _invalid()
        low = low or cast(float, percentage) < 90
    if not low:
        _invalid()


def observer_command(args: tuple[str, ...], result: subprocess.CompletedProcess[str], cwd: Path) -> None:
    global _missing_command_succeeded
    application = ("npm", "test", "--", "--maxWorkers=2", "--reporter=json")
    coverage = ("npm", "run", "test:server:coverage", "--", "--maxWorkers=2", "--reporter=json")
    if _case() == "missing" and args == application:
        if result.returncode != 0:
            _invalid()
        _missing_command_succeeded = True
    elif _case() == "application" and args[:len(application)] == application:
        if len(args) != len(application) + 1 or not args[-1].startswith("--outputFile=") or type(result.returncode) is not int or result.returncode <= 0:
            _invalid()
        path = Path(args[-1].split("=", 1)[1])
        _private_path(path, "application.json")
        _test_report(_read_json(path), cwd, "application")
        sys.stdout.write(MARKERS["application"])
    elif _case() == "coverage" and args[:len(coverage)] == coverage:
        if len(args) != len(coverage) + 2 or not args[-2].startswith("--outputFile=") or not args[-1].startswith("--coverage.reportsDirectory=") or type(result.returncode) is not int or result.returncode <= 0:
            _invalid()
        path = Path(args[-2].split("=", 1)[1])
        directory = Path(args[-1].split("=", 1)[1])
        _private_path(path, "server.json")
        if directory != path.parent / "coverage" or directory.is_symlink():
            _invalid()
        config = cwd / "vitest.server.config.ts"
        try:
            if config.is_symlink() or hashlib.sha256(config.read_bytes()).hexdigest() != COVERAGE_CONFIG_SHA256:
                _invalid()
        except (OSError, ValueError, RuntimeError):
            _invalid()
        _test_report(_read_json(path), cwd, "coverage")
        _coverage_report(directory / "coverage-summary.json")
        sys.stdout.write(MARKERS["coverage"])


def observer_read_json(path: Path) -> None:
    global _missing_command_succeeded
    if _case() != "missing" or not _private_target(path, "application.json"):
        return
    _private_path(path, "application.json")
    if not _missing_command_succeeded or path.exists():
        _invalid()
    _missing_command_succeeded = False
    sys.stdout.write(MARKERS["missing"])


def observer_test_count(path: Path, value: object) -> None:
    if _case() != "skipped" or not _private_target(path, "application.json"):
        return
    _private_path(path, "application.json")
    if _read_json(path) != value:
        _invalid()
    _test_report(value, ROOT, "skipped")
    sys.stdout.write(MARKERS["skipped"])


def _actual_run(run_id: str) -> bool:
    identity, attempt = os.environ.get("GITHUB_RUN_ID", ""), os.environ.get("GITHUB_RUN_ATTEMPT", "")
    return os.environ.get("GITHUB_ACTIONS") == "true" and re.fullmatch(r"[1-9][0-9]*", identity) is not None and re.fullmatch(r"[1-9][0-9]*", attempt) is not None and run_id == identity + "-" + attempt


def fault_created_at(created_at: int, run_id: str) -> int:
    return created_at - 901 if _case() == "stale" and _actual_run(run_id) else created_at


def observer_evidence(report: object, *, source_sha256: str, commit_sha: str, lock_sha256: str, run_id: str, now: int) -> None:
    if _case() != "stale" or not _actual_run(run_id):
        return
    document = _object(report, {"schemaVersion", "status", "sourceSha256", "commitSha", "lockSha256", "runId", "createdAt", "gates", "tests", "coverage", "securityCounts"})
    if type(document["schemaVersion"]) is not int or document["schemaVersion"] != 1 or document["status"] != "passed" or document["runId"] != run_id:
        _invalid()
    for field, expected, pattern in (("sourceSha256", source_sha256, r"[0-9a-f]{64}"), ("commitSha", commit_sha, r"[0-9a-f]{40}"), ("lockSha256", lock_sha256, r"[0-9a-f]{64}")):
        if re.fullmatch(pattern, expected) is None or document[field] != expected:
            _invalid()
    if not 901 <= _integer(now) - _integer(document["createdAt"]) <= 905:
        _invalid()
    gates = document["gates"]
    if not isinstance(gates, list):
        _invalid()
    entries = cast(list[object], gates)
    if len(entries) != len(REQUIRED_GATES):
        _invalid()
    names: list[str] = []
    for raw in entries:
        gate = _object(raw, {"name", "status"})
        if not isinstance(gate["name"], str) or gate["status"] != "passed":
            _invalid()
        names.append(gate["name"])
    if len(set(names)) != len(names) or set(names) != set(REQUIRED_GATES):
        _invalid()
    tests = _object(document["tests"], {"application", "server", "python"})
    if {key: _integer(value, 1) for key, value in tests.items()} != {"application": 219, "server": 164, "python": 190}:
        _invalid()
    for metric in _object(document["coverage"], METRICS).values():
        if type(metric) not in (int, float) or not math.isfinite(cast(float, metric)) or not 90 <= cast(float, metric) <= 100:
            _invalid()
    counts = {key: _integer(value) for key, value in _object(document["securityCounts"], COUNT_KEYS).items()}
    if counts["packages"] < 1 or counts["packages"] != counts["licensesAllowed"] + counts["licensesReviewed"] or counts["high"] != counts["highExcepted"] or any(counts[key] for key in ("critical", "licensesBlocked", "licensesReviewRequired", "secretFindings")):
        _invalid()
    sys.stdout.write(MARKERS["stale"])
