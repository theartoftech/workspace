# Workspace Monitor Jira index

Published and verified on 2026-11-25 under CO-D110. [Open Workspace Monitor backlog](https://cpqstudio.atlassian.net/jira/software/projects/WM/boards/2/backlog).

Inventory: **9 Epics, 35 Stories, 3 product-refinement Tasks and 81 Subtasks** (128 total), with **37 Blocks links**. At publication all items were To Do/unassigned without estimates, due dates or sprint assignments. CO-D111 subsequently assigned exactly WM-13, WM-19 and WM-14 to **WM Sprint 1 — Deployment foundation** (78), still future/unstarted with no dates. No other WM items have explicit sprint assignments. See the [first-sprint verification receipt](workspace-monitor-first-sprint-2026-11-25.json).

All 35 source Stories are included. CO-01.01/02 preserve historical acceptance as labeled reference records with current-verification tasks; no new Done claim was made. PA-T01/02/03 refine approved product direction rather than authorizing implementation. Deferred future work stays under CO-08.03.

## Evidence and source identity

- [Frozen source snapshot](workspace-monitor-source-snapshot-2026-11-25.md); original relative links are resolved against the parent documentation directory.
- [Import manifest](workspace-monitor-import-2026-11-25.json), [verified mapping and summary](workspace-monitor-import-receipt-2026-11-25.json), and [per-item journal](workspace-monitor-import-receipt-2026-11-25.jsonl).
- [Task breakdown](workspace-monitor-task-breakdown.md); [current work plan](../cloud-operations-work-plan.md).
- Imported source SHA-256: `a8a718f9d50acf2b3b25cd3ce9884e161f6e24f307a9505c5ebd0ce33fdfd99d`. This identifies the frozen pre-publication source; the current plan subsequently records completed publication.
- Verification: exact descriptions on native read-back; parent/type/labels; all 128 unique source IDs through three final JQL pages; 37 dependency directions; zero scheduling/status/assignment exceptions.

## First planned sprint scope

Configured under CO-D111. Recommended execution order follows the table and the verified Blocks chain. All three Stories remain To Do/unassigned; their 12 child tasks retain their parent hierarchy. Dates and estimates remain unset.

| Story | Jira | Scope |
| --- | --- | --- |
| CO-01.04 | [WM-13](https://cpqstudio.atlassian.net/browse/WM-13) | Automate Compose coexistence regression checks |
| CO-03.01 | [WM-19](https://cpqstudio.atlassian.net/browse/WM-19) | Build the application Helm chart and local overlay |
| CO-02.01 | [WM-14](https://cpqstudio.atlassian.net/browse/WM-14) | Build guarded T7/Lima planning and setup tooling |

## Epic inventory

| Source ID | Jira | Parent | Summary |
| --- | --- | --- | --- |
| CO-E01 | [WM-1](https://cpqstudio.atlassian.net/browse/WM-1) | — | Preserve safe, supportable lab operation |
| CO-E02 | [WM-2](https://cpqstudio.atlassian.net/browse/WM-2) | — | Build the disposable local validation environment |
| CO-E03 | [WM-3](https://cpqstudio.atlassian.net/browse/WM-3) | — | Package application and supporting releases reproducibly |
| CO-E04 | [WM-4](https://cpqstudio.atlassian.net/browse/WM-4) | — | Enforce identity, workload, and network boundaries |
| CO-E05 | [WM-5](https://cpqstudio.atlassian.net/browse/WM-5) | — | Establish validation-only CI |
| CO-E06 | [WM-6](https://cpqstudio.atlassian.net/browse/WM-6) | — | Prove backup and recovery |
| CO-E07 | [WM-7](https://cpqstudio.atlassian.net/browse/WM-7) | — | Prove upgrades, rollback, and disaster-recovery procedures |
| CO-E08 | [WM-8](https://cpqstudio.atlassian.net/browse/WM-8) | — | Certify the local path and prepare future cloud work |
| CO-E09 | [WM-9](https://cpqstudio.atlassian.net/browse/WM-9) | — | Provide configurable email notifications |

## Story inventory

| Source ID | Jira | Parent | Summary |
| --- | --- | --- | --- |
| CO-01.01 | [WM-10](https://cpqstudio.atlassian.net/browse/WM-10) | WM-1 | Maintain safe Kubernetes inventory-token renewal |
| CO-01.02 | [WM-11](https://cpqstudio.atlassian.net/browse/WM-11) | WM-1 | Monitor CPQ API/worker and RabbitMQ workload architecture |
| CO-01.03 | [WM-12](https://cpqstudio.atlassian.net/browse/WM-12) | WM-1 | Verify and remediate Demo PostgreSQL network exposure |
| CO-01.04 | [WM-13](https://cpqstudio.atlassian.net/browse/WM-13) | WM-1 | Automate Compose coexistence regression checks |
| CO-02.01 | [WM-14](https://cpqstudio.atlassian.net/browse/WM-14) | WM-2 | Build guarded T7/Lima planning and setup tooling |
| CO-02.02 | [WM-15](https://cpqstudio.atlassian.net/browse/WM-15) | WM-2 | Provision single-node `kind`, pinned Calico, and local storage |
| CO-02.03 | [WM-16](https://cpqstudio.atlassian.net/browse/WM-16) | WM-2 | Provide sequential simulation, identity, and read-only integration profiles |
| CO-02.04 | [WM-17](https://cpqstudio.atlassian.net/browse/WM-17) | WM-2 | Implement exact-run cleanup and final environment teardown |
| CO-02.05 | [WM-18](https://cpqstudio.atlassian.net/browse/WM-18) | WM-2 | Provision and verify the encrypted T7 image and Lima runtime |
| CO-03.01 | [WM-19](https://cpqstudio.atlassian.net/browse/WM-19) | WM-3 | Build the application Helm chart and local overlay |
| CO-03.02 | [WM-20](https://cpqstudio.atlassian.net/browse/WM-20) | WM-3 | Coordinate independent observability, Gatus, and exporter releases |
| CO-03.03 | [WM-21](https://cpqstudio.atlassian.net/browse/WM-21) | WM-3 | Define persistence contracts for every enabled release |
| CO-03.04 | [WM-22](https://cpqstudio.atlassian.net/browse/WM-22) | WM-3 | Guard install/upgrade targets and Secret references |
| CO-04.01 | [WM-23](https://cpqstudio.atlassian.net/browse/WM-23) | WM-4 | Implement namespace and dedicated service-account/RBAC contracts |
| CO-04.02 | [WM-24](https://cpqstudio.atlassian.net/browse/WM-24) | WM-4 | Enforce default-deny ingress/egress and exact flow rules |
| CO-04.03 | [WM-25](https://cpqstudio.atlassian.net/browse/WM-25) | WM-4 | Enforce resources, Pod security, and credential-failure behavior |
| CO-04.04 | [WM-26](https://cpqstudio.atlassian.net/browse/WM-26) | WM-4 | Validate optional Ingress/TLS manifests without live exposure |
| CO-05.01 | [WM-27](https://cpqstudio.atlassian.net/browse/WM-27) | WM-5 | Implement pinned read-only GitHub Actions validation |
| CO-05.02 | [WM-28](https://cpqstudio.atlassian.net/browse/WM-28) | WM-5 | Add fail-closed vulnerability, license, and secret checks |
| CO-05.03 | [WM-29](https://cpqstudio.atlassian.net/browse/WM-29) | WM-5 | Prove required checks and then apply branch protection |
| CO-06.01 | [WM-30](https://cpqstudio.atlassian.net/browse/WM-30) | WM-6 | Define per-data-class recovery and custody contracts |
| CO-06.02 | [WM-31](https://cpqstudio.atlassian.net/browse/WM-31) | WM-6 | Exercise consistent SQLite backup and isolated restore |
| CO-06.03 | [WM-32](https://cpqstudio.atlassian.net/browse/WM-32) | WM-6 | Exercise PostgreSQL-native backup and isolated restore |
| CO-06.04 | [WM-33](https://cpqstudio.atlassian.net/browse/WM-33) | WM-6 | Recover Gatus history, approved Grafana state, and configuration |
| CO-06.05 | [WM-34](https://cpqstudio.atlassian.net/browse/WM-34) | WM-6 | Verify NAS and 1Password prerequisites without changing configuration |
| CO-07.01 | [WM-35](https://cpqstudio.atlassian.net/browse/WM-35) | WM-7 | Define version compatibility and migration ownership |
| CO-07.02 | [WM-36](https://cpqstudio.atlassian.net/browse/WM-36) | WM-7 | Exercise rolling portal and single-writer API upgrades |
| CO-07.03 | [WM-37](https://cpqstudio.atlassian.net/browse/WM-37) | WM-7 | Write and exercise maintenance and DR runbooks |
| CO-08.01 | [WM-38](https://cpqstudio.atlassian.net/browse/WM-38) | WM-8 | Run integrated clean-install and adversarial certification |
| CO-08.02 | [WM-39](https://cpqstudio.atlassian.net/browse/WM-39) | WM-8 | Record acceptance and verify complete final teardown |
| CO-08.03 | [WM-40](https://cpqstudio.atlassian.net/browse/WM-40) | WM-8 | Maintain the future AWS/EKS and artifact-publication backlog |
| CO-09.01 | [WM-41](https://cpqstudio.atlassian.net/browse/WM-41) | WM-9 | Define the typed email-delivery interface and deployment configuration contract |
| CO-09.02 | [WM-42](https://cpqstudio.atlassian.net/browse/WM-42) | WM-9 | Implement configurable SMTP behind the email-delivery interface |
| CO-09.03 | [WM-43](https://cpqstudio.atlassian.net/browse/WM-43) | WM-9 | Connect rotation reminders to portal state and saved email deliveries |
| CO-09.04 | [WM-44](https://cpqstudio.atlassian.net/browse/WM-44) | WM-9 | Verify configuration portability, isolation, and delivery failure behavior |

## Task inventory

| Source ID | Jira | Parent | Summary |
| --- | --- | --- | --- |
| PA-T01 | [WM-45](https://cpqstudio.atlassian.net/browse/WM-45) | WM-8 | Refine the first CPQ application-assurance pack |
| PA-T02 | [WM-46](https://cpqstudio.atlassian.net/browse/WM-46) | WM-8 | Define recovery-evidence product acceptance |
| PA-T03 | [WM-47](https://cpqstudio.atlassian.net/browse/WM-47) | WM-8 | Refine guided constrained operations and operator validation |

## Subtask inventory

| Source ID | Jira | Parent | Summary |
| --- | --- | --- | --- |
| CO-01.01.T01 | [WM-48](https://cpqstudio.atlassian.net/browse/WM-48) | WM-10 | Revalidate inventory-token renewal and denied access |
| CO-01.02.T01 | [WM-49](https://cpqstudio.atlassian.net/browse/WM-49) | WM-11 | Revalidate CPQ worker and RabbitMQ catalog mappings |
| CO-01.03.T01 | [WM-50](https://cpqstudio.atlassian.net/browse/WM-50) | WM-12 | Review the owning PostgreSQL Service and tunnel contract |
| CO-01.03.T02 | [WM-51](https://cpqstudio.atlassian.net/browse/WM-51) | WM-12 | Verify a separately approved exposure correction |
| CO-01.04.T01 | [WM-52](https://cpqstudio.atlassian.net/browse/WM-52) | WM-13 | Add failing read-only dispatch and failure-evidence tests |
| CO-01.04.T02 | [WM-53](https://cpqstudio.atlassian.net/browse/WM-53) | WM-13 | Test eligible worktree packaging and secret exclusions |
| CO-01.04.T03 | [WM-54](https://cpqstudio.atlassian.net/browse/WM-54) | WM-13 | Implement minimal coexistence and persistence regression checks |
| CO-01.04.T04 | [WM-55](https://cpqstudio.atlassian.net/browse/WM-55) | WM-13 | Run the regression suite and retain sanitized evidence |
| CO-02.01.T01 | [WM-56](https://cpqstudio.atlassian.net/browse/WM-56) | WM-14 | Test T7 volume identity and path refusal before writes |
| CO-02.01.T02 | [WM-57](https://cpqstudio.atlassian.net/browse/WM-57) | WM-14 | Implement the bounded read-only validation planner |
| CO-02.01.T03 | [WM-58](https://cpqstudio.atlassian.net/browse/WM-58) | WM-14 | Test guarded setup adapters and partial-failure recovery |
| CO-02.01.T04 | [WM-59](https://cpqstudio.atlassian.net/browse/WM-59) | WM-14 | Publish the future provisioning plan and full test evidence |
| CO-02.02.T01 | [WM-60](https://cpqstudio.atlassian.net/browse/WM-60) | WM-15 | Pin the kind, Calico and local-path installation contract |
| CO-02.02.T02 | [WM-61](https://cpqstudio.atlassian.net/browse/WM-61) | WM-15 | Exercise clean installation and enforced NetworkPolicy paths |
| CO-02.03.T01 | [WM-62](https://cpqstudio.atlassian.net/browse/WM-62) | WM-16 | Build sequential simulation and synthetic identity profiles |
| CO-02.03.T02 | [WM-63](https://cpqstudio.atlassian.net/browse/WM-63) | WM-16 | Verify bounded read-only provider integration and tunnel teardown |
| CO-02.04.T01 | [WM-64](https://cpqstudio.atlassian.net/browse/WM-64) | WM-17 | Implement exact-run ownership and cleanup refusal tests |
| CO-02.04.T02 | [WM-65](https://cpqstudio.atlassian.net/browse/WM-65) | WM-17 | Prove retained uninstall and confirmed final disposal |
| CO-02.05.T01 | [WM-66](https://cpqstudio.atlassian.net/browse/WM-66) | WM-18 | Complete the exact-environment provisioning admission review |
| CO-02.05.T02 | [WM-67](https://cpqstudio.atlassian.net/browse/WM-67) | WM-18 | Provision and verify only the authorized encrypted runtime |
| CO-03.01.T01 | [WM-68](https://cpqstudio.atlassian.net/browse/WM-68) | WM-19 | Define the application chart schema and rejection fixtures |
| CO-03.01.T02 | [WM-69](https://cpqstudio.atlassian.net/browse/WM-69) | WM-19 | Implement application-only templates and the local overlay |
| CO-03.01.T03 | [WM-70](https://cpqstudio.atlassian.net/browse/WM-70) | WM-19 | Verify single-writer updates and retained application storage |
| CO-03.01.T04 | [WM-71](https://cpqstudio.atlassian.net/browse/WM-71) | WM-19 | Run offline Helm lint, deterministic render and negative tests |
| CO-03.02.T01 | [WM-72](https://cpqstudio.atlassian.net/browse/WM-72) | WM-20 | Define independent supporting-release overlays and ownership |
| CO-03.02.T02 | [WM-73](https://cpqstudio.atlassian.net/browse/WM-73) | WM-20 | Verify minimum-profile coordination and isolated rollback |
| CO-03.03.T01 | [WM-74](https://cpqstudio.atlassian.net/browse/WM-74) | WM-21 | Define per-volume budgets and retention contracts |
| CO-03.03.T02 | [WM-75](https://cpqstudio.atlassian.net/browse/WM-75) | WM-21 | Test storage enforcement, pressure and retained reuse |
| CO-03.04.T01 | [WM-76](https://cpqstudio.atlassian.net/browse/WM-76) | WM-22 | Implement exact-target install and upgrade preflight |
| CO-03.04.T02 | [WM-77](https://cpqstudio.atlassian.net/browse/WM-77) | WM-22 | Test malformed or missing Secret references and wrong targets |
| CO-04.01.T01 | [WM-78](https://cpqstudio.atlassian.net/browse/WM-78) | WM-23 | Define least-privilege accounts and explicit read contracts |
| CO-04.01.T02 | [WM-79](https://cpqstudio.atlassian.net/browse/WM-79) | WM-23 | Prove permitted reads and denied privileged operations |
| CO-04.02.T01 | [WM-80](https://cpqstudio.atlassian.net/browse/WM-80) | WM-24 | Define default-deny policies and exact required flow rules |
| CO-04.02.T02 | [WM-81](https://cpqstudio.atlassian.net/browse/WM-81) | WM-24 | Run positive and negative network probes with cleanup |
| CO-04.03.T01 | [WM-82](https://cpqstudio.atlassian.net/browse/WM-82) | WM-25 | Implement bounded resources and restricted workload settings |
| CO-04.03.T02 | [WM-83](https://cpqstudio.atlassian.net/browse/WM-83) | WM-25 | Test resource pressure and credential-failure evidence |
| CO-04.04.T01 | [WM-84](https://cpqstudio.atlassian.net/browse/WM-84) | WM-26 | Prepare disabled optional Ingress and TLS value contracts |
| CO-04.04.T02 | [WM-85](https://cpqstudio.atlassian.net/browse/WM-85) | WM-26 | Test exposure and certificate-configuration rejection |
| CO-05.01.T01 | [WM-86](https://cpqstudio.atlassian.net/browse/WM-86) | WM-27 | Build pinned read-only validation workflow definitions |
| CO-05.01.T02 | [WM-87](https://cpqstudio.atlassian.net/browse/WM-87) | WM-27 | Verify complete required checks and public-safe reports |
| CO-05.02.T01 | [WM-88](https://cpqstudio.atlassian.net/browse/WM-88) | WM-28 | Implement vulnerability, license and secret policy gates |
| CO-05.02.T02 | [WM-89](https://cpqstudio.atlassian.net/browse/WM-89) | WM-28 | Exercise scanner failures and prohibited evidence retention |
| CO-05.03.T01 | [WM-90](https://cpqstudio.atlassian.net/browse/WM-90) | WM-29 | Prove all required validation checks before protection |
| CO-05.03.T02 | [WM-91](https://cpqstudio.atlassian.net/browse/WM-91) | WM-29 | Apply separately authorized protection and verify bypass limits |
| CO-06.01.T01 | [WM-92](https://cpqstudio.atlassian.net/browse/WM-92) | WM-30 | Specify recovery objectives, custody and remaining contracts |
| CO-06.01.T02 | [WM-93](https://cpqstudio.atlassian.net/browse/WM-93) | WM-30 | Review tool compatibility and prerequisite readiness evidence |
| CO-06.02.T01 | [WM-94](https://cpqstudio.atlassian.net/browse/WM-94) | WM-31 | Implement consistent generated SQLite backup and restore checks |
| CO-06.02.T02 | [WM-95](https://cpqstudio.atlassian.net/browse/WM-95) | WM-31 | Test corrupt, wrong-target and unavailable-key restoration |
| CO-06.03.T01 | [WM-96](https://cpqstudio.atlassian.net/browse/WM-96) | WM-32 | Define independent PostgreSQL-native recovery procedures |
| CO-06.03.T02 | [WM-97](https://cpqstudio.atlassian.net/browse/WM-97) | WM-32 | Exercise timed generated PostgreSQL recovery and refusal cases |
| CO-06.04.T01 | [WM-98](https://cpqstudio.atlassian.net/browse/WM-98) | WM-33 | Define Gatus, Grafana and configuration recovery inventories |
| CO-06.04.T02 | [WM-99](https://cpqstudio.atlassian.net/browse/WM-99) | WM-33 | Exercise isolated source-tool restores and fresh evidence |
| CO-06.05.T01 | [WM-100](https://cpqstudio.atlassian.net/browse/WM-100) | WM-34 | Verify Synology identity, custody path and transfer capability |
| CO-06.05.T02 | [WM-101](https://cpqstudio.atlassian.net/browse/WM-101) | WM-34 | Verify 1Password automation and independent key recovery |
| CO-07.01.T01 | [WM-102](https://cpqstudio.atlassian.net/browse/WM-102) | WM-35 | Define exact current and previous release compatibility |
| CO-07.01.T02 | [WM-103](https://cpqstudio.atlassian.net/browse/WM-103) | WM-35 | Test incompatible rollback and failed migration recovery |
| CO-07.02.T01 | [WM-104](https://cpqstudio.atlassian.net/browse/WM-104) | WM-36 | Exercise portal rollout and single-writer API updates |
| CO-07.02.T02 | [WM-105](https://cpqstudio.atlassian.net/browse/WM-105) | WM-36 | Inject partial upgrades and prove data-preserving recovery |
| CO-07.03.T01 | [WM-106](https://cpqstudio.atlassian.net/browse/WM-106) | WM-37 | Write exact-target maintenance and disaster-recovery runbooks |
| CO-07.03.T02 | [WM-107](https://cpqstudio.atlassian.net/browse/WM-107) | WM-37 | Exercise monthly and pre-change recovery evidence |
| CO-08.01.T01 | [WM-108](https://cpqstudio.atlassian.net/browse/WM-108) | WM-38 | Define the integrated acceptance and failure-injection matrix |
| CO-08.01.T02 | [WM-109](https://cpqstudio.atlassian.net/browse/WM-109) | WM-38 | Run test fix and full retest through certification |
| CO-08.02.T01 | [WM-110](https://cpqstudio.atlassian.net/browse/WM-110) | WM-39 | Consolidate acceptance evidence and exact disposal inventory |
| CO-08.02.T02 | [WM-111](https://cpqstudio.atlassian.net/browse/WM-111) | WM-39 | Verify authorized final teardown and lab coexistence |
| CO-08.03.T01 | [WM-112](https://cpqstudio.atlassian.net/browse/WM-112) | WM-40 | Refine deferred AWS/EKS certification environment |
| CO-08.03.T02 | [WM-113](https://cpqstudio.atlassian.net/browse/WM-113) | WM-40 | Refine deferred Artifact publication and promotion |
| CO-08.03.T03 | [WM-114](https://cpqstudio.atlassian.net/browse/WM-114) | WM-40 | Refine deferred Live public Ingress/TLS |
| CO-08.03.T04 | [WM-115](https://cpqstudio.atlassian.net/browse/WM-115) | WM-40 | Refine deferred Managed secrets and workload identity |
| CO-08.03.T05 | [WM-116](https://cpqstudio.atlassian.net/browse/WM-116) | WM-40 | Refine deferred Storage snapshots, expansion and managed DR |
| CO-08.03.T06 | [WM-117](https://cpqstudio.atlassian.net/browse/WM-117) | WM-40 | Refine deferred Multi-replica/multi-zone availability |
| CO-08.03.T07 | [WM-118](https://cpqstudio.atlassian.net/browse/WM-118) | WM-40 | Refine deferred Sprint 8 live journeys |
| CO-08.03.T08 | [WM-119](https://cpqstudio.atlassian.net/browse/WM-119) | WM-40 | Refine deferred Advanced email integration |
| CO-08.03.T09 | [WM-120](https://cpqstudio.atlassian.net/browse/WM-120) | WM-40 | Refine deferred Additional lab or client scope |
| CO-09.01.T01 | [WM-121](https://cpqstudio.atlassian.net/browse/WM-121) | WM-41 | Define typed provider-neutral SMTP deployment inputs |
| CO-09.01.T02 | [WM-122](https://cpqstudio.atlassian.net/browse/WM-122) | WM-41 | Test secret-file validation and controlled restart procedure |
| CO-09.02.T01 | [WM-123](https://cpqstudio.atlassian.net/browse/WM-123) | WM-42 | Implement verified-TLS SMTP and bounded attempt outcomes |
| CO-09.02.T02 | [WM-124](https://cpqstudio.atlassian.net/browse/WM-124) | WM-42 | Test durable bounded retries and controlled credential activation |
| CO-09.03.T01 | [WM-125](https://cpqstudio.atlassian.net/browse/WM-125) | WM-43 | Persist reminder identity, deadlines and portal due state |
| CO-09.03.T02 | [WM-126](https://cpqstudio.atlassian.net/browse/WM-126) | WM-43 | Test expiry, rotation suppression and restored retry reconciliation |
| CO-09.04.T01 | [WM-127](https://cpqstudio.atlassian.net/browse/WM-127) | WM-44 | Verify two independent SMTP deployment configurations |
| CO-09.04.T02 | [WM-128](https://cpqstudio.atlassian.net/browse/WM-128) | WM-44 | Exercise delivery persistence and recovery failure boundaries |

## Dependency links

| Blocking story | Blocked story |
| --- | --- |
| [WM-13](https://cpqstudio.atlassian.net/browse/WM-13) (CO-01.04) | [WM-19](https://cpqstudio.atlassian.net/browse/WM-19) (CO-03.01) |
| [WM-19](https://cpqstudio.atlassian.net/browse/WM-19) (CO-03.01) | [WM-14](https://cpqstudio.atlassian.net/browse/WM-14) (CO-02.01) |
| [WM-14](https://cpqstudio.atlassian.net/browse/WM-14) (CO-02.01) | [WM-18](https://cpqstudio.atlassian.net/browse/WM-18) (CO-02.05) |
| [WM-18](https://cpqstudio.atlassian.net/browse/WM-18) (CO-02.05) | [WM-15](https://cpqstudio.atlassian.net/browse/WM-15) (CO-02.02) |
| [WM-15](https://cpqstudio.atlassian.net/browse/WM-15) (CO-02.02) | [WM-16](https://cpqstudio.atlassian.net/browse/WM-16) (CO-02.03) |
| [WM-15](https://cpqstudio.atlassian.net/browse/WM-15) (CO-02.02) | [WM-17](https://cpqstudio.atlassian.net/browse/WM-17) (CO-02.04) |
| [WM-27](https://cpqstudio.atlassian.net/browse/WM-27) (CO-05.01) | [WM-29](https://cpqstudio.atlassian.net/browse/WM-29) (CO-05.03) |
| [WM-28](https://cpqstudio.atlassian.net/browse/WM-28) (CO-05.02) | [WM-29](https://cpqstudio.atlassian.net/browse/WM-29) (CO-05.03) |
| [WM-34](https://cpqstudio.atlassian.net/browse/WM-34) (CO-06.05) | [WM-30](https://cpqstudio.atlassian.net/browse/WM-30) (CO-06.01) |
| [WM-30](https://cpqstudio.atlassian.net/browse/WM-30) (CO-06.01) | [WM-31](https://cpqstudio.atlassian.net/browse/WM-31) (CO-06.02) |
| [WM-30](https://cpqstudio.atlassian.net/browse/WM-30) (CO-06.01) | [WM-32](https://cpqstudio.atlassian.net/browse/WM-32) (CO-06.03) |
| [WM-30](https://cpqstudio.atlassian.net/browse/WM-30) (CO-06.01) | [WM-33](https://cpqstudio.atlassian.net/browse/WM-33) (CO-06.04) |
| [WM-35](https://cpqstudio.atlassian.net/browse/WM-35) (CO-07.01) | [WM-36](https://cpqstudio.atlassian.net/browse/WM-36) (CO-07.02) |
| [WM-35](https://cpqstudio.atlassian.net/browse/WM-35) (CO-07.01) | [WM-37](https://cpqstudio.atlassian.net/browse/WM-37) (CO-07.03) |
| [WM-41](https://cpqstudio.atlassian.net/browse/WM-41) (CO-09.01) | [WM-42](https://cpqstudio.atlassian.net/browse/WM-42) (CO-09.02) |
| [WM-41](https://cpqstudio.atlassian.net/browse/WM-41) (CO-09.01) | [WM-43](https://cpqstudio.atlassian.net/browse/WM-43) (CO-09.03) |
| [WM-42](https://cpqstudio.atlassian.net/browse/WM-42) (CO-09.02) | [WM-43](https://cpqstudio.atlassian.net/browse/WM-43) (CO-09.03) |
| [WM-43](https://cpqstudio.atlassian.net/browse/WM-43) (CO-09.03) | [WM-44](https://cpqstudio.atlassian.net/browse/WM-44) (CO-09.04) |
| [WM-38](https://cpqstudio.atlassian.net/browse/WM-38) (CO-08.01) | [WM-39](https://cpqstudio.atlassian.net/browse/WM-39) (CO-08.02) |
| [WM-15](https://cpqstudio.atlassian.net/browse/WM-15) (CO-02.02) | [WM-38](https://cpqstudio.atlassian.net/browse/WM-38) (CO-08.01) |
| [WM-16](https://cpqstudio.atlassian.net/browse/WM-16) (CO-02.03) | [WM-38](https://cpqstudio.atlassian.net/browse/WM-38) (CO-08.01) |
| [WM-17](https://cpqstudio.atlassian.net/browse/WM-17) (CO-02.04) | [WM-38](https://cpqstudio.atlassian.net/browse/WM-38) (CO-08.01) |
| [WM-20](https://cpqstudio.atlassian.net/browse/WM-20) (CO-03.02) | [WM-38](https://cpqstudio.atlassian.net/browse/WM-38) (CO-08.01) |
| [WM-21](https://cpqstudio.atlassian.net/browse/WM-21) (CO-03.03) | [WM-38](https://cpqstudio.atlassian.net/browse/WM-38) (CO-08.01) |
| [WM-22](https://cpqstudio.atlassian.net/browse/WM-22) (CO-03.04) | [WM-38](https://cpqstudio.atlassian.net/browse/WM-38) (CO-08.01) |
| [WM-23](https://cpqstudio.atlassian.net/browse/WM-23) (CO-04.01) | [WM-38](https://cpqstudio.atlassian.net/browse/WM-38) (CO-08.01) |
| [WM-24](https://cpqstudio.atlassian.net/browse/WM-24) (CO-04.02) | [WM-38](https://cpqstudio.atlassian.net/browse/WM-38) (CO-08.01) |
| [WM-25](https://cpqstudio.atlassian.net/browse/WM-25) (CO-04.03) | [WM-38](https://cpqstudio.atlassian.net/browse/WM-38) (CO-08.01) |
| [WM-26](https://cpqstudio.atlassian.net/browse/WM-26) (CO-04.04) | [WM-38](https://cpqstudio.atlassian.net/browse/WM-38) (CO-08.01) |
| [WM-27](https://cpqstudio.atlassian.net/browse/WM-27) (CO-05.01) | [WM-38](https://cpqstudio.atlassian.net/browse/WM-38) (CO-08.01) |
| [WM-28](https://cpqstudio.atlassian.net/browse/WM-28) (CO-05.02) | [WM-38](https://cpqstudio.atlassian.net/browse/WM-38) (CO-08.01) |
| [WM-31](https://cpqstudio.atlassian.net/browse/WM-31) (CO-06.02) | [WM-38](https://cpqstudio.atlassian.net/browse/WM-38) (CO-08.01) |
| [WM-32](https://cpqstudio.atlassian.net/browse/WM-32) (CO-06.03) | [WM-38](https://cpqstudio.atlassian.net/browse/WM-38) (CO-08.01) |
| [WM-33](https://cpqstudio.atlassian.net/browse/WM-33) (CO-06.04) | [WM-38](https://cpqstudio.atlassian.net/browse/WM-38) (CO-08.01) |
| [WM-36](https://cpqstudio.atlassian.net/browse/WM-36) (CO-07.02) | [WM-38](https://cpqstudio.atlassian.net/browse/WM-38) (CO-08.01) |
| [WM-37](https://cpqstudio.atlassian.net/browse/WM-37) (CO-07.03) | [WM-38](https://cpqstudio.atlassian.net/browse/WM-38) (CO-08.01) |
| [WM-44](https://cpqstudio.atlassian.net/browse/WM-44) (CO-09.04) | [WM-38](https://cpqstudio.atlassian.net/browse/WM-38) (CO-08.01) |
