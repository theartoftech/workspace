# Guarded validation planning — WM-14 / CO-02.01

Delivery boundary: source, offline supplied-observation planning, and fake setup adapters. There is no native setup, cleanup, credential-value access, environment collector, or provisioning CLI. Actual encrypted-image/Lima creation and current native admission remain CO-02.05. A kind cluster, Calico and local-path provisioner remain separate CO-02.02 work.

The accepted constraints come from [the work plan](cloud-operations-work-plan.md), [decisions](cloud-operations-decisions.md) S9-D003/004/020/021/025/031/034/049–054 and CO-D104/106, and [the threat model](cloud-operations-threat-model.md). The dated [capacity review](lab-capacity-product-and-jira-review.md) does not authorize current resource admission. Compose remains the independent primary lab deployment.

## Measurable source acceptance

- Planning dispatches zero setup or cleanup operations. Every incorrect volume, target, path, collision, resource or tool observation fails before the fake command boundary.
- A valid supplied observation document generates the exact run inventory, explicit budgets, and a digest binding confirmation to that request and observation snapshot.
- Every fake setup boundary revalidates identity and freshness. Wrong confirmation, altered plans, replay, changed identity and unsafe evidence prevent the next operation.
- Every failed fake operation retains a bounded created/absent/uncertain outcome. Recovery is a review inventory only, ordered backwards through this run's recorded operations; foreign or fabricated journals and changed identities are refused. No automatic cleanup is implemented.
- Application limits include the API and the portal's temporary rollout surge. Aggregate source, restore, WAL and staging peaks are accounted together. Invalid integer types, over-limit values and insufficient host headroom fail explicitly.
- CLI input rejects duplicate/unknown fields, fractional/nonfinite/oversized numbers, symlinks, nonregular files, oversized documents and malformed JSON without echoing supplied values. The CLI has no apply mode.

## Read-only planner

```sh
python3 scripts/plan-validation-environment.py --input /absolute/path/to/reviewed-observation-metadata.json
python3 -m unittest discover -s tests -p test_validation_planner.py
```

The CLI reads one regular JSON file, with a 100,000-byte limit. It does not call native environment tools. It validates **supplied observations**, which can describe an intended environment but cannot prove native volume identity, available resources, installed tools, encryption, backing paths, quotas, provisioning, or teardown. The output states that distinction. There is no current native admission claim.

The [synthetic example](../tests/fixtures/validation-environment-example.json) has invented volume/device identities, fake tool versions and a fixed test timestamp. It works only with the injected unit-test clock; a normal CLI invocation refuses the stale timestamp. Do not restamp this fixture and treat it as native evidence. CO-02.05 must collect and independently verify actual observations, including tool versions, mount/UUID/device metadata, canonical ancestors, existing VM/Keychain metadata cardinality, free space, and current memory pressure and swap trend. Unknown or inaccessible evidence blocks admission.

Observation age must be between zero and five minutes; future timestamps fail. Host pressure must be normal, swap growth nonpositive, and no validation profile already active. These are necessary planning checks; platform measurements and sustained/peak behavior remain unverified. Before real provisioning, repeat measurements after freeing resources and observe representative CPU/IO contention and memory/swap trends. Resource ceilings are not requests to consume all available capacity.

## Future CO-02.05 artifact inventory

For `run-<suffix>`, every identity is derived, rather than accepting arbitrary sibling paths:

| Artifact | Exact intended identity or location | Ownership and custody |
| --- | --- | --- |
| Existing external drive | `/Volumes/T7`, exact reviewed UUID and device, writable external exFAT | Existing user drive; never format, repartition, encrypt or broadly clean it |
| Dedicated encrypted APFS image | `/Volumes/T7/workspace-monitor-validation-run-<suffix>.sparsebundle` | New exact run only; grow on demand within the fixed image ceiling |
| Projected image mount | `/Volumes/workspace-monitor-validation-run-<suffix>` | Must be absent before setup; mounted-volume and filesystem observations must agree |
| Lima home | `<image-mount>/lima` | Set `LIMA_HOME` explicitly; instance disks and state remain inside this image |
| Validation storage backing | `<image-mount>/storage` | Future application/supporting backing data only; verify actual VM/cluster mappings before later installation |
| Runtime/download cache | `<image-mount>/cache` | Set `XDG_CACHE_HOME` explicitly; verify Lima base-image, download and runtime caches actually resolve here or under `LIMA_HOME` |
| Lima instance | `workspace-monitor-validation-run-<suffix>` | New exact run, at most 6 GiB RAM/four CPUs |
| Protected Keychain reference | Service `workspace-monitor-validation-run-<suffix>`, account `run-<suffix>` | Reference metadata only in plans/tests; passphrase custody only in macOS Keychain during future authorized creation |

Every existing ancestor is checked for canonical identity. Missing observations, symlink ancestors, `..` aliases, prefix traps, sibling targets, existing target files, duplicated selected UUID/device identity, ambiguous mounts, occupied projected mounts, and VM/Keychain collisions are rejected. A matching pathname alone does not establish existing-run ownership. The current tool plans fresh runs; it does not resume or adopt existing artifacts.

