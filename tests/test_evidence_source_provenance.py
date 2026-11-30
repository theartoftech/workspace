"""Preserve historical source facts in an unambiguous evidence representation."""
from __future__ import annotations

import copy
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
from typing import cast
import unittest


ROOT = Path(__file__).resolve().parents[1]
RECORDS = (
    ("wm-sprint1-wm19-local-2026-11-25.json", False, 16),
    ("wm-sprint1-final-2026-11-25.json", False, 34),
    ("gatus-no-response-fix-2026-11-25.json", True, 70),
)
FORMAT_KEYS = {"version", "encoding", "entries", "original_map_canonical_sha256", "source_manifest_sha256_semantics"}


def canonical_map_digest(entries: dict[str, str]) -> str:
    encoded = json.dumps(entries, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def provenance_map(records: object, representation: object) -> dict[str, str]:
    if not isinstance(records, list) or not records or not isinstance(representation, dict):
        raise ValueError("Evidence provenance representation is invalid")
    items = cast(list[object], records)
    metadata = cast(dict[str, object], representation)
    if (set(metadata) != FORMAT_KEYS or type(metadata["version"]) is not int or metadata["version"] != 1
            or metadata["encoding"] != "path-sha256-records" or type(metadata["entries"]) is not int
            or metadata["entries"] != len(items)
            or metadata["source_manifest_sha256_semantics"] != "original-run-manifest"):
        raise ValueError("Evidence provenance metadata is invalid")
    entries: dict[str, str] = {}
    for raw in items:
        if not isinstance(raw, dict) or set(cast(dict[object, object], raw)) != {"path", "sha256"}:
            raise ValueError("Evidence provenance entry is invalid")
        item = cast(dict[str, object], raw)
        path, digest = item["path"], item["sha256"]
        if (not isinstance(path, str) or not path or len(path) > 512 or "\\" in path
                or any(ord(character) < 32 for character in path)
                or PurePosixPath(path).is_absolute() or ".." in PurePosixPath(path).parts
                or path in entries or not isinstance(digest, str)
                or re.fullmatch(r"[0-9a-f]{64}", digest) is None):
            raise ValueError("Evidence provenance identity is invalid")
        entries[path] = digest
    if metadata["original_map_canonical_sha256"] != canonical_map_digest(entries):
        raise ValueError("Historical evidence associations changed")
    return entries


def fixture() -> tuple[list[dict[str, str]], dict[str, object]]:
    entries = {"src/example.ts": hashlib.sha256(b"generated source fixture\n").hexdigest()}
    metadata: dict[str, object] = {
        "version": 1, "encoding": "path-sha256-records", "entries": 1,
        "original_map_canonical_sha256": canonical_map_digest(entries),
        "source_manifest_sha256_semantics": "original-run-manifest",
    }
    return [{"path": path, "sha256": digest} for path, digest in entries.items()], metadata


class HistoricalSourceProvenanceTests(unittest.TestCase):
    def test_historical_records_keep_complete_canonical_source_associations(self) -> None:
        for filename, nested, count in RECORDS:
            with self.subTest(filename=filename):
                document = cast(dict[str, object], json.loads((ROOT / "documentation/evidence" / filename).read_text()))
                owner = cast(dict[str, object], document["source_provenance"]) if nested else document
                entries = provenance_map(owner["source_sha256"], owner.get("source_sha256_format"))
                self.assertEqual(len(entries), count)
                self.assertTrue(owner.get("source_manifest_sha256"))

    def test_valid_generated_record_preserves_source_identity(self) -> None:
        records, metadata = fixture()
        self.assertEqual(provenance_map(records, metadata), {records[0]["path"]: records[0]["sha256"]})

    def test_unknown_fields_duplicate_or_unsafe_paths_are_rejected(self) -> None:
        records, metadata = fixture()
        for unsafe in ("../escape", "/absolute", "src/../escape", "src\\escape", "src/line\nfeed"):
            altered = copy.deepcopy(records)
            altered[0]["path"] = unsafe
            with self.subTest(unsafe=unsafe), self.assertRaises(ValueError):
                provenance_map(altered, metadata)
        with self.assertRaises(ValueError):
            provenance_map(records + records, {**metadata, "entries": 2})
        with self.assertRaises(ValueError):
            provenance_map([{**records[0], "token": "unapproved extra field"}], metadata)

    def test_digest_shape_alone_cannot_attest_an_injected_secret_value(self) -> None:
        records, metadata = fixture()
        for canary in ("ghp_" + os.urandom(24).hex()[:36], os.urandom(32).hex()):
            altered = copy.deepcopy(records)
            altered[0]["sha256"] = canary
            with self.subTest(length=len(canary)), self.assertRaises(ValueError) as error:
                provenance_map(altered, metadata)
            self.assertNotIn(canary, str(error.exception))


if __name__ == "__main__":
    unittest.main()
