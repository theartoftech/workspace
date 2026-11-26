# Workspace Monitor — Cloud Operations Work Plan

Status: initial planning complete on 2026-11-15 (CO-D106). All six grouped questions are closed. The first planned sprint is Deployment foundation; implementation has not started, and dates/estimates remain pending.

Product direction approved on 2026-11-25 (CO-D108): application assurance for small teams, beginning with CPQ business outcomes, recovery evidence, and guided operations.

Jira destination created on 2026-11-25 (CO-D109): [Workspace Monitor (WM), board 2](https://cpqstudio.atlassian.net/jira/software/projects/WM/boards/2/backlog), a separate team-managed Scrum project. Publication completed under explicit authorization in CO-D110: nine Epics, all 35 Stories including two historical references, three product-refinement Tasks, and 81 child Subtasks. At import all 128 items were To Do/unassigned without sprint assignments, estimates or due dates. CO-D111 subsequently configured the first future sprint with the three deployment-foundation Stories; it remains unstarted. See the [Jira key index](jira/workspace-monitor-jira-index.md), [task breakdown](jira/workspace-monitor-task-breakdown.md), [verified import receipt](jira/workspace-monitor-import-receipt-2026-11-25.json), and [first-sprint receipt](jira/workspace-monitor-first-sprint-2026-11-25.json).

Planning structure accepted: 2026-11-12 (CO-D056).

This is a work program spanning multiple sprints. Epics describe outcomes; stories describe independently reviewable increments. Future sprints select ready stories based on dependencies, capacity, and accepted decisions. The decision interview refines those stories; its question numbers are not story or sprint numbers.

## Planning records

- [Discovery and decision record](cloud-operations-decisions.md): accepted choices, dated discovery evidence, and unresolved decisions.
- [Threat model](cloud-operations-threat-model.md): trust boundaries, failure cases, and certification requirements.
- [Delivery history and sprint planning](detailed-sprint-plan.md): historical increments and acceptance records.

Existing `S9-D001` through `S9-D055` decision identifiers remain stable for traceability. New decisions use `CO-D` identifiers. No existing decision is discarded or silently broadened by this reorganization.

## Scope and constraints

Development is lab-only: no cloud environment is available or required. The 2026-11-22 [current architecture/features baseline](workspace-monitor-current-architecture.md), with workflow drawings, and [capacity/product/Jira review](lab-capacity-product-and-jira-review.md) establish the review prerequisite (CO-D107). CPU contention, observed Mac memory pressure, cAdvisor restart churn, and unverified llmserver/k3s capacity are explicit readiness findings; do not treat earlier resource ceilings as permission or proof to start a VM. The application-assurance direction is approved under CO-D108; its customer benefit and implementation remain to be demonstrated. The dedicated WM Jira project and board were created under explicit authorization in CO-D109; issue publication and implementation retain their applicable scope/readiness gates.

Email notifications are provider-neutral and configured independently for each lab or client deployment (CO-D088). No provider is set up or selected. Jeff-only recipients are a lab profile setting. Each deployment supplies its own sender/recipients, supported delivery/authentication configuration, and protected credential references; the application has no hardcoded vendor, default mailbox, or shared client credentials. Email can remain explicitly unconfigured while core monitoring and portal reminders operate. Email delivery must not be reported as successful without evidence. CO-D089 selects configurable SMTP first; API adapters are deferred until a concrete separately accepted need. Client configurability does not imply a hosted multi-tenant service.

Lab setup discovery covers the actual `cpqserver` and `llmserver` machines (CO-D078). Existing cpqserver host configuration identifies them as `192.168.86.246` and `192.168.86.40`, respectively. Discovery is read-only; llmserver data is not automatically added to backup or monitoring-catalog scope. Complete each host's inventory only through authenticated access and record access limitations explicitly.

Docker Compose remains the primary independent lab deployment. The local validation target is a disposable single-node `kind` cluster inside a dedicated Lima VM, capped at 6 GiB RAM and four CPU cores. Heavyweight storage lives inside the dedicated encrypted T7 validation image, capped at 200 GiB. Existing T7 documents are outside the environment.

Use minimal sequential test profiles, generated data, synthetic test identities, and separately bounded read-only lab integration. The target validation layout uses separate incident, authentication, and planned notification SQLite files on one 1 GiB-request application PVC and one API replica; the portal has one steady-state replica. Supporting test-data volumes, source/restore databases, and backup staging have a separate 20 GiB aggregate budget; all data, images, and runtime overhead must fit the 200 GiB image maximum. Independent monitoring releases retain separate ownership. Accepted scope includes consistent backup/restore exercises; volume snapshots are deferred. Prometheus history loss is accepted; configuration is recovered from versioned source.

AWS/EKS, public GHCR publication, signing, attestation, promotion, live Ingress/TLS certification, and live synthetic journeys remain future work. The AWS out-of-pocket ceiling remains $0. Planning acceptance grants no new resource creation, live-data access, backup, restore, deployment, or destructive teardown authority.

## Approved product direction

CO-D108 adopts an application-assurance workspace for small teams and private deployments. The product should explain whether an application completes its intended business operation and provide the evidence needed to investigate and recover it. Broader generic telemetry features are not the immediate product focus.

| Priority | Intended outcome | Planning and evidence boundary |
| --- | --- | --- |
| Application-specific assurance packs | Follow a CPQ quote through correct calculation, document enqueue/worker processing, valid output, and the configured email handoff; identify the failed stage | Refine safe generated-data contracts, identities, invariants, correlation, cleanup, and uncertainty before implementation; queue health or SMTP acceptance alone does not prove completed business delivery |
| Recovery evidence | Show the last successful timed restore, recovered application checks, actual RPO/RTO results, and failed or overdue exercises | Build on CO-E06/07; objectives remain unproven until an authorized isolated exercise produces evidence |
| Guided constrained operations | Connect evidence to an exact-target runbook with a reviewable plan, required approval, and audit | Preserve existing read-only identities and deployment guards; no general remediation authority or automatic live execution is implied |

The three deployment-foundation stories below remain the first planned sprint. Refine the first application-assurance increment using generated-data success and failure scenarios, including invalid business results, failed workers, uncertain email acceptance, missing evidence, and failed recovered-state invariants. Agree measurable acceptance criteria before coding and measure operator setup/investigation effort before asserting customer differentiation. The existing nine epics/35 stories remain the delivery inventory. CO-D110 adds planning-only Tasks PA-T01 (CPQ assurance pack), PA-T02 (recovery evidence), and PA-T03 (guided operations/operator validation), plus child task breakdowns of existing stories; these are tracked under CO-E08 and do not approve new implementation stories or live execution. AWS and live synthetic activation retain their existing future-work gates.

## Epic and story backlog

Statuses distinguish planning from delivery: **Selected for first planned sprint** is an agreed scope, not implementation authorization or delivery evidence; **Defined** means scope is agreed but implementation is not accepted; **Needs decisions** means the story still has unresolved requirements; **Previously accepted** records dated delivery evidence and requires current regression checks before reuse. Only CO-01.04, CO-02.01, and CO-03.01 are selected for the first planned sprint. Other stories remain unscheduled; none are marked delivered by planning closeout.

### CO-E01 — Preserve safe, supportable lab operation

Outcome: continue operating the lab while adding an independent validation path.

| Story | Scope | Status | Acceptance evidence |
| --- | --- | --- | --- |
| CO-01.01 | Maintain safe Kubernetes inventory-token renewal | Previously accepted, 2026-09-20 | Exact read-only allow/deny checks, atomic rotation, rollback on failure, source recovery, and secret-free diagnostics pass |
| CO-01.02 | Monitor CPQ API/worker and RabbitMQ workload architecture | Previously accepted, 2026-09-21 | CPQ Test and isolated Mailpit workload evidence is available, new workloads are ready, and Secret access is denied; deployed commit `189a921` and human acceptance recorded in the conversation |
| CO-01.03 | Verify and remediate Demo PostgreSQL network exposure | Defined; Demo LoadBalancer reconfirmed 2026-11-14 | Review the owning manifest, retain DBVisualizer tunnel access, close unintended exposure, and prove CPQ/exporter health without replacing database Pods/PVCs under a separately approved procedure |
| CO-01.04 | Automate Compose coexistence regression checks | Selected for first planned sprint; not started | Plan/preflight/status/verify and persistence contracts pass without AWS configuration or connectivity; preserve eligible dirty/untracked worktree packaging and no-commit deployment semantics; failure is explicit and no test mutates the lab |

### CO-E02 — Build the disposable local validation environment

Outcome: reproducible, bounded tests with verifiable environment ownership and cleanup.

| Story | Scope | Status | Acceptance evidence |
| --- | --- | --- | --- |
| CO-02.01 | Build guarded T7/Lima planning and setup tooling | Selected for first planned sprint; not started; provisioning split into CO-02.05 | Test read-only planning, exact path/volume/run identity, protected passphrase references, 200 GiB image maximum, 20 GiB supporting-data budget, 6 GiB RAM/four-CPU ceilings, refusal before writes, and simulated setup failures without creating an image, VM, credential, or cluster |
| CO-02.02 | Provision single-node `kind`, pinned Calico, and local storage | Defined; depends on authorized CO-02.05 | Repeatable clean install, working positive/negative NetworkPolicy probes, verified backing-storage path, and measured resource use |
| CO-02.03 | Provide sequential simulation, identity, and read-only integration profiles | Defined | Production auth verification is exercised with ephemeral synthetic roles; approved provider tunnels enforce exact targets and eight-hour maximum; failures are explicit |
| CO-02.04 | Implement exact-run cleanup and final environment teardown | Defined | Temporary access is removed; unrelated resources/T7 files survive; retained test volumes survive routine uninstall but all disposable state is removed at confirmed final teardown |
| CO-02.05 | Provision and verify the encrypted T7 image and Lima runtime | Defined; unscheduled; depends on CO-02.01 and separate exact-environment authorization | Execute tested tooling only after path/volume identity, Keychain custody, available space, image/resource/budget ceilings, sibling-file protection, ownership inventory, and recovery/cleanup plan pass; verify actual backing paths and measured resource use; no creation or teardown follows from selecting the first sprint |

### CO-E03 — Package application and supporting releases reproducibly

Outcome: install from versioned inputs without manual file editing or accidental shared-release ownership.

| Story | Scope | Status | Acceptance evidence |
| --- | --- | --- | --- |
| CO-03.01 | Build the application Helm chart and local overlay | Selected for first planned sprint; not started | Offline schema/lint/render tests cover immutable image identity, one portal/API replica, API Recreate/portal RollingUpdate, disabled journeys, private Services, explicit providers, retained application persistence, and secret-reference-only templates; no install or Kubernetes resource creation |
| CO-03.02 | Coordinate independent observability, Gatus, and exporter releases | Defined | Separate credentials, persistence, revision histories, health gates, and rollback boundaries; only the profile's minimum components run |
| CO-03.03 | Define persistence contracts for every enabled release | Budget/ownership defined in CO-D104; exact allocations/enforcement require implementation evidence | Use the 20 GiB aggregate supporting-data budget separately from the 1 GiB application request and inside the global 200 GiB T7 limit; propose/test exact per-volume allocations, source/restore/WAL/staging peaks, independent ownership, and measured quota/budget behavior; preserve PVCs on uninstall with Retain PVs, and reject unapproved automatic growth |
| CO-03.04 | Guard install/upgrade targets and Secret references | Defined | Wrong context/namespace/release/run, missing or malformed references, and identity mismatch cause refusal before mutation |

### CO-E04 — Enforce identity, workload, and network boundaries

Outcome: every identity and connection has a tested purpose.

| Story | Scope | Status | Acceptance evidence |
| --- | --- | --- | --- |
| CO-04.01 | Implement namespace and dedicated service-account/RBAC contracts | Defined | Exact namespaced read allowlist and Node/Namespace-only cluster reads pass; prohibited resources, subresources, and writes fail; token mounts are disabled unless needed |
| CO-04.02 | Enforce default-deny ingress/egress and exact flow rules | Defined | Allowed flows pass and denied flows fail from ephemeral probes; loopback portal access works; no unrestricted internet egress or unintended listener exists |
| CO-04.03 | Enforce resources, Pod security, and credential-failure behavior | Defined | Resource limits and restricted workload settings pass; critical identity failures fail readiness, provider failures report unavailable evidence, and no fallback supplies false health |
| CO-04.04 | Validate optional Ingress/TLS manifests without live exposure | Defined | Schema/render/policy checks reject internal-service exposure and unsafe TLS configuration; live certification stays deferred |

### CO-E05 — Establish validation-only CI

Outcome: repeatable source, build, security, and policy evidence before merge.

| Story | Scope | Status | Acceptance evidence |
| --- | --- | --- | --- |
| CO-05.01 | Implement pinned read-only GitHub Actions validation | Defined | PR/push/manual triggers run locked dependency installs, relevant tests, server coverage of at least 90% in all categories, lint, types, builds, and applicable Helm gates; no lab access or artifact publication |
| CO-05.02 | Add fail-closed vulnerability, license, and secret checks | Defined | Missing/scanner-failure evidence blocks; accepted severity/license policy is enforced; seeded secrets do not reach outputs; sanitized reports follow 30-day retention |
| CO-05.03 | Prove required checks and then apply branch protection | Defined; depends on CO-05.01 and CO-05.02 | Passing checks exist before protection is enabled; failed/stale/missing results block merge; owner-only emergency bypass follows its accepted evidence rules |

### CO-E06 — Prove backup and recovery

Outcome: demonstrate recoverability with generated data before considering live lab operations.

| Story | Scope | Status | Acceptance evidence |
| --- | --- | --- | --- |
| CO-06.01 | Define per-data-class recovery and custody contracts | Needs decisions; policies through CO-D103; CO-06.05 gates NAS/1Password readiness and CO-D077 remains unverified | Notification SQLite has a 15-minute RPO and two-hour RTO with 30-day completed-delivery history under CO-D101; incident/authentication history has a 15-minute RPO, and the API and these records have a two-hour RTO; CPQ Demo PostgreSQL has a separate 15-minute RPO and four-hour RTO; CPQ Test PostgreSQL has an independent one-hour RPO and four-hour RTO; each Gatus history store has a one-hour RPO, with a four-hour RTO for both probe instances; approved Grafana UI-managed state has a 24-hour RPO and four-hour RTO; Prometheus has a four-hour rebuild RTO with historical-metric loss accepted; recovery times include detection, restoration/rebuild, and verified service behavior; keep RPO-resolution points for 24 hours and daily points for the rest of the seven-day operational window, preserving restore dependencies; encrypt backups before authenticated encrypted transfer to the separate Synology NAS; keep independent recovery-key custody in a dedicated custom 1Password backup-key vault with read-only automation access, no other-vault access, and no write/delete/share/vault-creation permissions; retrieve the encryption key per run, failing visibly without persistent local fallback; verify unknown account type, entitlement, bootstrap access, quota/cost, and RPO behavior before implementing retrieval; accept remaining RPO/RTO, exact device/path and vault identity, encrypted systemd bootstrap-token protection, 90-day operator-assisted rotation with portal/email reminders, 14/7/1-day and daily-overdue reminders, Jeff-only lab recipient policy, provider-neutral per-deployment email under CO-D088/CO-E09, configurable SMTP and deployment-configuration-first management under CO-D089/090, with dedicated SMTP credentials from protected files under CO-D091/092 and controlled delivery-component restart under CO-D093 and saved bounded-retry delivery under CO-D094 with a 24-hour window and eight total attempts under CO-D095/096, the increasing-delay schedule under CO-D097, the 60-second total attempt timeout under CO-D098, bounded uncertain-acceptance retries with possible duplicates disclosed under CO-D099, a separate notification SQLite file under CO-D100, and schema/platform/recovery details, recovery, identities, Jeff as lab owner and monthly timed restore exercises under CO-D103; distinguish disposable exercise recovery from operational disaster recovery |
| CO-06.02 | Exercise consistent SQLite backup and isolated restore | Policy under CO-D103; recovery contracts/readiness and tested tool design required | Active WAL, corruption, unavailable key, wrong/nonempty target, schema mismatch, integrity, application invariants, and timing tests pass using generated records; CO-D103 requires monthly timed restore exercises and repetition before major relevant changes |
| CO-06.03 | Exercise PostgreSQL-native backup and isolated restore | Tool selection constrained by CO-D103; live data-use authority remains separate | Independent Demo/Test procedures cover approved object/version/consistency requirements with generated databases; accepted lab Pods/PVCs are not modified; prove accepted RPO/RTO with complete native recovery dependencies; repeat timed exercises monthly and before major relevant changes |
| CO-06.04 | Recover Gatus history, approved Grafana state, and configuration | Monthly recovery exercises accepted in CO-D103; remaining storage/recovery contracts required | Generated state restores consistently; Prometheus rebuilds from versioned configuration with accepted historical-metric loss; credentials remain outside application backups |
| CO-06.05 | Verify NAS and 1Password prerequisites without changing configuration | Defined prerequisite under CO-D102; evidence not yet verified | Read-only sanitized evidence fixes Synology model/DSM/address/share/capacity, scoped access and authenticated encrypted-transfer support; verifies 1Password account automation eligibility, permissions, quota/cost, encrypted systemd bootstrap compatibility, and independent recovery access; no secrets printed or credentials/configuration/resources changed; unsupported or paid prerequisites stay explicit blockers; dependent operational activation remains blocked until accepted evidence passes |

### CO-E07 — Prove upgrades, rollback, and disaster-recovery procedures

Outcome: define and test recovery boundaries without losing approved persistent data.

| Story | Scope | Status | Acceptance evidence |
| --- | --- | --- | --- |
| CO-07.01 | Define version compatibility and migration ownership | Policy defined in CO-D105; exact matrix/procedures require implementation evidence | Support current and immediately preceding approved releases through an exact immutable artifact/runtime/chart/schema matrix; component-owned guarded migrations preserve monitor single-writer boundaries; unsupported combinations and incompatible rollback fail before mutation; test forward-fix/separately approved restore boundaries without claiming blanket backward schema compatibility |
| CO-07.02 | Exercise rolling portal and single-writer API upgrades | Policy defined in CO-D105; depends on tested CO-07.01 matrix | Portal uses zero-unavailable/one-surge rollout; API Recreate updates avoid overlapping writers; failed upgrade/rollback preserves representative records and notification retry evidence, rejects incompatible schemas, and reports maintenance truthfully |
| CO-07.03 | Write and exercise maintenance and DR runbooks | Jeff owns lab backup operations with monthly restore exercises under CO-D103; CO-D105 assigns lab restore/failover/failback authority to Jeff and requires guarded compatible recovery | Approved recovery scenarios are timed against accepted objectives, client operator/approver is named, no automatic failover or routing/Cloudflare changes are implied, and notification failure is visible; record monthly and pre-change timed restore evidence with failures/overdue exercises explicit; rotation reminder channels are portal/email under CO-D083, timing is 14/7/1 days before rotation and daily while overdue under CO-D084, Jeff is sole recipient in the lab profile under CO-D085, with provider-neutral per-deployment email under CO-D088/CO-E09, configurable SMTP and deployment-configuration-first management under CO-D089/090, with dedicated SMTP credentials from protected files under CO-D091/092 and controlled delivery-component restart under CO-D093 and saved bounded-retry delivery under CO-D094 with a 24-hour window and eight total attempts under CO-D095/096, retry spacing under CO-D097, and a 60-second total attempt timeout under CO-D098; CO-D099 selects bounded retries for uncertain acceptance with possible duplicates shown in the portal; CO-D100 selects a separate notification SQLite file; schema/platform/recovery and detailed outcome classification remain open; single-node validation makes no host/AZ availability claim |

### CO-E08 — Certify the local path and prepare future cloud work

Outcome: retain accepted evidence, remove disposable infrastructure, and leave a ready future backlog.

| Story | Scope | Status | Acceptance evidence |
| --- | --- | --- | --- |
| CO-08.01 | Run integrated clean-install and adversarial certification | Defined; depends on applicable earlier stories | Test/fix/full-retest loop passes install, auth, denied paths, provider failure, storage pressure, upgrades, rollback, and generated-data recovery within resource limits |
| CO-08.02 | Record acceptance and verify complete final teardown | Defined; depends on CO-08.01 | Redacted versioned acceptance evidence includes timings, tool/revision identity, and teardown proof; temporary credentials/state are gone and lab regressions pass |
| CO-08.03 | Maintain the future AWS/EKS and artifact-publication backlog | Deferred | Preserve re-entry requirements for costs, accounts, registry/promotion, identities, secrets, Ingress/TLS, storage, and operational ownership; no resource creation or publication follows from this planning story |

### CO-E09 — Provide configurable email notifications

Outcome: lab and client deployments use their own email delivery service through versioned configuration and a stable application boundary.

| Story | Scope | Status | Acceptance evidence |
| --- | --- | --- | --- |
| CO-09.01 | Define the typed email-delivery interface and deployment configuration contract | SMTP/deployment configuration, secret files, and controlled restart accepted in CO-D088 through CO-D093; detailed schema/procedure open | SMTP connection/TLS, read-only protected username/secret file references, and sender/recipients are authoritative deployment inputs; no provider default or hardcoded lab identity; unconfigured/invalid/enabled states are explicit; validate references, contents, and permissions before controlled delivery-component restart and authentication verification; no environment-secret fallback; portal shows sanitized status without editing or receiving values; OAuth SMTP deferred |
| CO-09.02 | Implement configurable SMTP behind the email-delivery interface | SMTP/restart scope agreed; saved deliveries, 24-hour window, eight total attempts, retry spacing, and 60-second timeout selected in CO-D094 through CO-D098, with bounded uncertain-acceptance retries under CO-D099; separate notification SQLite file selected in CO-D100; schema/recovery and detailed outcome classification open | Test-driven dedicated SMTP authentication over verified TLS; least-privilege/read-only files; validate changes, restart/roll out only the delivery owner, verify actual credential activation/authentication, and preserve persistent data/single-writer boundaries; one 60-second elapsed-time limit across the complete attempt including DNS/TLS/authentication/submission/final response, explicit cancellation and consumed-budget accounting, increasing-delay retries of temporary failures and uncertain acceptance within the same limits, explicit terminal/uncertain outcomes with persistent possible-duplicate disclosure under CO-D099, and no provider/secret-source fallback; no mandatory secret manager; OAuth SMTP, hot reload, API adapters, and editing UI deferred; no live restart or sending without separate authority |
| CO-09.03 | Connect rotation reminders to portal state and saved email deliveries | Reminder and saved retry policies defined through CO-D101; depends on CO-09.01/02 and persistence/recovery/limit decisions | Preserve portal/email channels and 14/7/1-day plus daily-overdue timing; use lab/client recipient configuration; persist in a separate notifications.sqlite file under CO-D100 the pending delivery identity, the original 24-hour deadline, and consumed attempt counts and next eligible retry time across restarts; use successive waits of 5/15 minutes and 1/2/4/6/8 hours from temporary failure under CO-D097; permit at most eight total attempts including the initial attempt, each limited to 60 seconds in total under CO-D098; start no attempts at or after expiry or after budget exhaustion; verify logical reminder deduplication, finite retries of temporary/uncertain outcomes, retained possible-duplicate disclosure after later SMTP acceptance, visible terminal/partial failures, and obsolete reminder suppression after verified rotation; acknowledgments and failed attempts do not clear due status; retain completed history for 30 days, meet the 15-minute RPO and two-hour RTO, and exercise consistent restore with sending disabled until reconciliation/authorized activation; no SMTP credentials in saved state |
| CO-09.04 | Verify configuration portability, isolation, and delivery failure behavior | SMTP, saved deliveries, 24-hour window, eight-attempt cap, retry schedule, and 60-second total attempt timeout agreed; uncertain-acceptance retries with possible-duplicate disclosure accepted in CO-D099; separate notification SQLite file accepted in CO-D100; 30-day history and 15-minute RPO/two-hour RTO accepted in CO-D101; detailed authentication, schema/restore mechanics, and outcome classification open | At least two independent synthetic SMTP configurations work without application edits; configuration/credentials do not leak between deployments; wrong TLS identity, denied/revoked credentials, timeouts, unavailable endpoints, incomplete/unconfigured email, lost acceptance responses with bounded retries and retained possible-duplicate evidence after later acceptance, restart recovery without deadline reset, expiry boundaries/delayed processing, eight-failure exhaustion with no ninth attempt, partially consumed budgets after restart, separate SQLite file restart/locking/full/corruption and migration/restore cases, 30-day completed-history pruning without pending-work loss, timed recovery and disabled-send reconciliation, seven wait boundaries and restart during a wait, stalled phases and progress that must not reset the total timeout, late completion/cancellation, and duplicate/obsolete reminder cases give honest outcomes; core monitoring remains usable; synthetic capture is not claimed as live-provider or customer-inbox acceptance |

This epic covers notification capability and portability. CO-06.01 owns recovery/key policy and CO-07.03 owns operational notification/runbook decisions. Provider accounts, credentials, billing, DNS, and live acceptance remain separately authorized deployment work; no sprint assignment is made here.

## Scheduling and definition of ready

No epic is assigned wholesale to a sprint. Select a small set of stories only after their decisions, dependencies, measurable acceptance criteria, tests, and any required execution authority are explicit. Split broad stories into independently reviewable increments during refinement; estimate after those boundaries are understood.

Planning may proceed across epics. Resource creation and deployments remain subject to their existing execution boundaries. Historical discovery and deployed-state evidence must be refreshed for the affected story. Passing relevant automated checks, at least 90% server coverage when server code changes, reviewed recovery behavior, updated documentation, and required human acceptance establish completion.

## Planning closeout — six grouped questions

Accepted interview structure and completed closeout: 2026-11-15. All six groups are answered and the initial work plan/first-sprint scope are consolidated under CO-D106. Routine engineering choices are documented and tested within stories. Ask again only for new material cost, security, data-loss, or scope decisions. Unknown host/account facts remain explicit verification prerequisites, not assumed capabilities. Planning completion grants no implementation, resource creation, live-data, backup/restore, deployment, or teardown authority.

| Group | Decision bundle | Status | Related stories |
| --- | --- | --- | --- |
| G1 — Question 1 of 6 | Notification storage, retained history, and recovery | Complete: CO-D100/101 accept separate SQLite storage, 30-day completed history, 15-minute RPO, and two-hour RTO | CO-09.02/03/04, CO-06.01/02 |
| G2 — Question 2 of 6 | NAS and 1Password readiness: actual model/share/capacity, account automation support/cost, and treatment of unverified capabilities | Complete: CO-D102 creates prerequisite verification story CO-06.05; capabilities remain unverified and dependent activation blocked | CO-06.05, CO-06.01, CO-04.03 |
| G3 — Question 3 of 6 | Backup/restore operations: tooling, remaining data-class objectives, ownership, and restore-test cadence, preserving generated-data-first and live-data boundaries | Complete: CO-D103 accepts constrained tool selection, automated acquisition policy, Jeff as lab owner, and monthly/pre-change timed restore exercises; dependent recovery contracts/readiness still gate activation | CO-06.01/02/03/04, CO-07.03 |
| G4 — Question 4 of 6 | Remaining supporting-volume capacities, ownership, retention, and fixed-size behavior | Complete: CO-D104 accepts a 20 GiB supporting-data budget, independent ownership, retained data, and no automatic growth; exact allocations/enforcement remain implementation work | CO-03.03, CO-06.04 |
| G5 — Question 5 of 6 | Version compatibility, migration ownership, rollback limits, and DR operating authority | Complete: CO-D105 accepts current/previous approved releases, component-owned migrations, compatible rollback only, and Jeff as lab recovery authority | CO-07.01/02/03 |
| G6 — Question 6 of 6 | Select the first small set of ready stories and its execution boundary; consolidate the plan and leave later prerequisites explicit | Complete: CO-D106 selects deployment foundation first and closes initial planning; implementation is not started | CO-01.04, CO-02.01, CO-03.01; CO-02.05 preserves later provisioning |

G1 accepted (CO-D100/101): a separate notification SQLite file, 30-day completed-delivery history, 15-minute notification-state RPO, and two-hour RTO measured from failure through detection, restoration, reconciliation, and verified operation. These are objectives requiring evidence, not current capabilities. History retention applies to completed records; do not age-prune pending work before its existing retry policy ends. Operational backup restore points retain the separately accepted seven-day window; history length is a different setting. Require consistent encrypted backups and isolated restore tests with outbound sending disabled; reconcile current rotation state, original retry limits, and possible-duplicate evidence before separately authorized activation. A restore must not silently reset retry budgets or blindly replay old reminders; incomplete reconciliation remains explicit. Schema, bounded record capacity, migration mechanics, and detailed implementation failure handling are story design work.

G2 accepted (CO-D102): track read-only NAS/1Password readiness in CO-06.05 and continue initial planning. Exact NAS identity/share/capacity, supported transfer and access, account automation entitlement/permissions/quota/cost, encrypted bootstrap compatibility, and independent recovery access must pass before dependent operational activation. CO-D077 stays unverified. No purchase, upgrade, credential creation, configuration change, or fallback follows from this selection; unsupported or paid prerequisites return as explicit blockers and decisions.

G3 accepted (CO-D103): automate acquisition to meet already accepted RPO/retention objectives; use PostgreSQL-native consistency/recovery tooling and consistent SQLite backup methods, with encrypted custody and transfer to the verified NAS and existing key controls. Select compatible tools during implementation and prove consistency, restore dependencies, bounded resource use, licensing/cost, and accepted recovery targets with adversarial tests; inability to meet those constraints is an explicit blocker, not a silent tool or target substitution. Jeff is the lab operational owner; each client deployment names its own owner. Restore exercises initially use generated data in isolated targets with sending disabled; no copied real data or changes to accepted PostgreSQL Pods/PVCs are authorized. Repeat a relevant timed restore exercise before major storage/schema/recovery-tool changes. Perform monthly timed restore exercises. Preserve independent recovery checks, the seven-day backup window, previously accepted data-class objectives, and separate live backup/restore authority. Remaining configuration/secret-recovery contracts must be documented and verified as prerequisites to their dependent operational stories; no unverified backend capability or target is treated as accepted.

G4 accepted (CO-D104): preserve the existing 1 GiB application request (including the separate notification file), dedicated independent-release volume ownership, Retain reclaim behavior and PVC preservation on routine uninstall, fixed capacity per run, and complete exact-run disposal only at confirmed final teardown. All validation backing storage stays in the dedicated encrypted T7 image, with its unchanged 200 GiB maximum and sibling-document protection. Budget up to 20 GiB in aggregate for supporting generated-data volumes, source/restore databases, and temporary backup staging. Images, VM/runtime/cluster overhead and the application volume are additional and must still fit the global image/free-space constraints. Implementation proposes and tests exact per-volume allocations within the selected budget and the active sequential profile; resource planning must include concurrent source/restore and WAL/backup staging peaks. A PVC request alone is not evidence of an enforced storage limit: prove quota/budget accounting and stop visibly on pressure or exhausted capacity. No automatic expansion, deletion of retained data to make space, new NAS allocation, or changes to live lab volumes are authorized by this choice. An insufficient budget blocks the run and requires a revised plan.

G5 accepted (CO-D105): maintain a versioned compatibility matrix for exact application/chart/runtime and schema combinations. Test upgrade/recovery against the current and immediately preceding approved release; fail preflight on unsupported combinations before mutation. Each component owns its versioned schema migrations; monitor application migrations preserve single-writer/Recreate boundaries and require a guarded explicit procedure, with compatibility and failed-migration recovery tests. The monitor does not own CPQ/PostgreSQL application schemas or authorize live PostgreSQL/major-version upgrades. Roll back only to a tested immutable release whose binary/schema combination is compatible; refuse unsafe rollback and use a forward fix or a separately approved backup/restore procedure and maintenance boundary. Jeff is lab restore/failover/failback decision authority; client deployments designate their own operator/approver. No automatic failover, live overwrite, public routing/Cloudflare change, or new DR infrastructure is authorized. Support the current and immediately preceding approved release. A support window is a tested upgrade/recovery commitment, not a claim that every older binary can read every newer schema. Exact component pins and migration mechanics are tested implementation work.

G6 accepted (CO-D106): deployment foundation first. The first planned sprint contains exactly CO-01.04, CO-02.01, and CO-03.01. CO-02.01 now covers tested planning/setup tooling only; actual encrypted-image/Lima provisioning is preserved as separate unscheduled story CO-02.05. All six grouped questions are complete. Initial scope planning is closed; implementation, infrastructure, deployed acceptance, estimates, and dates are separate.

## First planned sprint — Deployment foundation

Goal: prepare a reviewable, tested deployment foundation that preserves the running Compose lab and can later create the isolated local validation environment through a separately authorized procedure.

Scope accepted on 2026-11-15 under CO-D106. No sprint number is assigned over the historical delivery records. These three stories are selected, not started; estimates and calendar dates follow implementation authorization and a bounded source/tool availability check. There is no environment creation, lab deployment, backup/restore, secret provisioning, GitHub workflow activation, commit, or push in this planning task.

Jira setup authorized and verified on 2026-11-25 (CO-D111): reused the template-created sprint 78 and named it **WM Sprint 1 — Deployment foundation**. Its goal is tested deployment tooling that preserves the Compose lab. It contains exactly WM-13 (CO-01.04), WM-19 (CO-03.01), and WM-14 (CO-02.01), with their 12 existing child tasks preserved. Recommended execution order is WM-13 → WM-19 → WM-14, matching the Blocks links. Sprint state is future/unstarted; dates, estimates and assignees remain unset, and all Stories remain To Do. No other WM item has an explicit sprint assignment. This sets up the sprint without starting code or provisioning work.

| Order | Story | Deliverable | Dependency |
| --- | --- | --- | --- |
| 1 | CO-01.04 | Automated Compose coexistence and packaging regression checks with sanitized results | Refresh source/test baseline; use simulated command/SSH boundaries for mutation checks |
| 2 | CO-03.01 | Application-only Helm chart, local-validation overlay, typed/schema-validated values, offline lint/render/negative tests, and usage notes | CO-01.04 establishes the non-regression contract; inspect existing monitoring chart ownership first |
| 3 | CO-02.01 | Read-only environment planner and guarded T7/Lima setup tooling with simulated success/failure tests and a reviewable future creation plan | Consume the accepted chart/resource/storage contract; defer actual provision/activation to CO-02.05 |

### CO-01.04 acceptance criteria

1. Tests cover plan, preflight, status, and verify dispatch with representative healthy, unavailable, malformed, and nonzero-exit evidence. Read-only actions never select deploy or alter running services; unavailable evidence is not success.
2. Eligible tracked modifications and untracked files remain packaged. Dirty source is accepted; staging or a commit is not required. Existing archive exclusions still reject secrets and generated persistent data; use synthetic canaries, never real credentials.
3. Portal/API configuration, independent Compose source-service boundaries, SQLite persistence paths, and rollback provenance remain intact. No implicit Kubernetes application, database reset, Cloudflare action, or whole-stack restart is introduced.
4. Reviewable evidence includes passing tests, exact source/worktree provenance, affected contracts, and unresolved limitations. Simulated read-only checks are labeled as simulations; any later live read-only observation is separately labeled and dated.

### CO-03.01 acceptance criteria

1. A valid synthetic local overlay passes schema checks, Helm lint, and deterministic template rendering without a cluster, manual file edits, provider credentials, or cloud access. Exact tool and artifact identities are recorded.
2. Portal and API use immutable image digests; the API has one replica and Recreate updates, the portal one steady replica with zero-unavailable/one-surge RollingUpdate. The application retains its 1 GiB-request PVC and separate database-file layout; notification storage is a planned path, not a claimed implemented sender.
3. Templates accept protected secret references only. Ingress is disabled and application Services are private by default. Journeys remain disabled; missing enabled-provider configuration and unsupported replica/update combinations fail explicitly without fixture fallback.
4. The application chart does not take ownership of Prometheus, Grafana, Gatus, exporters, existing databases, Cloudflare resources, or independently managed releases. Namespace, service-account, resource, and security settings respect accepted boundaries; later live RBAC/NetworkPolicy enforcement remains CO-E04 work.
5. Negative render/schema tests reject mutable image identity, secret-value injection, unintended public exposure, unsafe SQLite writers, and enabled live journeys. Rendered test output contains zero synthetic secret canaries. Lint/render evidence does not claim clean-install, runtime connectivity, security enforcement, or live TLS certification.

### CO-02.01 acceptance criteria

1. Planning performs no provisioning. Exact intended image path, mounted-volume identity, backing path, run ownership, and existing-path collisions are validated; a missing/wrong T7, symlink escape, ambiguous mount, or unrelated-file target fails before any mutating command.
2. Enforce the planned ceilings: image maximum 200 GiB, Lima at most 6 GiB RAM/four CPUs, application request 1 GiB, supporting-data budget 20 GiB. Include image/runtime overhead, free-space checks, active-profile memory, and concurrent source/restore/WAL/staging peaks; a PVC request is not treated as enforced quota.
3. Setup operations are represented through testable command adapters with exact-environment confirmation and fail-before-write guards. Test missing tools, invalid identity, low disk/memory, partial simulated setup, failure reporting, and exact-run recovery scope; never expand scope or erase retained/unrelated data to force success.
4. Use synthetic credential references and fake command/Keychain/disk/VM adapters in tests. No actual T7 image, Lima VM, kind cluster, Keychain item, synthetic runtime credential, listener, or live tunnel is created during this sprint.
5. The resulting plan inventories intended artifacts, ownership, prerequisites, costs, resource limits, and recovery/cleanup boundaries for CO-02.05. Simulated success is not proof of actual encryption, quota enforcement, provisioning, teardown, or operational recovery.

### Required failure tests and sprint exit evidence

| Failure or adversarial input | Required result |
| --- | --- |
| Dirty source, eligible untracked file, or no new commit | Correct worktree packaging; no clean-tree/commit prerequisite |
| Read-only action accidentally routes to deploy or Kubernetes mutation | Test fails before dispatch; zero mutating adapter calls |
| Missing provider, stale/unavailable source, failed command, or malformed evidence | Explicit failed/unavailable result; no fixture fallback or false health |
| Mutable/missing image identity, inline secret canary, or public service request | Schema/render refusal and zero canaries in retained output |
| Multiple SQLite writers or incompatible update strategy | Refuse the unsafe values; preserve single-writer contract |
| Wrong T7/mount/run/path, symlink escape, or sibling-file target | Refuse before any write; unrelated-file canaries survive |
| Insufficient disk/RAM, storage peaks over budget, or missing dependency | Fail preflight explicitly; no expansion, installation, or data deletion fallback |
| Simulated partial setup or cleanup outside owned run | Report partial state and exact recovery scope; no broad cleanup |

Use failing tests before implementation, then fix and rerun representative and adversarial cases until all applicable gates pass. For the eventual sprint, run relevant Python/deployment tests, application/server suites, lint, strict type checks, browser/server builds, Helm schema/lint/render checks, and diff/secret-canary checks. Existing commands include `python3 -m unittest discover -s tests`, `npm test`, `npm run test:server:coverage`, `npm run lint`, `npm run typecheck`, `npm run build`, and `npm run build:server`; record the actual test counts, tool versions, exit results, and any blocked checks. Server coverage must be at least 90% for statements, lines, functions, and branches; do not waive or silently exclude a failed gate. Tests must never depend on a live database or secret.

Completion requires all three story acceptance sets, reviewed sanitized evidence, documented limitations, and the prior-review gate being accepted/fixed/explicitly deferred. Stop at source/tooling delivery; do not label infrastructure, installed runtime, backup restoration, or human acceptance complete. This planning closeout has run documentation checks only; it does not refresh historical application/server/runtime test evidence.

## Prerequisites and execution gates

| Gate | Required evidence | Blocks |
| --- | --- | --- |
| Current architecture and readiness review | CO-D107 baseline of current features, four workflow drawings, read-only capacity findings, Datadog overlap/product hypotheses and Jira licensing/setup evidence; user reviews the baseline and proposed next work | Implementation and Jira project/issue creation; does not authorize cloud use, capacity changes, live recovery or publication |
| Implementation start | Explicit authorization for the three selected stories; preserve dirty deployed source, inspect current source/ADRs/scripts/tests, and record a fresh bounded baseline plus exact tooling | Starting first-sprint code work; no current authorization inferred from planning |
| Local tools and simulation | Supported Node/Python/Helm versions, pinned dependencies, synthetic fixtures, and fake external command adapters; missing tools reported without unsolicited install | Affected local checks; does not require a live VM, cloud account, or NAS |
| Real T7/Lima environment | Completed CO-02.01 tooling and safety tests, exact path/mount/run confirmation, capacity and resource evidence, Keychain/recovery/cleanup procedure, and separate creation authority | CO-02.05; then CO-02.02/03 and live local certification |
| Lab integration and exposure | Fresh read-only host evidence, accepted exact integration contract, and CO-01.03 review of Demo PostgreSQL exposure while retaining DBVisualizer tunnel access | Affected integration/exposure changes; no database Pod/PVC replacement |
| NAS/1Password readiness | CO-06.05 verifies NAS model/share/capacity/access, account support/permissions/quota/cost, bootstrap compatibility, and independent key recovery; CO-D077 is still unverified | Dependent operational backup/key retrieval; does not block offline chart/tooling work |
| Recovery and notifications | CO-06.01/02/03/04 and CO-E09 complete consistent backup/restore, exact tool/migration/volume contracts, SMTP/provider configuration, and measured targets; remaining config/secret RPO/RTO values remain proposals until accepted and verified | Respective backup/restore/sender activation; no paid fallback, copied real data, or live database mutation implied |
| Compatibility and data mutation | CO-07.01 exact current/previous release/schema matrix and tested recovery paths; Jeff approves the specific live action and maintenance/restore boundary | Live upgrade, rollback, restore, failover/failback; no automatic failover |
| Release and review | Applicable automated gates, redacted evidence, required human review, and exact environment/release confirmation | Commit/push/deploy and later sprint promotion require their own applicable authorization; no commit prerequisite for Compose deployment |

The explicit Sprint 8 live-activation deferral remains accepted; Sprint 8 itself stays open. Viewer/Administrator public-browser role acceptance remains separately open and must be surfaced for affected identity certification. Read-only discovery from 2026-11-13/14 is dated evidence, not a current health guarantee. No actual restore exercise, NAS integration, notification sender, or cloud environment is certified by this plan.

## Subsequent delivery sequence

These are dependency stages for later sprint selection, not estimated or automatically started sprints.

| Stage | Stories and dependency | Reviewable outcome |
| --- | --- | --- |
| Safe local activation | CO-02.05 then CO-02.02/03/04, with CO-03.03/04 and applicable CO-E04 controls | Authorized encrypted environment, enforced isolation/budgets, bounded integration, exact-run cleanup, preserved lab |
| Delivery validation | CO-03.02 and CO-E05 after source/contract checks exist | Independently owned supporting releases and validation-only CI; required checks before branch protection, no publication or lab access |
| Recovery readiness and proof | CO-06.05 and CO-06.01 before CO-06.02/03/04 | Verified prerequisites and generated-data consistent encrypted restore evidence timed to accepted objectives |
| Notification operations | CO-09.01/02 before CO-09.03/04, with recovery/compatibility gates | Configurable SMTP, separate notification SQLite, bounded retries/possible-duplicate evidence, tested restart/restore behavior; live activation separately approved |
| Upgrade and DR certification | CO-07.01 before CO-07.02/03 | Current/previous release matrix, data-preserving upgrade/compatible rollback, operator-owned recovery, monthly/pre-change restore evidence |
| Integrated acceptance and final disposal | CO-08.01 then CO-08.02 | Test/fix/full-retest to green, human review, redacted evidence, and authorized complete removal of only disposable resources before Test/Demo promotion |

## Future-work bucket

This bucket is outside the selected first sprint and is not a dependency for continued Compose lab operation. Current program work above, including validation-only CI, backups, SMTP, and local certification, remains in the active backlog rather than silently deferred here.

| Future work | Scope and re-entry requirement |
| --- | --- |
| AWS/EKS certification environment | Separately resume CO-08.03 with exact account/region/owner, then-current cost estimate, approved ceiling or verified credits, billing alerts, TTL, teardown and retained-data rules; current out-of-pocket ceiling is $0 and no AWS resources are authorized |
| Artifact publication and promotion | Public GHCR image/Helm publication, signing, SBOM/provenance/attestation and gated promotion require exact repositories, identities, retention, security policy and separate authorization; current CI validates only |
| Live public Ingress/TLS | Exact controller/issuer/hostname, certificates/renewal, exposure and failure tests require re-entry approval; no DNS/TLS/Cloudflare changes are part of current lab validation |
| Managed secrets and workload identity | Environment-specific backend/identity/controller integration requires supported capability/cost and least-privilege decisions; this does not change accepted protected SMTP files or the gated NAS/1Password backup-key plan |
| Storage snapshots, expansion and managed DR | Certify an approved storage backend, encryption/consistency, retention, off-site custody and restore permissions; no current PVC snapshots, live migration, automatic expansion or failover |
| Multi-replica/multi-zone availability | Requires a separately accepted state architecture, failure domains, PDB/autoscaling and compatibility plan; current API remains a single SQLite writer |
| Sprint 8 live journeys | Remain incomplete and independently disabled pending identity/contracts, credentials, persistent claims/restart recovery, adapters, schedules and separate activation authority |
| Advanced email integration | SMTP OAuth, provider HTTP API adapters, hot reload and portal settings editing wait for a separately accepted need; no provider or account selected |
| Additional lab or client scope | llmserver backup/catalog inclusion, other volumes, a future cloud DB Manager and hosted multi-tenancy require their own scope/access/cost decisions; laptop DBVisualizer access remains a supported tunnel requirement |

The detailed AWS re-entry checklist remains in the [decision register](cloud-operations-decisions.md#future-work-bucket-aws-eks-certification). No future bucket item authorizes an account, paid service, registry, credential, DNS/certificate, backup, snapshot, restore target, CI secret, publication, or destructive action.

## Planning completion and next action

All six grouped questions are closed under CO-D100 through CO-D106. The initial work plan contains nine epics and 35 uniquely identified stories after splitting real provisioning into CO-02.05; only three stories are selected for the first planned sprint. Exact allocations, tool pins, schema mechanics, estimates, and deployment inputs remain implementation/refinement work with explicit prerequisites, not an unbounded decision interview.

Next action is review and authorization to implement the selected deployment-foundation stories. No code implementation, environment creation, live backup/restore, deployment, commit, or push has been performed as part of planning consolidation. Preserve existing dirty source and unrelated changes. Any eventual commit message must include `dev: jhaynes`.
