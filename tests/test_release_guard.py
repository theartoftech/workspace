from __future__ import annotations

import json
import sys
import unittest
from dataclasses import asdict, replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable, cast

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lab_observability.release_guard import (  # noqa: E402
    ArtifactIdentity, FakeCommandAdapter, FakeKubernetesAdapter, GuardError,
    ReleaseRequest, SecretMetadata, SecretReference, Snapshot, TargetIdentity,
    build_preflight, simulate_dispatch,
)

NOW = datetime(2026, 11, 26, 16, 0, tzinfo=timezone.utc)
CANARY = "GENERATED-CREDENTIAL-CANARY-" + "do-not-disclose"


def artifacts() -> ArtifactIdentity:
    return ArtifactIdentity("candidate-" + "a" * 64, "sha256:" + "b" * 64, "sha256:" + "c" * 64,
                            "render.invalid/wm/api@sha256:" + "1" * 64,
                            "render.invalid/wm/portal@sha256:" + "2" * 64)


def target() -> TargetIdentity:
    return TargetIdentity("kind-wm-validation-run-guard", "cluster-guard-uid", "workspace-monitor",
                          "namespace-guard-uid", "wm-guard", "run-guard")


def references() -> tuple[SecretReference, ...]:
    return tuple(SecretReference(purpose, "wm-identity", key) for purpose, key in
                 (("publicOrigin", "public-origin"), ("teamDomain", "team-domain"),
                  ("audience", "audience"), ("roles", "roles.json"))) + (
        SecretReference("token", "wm-kubernetes", "token"), SecretReference("ca", "wm-kubernetes", "ca.crt"))


def request() -> ReleaseRequest:
    return ReleaseRequest("install", target(), artifacts(), references(), 0)


def snapshot() -> Snapshot:
    return Snapshot(NOW, target(), artifacts(), references(), 0, None, (
        SecretMetadata("wm-identity", "workspace-monitor", "run-guard", "identity-uid", "1", True,
                       ("public-origin", "team-domain", "audience", "roles.json")),
        SecretMetadata("wm-kubernetes", "workspace-monitor", "run-guard", "kubernetes-uid", "1", True,
                       ("token", "ca.crt")),
    ))


