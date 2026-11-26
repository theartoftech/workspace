#!/usr/bin/env python3
"""Print an offline validation plan from explicit supplied observation metadata."""

from __future__ import annotations

import argparse
import json
import os
import stat
import sys
from pathlib import Path
from typing import NoReturn


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from lab_observability.validation_planner import PlannerError, build_plan, load_observations  # noqa: E402


class BoundedParser(argparse.ArgumentParser):
    def error(self, message: str) -> NoReturn:
        self.exit(2, "Invalid planner arguments. Only --input <observation-json> is supported.\n")


def unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise PlannerError("Observation JSON contains ambiguous duplicate fields.")
        result[key] = value
    return result


def reject_constant(value: str) -> NoReturn:
    raise PlannerError("Observation JSON contains unsupported numeric constants.")


def bounded_integer(value: str) -> int:
    if len(value) > 17:
        raise PlannerError("Observation JSON exceeds numeric bounds.")
    return int(value)


def read_observation_json(path: Path) -> object:
    descriptor = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
    with os.fdopen(descriptor, "rb") as source:
        if not stat.S_ISREG(os.fstat(source.fileno()).st_mode):
            raise PlannerError("Observation input must be a regular file.")
        payload = source.read(100_001)
    if len(payload) > 100_000:
        raise PlannerError("Observation input exceeds the supported size.")
    return json.loads(payload.decode("utf-8"), object_pairs_hook=unique_object, parse_constant=reject_constant,
                      parse_float=reject_constant, parse_int=bounded_integer)


def main(arguments: list[str] | None = None) -> int:
    parser = BoundedParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--input", required=True)
    options = parser.parse_args(arguments)
    try:
        path = Path(str(options.input))
        raw = read_observation_json(path)
        plan = build_plan(load_observations(raw))
    except (OSError, UnicodeError, json.JSONDecodeError, RecursionError):
        print("Planner input could not be read as observation JSON.", file=sys.stderr)
        return 1
    except PlannerError as error:
        print(f"Validation planning refused: {error}", file=sys.stderr)
        return 1
    print(json.dumps(plan.to_dict(), sort_keys=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
