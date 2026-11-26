#!/usr/bin/env python3
"""Validate bounded read-only lab evidence without printing response contents."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections.abc import Callable
from typing import NoReturn, cast


class EvidenceError(ValueError):
    """Evidence is unavailable, malformed, or contradicts the lab contract."""


def unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise EvidenceError("JSON evidence contains duplicate keys.")
        result[key] = value
    return result


def reject_constant(value: str) -> NoReturn:
    raise EvidenceError("JSON evidence contains a nonstandard numeric constant.")


def json_object(evidence: str) -> dict[str, object]:
    try:
        value: object = json.loads(evidence, object_pairs_hook=unique_object, parse_constant=reject_constant)
    except (json.JSONDecodeError, ValueError) as error:
        raise EvidenceError("Expected a valid JSON object.") from error
    if not isinstance(value, dict):
        raise EvidenceError("Expected a JSON object.")
    return cast(dict[str, object], value)


def portal_binding(evidence: str) -> None:
    ports = json_object(evidence)
    expected = [{"HostIp": "127.0.0.1", "HostPort": "3100"}]
    if ports.get("8080/tcp") != expected:
        raise EvidenceError("Portal must publish only container 8080/tcp to 127.0.0.1:3100.")
    if any(bindings is not None for port, bindings in ports.items() if port != "8080/tcp"):
        raise EvidenceError("Portal has an unexpected or malformed published port.")


def listener(evidence: str) -> None:
    rows = evidence.splitlines()
    if not rows:
        raise EvidenceError("Listener evidence is missing.")
    for row in rows:
        fields = row.split()
        if (len(fields) != 5 or fields[0] != "LISTEN" or not fields[1].isdigit()
                or not fields[2].isdigit() or fields[3] != "127.0.0.1:3100"
                or fields[4] not in ("0.0.0.0:*", "*:*")):
            raise EvidenceError("Every port 3100 listener must have the exact loopback binding.")


def grafana(evidence: str) -> None:
    health = json_object(evidence)
    # In pinned Grafana 13.1 the optional apiserver field is set only on
    # failure ("not ready"); successful responses omit it.
    if health.get("database") != "ok" or "apiserver" in health:
        raise EvidenceError("Grafana must report an available database without API-server failure evidence.")


def exact_response(evidence: str, expected: str) -> None:
    if evidence.rstrip("\n") != expected:
        raise EvidenceError("Readiness response does not match the pinned service contract.")


def prometheus(evidence: str) -> None:
    exact_response(evidence, "Prometheus Server is Ready.")


def blackbox(evidence: str) -> None:
    exact_response(evidence, "Healthy")


def gatus(evidence: str) -> None:
    # Prometheus text exposition from Gatus's default Go/process registry proves
    # scrape availability, not successful endpoint probes or business outcomes.
    label = r'[a-zA-Z_][a-zA-Z0-9_]*="(?:[^"\\\n]|\\[\\n"])*"'
    labels = r'\{\s*(?:' + label + r'(?:\s*,\s*' + label + r')*\s*,?)?\}'
    number = r'(?:[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?|NaN|[-+]?Inf)'
    sample = re.compile(r'[a-zA-Z_:][a-zA-Z0-9_:]*(?P<labels>' + labels + r')?\s+' + number + r'(?:\s+[-+]?\d+)?')
    label_parser = re.compile(r'\s*(' + label + r')\s*,?')
    samples = 0
    for line in evidence.splitlines():
        if not line or line.startswith("#"):
            continue
        match = sample.fullmatch(line)
        if match is None:
            raise EvidenceError("Gatus metrics contain malformed Prometheus text evidence.")
        label_names: set[str] = set()
        label_text = match.group("labels")
        if label_text:
            remaining = label_text[1:-1]
            while remaining.strip():
                parsed = label_parser.match(remaining)
                if parsed is None:
                    raise EvidenceError("Gatus metrics contain malformed labels.")
                name = parsed.group(1).split("=", maxsplit=1)[0]
                if name in label_names:
                    raise EvidenceError("Gatus metrics contain duplicate labels.")
                label_names.add(name)
                remaining = remaining[parsed.end():]
        samples += 1
    if not samples:
        raise EvidenceError("Gatus metrics contain no sample evidence.")


def main(arguments: list[str]) -> int:
    validators: dict[str, Callable[[str], None]] = {
        "portal-binding": portal_binding, "listener": listener, "grafana": grafana,
        "prometheus": prometheus, "blackbox": blackbox, "gatus": gatus,
    }
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("contract", choices=tuple(validators))
    options = parser.parse_args(arguments)
    contract = cast(str, options.contract)
    try:
        validators[contract](sys.stdin.read())
    except EvidenceError as error:
        print(str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