`LIMA_HOME` alone is not proof that all heavyweight state is image-backed. CO-02.05 must inspect the exact pinned Lima configuration and observed base-image/cache/disk backing paths. Reject defaults that place heavyweight state on the internal drive or outside the validated image. The projected storage and cache paths in a plan are intended locations, not verified runtime mappings.

## Fixed per-run resource plan

The example deliberately totals the entire supporting budget, to exercise concurrent accounting:

| Item | Example peak or ceiling | Admission boundary |
| --- | --- | --- |
| Generated source data | 4 GiB | Added concurrently with restore, WAL, staging and other supporting data |
| Isolated restore target | 4 GiB | No real-data copy or actual restore authorized |
| WAL peak | 4 GiB | Included before allocation; not hidden in a request |
| Backup staging peak | 4 GiB | No backup creation authorized |
| Other supporting data | 4 GiB | Independent release ownership; all supporting items total at most 20 GiB |
| Application persistence | Exactly 1 GiB request | Separate incident/authentication/planned-notification SQLite paths; request is not enforced quota |
| Images / VM-runtime storage / image overhead | 40 / 10 / 2 GiB in the example | Positive explicit budgets; add to all application/supporting data |
| Total modeled image peak | 73 GiB | Must fit the chosen fixed image maximum, never above 200 GiB |
| External image overhead/reserve | 2 GiB in the example | Free external space must cover the entire image ceiling plus this overhead, not just current sparse allocation |
| Application rollout limits | 512 MiB / 750 millicores | API 256 MiB/250m plus two portal Pods at 128 MiB/250m each; API init is sequential, and memory-backed temporary volumes are already charged within container limits |
| Supporting active-profile limits | 2,048 MiB / 1,250m in the example | One minimal sequential profile; no full-stack duplication |
| VM OS/control-plane/runtime allowance | 2,048 MiB / 500m in the example | Explicit allowance in addition to application and supporting profile |
| VM allocation | 6,144 MiB / four CPUs in the example | Sum all modeled limits; never automatically increase these ceilings |
| Host memory reserve | At least 1,024 MiB | Host available memory must cover the requested VM plus reserve; available CPUs must cover the VM |

These are proposed planning allocations, not measured usage or quota enforcement. Tests bind the application peak and 1 GiB persistence request to the chart schema's fixed resources and rollout limits. CO-02.05 must recheck actual runtime overhead and concurrent peaks against this plan. Later supporting storage work must prove aggregate budget enforcement, pressure behavior, retained PVC/PV behavior and fixed capacity; no PVC request is claimed as a quota. Routine uninstall must preserve PVCs; the future storage class must have Retain behavior. Pressure or exhaustion stops the run without growth or deletion of retained data.

## Fake setup and bounded recovery

The library represents five future setup boundaries: protected Keychain-reference reservation, encrypted-image creation, exact image attachment, image-backed runtime layout, and bounded Lima definition. Their only supplied implementation is a fake command adapter. It records logical operation/artifact identities and safe outcome classes; it never constructs a passphrase, native command line, disk image, VM, cluster, listener or tunnel.

The frozen plan is recomputed before fake dispatch, and every subsequent operation checks the same observation digest and freshness. Confirmation begins `simulate-` and confers no real-environment authorization. Interrupted, failed, malformed, or unexpected fake outcomes remain explicit. A failure after possible creation inventories the attempted artifact as uncertain. Adapter diagnostics are discarded rather than retained.

The recovery inventory includes only this run's recorded created/uncertain artifacts. It is a list for inspection, not an executable teardown plan. Recovery review verifies the original identity and actual recorded fake journal, and refuses drift, fabricated journals and unrelated/retained identities. CO-02.05 must obtain new exact-environment approval and prove native ownership/current state before any real recovery action. Never delete sibling documents, change co-tenant services, erase retained data, or expand targets to force success.

## CO-02.05 prerequisites and remaining evidence

The future creation review must provide exact tool versions/checksums, current native disk/mount/path/resource evidence, a pinned Lima configuration with verified image-backed caches, no existing target collisions, protected Keychain custody and unambiguous reference lookup, and a current exact-run creation/recovery/disposal plan. Costs remain $0; paid tools, purchases, cloud accounts/resources and artifact publication remain outside this plan.

Future native passphrase generation and use must avoid arguments, files, logs, history and retained diagnostics. There is no second passphrase, export, escrow, backup or recovery file. Lost Keychain/image material abandons only the disposable run. Real lab, Cloudflare, PostgreSQL, human and cloud credentials remain excluded.

Before claiming provisioning complete, verify actual image-only encryption, mount identity, every heavyweight backing/cache path, observed VM resources, and sibling-document preservation. Before claiming final teardown, independently verify removal of only the confirmed run's artifacts. Actual cluster/Calico installation, runtime security enforcement, Secret creation, synthetic journeys, listeners/tunnels, backups/restores and live deployment remain separately governed. None were performed by this source delivery.
