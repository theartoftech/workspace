from __future__ import annotations

import copy
import json
import os
import runpy
import stat
import subprocess
import sys
import tempfile
import unittest
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable, cast
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from lab_observability.validation_planner import (  # noqa: E402
    APPLICATION_PEAK_CPU_MILLIS,
    APPLICATION_PEAK_MEMORY_MIB,
    Artifact,
    JournalEntry,
    PlannerError,
    build_plan,
    load_observations,
    simulate_setup,
    review_recovery,
)


NOW = datetime(2026, 11, 25, 18, 0, tzinfo=timezone.utc)
EXAMPLE = ROOT / "tests/fixtures/validation-environment-example.json"


def example() -> dict[str, object]:
    return cast(dict[str, object], json.loads(EXAMPLE.read_text(encoding="utf-8")))


def section(document: dict[str, object], name: str) -> dict[str, object]:
    return cast(dict[str, object], document[name])


class ValidationPlannerTests(unittest.TestCase):
    def test_read_only_plan_has_exact_artifacts_budgets_and_no_command_calls(self) -> None:
        observations = load_observations(example())
        plan = build_plan(observations, NOW)
        self.assertEqual(plan.application_peak_memory_mib, 512)
        self.assertEqual(plan.application_peak_cpu_millis, 750)
        self.assertEqual(plan.supporting_peak_gib, 20)
        self.assertEqual(plan.image_peak_gib, 73)
        self.assertEqual(plan.budget.ram_mib, 6144)
        self.assertEqual(plan.observed_at, NOW.isoformat())
        self.assertEqual(len(plan.tool_versions), 7)
        self.assertEqual(plan.cost_usd, 0)
        self.assertEqual(len(plan.steps), 5)
        self.assertIn("supplied observations", plan.evidence_kind)
        self.assertIn("not native admission", plan.evidence_kind)
        self.assertEqual(observations.commands.calls, [])
        self.assertTrue(all("run-example" in item.identity for item in plan.artifacts))
        self.assertIn("not an enforced quota", plan.persistence_boundary)
        self.assertIn("No cleanup implementation", plan.recovery_boundary)
        self.assertEqual(plan.artifacts[3].related_paths, (plan.request.backing_path, plan.request.cache_path))

    def test_chart_limit_contract_includes_portal_surge_and_sequential_api_init(self) -> None:
        chart = (ROOT / "deploy/helm/workspace-monitor/values.yaml").read_text()
        schema = json.loads((ROOT / "deploy/helm/workspace-monitor/values.schema.json").read_text())
        # Fixed chart limits are schema constants, so changed chart budgets must update admission.
        properties = schema["properties"]
        api = properties["api"]["properties"]["resources"]["properties"]["limits"]["properties"]
        portal = properties["portal"]["properties"]["resources"]["properties"]["limits"]["properties"]
        self.assertEqual(api["memory"]["const"], "256Mi")
        self.assertEqual(portal["memory"]["const"], "128Mi")
        self.assertEqual(api["cpu"]["const"], "250m")
        self.assertEqual(portal["cpu"]["const"], "250m")
        self.assertEqual(APPLICATION_PEAK_MEMORY_MIB, 256 + 2 * 128)
        self.assertEqual(APPLICATION_PEAK_CPU_MILLIS, 250 + 2 * 250)
        self.assertEqual(properties["api"]["properties"]["replicas"]["const"], 1)
        self.assertEqual(properties["api"]["properties"]["strategy"]["const"], "Recreate")
        self.assertEqual(properties["portal"]["properties"]["maxSurge"]["const"], 1)
        self.assertEqual(properties["persistence"]["properties"]["size"]["const"], "1Gi")
        self.assertTrue(properties["persistence"]["properties"]["retain"]["const"])
        self.assertIn("maxSurge: 1", chart)
        template = (ROOT / "deploy/helm/workspace-monitor/templates/api.yaml").read_text()
        self.assertIn("initContainers:", template)

    def test_wrong_missing_or_ambiguous_t7_is_refused_before_commands(self) -> None:
        for field, value in (("mount", "/Volumes/T7-other"), ("uuid", "wrong"),
                             ("device", "disk99s1"), ("filesystem", "APFS"),
                             ("external", False), ("writable", False)):
            with self.subTest(field=field):
                document = example()
                volumes = cast(list[dict[str, object]], document["volumes"])
                volumes[0][field] = value
                self.assert_refused(document)
        document = example()
        document["volumes"] = []
        self.assert_refused(document)
        document = example()
        document["volumes"] = [*cast(list[object], document["volumes"]), *cast(list[object], document["volumes"])]
        self.assert_refused(document)
        document = example()
        cast(list[object], document["volumes"]).append({**cast(list[dict[str, object]], document["volumes"])[0], "mount": "/Volumes/T7/submount"})
        self.assert_refused(document)
        document = example()
        cast(list[object], document["volumes"]).append({**cast(list[dict[str, object]], document["volumes"])[0], "mount": section(document, "request")["mount_path"]})
        self.assert_refused(document)
        document = example()
        cast(list[object], document["volumes"]).append({**cast(list[dict[str, object]], document["volumes"])[0], "mount": "/Volumes/T7-alias"})
        self.assert_refused(document)

    def test_wrong_targets_symlink_ancestors_and_collisions_are_refused(self) -> None:
        for field in ("image_path", "mount_path", "lima_home", "backing_path", "cache_path", "vm_name", "keychain_service", "keychain_account"):
            document = example()
            section(document, "request")[field] = "unrelated-target"
            with self.subTest(field=field):
                self.assert_refused(document)
        for index in range(len(cast(list[object], example()["paths"]))):
            for mutation in ({"canonical": "/unrelated"}, {"exists": True, "kind": "file"}):
                document = example()
                path = cast(list[dict[str, object]], document["paths"])[index]
                if path["path"] in ("/", "/Volumes", "/Volumes/T7") and "exists" in mutation:
                    continue
                path.update(mutation)
                with self.subTest(path=path["path"], mutation=mutation):
                    self.assert_refused(document)
        for path in ("/Volumes/T7-other/run-example.sparsebundle", "/Volumes/T7/workspace-monitor-validation-run-example-other.sparsebundle", "/Volumes/T7/../T7/workspace-monitor-validation-run-example.sparsebundle", "/Volumes/T7/existing-document.txt"):
            document = example()
            section(document, "request")["image_path"] = path
            self.assert_refused(document)
        document = example()
        cast(list[object], document["paths"]).pop()
        self.assert_refused(document)
        for key in ("keychain_matches", "vm_matches"):
            document = example()
            document[key] = 1
            self.assert_refused(document)

    def test_capacity_and_missing_tools_fail_closed(self) -> None:
        for key, value in (("available_memory_mib", 6144), ("available_cpus", 3),
                           ("memory_pressure", "warning"), ("swap_delta_mib", 1),
                           ("active_profiles", ["another-profile"])):
            document = example()
            section(document, "host")[key] = value
            with self.subTest(key=key):
                self.assert_refused(document)
        document = example()
        cast(list[dict[str, object]], document["volumes"])[0]["free_gib"] = 201
        self.assert_refused(document)
        for tool in cast(dict[str, object], example()["tools"]):
            document = example()
            section(document, "tools").pop(tool)
            with self.subTest(tool=tool):
                self.assert_refused(document)
        document = example()
        section(document, "tools")["helm"] = "GENERATED-CANARY-DO-NOT-RETAIN"
        with self.assertRaises(PlannerError) as raised:
            build_plan(load_observations(document), NOW)
        self.assertNotIn("GENERATED-CANARY", str(raised.exception))

    def test_freshness_and_all_resource_boundaries(self) -> None:
        for delta in (-301, 1):
            document = example()
            document["observed_at"] = (NOW + timedelta(seconds=delta)).isoformat()
            self.assert_refused(document)
        for key, values in {
            "image_gib": (0, -1, True, 200.1, 201, 72),
            "application_gib": (0, 2, True),
            "ram_mib": (0, -1, True, 6145, 2000),
            "cpus": (0, -1, True, 5, 1),
            "support_source_gib": (-1, True, 1.1, 9),
            "runtime_memory_mib": (0, -1, True, 6000),
            "runtime_cpu_millis": (0, True, 4000),
            "host_reserve_mib": (0, -1, True, 1023),
            "external_overhead_gib": (0, -1, True),
            "images_gib": (0, -1, True),
        }.items():
            for value in values:
                document = example()
                section(document, "budget")[key] = value
                with self.subTest(key=key, value=value):
                    self.assert_refused(document)
        document = example()
        section(document, "budget")["image_gib"] = 73
        self.assertEqual(build_plan(load_observations(document), NOW).image_peak_gib, 73)
        document = example()
        document["observed_at"] = (NOW - timedelta(seconds=300)).isoformat()
        self.assertEqual(build_plan(load_observations(document), NOW).budget.image_gib, 200)

    def test_closed_parser_does_not_echo_unknown_values_or_credentials(self) -> None:
        for path in (None, "request", "budget", "host", "tools"):
            document = example()
            target = document if path is None else section(document, path)
            target["inline_secret"] = "GENERATED-CANARY-DO-NOT-RETAIN"
            with self.subTest(path=path), self.assertRaises(PlannerError) as raised:
                load_observations(document)
            self.assertNotIn("GENERATED-CANARY", str(raised.exception))
            self.assertNotIn("inline_secret", str(raised.exception))
        for document in ({}, {**example(), "observed_at": "GENERATED-CANARY"}):
            self.assert_refused(document)

    def test_direct_api_rejects_bool_resource_or_cardinality_values(self) -> None:
        for field_name in ("available_memory_mib", "available_cpus", "swap_delta_mib"):
            observations = load_observations(example())
            observations.host = replace(observations.host, **{field_name: True})
            with self.subTest(field=field_name), self.assertRaises(PlannerError):
                build_plan(observations, NOW)
        observations = load_observations(example())
        observations.vm.matches = False
        with self.assertRaises(PlannerError):
            build_plan(observations, NOW)
        observations = load_observations(example())
        observations.keychain.matches = False
        with self.assertRaises(PlannerError):
            build_plan(observations, NOW)

    def test_fake_setup_requires_exact_snapshot_bound_confirmation_and_no_native_adapter(self) -> None:
        observations = load_observations(example())
        plan = build_plan(observations, NOW)
        for confirmation in ("", "yes", plan.confirmation + "x"):
            with self.assertRaises(PlannerError):
                simulate_setup(plan, observations, confirmation, NOW)
            self.assertEqual(observations.commands.calls, [])
        observations.commands.simulation_only = False
        with self.assertRaises(PlannerError):
            simulate_setup(plan, observations, plan.confirmation, NOW)
        self.assertEqual(observations.commands.calls, [])

    def test_unrelated_filesystem_metadata_survives_every_fake_failure(self) -> None:
        for index in range(5):
            observations = load_observations(example())
            sibling = "/Volumes/T7/existing-user-document.txt"
            observations.filesystem.paths[sibling] = (sibling, True, "file")
            original_paths = dict(observations.filesystem.paths)
            original_volumes = observations.disk.volumes
            plan = build_plan(observations, NOW)
            observations.commands.fail_at = index
            result = simulate_setup(plan, observations, plan.confirmation, NOW)
            self.assertFalse(result.success)
            self.assertEqual(observations.filesystem.paths, original_paths)
            self.assertEqual(observations.disk.volumes, original_volumes)
            self.assertFalse(any(sibling == item.artifact.identity for item in result.recovery))

    def test_fake_setup_success_replay_refusal_and_evidence_drift(self) -> None:
        observations = load_observations(example())
        plan = build_plan(observations, NOW)
        result = simulate_setup(plan, observations, plan.confirmation, NOW)
        self.assertTrue(result.success)
        self.assertEqual(len(observations.commands.calls), 5)
        self.assertTrue(all(item.state == "created" for item in result.journal))
        self.assertEqual(len(result.recovery), 5)
        self.assertTrue(all(item.requires_review for item in result.recovery))
        with self.assertRaises(PlannerError):
            simulate_setup(plan, observations, plan.confirmation, NOW)
        for drift in ("volume", "filesystem", "keychain", "vm", "capacity", "observation", "boundary"):
            observations = load_observations(example())
            plan = build_plan(observations, NOW)
            def change() -> None:
                if drift == "volume":
                    observations.disk.volumes = ()
                elif drift == "filesystem":
                    observations.filesystem.paths[plan.artifacts[1].identity] = ("/other", False, "directory")
                elif drift == "keychain":
                    observations.keychain.matches = 1
                elif drift == "vm":
                    observations.vm.matches = 1
                elif drift == "capacity":
                    observations.disk.volumes = tuple(replace(item, free_gib=0) for item in observations.disk.volumes)
                elif drift == "observation":
                    observations.observed_at = NOW - timedelta(hours=1)
                else:
                    observations.commands.simulation_only = False
            observations.commands.before_call = {1: change}
            with self.subTest(drift=drift):
                result = simulate_setup(plan, observations, plan.confirmation, NOW)
                self.assertFalse(result.success)
                self.assertEqual(len(result.journal), 1)
                self.assertEqual(len(observations.commands.calls), 1)

    def test_every_partial_failure_inventories_created_or_uncertain_artifacts(self) -> None:
        for index in range(5):
            for outcome in ("absent", "created", "uncertain"):
                observations = load_observations(example())
                plan = build_plan(observations, NOW)
                observations.commands.fail_at = index
                observations.commands.failure_state = outcome
                result = simulate_setup(plan, observations, plan.confirmation, NOW)
                with self.subTest(index=index, outcome=outcome):
                    self.assertFalse(result.success)
                    self.assertEqual(len(observations.commands.calls), index + 1)
                    self.assertEqual(len(result.recovery), index + (outcome != "absent"))
                    self.assertEqual(result.journal[-1].state, outcome)
                    self.assertTrue(all(item.artifact.run_id == "run-example" for item in result.recovery))
                    self.assertFalse(any("delete" in item.instruction for item in result.recovery))

    def test_foreign_plan_and_unexpected_adapter_errors_are_bounded(self) -> None:
        observations = load_observations(example())
        plan = build_plan(observations, NOW)
        other = copy.deepcopy(example())
        section(other, "budget")["images_gib"] = 41
        with self.assertRaises(PlannerError):
            simulate_setup(plan, load_observations(other), plan.confirmation, NOW)
        observations.commands.raise_at = 2
        result = simulate_setup(plan, observations, plan.confirmation, NOW)
        self.assertFalse(result.success)
        self.assertEqual(result.journal[-1].state, "uncertain")
        self.assertNotIn("GENERATED-CANARY", json.dumps(result.to_dict()))

    def test_forged_setup_and_recovery_inventory_are_refused(self) -> None:
        observations = load_observations(example())
        plan = build_plan(observations, NOW)
        foreign = Artifact("encrypted-image", "/Volumes/T7/retained-document.txt", "foreign-run")
        forged_step = replace(plan.steps[0], artifact=foreign)
        with self.assertRaises(PlannerError):
            simulate_setup(replace(plan, steps=(forged_step, *plan.steps[1:])), observations, plan.confirmation, NOW)
        self.assertEqual(observations.commands.calls, [])
        with self.assertRaises(PlannerError):
            review_recovery(plan, observations, (JournalEntry(plan.steps[0], "created"),), NOW)
        result = simulate_setup(plan, observations, plan.confirmation, NOW)
        self.assertEqual(review_recovery(plan, observations, result.journal, NOW), result.recovery)
        for journal in ((JournalEntry(forged_step, "created"),), result.journal + result.journal):
            with self.assertRaises(PlannerError):
                review_recovery(plan, observations, journal, NOW)
        observations.disk.volumes = ()
        with self.assertRaises(PlannerError):
            review_recovery(plan, observations, result.journal, NOW)

    def test_cli_is_read_only_and_never_echoes_invalid_inputs(self) -> None:
        script = ROOT / "scripts/plan-validation-environment.py"
        with tempfile.TemporaryDirectory() as temporary:
            document = example()
            document["observed_at"] = (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat()
            path = Path(temporary) / "observations.json"
            path.write_text(json.dumps(document), encoding="utf-8")
            result = subprocess.run([sys.executable, str(script), "--input", str(path)], capture_output=True, text=True, timeout=20)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("fresh", result.stderr.lower())
            document["observed_at"] = datetime.now(timezone.utc).isoformat()
            path.write_text(json.dumps(document), encoding="utf-8")
            result = subprocess.run([sys.executable, str(script), "--input", str(path)], capture_output=True, text=True, timeout=20)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("supplied observations", result.stdout)
            self.assertIn("not native admission", result.stdout)
            link = Path(temporary) / "observation-link.json"
            link.symlink_to(path)
            result = subprocess.run([sys.executable, str(script), "--input", str(link)], capture_output=True, text=True, timeout=20)
            self.assertNotEqual(result.returncode, 0)
            duplicate = json.dumps(document)[:-1] + ',"request":' + json.dumps(document["request"]) + '}'
            for payload in (duplicate, '[' * 1100 + '"GENERATED-CANARY"' + ']' * 1100, " " * 100001, '{"value":' + '1' * 5000 + '}'):
                path.write_text(payload, encoding="utf-8")
                result = subprocess.run([sys.executable, str(script), "--input", str(path)], capture_output=True, text=True, timeout=20)
                self.assertNotEqual(result.returncode, 0)
                self.assertNotIn("Traceback", result.stderr)
                self.assertNotIn("GENERATED-CANARY", result.stdout + result.stderr)
        for arguments in (("--apply", "GENERATED-CANARY"), ("--input", "/missing/GENERATED-CANARY")):
            result = subprocess.run([sys.executable, str(script), *arguments], capture_output=True, text=True, timeout=20)
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn("GENERATED-CANARY", result.stdout + result.stderr)

    def test_input_reader_refuses_nonregular_metadata_without_reading_a_runtime_object(self) -> None:
        namespace = runpy.run_path(str(ROOT / "scripts/plan-validation-environment.py"))
        read_input = cast(Callable[[Path], object], namespace["read_observation_json"])
        fifo_metadata = os.stat_result((stat.S_IFIFO, 0, 0, 0, 0, 0, 0, 0, 0, 0))
        with patch("os.fstat", return_value=fifo_metadata), self.assertRaises(PlannerError) as raised:
            read_input(EXAMPLE)
        self.assertIn("regular file", str(raised.exception))

    def assert_refused(self, document: dict[str, object]) -> None:
        with self.assertRaises(PlannerError):
            observations = load_observations(document)
            build_plan(observations, NOW)


if __name__ == "__main__":
    unittest.main()
