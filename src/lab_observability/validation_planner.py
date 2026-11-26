"""Read-only validation planning and explicitly simulated setup boundaries.

This module deliberately has no subprocess, native filesystem write, disk, VM,
Keychain-value, cluster, credential, listener, or tunnel implementation.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import PurePosixPath
from typing import Callable, Literal, Protocol, cast


APPLICATION_PEAK_MEMORY_MIB = 512  # API 256 + two portal Pods at 128 each.
APPLICATION_PEAK_CPU_MILLIS = 750  # API 250 + two portal Pods at 250 each.
REQUIRED_TOOLS = frozenset({"diskutil", "hdiutil", "security", "limactl", "kind", "docker", "helm"})
ArtifactState = Literal["absent", "created", "uncertain"]


class PlannerError(ValueError):
    """A bounded failure; supplied values and adapter diagnostics are omitted."""


@dataclass(frozen=True)
class TargetRequest:
    run_id: str
    volume_uuid: str
    volume_device: str
    image_path: str
    mount_path: str
    lima_home: str
    backing_path: str
    cache_path: str
    vm_name: str
    keychain_service: str
    keychain_account: str


@dataclass(frozen=True)
class Budget:
    image_gib: int
    application_gib: int
    support_source_gib: int
    support_restore_gib: int
    support_wal_gib: int
    support_staging_gib: int
    support_other_gib: int
    images_gib: int
    runtime_gib: int
    image_overhead_gib: int
    external_overhead_gib: int
    ram_mib: int
    cpus: int
    profile_memory_mib: int
    runtime_memory_mib: int
    profile_cpu_millis: int
    runtime_cpu_millis: int
    host_reserve_mib: int


@dataclass(frozen=True)
class HostEvidence:
    available_memory_mib: int
    available_cpus: int
    memory_pressure: str
    swap_delta_mib: int
    active_profiles: tuple[str, ...]


@dataclass(frozen=True)
class VolumeEvidence:
    mount: str
    uuid: str
    device: str
    filesystem: str
    external: bool
    writable: bool
    free_gib: int


class FilesystemAdapter(Protocol):
    def inspect(self, path: str) -> tuple[str, bool, str]: ...


class DiskAdapter(Protocol):
    def mounted_volumes(self) -> tuple[VolumeEvidence, ...]: ...


class VMAdapter(Protocol):
    def matching_instances(self, name: str) -> int: ...


class KeychainReferenceAdapter(Protocol):
    def matching_references(self, service: str, account: str) -> int: ...


@dataclass
class FakeFilesystemAdapter:
    paths: dict[str, tuple[str, bool, str]]

    def inspect(self, path: str) -> tuple[str, bool, str]:
        if path not in self.paths:
            raise PlannerError("Filesystem observation is incomplete.")
        return self.paths[path]


@dataclass
class FakeDiskAdapter:
    volumes: tuple[VolumeEvidence, ...]

    def mounted_volumes(self) -> tuple[VolumeEvidence, ...]:
        return self.volumes


@dataclass
class FakeVMAdapter:
    matches: int

    def matching_instances(self, name: str) -> int:
        return self.matches


@dataclass
class FakeKeychainReferenceAdapter:
    matches: int

    def matching_references(self, service: str, account: str) -> int:
        # Metadata cardinality only. There is intentionally no value getter.
        return self.matches


@dataclass(frozen=True)
class Artifact:
    kind: str
    identity: str
    run_id: str
    related_paths: tuple[str, ...] = ()


@dataclass(frozen=True)
class SetupStep:
    operation: str
    artifact: Artifact


@dataclass(frozen=True)
class CommandOutcome:
    success: bool
    state: ArtifactState


class SimulatedCommandAdapter(Protocol):
    simulation_only: bool
    calls: list[SetupStep]

    def prepare(self, index: int) -> None: ...
    def execute(self, step: SetupStep) -> CommandOutcome: ...


@dataclass
class FakeCommandAdapter:
    simulation_only: bool = True
    calls: list[SetupStep] = field(default_factory=lambda: list[SetupStep]())
    fail_at: int = -1
    failure_state: str = "uncertain"
    raise_at: int = -1
    before_call: dict[int, Callable[[], None]] = field(default_factory=lambda: dict[int, Callable[[], None]]())

    def prepare(self, index: int) -> None:
        if index in self.before_call:
            self.before_call[index]()

    def execute(self, step: SetupStep) -> CommandOutcome:
        index = len(self.calls)
        self.calls.append(step)
        if index == self.raise_at:
            raise RuntimeError("GENERATED-CANARY: simulated untrusted command output")
        if index == self.fail_at:
            if self.failure_state not in {"absent", "created", "uncertain"}:
                raise PlannerError("Simulated command outcome is invalid.")
            return CommandOutcome(False, cast(ArtifactState, self.failure_state))
        return CommandOutcome(True, "created")


@dataclass
class Observations:
    request: TargetRequest
    budget: Budget
    observed_at: datetime
    host: HostEvidence
    tools: dict[str, str]
    filesystem: FakeFilesystemAdapter
    disk: FakeDiskAdapter
    vm: FakeVMAdapter
    keychain: FakeKeychainReferenceAdapter
    commands: FakeCommandAdapter = field(default_factory=FakeCommandAdapter)
    _journal: tuple[JournalEntry, ...] | None = field(default=None, init=False, repr=False)

    def record_journal(self, journal: tuple[JournalEntry, ...]) -> None:
        self._journal = journal

    def recorded_journal(self) -> tuple[JournalEntry, ...] | None:
        return self._journal


@dataclass(frozen=True)
class ValidationPlan:
    request: TargetRequest
    budget: Budget
    observed_at: str
    tool_versions: tuple[tuple[str, str], ...]
    artifacts: tuple[Artifact, ...]
    steps: tuple[SetupStep, ...]
    confirmation: str
    supporting_peak_gib: int
    image_peak_gib: int
    application_peak_memory_mib: int = APPLICATION_PEAK_MEMORY_MIB
    application_peak_cpu_millis: int = APPLICATION_PEAK_CPU_MILLIS
    cost_usd: int = 0
    evidence_kind: str = "Offline plan from supplied observations; not native admission or provisioning."
    persistence_boundary: str = "Application request is 1 GiB, not an enforced quota; storage enforcement remains unverified."
    runtime_boundary: str = "LIMA_HOME, VM backing, XDG_CACHE_HOME, base-image and download caches must remain inside the image; native backing/cache verification is a CO-02.05 prerequisite."
    prerequisites: tuple[str, ...] = (
        "Fresh native volume, canonical path, resource, memory-pressure and swap-trend verification in CO-02.05.",
        "Pinned reviewed tool/base-image identities and verified image-backed Lima disk/cache configuration.",
        "Exact-environment creation approval and protected Keychain-only passphrase custody; no existing-run adoption.",
        "No cluster, Secret, listener, tunnel, backup, restore, deployment or runtime security claim from this plan.",
    )
    recovery_boundary: str = "Only recorded fake-run artifacts may enter recovery review; changed identity or uncertain ownership blocks real recovery. No cleanup implementation exists."

    def to_dict(self) -> dict[str, object]:
        return cast(dict[str, object], asdict(self))


@dataclass(frozen=True)
class JournalEntry:
    step: SetupStep
    state: ArtifactState


@dataclass(frozen=True)
class RecoveryReview:
    artifact: Artifact
    state: ArtifactState
    instruction: str = "Reobserve exact run ownership and target identity before a separately authorized recovery review."
    requires_review: bool = True


@dataclass(frozen=True)
class SimulationResult:
    success: bool
    journal: tuple[JournalEntry, ...]
    recovery: tuple[RecoveryReview, ...]
    message: str

    def to_dict(self) -> dict[str, object]:
        return cast(dict[str, object], asdict(self))


def _object(value: object, fields: frozenset[str]) -> dict[str, object]:
    if not isinstance(value, dict):
        raise PlannerError("Input object is malformed.")
    raw = cast(dict[object, object], value)
    if frozenset(raw) != fields:
        raise PlannerError("Input fields are missing or unsupported.")
    return cast(dict[str, object], raw)


def _integer(value: object, minimum: int = 0) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise PlannerError("Resource observation must be a bounded integer.")
    if value > 2**53:
        raise PlannerError("Resource observation exceeds numeric bounds.")
    return value


def _string(value: object) -> str:
    if not isinstance(value, str) or not value or len(value) > 255 or any(ord(c) < 32 for c in value):
        raise PlannerError("Input text is malformed.")
    return value


def _boolean(value: object) -> bool:
    if not isinstance(value, bool):
        raise PlannerError("Input boolean is malformed.")
    return value


def _array(value: object) -> list[object]:
    if not isinstance(value, list):
        raise PlannerError("Input collection is malformed.")
    items = cast(list[object], value)
    if len(items) > 1000:
        raise PlannerError("Input collection is malformed.")
    return items


def load_observations(value: object) -> Observations:
    """Parse a closed, reference-only synthetic observation document.

    The parser never includes supplied values or field names in errors. Native
    observations must be collected and reviewed separately in CO-02.05.
    """
    raw = _object(value, frozenset({"request", "budget", "observed_at", "host", "tools", "volumes", "paths", "vm_matches", "keychain_matches"}))
    request_raw = _object(raw["request"], frozenset(TargetRequest.__dataclass_fields__))
    request = TargetRequest(**{key: _string(item) for key, item in request_raw.items()})
    budget_raw = _object(raw["budget"], frozenset(Budget.__dataclass_fields__))
    budget = Budget(**{key: _integer(item) for key, item in budget_raw.items()})
    host_raw = _object(raw["host"], frozenset({"available_memory_mib", "available_cpus", "memory_pressure", "swap_delta_mib", "active_profiles"}))
    swap_delta = host_raw["swap_delta_mib"]
    if isinstance(swap_delta, bool) or not isinstance(swap_delta, int):
        raise PlannerError("Swap trend is malformed.")
    host = HostEvidence(_integer(host_raw["available_memory_mib"]), _integer(host_raw["available_cpus"]), _string(host_raw["memory_pressure"]), swap_delta,
                        tuple(_string(item) for item in _array(host_raw["active_profiles"])))
    tools_raw = _object(raw["tools"], REQUIRED_TOOLS)
    tools = {key: _string(item) for key, item in tools_raw.items()}
    volumes: list[VolumeEvidence] = []
    for item in _array(raw["volumes"]):
        volume = _object(item, frozenset(VolumeEvidence.__dataclass_fields__))
        volumes.append(VolumeEvidence(_string(volume["mount"]), _string(volume["uuid"]), _string(volume["device"]), _string(volume["filesystem"]),
                                      _boolean(volume["external"]), _boolean(volume["writable"]), _integer(volume["free_gib"])))
    paths: dict[str, tuple[str, bool, str]] = {}
    for item in _array(raw["paths"]):
        path = _object(item, frozenset({"path", "canonical", "exists", "kind"}))
        identity = _string(path["path"])
        if identity in paths:
            raise PlannerError("Filesystem observations are ambiguous.")
        paths[identity] = (_string(path["canonical"]), _boolean(path["exists"]), _string(path["kind"]))
    try:
        observed_at = datetime.fromisoformat(_string(raw["observed_at"]))
    except ValueError as error:
        raise PlannerError("Observation timestamp is malformed.") from error
    if observed_at.tzinfo is None:
        raise PlannerError("Observation timestamp must include its timezone.")
    return Observations(request, budget, observed_at, host, tools, FakeFilesystemAdapter(paths), FakeDiskAdapter(tuple(volumes)),
                        FakeVMAdapter(_integer(raw["vm_matches"])), FakeKeychainReferenceAdapter(_integer(raw["keychain_matches"])))


def _derived(request: TargetRequest) -> TargetRequest:
    if not re.fullmatch(r"run-[a-z0-9][a-z0-9-]{0,30}", request.run_id):
        raise PlannerError("Run identity is invalid.")
    name = f"workspace-monitor-validation-{request.run_id}"
    mount = f"/Volumes/{name}"
    return TargetRequest(request.run_id, request.volume_uuid, request.volume_device,
                         f"/Volumes/T7/{name}.sparsebundle", mount, f"{mount}/lima", f"{mount}/storage", f"{mount}/cache",
                         name, name, request.run_id)


def _validate_disk(request: TargetRequest, disk: DiskAdapter, budget: Budget) -> None:
    root = PurePosixPath("/Volumes/T7")
    projected_mount = PurePosixPath(request.mount_path)
    volumes = disk.mounted_volumes()
    if sum(volume.uuid == request.volume_uuid or volume.device == request.volume_device for volume in volumes) != 1:
        raise PlannerError("T7 volume UUID or device observations are missing or ambiguous.")
    for volume in volumes:
        _integer(volume.free_gib)
        _boolean(volume.external)
        _boolean(volume.writable)
        if ".." in PurePosixPath(volume.mount).parts or str(PurePosixPath(volume.mount)) != volume.mount:
            raise PlannerError("Mounted-volume path observation is not canonical.")
    if any(PurePosixPath(volume.mount) == projected_mount or projected_mount in PurePosixPath(volume.mount).parents for volume in volumes):
        raise PlannerError("Projected image mount collides with an existing mounted volume.")
    related = tuple(volume for volume in volumes
                    if PurePosixPath(volume.mount) == root or root in PurePosixPath(volume.mount).parents)
    if len(related) != 1:
        raise PlannerError("T7 mount is missing or ambiguous.")
    volume = related[0]
    if (volume.mount != str(root) or volume.uuid != request.volume_uuid or volume.device != request.volume_device
            or volume.filesystem != "exFAT" or not volume.external or not volume.writable):
        raise PlannerError("T7 volume identity or protection metadata does not match.")
    if volume.free_gib < budget.image_gib + budget.external_overhead_gib:
        raise PlannerError("T7 free space is insufficient for the image ceiling and external overhead.")


def _validate_paths(request: TargetRequest, filesystem: FilesystemAdapter) -> None:
    for parent in ("/", "/Volumes", "/Volumes/T7"):
        canonical, exists, kind = filesystem.inspect(parent)
        if canonical != parent or not exists or kind != "directory":
            raise PlannerError("Existing target ancestor is unresolved, replaced, or a symlink.")
    for path in (request.image_path, request.mount_path, request.lima_home, request.backing_path, request.cache_path):
        canonical, exists, kind = filesystem.inspect(path)
        if canonical != path or str(PurePosixPath(path)) != path or ".." in PurePosixPath(path).parts:
            raise PlannerError("Target path is not canonical or escapes its dedicated run.")
        if exists or kind != "absent":
            raise PlannerError("Target path collides with an existing or unclassified artifact.")


def _snapshot_identity(observations: Observations) -> str:
    document = {
        "request": asdict(observations.request), "budget": asdict(observations.budget), "host": asdict(observations.host),
        "observed_at": observations.observed_at.isoformat(), "volumes": [asdict(item) for item in observations.disk.mounted_volumes()],
        "paths": observations.filesystem.paths, "tools": observations.tools,
        "vm_matches": observations.vm.matching_instances(observations.request.vm_name),
        "keychain_matches": observations.keychain.matching_references(observations.request.keychain_service, observations.request.keychain_account),
    }
    return hashlib.sha256(json.dumps(document, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def build_plan(observations: Observations, now: datetime | None = None) -> ValidationPlan:
    """Validate supplied evidence without calling any setup or cleanup adapter."""
    clock = datetime.now(timezone.utc) if now is None else now
    if clock.tzinfo is None or not 0 <= (clock - observations.observed_at).total_seconds() <= 300:
        raise PlannerError("Fresh observations from the last five minutes are required.")
    request, budget, host = observations.request, observations.budget, observations.host
    _integer(host.available_memory_mib, 1)
    _integer(host.available_cpus, 1)
    if isinstance(cast(object, host.swap_delta_mib), bool) or not isinstance(cast(object, host.swap_delta_mib), int):
        raise PlannerError("Swap trend is malformed.")
    if request != _derived(request):
        raise PlannerError("Targets must match the exact derived run inventory.")
    if not re.fullmatch(r"[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}", request.volume_uuid) or not re.fullmatch(r"disk[0-9]+s[0-9]+", request.volume_device):
        raise PlannerError("Stable T7 volume identity is required.")
    if frozenset(observations.tools) != REQUIRED_TOOLS or any(not re.fullmatch(r"(?:synthetic-test-only|v?[0-9]{1,4}(?:\.[0-9A-Za-z-]{1,20}){1,3})", version) for version in observations.tools.values()):
        raise PlannerError("Required tool version evidence is missing.")
    for key, value in asdict(budget).items():
        minimum = 0 if key.startswith("support_") else 1
        _integer(value, minimum)
    supporting = sum((budget.support_source_gib, budget.support_restore_gib, budget.support_wal_gib, budget.support_staging_gib, budget.support_other_gib))
    peak = budget.application_gib + supporting + budget.images_gib + budget.runtime_gib + budget.image_overhead_gib
    if budget.application_gib != 1 or supporting > 20 or budget.image_gib > 200 or peak > budget.image_gib:
        raise PlannerError("Application, supporting peak, or image storage budget is unsafe.")
    if (budget.ram_mib > 6144 or budget.cpus > 4
            or APPLICATION_PEAK_MEMORY_MIB + budget.profile_memory_mib + budget.runtime_memory_mib > budget.ram_mib
            or APPLICATION_PEAK_CPU_MILLIS + budget.profile_cpu_millis + budget.runtime_cpu_millis > budget.cpus * 1000):
        raise PlannerError("Application surge, profile, and runtime peak exceed VM resource ceilings.")
    if (budget.host_reserve_mib < 1024 or host.memory_pressure != "normal" or host.swap_delta_mib > 0 or host.active_profiles
            or host.available_memory_mib < budget.ram_mib + budget.host_reserve_mib
            or host.available_cpus < budget.cpus):
        raise PlannerError("Current host resources, memory pressure, swap trend, or active profile prevent admission planning.")
    _validate_disk(request, observations.disk, budget)
    _validate_paths(request, observations.filesystem)
    if _integer(observations.vm.matching_instances(request.vm_name)) != 0 or _integer(observations.keychain.matching_references(request.keychain_service, request.keychain_account)) != 0:
        raise PlannerError("VM or protected Keychain reference collides with existing material.")
    artifacts = (
        Artifact("keychain-reference", f"{request.keychain_service}/{request.keychain_account}", request.run_id),
        Artifact("encrypted-image", request.image_path, request.run_id),
        Artifact("image-mount", request.mount_path, request.run_id),
        Artifact("runtime-layout", request.lima_home, request.run_id, (request.backing_path, request.cache_path)),
        Artifact("lima-instance", request.vm_name, request.run_id),
    )
    operations = ("reserve-protected-keychain-reference", "create-encrypted-apfs-image", "attach-exact-image", "prepare-image-backed-runtime", "define-bounded-lima-instance")
    steps = tuple(SetupStep(operation, artifact) for operation, artifact in zip(operations, artifacts, strict=True))
    return ValidationPlan(request, budget, observations.observed_at.isoformat(), tuple(sorted(observations.tools.items())), artifacts, steps,
                          "simulate-" + _snapshot_identity(observations), supporting, peak)


def _recovery_inventory(plan: ValidationPlan, journal: tuple[JournalEntry, ...]) -> tuple[RecoveryReview, ...]:
    if len(journal) > len(plan.steps):
        raise PlannerError("Recovery journal exceeds the exact run inventory.")
    for index, entry in enumerate(journal):
        if entry.step != plan.steps[index] or entry.step.artifact.run_id != plan.request.run_id or entry.state not in {"absent", "created", "uncertain"}:
            raise PlannerError("Recovery ownership or journal is invalid.")
    return tuple(RecoveryReview(item.step.artifact, item.state) for item in reversed(journal) if item.state != "absent")


def review_recovery(plan: ValidationPlan, observations: Observations, journal: tuple[JournalEntry, ...], now: datetime | None = None) -> tuple[RecoveryReview, ...]:
    """Review a fake journal only; never authorize or execute cleanup.

    A possible artifact remains inventoried when evidence changes, but recovery
    review refuses that changed environment until exact ownership is reobserved.
    """
    if build_plan(observations, now) != plan:
        raise PlannerError("Recovery review requires the exact original environment identity.")
    if observations.recorded_journal() != journal or tuple(observations.commands.calls) != tuple(item.step for item in journal):
        raise PlannerError("Recovery review requires this simulation's recorded journal.")
    return _recovery_inventory(plan, journal)


def simulate_setup(plan: ValidationPlan, observations: Observations, confirmation: str, now: datetime | None = None) -> SimulationResult:
    """Exercise guarded fake command boundaries. No real setup implementation exists."""
    command: SimulatedCommandAdapter = observations.commands
    if not command.simulation_only or command.calls:
        raise PlannerError("Only a fresh explicitly simulated command adapter is permitted.")
    if confirmation != plan.confirmation or build_plan(observations, now) != plan:
        raise PlannerError("Exact plan and fresh observation confirmation is required.")
    journal: list[JournalEntry] = []
    for index, step in enumerate(plan.steps):
        try:
            command.prepare(index)
            if not command.simulation_only:
                raise PlannerError("Simulation boundary changed before a simulated step.")
            if build_plan(observations, now) != plan:
                raise PlannerError("Environment observations changed before a simulated step.")
        except Exception:
            entries = tuple(journal)
            observations.record_journal(entries)
            return SimulationResult(False, entries, _recovery_inventory(plan, entries), "Simulation stopped before the next operation; reobserve identity before recovery review.")
        try:
            outcome = command.execute(step)
            if type(outcome.success) is not bool or outcome.state not in {"absent", "created", "uncertain"} or (outcome.success and outcome.state != "created"):
                raise PlannerError("Simulated command evidence is malformed.")
        except Exception:
            outcome = CommandOutcome(False, "uncertain")
        journal.append(JournalEntry(step, outcome.state))
        if not outcome.success:
            entries = tuple(journal)
            observations.record_journal(entries)
            return SimulationResult(False, entries, _recovery_inventory(plan, entries), "Simulated setup failed; possible artifacts require exact-run recovery review. No cleanup executed.")
    entries = tuple(journal)
    observations.record_journal(entries)
    return SimulationResult(True, entries, _recovery_inventory(plan, entries), "Simulation completed; no native provisioning, encryption, quota, or teardown was performed.")
