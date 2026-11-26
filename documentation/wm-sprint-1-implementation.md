# WM Sprint 1 — source and offline verification

Implementation started November 25, 2026. This record supplements the accepted work plan; it does not replace historical planning or grant operational authority.

## Scope verified before implementation

Live Jira board 2 confirmed sprint 78 active, November 25–December 9, 2026. WM-13, WM-19, WM-14 and their 12 existing subtasks were To Do. Dependency order is WM-13 → WM-19 → WM-14. Jira descriptions, acceptance criteria, subtasks and Blocks links were read. Earlier local future/unstarted sprint records are historical. No Jira state was changed.

Source baseline: `main`, HEAD and local `origin/main` at `189a921c22849af96b44cf4cc1f9df4f5a51fd49`. Pre-existing documentation modifications, deletions and untracked planning/evidence/diagrams are preserved. No branch, commit or push is authorized.

## Measurable gates defined before implementation

| Story / existing subtasks | Success | Failure cases |
| --- | --- | --- |
| WM-13 / WM-52–55 | Read-only dispatch records zero mutating command/SSH calls; failures return nonzero; deploy archives preserve eligible dirty/untracked bytes and content-derived provenance; existing independent services, SQLite paths and compatible rollback remain intact | Missing/malformed/nonzero command and readiness evidence; remote source synchronization from a read-only action; generated secret, environment and persistent-data canaries in candidate archives |
| WM-19 / WM-68–71 | Offline schema validation, strict lint, deterministic rendering and manifest policy pass for application-only resources; immutable images; one API/Recreate and portal/0-unavailable/1-surge; retained 1 GiB application claim; protected Secret references; private Services; journeys disabled | Mutable/missing digests, credential-value injection, missing provider configuration, unsafe update/replica values, public exposure, enabled journeys or supporting-release ownership |
| WM-14 / WM-56–59 | Read-only planning and fake setup adapters validate exact volume/path/run ownership and resources before writes; partial failures yield bounded exact-run recovery; future CO-02.05 artifact/prerequisite plan is reviewable | Missing tools, wrong/missing/ambiguous T7, collisions, symlink escape, stale evidence, insufficient disk/RAM/CPU, concurrent storage peaks over 200/20 GiB, VM over 6 GiB/four CPUs, wrong confirmation or identity drift |

Each story uses failing tests before fixes, then representative and adversarial retesting. Full Python/application/server checks, lint, typecheck and builds remain required; server statements, branches, functions and lines must each meet 90%. Missing tools or unreadable dependencies are blocked checks, never passes.

## Evidence boundaries

Only local source, test and documentation delivery is authorized. Command/SSH/disk/VM/Keychain tests use generated fixtures and fake boundaries. No deployment, provisioning, credential creation, image/VM/cluster creation, live service mutation, real-data copy, backup/restore, listener/tunnel, Cloudflare change, publication or destructive cleanup is part of this sprint. Rendering does not establish installation, live readiness, storage quota enforcement, runtime security or human acceptance.

Fresh capacity admission and exact-environment authorization remain prerequisites to CO-02.05. Existing PostgreSQL Pods/PVCs, co-tenants and unrelated T7 documents remain outside this tooling's ownership.

## Fresh baseline

The reconstructed original Python baseline passed 73 tests. The unchanged application baseline passed 187 application tests and 132 server tests. Server coverage: statements 98.75%, branches 90.90%, functions 96.84%, lines 98.75%. Lint, typecheck, browser build and server build passed.

Cloud-evicted workspace dependencies required an isolated temporary source mirror and locked dependency installation. Seventy application/configuration files were compared byte-for-byte with the workspace, with zero mismatches. The existing HTTP integration test used a temporary loopback port and closed its server in `finally`; it did not provision a validation runtime or alter a lab service. Original Python source was reconstructed from HEAD in a separate temporary tree. See the [sanitized baseline record](evidence/wm-sprint1-baseline-2026-11-25.json) for commands, provenance and resolved test-environment limitations.

## Deployment and chart gates

