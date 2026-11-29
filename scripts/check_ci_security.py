#!/usr/bin/env python3
"""Write only a sanitized result from fresh private security evidence."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys
from typing import NoReturn, Sequence, cast

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

from lab_observability.ci_security import COUNT_KEYS, SecurityError, run_security  # noqa: E402
from scripts.ci_validation import source_identity  # noqa: E402

from scripts.hosted_negative_fixture import FaultRunner


class SafeParser(argparse.ArgumentParser):
    def error(self, message: str) -> NoReturn:
        raise SecurityError("security-arguments-invalid")


def main(arguments: Sequence[str]) -> int:
    parser = SafeParser(description=__doc__)
    parser.add_argument("--report", required=True)
    try:
        options = parser.parse_args(arguments)
        path = Path(cast(str, options.report)).absolute()
        if path.is_symlink() or any(parent.is_symlink() for parent in path.parents) or (path.exists() and (not path.is_file() or path.stat().st_nlink != 1)):
            raise SecurityError("security-report-path-invalid")
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW, 0o600)
        os.fchmod(descriptor, 0o600)
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            # Invalidate an explicitly selected output before any work; cancellation or
            # an unexpected failure must never leave an old success consumable.
            report: dict[str, object] = {"schemaVersion": 1, "gate": "security", "status": "blocked", "sourceSha256": "0" * 64, "lockSha256": "0" * 64, "counts": dict.fromkeys(COUNT_KEYS, 0), "reasons": ["security-run-incomplete"]}
            json.dump(report, stream, sort_keys=True, allow_nan=False)
            stream.flush()
            os.fsync(stream.fileno())
            try:
                report = run_security(ROOT, FaultRunner(), lambda: source_identity(ROOT))
            except Exception:
                # Unknown failures are explicit blocked evidence; exception text can
                # contain credentials and must not cross this boundary.
                report["reasons"] = ["security-run-unavailable"]
            stream.seek(0)
            stream.truncate()
            json.dump(report, stream, sort_keys=True, allow_nan=False)
            stream.write("\n")
        sys.stdout.write("Security validation passed.\n" if report["status"] == "passed" else "Security validation blocked; inspect sanitized reason codes.\n")
        return 0 if report["status"] == "passed" else 1
    except (SecurityError, OSError, ValueError, UnicodeError):
        sys.stderr.write("Security validation unavailable.\n")
        return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