class ReleaseGuardTests(unittest.TestCase):
    def refuse(self, change: Callable[[Snapshot], Snapshot], req: ReleaseRequest | None = None) -> None:
        commands = FakeCommandAdapter()
        kube = FakeKubernetesAdapter((change(snapshot()),))
        with self.assertRaises(GuardError) as caught:
            plan = build_preflight(req or request(), kube, NOW)
            simulate_dispatch(plan, kube, commands, plan.confirmation, NOW)
        self.assertEqual(commands.calls, [])
        self.assertNotIn(CANARY, str(caught.exception))

    def test_valid_plan_is_read_only_and_only_explicit_simulation_dispatches(self) -> None:
        kube, commands = FakeKubernetesAdapter((snapshot(),)), FakeCommandAdapter()
        plan = build_preflight(request(), kube, NOW)
        self.assertEqual(commands.calls, [])
        self.assertIn("supplied metadata", plan.evidence_kind)
        self.assertTrue(plan.confirmation.startswith("simulate-"))
        result = simulate_dispatch(plan, kube, commands, plan.confirmation, NOW)
        self.assertTrue(result.success)
        self.assertEqual(len(commands.calls), 1)
        self.assertEqual(commands.calls[0].request, request())
        self.assertIsNone(commands.calls[0].previous_artifacts)
        self.assertNotIn(CANARY, json.dumps(asdict(result)))

    def test_wrong_target_fields_all_refuse_before_dispatch(self) -> None:
        for field in ("context", "cluster_uid", "namespace", "namespace_uid", "release", "run_id"):
            with self.subTest(field=field):
                self.refuse(lambda s: replace(s, target=replace(s.target, **{field: CANARY})))

    def test_missing_ambiguous_stale_and_future_observations_refuse(self) -> None:
        for snapshots in ((), (snapshot(), snapshot())):
            commands = FakeCommandAdapter()
            with self.assertRaises(GuardError):
                build_preflight(request(), FakeKubernetesAdapter(snapshots), NOW)
            self.assertEqual(commands.calls, [])
        for delta in (timedelta(seconds=-301), timedelta(seconds=1)):
            self.refuse(lambda s: replace(s, observed_at=NOW + delta))
        self.refuse(lambda s: replace(s, observed_at=NOW.replace(tzinfo=None)))

    def test_immutable_artifact_identity_and_candidate_values_are_bound(self) -> None:
        for field in ("candidate_digest", "chart_digest", "values_digest", "api_image", "portal_image"):
            with self.subTest(field=field):
                self.refuse(lambda s: replace(s, artifacts=replace(s.artifacts, **{field: CANARY})))
                bad = replace(request(), artifacts=replace(artifacts(), **{field: "latest"}))
                self.refuse(lambda s: s, bad)

    def test_image_identity_grammar_matches_closed_chart_contract(self) -> None:
        for image in ("render..invalid/wm/api@sha256:" + "1" * 64,
                      "render.invalid:65536/wm/api@sha256:" + "1" * 64,
                      "render.invalid:0/wm/api@sha256:" + "1" * 64,
                      "user@render.invalid/wm/api@sha256:" + "1" * 64,
                      "render.invalid/wm/api:latest", "render.invalid/../api@sha256:" + "1" * 64):
            invalid = replace(artifacts(), api_image=image)
            self.refuse(lambda s: replace(s, artifacts=invalid), replace(request(), artifacts=invalid))

    def test_secret_missing_wrong_namespace_owner_keys_protection_uid_version_refuse(self) -> None:
        self.refuse(lambda s: replace(s, secrets=()))
        self.refuse(lambda s: replace(s, secrets=s.secrets + (s.secrets[0],)))
        for field, value in (("name", "wrong"), ("namespace", "default"), ("run_id", "run-foreign"),
                             ("uid", ""), ("resource_version", ""), ("protected", False), ("keys", ("wrong",))):
            with self.subTest(field=field):
                self.refuse(lambda s: replace(s, secrets=(replace(s.secrets[0], **{field: value}), s.secrets[1])))
        self.refuse(lambda s: replace(s, secrets=(replace(s.secrets[0], keys=("audience", "audience")), s.secrets[1])))

    def test_reference_contract_is_complete_unique_and_matches_validated_values(self) -> None:
        for refs in ((), references()[:-1], references() + (references()[0],),
                     (replace(references()[0], purpose="other"),) + references()[1:],
                     (replace(references()[0], key=CANARY),) + references()[1:],
                     (replace(references()[0], name="../escape"),) + references()[1:]):
            with self.subTest(refs=len(refs)):
                self.refuse(lambda s: replace(s, references=refs))
                self.refuse(lambda s: s, replace(request(), references=refs))

    def test_upgrade_requires_owned_existing_revision_and_retains_previous_identity(self) -> None:
        req = replace(request(), operation="upgrade", expected_revision=3)
        previous = replace(artifacts(), candidate_digest="candidate-" + "d" * 64)
        observed = replace(snapshot(), release_revision=3, previous_artifacts=previous)
        kube, commands = FakeKubernetesAdapter((observed,)), FakeCommandAdapter()
        plan = build_preflight(req, kube, NOW)
        self.assertTrue(simulate_dispatch(plan, kube, commands, plan.confirmation, NOW).success)
        self.assertEqual(commands.calls[0].previous_artifacts, previous)
        for bad in (replace(observed, release_revision=2), replace(observed, previous_artifacts=None)):
            with self.assertRaises(GuardError):
                build_preflight(req, FakeKubernetesAdapter((bad,)), NOW)
        self.refuse(lambda s: replace(s, release_revision=1, previous_artifacts=previous))
        self.refuse(lambda s: s, replace(request(), expected_revision=True))

    def test_drift_between_plan_and_dispatch_refuses_before_any_mutation(self) -> None:
        original = snapshot()
        changes = [replace(original, target=replace(target(), context="kind-other")),
                   replace(original, artifacts=replace(artifacts(), values_digest="sha256:" + "f" * 64)),
                   replace(original, secrets=(replace(original.secrets[0], resource_version="2"), original.secrets[1])),
                   replace(original, release_revision=1)]
        for changed in changes:
            with self.subTest(changed=changed.release_revision):
                kube, commands = FakeKubernetesAdapter((original,)), FakeCommandAdapter()
                plan = build_preflight(request(), kube, NOW)
                kube.snapshots = (changed,)
                with self.assertRaises(GuardError):
                    simulate_dispatch(plan, kube, commands, plan.confirmation, NOW)
                self.assertEqual(commands.calls, [])

    def test_simulated_confirmation_is_single_use_even_with_a_new_command_recorder(self) -> None:
        kube = FakeKubernetesAdapter((snapshot(),))
        plan = build_preflight(request(), kube, NOW)
        self.assertTrue(simulate_dispatch(plan, kube, FakeCommandAdapter(), plan.confirmation, NOW).success)
        commands = FakeCommandAdapter()
        with self.assertRaises(GuardError):
            simulate_dispatch(plan, kube, commands, plan.confirmation, NOW)
        self.assertEqual(commands.calls, [])

    def test_forged_plan_wrong_confirmation_expiration_and_native_adapter_refuse(self) -> None:
        kube, commands = FakeKubernetesAdapter((snapshot(),)), FakeCommandAdapter()
        plan = build_preflight(request(), kube, NOW)
        for forged in (replace(plan, snapshot_digest="0" * 64),
                       replace(plan, request=replace(request(), target=replace(target(), release="foreign")))):
            with self.assertRaises(GuardError):
                simulate_dispatch(forged, kube, commands, forged.confirmation, NOW)
        with self.assertRaises(GuardError):
            simulate_dispatch(plan, kube, commands, CANARY, NOW)
        with self.assertRaises(GuardError):
            simulate_dispatch(plan, kube, commands, plan.confirmation, NOW + timedelta(seconds=301))
        commands.simulation_only = False
        with self.assertRaises(GuardError):
            simulate_dispatch(plan, kube, commands, plan.confirmation, NOW)
        self.assertEqual(commands.calls, [])

    def test_forged_nonserializable_plan_and_unbounded_revision_have_bounded_errors(self) -> None:
        kube, commands = FakeKubernetesAdapter((snapshot(),)), FakeCommandAdapter()
        plan = build_preflight(request(), kube, NOW)
        for forged in (replace(plan, snapshot_digest=object()), replace(plan, confirmation=object())):
            with self.subTest(field=type(forged.snapshot_digest).__name__):
                with self.assertRaises(GuardError) as caught:
                    simulate_dispatch(forged, kube, commands, forged.confirmation, NOW)
                self.assertNotIn(CANARY, str(caught.exception))
        huge = 10 ** 5000
        req = replace(request(), operation="upgrade", expected_revision=huge)
        observed = replace(snapshot(), release_revision=huge, previous_artifacts=artifacts())
        with self.assertRaises(GuardError):
            build_preflight(req, FakeKubernetesAdapter((observed,)), NOW)
        self.assertEqual(commands.calls, [])

    def test_arbitrary_command_implementations_cannot_opt_into_native_dispatch(self) -> None:
        class PretendNative:
            simulation_only: bool = True

            def __init__(self) -> None:
                self.calls: list[object] = []

            def execute(self, operation: object) -> bool:
                self.calls.append(operation)
                return True

        native = PretendNative()
        kube = FakeKubernetesAdapter((snapshot(),))
        plan = build_preflight(request(), kube, NOW)
        with self.assertRaises(GuardError):
            simulate_dispatch(plan, kube, cast(FakeCommandAdapter, native), plan.confirmation, NOW)
        self.assertEqual(native.calls, [])

    def test_unsafe_inputs_and_adapter_diagnostics_never_reveal_credentials(self) -> None:
        for bad in (replace(request(), operation=CANARY),  # type: ignore[arg-type]
                    replace(request(), target=replace(target(), release="--debug")),
                    replace(request(), target=replace(target(), run_id="../../foreign")),
                    replace(request(), target=replace(target(), namespace="default"))):
            self.refuse(lambda s: s, bad)
        kube = FakeKubernetesAdapter((snapshot(),), failure=CANARY)
        with self.assertRaises(GuardError) as caught:
            build_preflight(request(), kube, NOW)
        self.assertNotIn(CANARY, str(caught.exception))
        self.assertIsNone(caught.exception.__cause__)
        self.assertTrue(caught.exception.__suppress_context__)

    def test_malformed_runtime_shapes_fail_as_bounded_guard_errors(self) -> None:
        malformed: tuple[object, ...] = (None, {}, "install", 1, True)
        for bad in malformed:
            with self.assertRaises(GuardError):
                build_preflight(cast(ReleaseRequest, bad), FakeKubernetesAdapter((snapshot(),)), NOW)
        self.refuse(lambda s: replace(s, release_revision=True))
        self.refuse(lambda s: replace(s, secrets=cast(tuple[SecretMetadata, ...], (None,))))
        self.refuse(lambda s: replace(s, references=cast(tuple[SecretReference, ...], (None,))))

    def test_failed_or_invalid_fake_dispatch_is_explicit_and_sanitized(self) -> None:
        kube = FakeKubernetesAdapter((snapshot(),))
        plan = build_preflight(request(), kube, NOW)
        for adapter in (FakeCommandAdapter(outcome=False), FakeCommandAdapter(failure=CANARY)):
            kube = FakeKubernetesAdapter((snapshot(),))
            result = simulate_dispatch(plan, kube, adapter, plan.confirmation, NOW)
            self.assertFalse(result.success)
            self.assertEqual(len(adapter.calls), 1)
            self.assertIn("uncertain", result.message)
            self.assertNotIn(CANARY, json.dumps(asdict(result)))


if __name__ == "__main__":
    unittest.main()