WM-13 added generated command/SSH boundaries, dirty/untracked archive-byte checks, secret/persistent-data exclusions, and persistence/provenance regression checks. Remote read-only actions inspect the existing release without uploading source or changing permissions. Port preflight verifies the exact loopback listener and portal mapping; readiness validates pinned service response contracts with a typed, packaged Python helper. Malformed, ambiguous and unavailable evidence fails explicitly. The final focused lab gate passed 45 tests; the combined Python gate after WM-19 passed 101 tests. See [WM-13 evidence](evidence/wm-sprint1-wm13-local-2026-11-25.json).

WM-19 added the independent [application chart](../deploy/helm/workspace-monitor/README.md), recursively closed values schema and synthetic render overlay. It owns eight application resources and no supporting release. Thirteen offline tests passed, including 32 unsafe-value cases, additional credential-canary cases, initialization through a fake filesystem, and guarded command failures. Strict lint, deterministic rendering, local packaging and source/package render equality passed. Use [the guarded Helm entry point](../scripts/check_application_helm.py), which withholds failed Helm output and returns a nonzero status; raw Helm schema errors can quote rejected input. Exact source, package and render hashes are in [WM-19 evidence](evidence/wm-sprint1-wm19-local-2026-11-25.json). Nothing was published or installed.

The final application rerun after the package/lockfile update passed 187 application tests, 132 server tests, lint, typecheck and both builds. Coverage was statements 98.75%, branches 90.89%, functions 96.84%, lines 98.75%. Coverage uses the unchanged repository configuration, including its pre-existing `main.ts` and `source.ts` exclusions; no gate or exclusion was changed. Seventy application/configuration/package files matched the tested temporary mirror exactly. See [final application evidence](evidence/wm-sprint1-final-application-2026-11-25.json).

## Validation planner and final verification

WM-14 added a typed [read-only planner and fake setup adapters](../src/lab_observability/validation_planner.py), a bounded JSON-only [CLI](../scripts/plan-validation-environment.py), generated fixtures, and the [future CO-02.05 provisioning plan](validation-provisioning-plan.md). Sixteen focused tests passed. Exact volume/run/path identity, aliases, collisions, ancestor escapes, resource ceilings, concurrent storage peaks, fresh observations, confirmation, partial outcomes and recovery journals are covered. The generated plan includes the complete budget, observation time, safe tool identities, owned artifact inventory and prerequisites. There is no native collector, mutation adapter, apply route or cleanup implementation.

Representative execution produced a complete plan from generated synthetic observations, refused stale observations and unsupported credential input without value disclosure, and dispatched zero setup calls during planning. A simulated failure at the third boundary retained exactly three journal/recovery entries, with no cleanup. These are simulations, not native admission or operational recovery. See [WM-14 evidence](evidence/wm-sprint1-wm14-local-2026-11-25.json).

Final combined verification passed **117 Python tests**, including the 13 Helm tests and 16 planner tests, in 74.080 seconds. Strict Pyright reported zero errors/warnings across the new Python tooling/tests. Bash syntax and Git diff whitespace checks passed. Independent source review found no remaining actionable findings after the demonstrated failures were fixed. Exact final source identities and verification are in the [combined record](evidence/wm-sprint1-final-2026-11-25.json).

The Python/Helm run used the actual worktree with `HELM=/private/tmp/wm-sprint1-tools/darwin-arm64/helm` and `WM_TEST_NODE_MODULES=/private/tmp/wm-sprint1-verification/node_modules`. The final application checks used the byte-matched temporary copy and locked dependencies. Workspace cloud-evicted dependencies were not replaced. Helm 4.3.2 and Pyright 1.1.408 were temporary test tools; no cluster access or installation was used by the Helm gates.

## Review readiness and limits

The three authorized source/tooling increments are ready for human review. Existing planning/history/diagrams and untracked user work are preserved. Branch remains `main`; HEAD and local `origin/main` remain `189a921c22849af96b44cf4cc1f9df4f5a51fd49`. No branch, commit, push or Jira state change was made.

No deployment or validation environment was provisioned. Current native admission, real image/VM/Keychain custody, image-backed runtime/cache paths, quotas/Retain behavior, installed identity/network enforcement, runtime persistence and recovery, and human acceptance remain unverified. Synthetic overlay images are placeholders, not published application artifacts. Future exact-environment authority and the accepted separate stories remain required. PostgreSQL Pods/PVCs, co-tenants, unrelated T7 documents and Cloudflare were not changed.
