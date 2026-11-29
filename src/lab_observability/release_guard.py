"""Metadata-only release preflight and fake install/upgrade dispatch.

No native Kubernetes client, subprocess, Secret-value getter, or Helm mutation
exists here. Supplied observations are not proof of a real target or artifact.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Literal, cast


class GuardError(ValueError):
    """A bounded refusal that never incorporates supplied metadata or diagnostics."""


@dataclass(frozen=True)
class TargetIdentity:
    context: str
    cluster_uid: str
    namespace: str
    namespace_uid: str
    release: str
    run_id: str


@dataclass(frozen=True)
class ArtifactIdentity:
    candidate_digest: str
    chart_digest: str
    values_digest: str
    api_image: str
    portal_image: str


@dataclass(frozen=True)
class SecretReference:
    purpose: str
    name: str
    key: str


@dataclass(frozen=True)
class SecretMetadata:
    name: str
    namespace: str
    run_id: str
    uid: str
    resource_version: str
    protected: bool
    keys: tuple[str, ...]


@dataclass(frozen=True)
class ReleaseRequest:
    operation: Literal["install", "upgrade"]
    target: TargetIdentity
    artifacts: ArtifactIdentity
    references: tuple[SecretReference, ...]
    expected_revision: int


@dataclass(frozen=True)
class Snapshot:
    observed_at: datetime
    target: TargetIdentity
    artifacts: ArtifactIdentity
    references: tuple[SecretReference, ...]
    release_revision: int
    previous_artifacts: ArtifactIdentity | None
    secrets: tuple[SecretMetadata, ...]


@dataclass
class FakeKubernetesAdapter:
    """Metadata-only fake; cardinality includes every matching target observation."""

    snapshots: tuple[Snapshot, ...]
    failure: str = ""
    consumed_confirmations: set[str] = field(default_factory=set[str])

    def inspect(self) -> tuple[Snapshot, ...]:
        if self.failure:
            raise RuntimeError(self.failure)
        return self.snapshots


@dataclass(frozen=True)
class Preflight:
    request: ReleaseRequest
    observed_at: datetime
    snapshot_digest: str
    confirmation: str
    evidence_kind: str = "Offline supplied metadata; not native target or artifact verification."


@dataclass(frozen=True)
class SimulatedOperation:
    request: ReleaseRequest
    previous_artifacts: ArtifactIdentity | None


@dataclass
class FakeCommandAdapter:
    simulation_only: bool = True
    calls: list[SimulatedOperation] = field(default_factory=lambda: list[SimulatedOperation]())
    outcome: bool = True
    failure: str = ""

    def execute(self, operation: SimulatedOperation) -> bool:
        self.calls.append(operation)
        if self.failure:
            raise RuntimeError(self.failure)
        return self.outcome


@dataclass(frozen=True)
class SimulationResult:
    success: bool
    message: str


PURPOSES = frozenset({"publicOrigin", "teamDomain", "audience", "roles", "token", "ca"})
NAME = r"[a-z0-9](?:[a-z0-9-]*[a-z0-9])?"
KEY = r"[A-Za-z0-9][A-Za-z0-9._-]*"
IDENTIFIER = r"[A-Za-z0-9][A-Za-z0-9._:-]*"
DIGEST = r"sha256:[0-9a-f]{64}"
HOST_LABEL = r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
PORT = r"(?:[1-9][0-9]{0,3}|[1-5][0-9]{4}|6[0-4][0-9]{3}|65[0-4][0-9]{2}|655[0-2][0-9]|6553[0-5])"
IMAGE = (HOST_LABEL + r"(?:\." + HOST_LABEL + r")*(?::" + PORT + r")?/"
         r"(?:[a-z0-9]+(?:(?:[._]|__|-+)[a-z0-9]+)*/)*[a-z0-9]+(?:(?:[._]|__|-+)[a-z0-9]+)*@sha256:[0-9a-f]{64}")


def _text(value: object, pattern: str, limit: int) -> str:
    if not isinstance(value, str) or len(value) > limit or re.fullmatch(pattern, value) is None:
        raise GuardError("Release metadata is missing, malformed, or unsafe.")
    return value


def _tuple(value: object) -> tuple[object, ...]:
    if not isinstance(value, tuple):
        raise GuardError("Release metadata collection has an invalid shape.")
    return cast(tuple[object, ...], value)


def _target(target: object) -> None:
    if not isinstance(target, TargetIdentity):
        raise GuardError("Target metadata has an invalid shape.")
    _text(target.context, IDENTIFIER, 253)
    _text(target.cluster_uid, IDENTIFIER, 128)
    _text(target.namespace_uid, IDENTIFIER, 128)
    _text(target.release, NAME, 53)
    _text(target.run_id, r"run-" + NAME, 63)
    if target.namespace != "workspace-monitor":
        raise GuardError("Application namespace does not match the accepted boundary.")


def _artifacts(artifacts: object) -> None:
    if not isinstance(artifacts, ArtifactIdentity):
        raise GuardError("Artifact metadata has an invalid shape.")
    _text(artifacts.candidate_digest, r"candidate-[0-9a-f]{64}", 74)
    for digest in (artifacts.chart_digest, artifacts.values_digest):
        _text(digest, DIGEST, 71)
    for image in (artifacts.api_image, artifacts.portal_image):
        _text(image, IMAGE, 512)


def _references(references: object) -> None:
    items = _tuple(references)
    if len(items) != len(PURPOSES):
        raise GuardError("Protected Secret references are incomplete or ambiguous.")
    purposes: set[str] = set()
    pairs: set[tuple[str, str]] = set()
    checked: list[SecretReference] = []
    for reference in items:
        if not isinstance(reference, SecretReference):
            raise GuardError("Protected Secret reference has an invalid shape.")
        _text(reference.name, NAME, 63)
        _text(reference.key, KEY, 253)
        _text(reference.purpose, r"publicOrigin|teamDomain|audience|roles|token|ca", 32)
        if reference.purpose not in PURPOSES or reference.purpose in purposes:
            raise GuardError("Protected Secret purposes are incomplete or ambiguous.")
        if (reference.name, reference.key) in pairs:
            raise GuardError("Protected Secret keys cannot alias different purposes.")
        purposes.add(reference.purpose)
        pairs.add((reference.name, reference.key))
        checked.append(reference)
    # Chart sections use a single name each; identity and Kubernetes credentials
    # remain separately owned even when individual key names are customized.
    identity_names = {r.name for r in checked if r.purpose in {"publicOrigin", "teamDomain", "audience", "roles"}}
    kubernetes_names = {r.name for r in checked if r.purpose in {"token", "ca"}}
    if len(identity_names) != 1 or len(kubernetes_names) != 1 or identity_names == kubernetes_names:
        raise GuardError("Protected Secret ownership does not match chart sections.")


def _request(request: object) -> None:
    if not isinstance(request, ReleaseRequest) or request.operation not in ("install", "upgrade"):
        raise GuardError("Release operation or input shape is unsupported.")
    _target(request.target)
    _artifacts(request.artifacts)
    _references(request.references)
    if type(request.expected_revision) is not int or not 0 <= request.expected_revision <= 2 ** 63 - 1:
        raise GuardError("Expected release revision is invalid.")
    if (request.operation == "install") != (request.expected_revision == 0):
        raise GuardError("Release operation and expected revision disagree.")


def _fresh(observed_at: object, now: object) -> None:
    if (not isinstance(observed_at, datetime) or not isinstance(now, datetime)
            or observed_at.utcoffset() is None or now.utcoffset() is None):
        raise GuardError("Observation time is unavailable or ambiguous.")
    age = (now - observed_at).total_seconds()
    if age < 0 or age > 300:
        raise GuardError("Release observation is stale or from the future.")


def _snapshot(request: ReleaseRequest, snapshot: object, now: datetime) -> None:
    if not isinstance(snapshot, Snapshot):
        raise GuardError("Release observation has an invalid shape.")
    _fresh(snapshot.observed_at, now)
    _target(snapshot.target)
    _artifacts(snapshot.artifacts)
    _references(snapshot.references)
    if snapshot.target != request.target:
        raise GuardError("Exact context, cluster, namespace, release, or run identity mismatched.")
    if snapshot.artifacts != request.artifacts or snapshot.references != request.references:
        raise GuardError("Validated artifact or protected-reference identity mismatched.")
    if type(snapshot.release_revision) is not int or snapshot.release_revision != request.expected_revision:
        raise GuardError("Observed release revision does not match the reviewed operation.")
    if request.operation == "install":
        if snapshot.previous_artifacts is not None:
            raise GuardError("Install cannot adopt an existing release or rollback identity.")
    else:
        if snapshot.previous_artifacts is None:
            raise GuardError("Upgrade requires an immutable previous release identity.")
        _artifacts(snapshot.previous_artifacts)
    required_names = {reference.name for reference in request.references}
    secret_items = _tuple(snapshot.secrets)
    if len(secret_items) != len(required_names):
        raise GuardError("Protected Secret metadata is missing or ambiguous.")
    names: set[str] = set()
    for secret in secret_items:
        if not isinstance(secret, SecretMetadata):
            raise GuardError("Protected Secret observation has an invalid shape.")
        _text(secret.name, NAME, 63)
        _text(secret.uid, IDENTIFIER, 128)
        _text(secret.resource_version, IDENTIFIER, 128)
        if (secret.name not in required_names or secret.name in names
                or secret.namespace != request.target.namespace or secret.run_id != request.target.run_id
                or secret.protected is not True):
            raise GuardError("Protected Secret identity, ownership, or protection mismatched.")
        names.add(secret.name)
        key_items = _tuple(secret.keys)
        if not key_items or len(key_items) > 64:
            raise GuardError("Protected Secret key metadata is invalid.")
        keys = tuple(_text(key, KEY, 253) for key in key_items)
        if len(set(keys)) != len(keys):
            raise GuardError("Protected Secret key metadata is ambiguous.")
        if any(reference.key not in keys for reference in request.references if reference.name == secret.name):
            raise GuardError("A required protected Secret key is unavailable.")


def _inspect(adapter: FakeKubernetesAdapter) -> Snapshot:
    try:
        snapshots = _tuple(adapter.inspect())
    except Exception:
        raise GuardError("Target and protected-reference inspection failed; raw diagnostics withheld.") from None
    if len(snapshots) != 1 or not isinstance(snapshots[0], Snapshot):
        raise GuardError("Exactly one target observation is required; missing or ambiguous metadata refused.")
    return snapshots[0]


def _digest(value: object) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _snapshot_digest(snapshot: Snapshot) -> str:
    # A newly collected timestamp may differ; every observation is freshness
    # checked independently. Every target/revision/Secret identity remains bound.
    document = asdict(snapshot)
    del document["observed_at"]
    return _digest(document)


def _confirmation(request: ReleaseRequest, observed_at: datetime, snapshot_digest: str) -> str:
    return "simulate-" + _digest({"request": asdict(request), "observed_at": observed_at.isoformat(),
                                  "snapshot_digest": snapshot_digest})


def build_preflight(request: ReleaseRequest, adapter: FakeKubernetesAdapter,
                    now: datetime | None = None) -> Preflight:
    """Validate supplied metadata only; never read Secret values or mutate state."""
    clock = now if now is not None else datetime.now(timezone.utc)
    _request(request)
    snapshot = _inspect(adapter)
    _snapshot(request, snapshot, clock)
    digest = _snapshot_digest(snapshot)
    return Preflight(request, snapshot.observed_at, digest, _confirmation(request, snapshot.observed_at, digest))


def _plan(value: object) -> Preflight:
    if not isinstance(value, Preflight):
        raise GuardError("Release preflight has an invalid shape.")
    _text(value.snapshot_digest, r"[0-9a-f]{64}", 64)
    _text(value.confirmation, r"simulate-[0-9a-f]{64}", 73)
    return value


def _commands(value: object) -> FakeCommandAdapter:
    if type(value) is not FakeCommandAdapter:
        raise GuardError("A native or arbitrary command implementation is not supported.")
    return value


def simulate_dispatch(plan: Preflight, adapter: FakeKubernetesAdapter, commands: FakeCommandAdapter,
                      confirmation: str, now: datetime | None = None) -> SimulationResult:
    """Recheck exact identity then call one fake boundary; no cleanup or rollback."""
    clock = now if now is not None else datetime.now(timezone.utc)
    plan = _plan(plan)
    commands = _commands(commands)
    if commands.simulation_only is not True:
        raise GuardError("Only an explicit simulated release boundary is supported.")
    _request(plan.request)
    _fresh(plan.observed_at, clock)
    if plan.confirmation != _confirmation(plan.request, plan.observed_at, plan.snapshot_digest) or confirmation != plan.confirmation:
        raise GuardError("Release preflight or exact simulation confirmation was altered.")
    snapshot = _inspect(adapter)
    _snapshot(plan.request, snapshot, clock)
    if _snapshot_digest(snapshot) != plan.snapshot_digest:
        raise GuardError("Target, artifact, release, or protected Secret identity drifted; create a new reviewed preflight.")
    if commands.calls or plan.confirmation in adapter.consumed_confirmations:
        raise GuardError("Simulated dispatch cannot replay a previously used command boundary.")
    adapter.consumed_confirmations.add(plan.confirmation)
    try:
        success = commands.execute(SimulatedOperation(plan.request, snapshot.previous_artifacts))
    except Exception:
        success = False
    if success is not True:
        return SimulationResult(False, "Simulated release failed; state is uncertain and needs review. No recovery mutation dispatched.")
    return SimulationResult(True, "Simulated release passed. No native installation, upgrade, rollback, or data mutation performed.")
