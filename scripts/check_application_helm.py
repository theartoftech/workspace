#!/usr/bin/env python3
"""Run application-only offline Helm checks without echoing rejected values."""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Literal, NoReturn, Sequence, cast


ROOT = Path(__file__).resolve().parents[1]
CHART = ROOT / "deploy/helm/workspace-monitor"
Action = Literal["lint", "template"]


class CheckError(Exception):
    """A bounded check failure whose message contains no supplied values."""


class SafeArgumentParser(argparse.ArgumentParser):
    def error(self, message: str) -> NoReturn:
        # argparse's default message includes the rejected argument value.
        raise CheckError("Invalid Helm check arguments; use --help for the supported interface")


@dataclass(frozen=True)
class CheckOptions:
    action: Action
    values: tuple[Path, ...]
    release: str
    namespace: str
    helm: str


def parse_options(arguments: Sequence[str]) -> CheckOptions:
    parser = SafeArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("lint", "template"))
    parser.add_argument("--values", action="append", default=[])
    parser.add_argument("--release", default="wm-test")
    parser.add_argument("--namespace", default="workspace-monitor")
    parser.add_argument("--helm", default=os.environ.get("HELM") or shutil.which("helm"))
    parsed = parser.parse_args(arguments)
    action = cast(Action, parsed.action)
    values = tuple(Path(value).resolve() for value in cast(list[str], parsed.values))
    release = cast(str, parsed.release)
    namespace = cast(str, parsed.namespace)
    executable = cast(str | None, parsed.helm)
    if namespace != "workspace-monitor":
        raise CheckError("Application Helm namespace must be workspace-monitor")
    if len(release) > 53 or not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]*[a-z0-9])?", release):
        raise CheckError("Application Helm release name is invalid")
    if not executable:
        raise CheckError("Helm is required; the schema/lint/render gate cannot be skipped")
    if not CHART.is_dir() or any(not value.is_file() for value in values):
        raise CheckError("Application chart or values input is unavailable")
    return CheckOptions(action, values, release, namespace, executable)


def checked_output(options: CheckOptions) -> str:
    if options.action == "lint":
        arguments = ["lint", str(CHART), "--strict", "--namespace", options.namespace]
    else:
        arguments = ["template", options.release, str(CHART), "--namespace", options.namespace, "--kube-version", "1.35.0"]
    for values in options.values:
        arguments.extend(("--values", str(values)))
    with tempfile.TemporaryDirectory(prefix="wm-helm-offline-") as directory:
        environment = os.environ.copy()
        environment.update({
            "KUBECONFIG": os.devnull,
            "HELM_CACHE_HOME": directory + "/cache",
            "HELM_CONFIG_HOME": directory + "/config",
            "HELM_DATA_HOME": directory + "/data",
            "HELM_PLUGINS": directory + "/plugins",
        })
        try:
            result = subprocess.run(
                [options.helm, *arguments], cwd=ROOT, env=environment, check=False,
                capture_output=True, stdin=subprocess.DEVNULL, text=True, timeout=30,
            )
        except (OSError, subprocess.TimeoutExpired, UnicodeError) as error:
            raise CheckError("Application Helm tool is unavailable, failed to execute, or exceeded its time limit") from error
    if result.returncode != 0:
        # Helm schema errors can quote values and emit partial output. Retain neither stream.
        raise CheckError("Application Helm validation failed; raw diagnostics withheld because rejected values may contain sensitive input")
    if options.action == "lint":
        return "Application Helm lint passed.\n"
    return result.stdout


def main(arguments: Sequence[str]) -> int:
    try:
        output = checked_output(parse_options(arguments))
    except CheckError as error:
        sys.stderr.write(str(error) + "\n")
        return 1
    except (OSError, ValueError):
        sys.stderr.write("Application Helm input or tool state could not be validated\n")
        return 1
    sys.stdout.write(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
