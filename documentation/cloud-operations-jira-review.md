# Workspace Monitor — Plan Review and Jira Publication Record

Status: publication completed and verified on 2026-11-25 under CO-D110: 128 items and 37 Blocks links. CO-D111 subsequently configured **WM Sprint 1 — Deployment foundation** (78) on WM board 2 with exactly WM-13, WM-19 and WM-14, preserving their 12 child tasks. The sprint is future/unstarted with no dates; Stories remain To Do/unassigned with no estimates, and no other WM item has an explicit sprint assignment. Implementation has not started. The [key index](jira/workspace-monitor-jira-index.md), [task breakdown](jira/workspace-monitor-task-breakdown.md), [frozen source](jira/workspace-monitor-source-snapshot-2026-11-25.md), [manifest](jira/workspace-monitor-import-2026-11-25.json), [import receipt](jira/workspace-monitor-import-receipt-2026-11-25.json), and [first-sprint receipt](jira/workspace-monitor-first-sprint-2026-11-25.json) retain the evidence.

The 2026-11-22 architecture/readiness review (CO-D107) and approved application-assurance direction (CO-D108) remain linked to the [architecture baseline](workspace-monitor-current-architecture.md) and [capacity/product/Jira findings](lab-capacity-product-and-jira-review.md). CO-D110 subsequently authorized publication of all existing epics/stories and their task breakdowns. The three product-refinement Tasks define future increments; they are not new approved implementation stories. Development remains lab-only and cloud activation stays deferred.

The [accepted work plan](cloud-operations-work-plan.md) remains the scope source; [decisions](cloud-operations-decisions.md) and the [threat model](cloud-operations-threat-model.md) retain constraints. Initial planning closed on 2026-11-15 under CO-D106. This document records the completed Jira publication and the continuing execution boundaries.

## Review the plan

The program preserves the Compose lab while developing a reproducible, isolated local Kubernetes validation path. It contains nine epics and 35 stories, including two historical acceptance records. Three stories are selected for the first planned sprint; remaining work is unscheduled or deferred.

| Review area | Agreed boundary |
| --- | --- |
| First planned sprint | Compose regression checks, application Helm chart/local overlay, and guarded T7/Lima planning/setup tooling; source tests and simulations only |
| Later local environment | Separate CO-02.05 provisioning and CO-02.02 cluster work require exact environment authorization; no environment is created in the first sprint |
| Resource limits | Dedicated encrypted T7 image at most 200 GiB, at most 6 GiB RAM/four CPUs, separate 1 GiB application request and 20 GiB supporting-data budget; sibling T7 documents untouched |
| Recovery | Accepted per-data-class objectives, seven-day tiered backup retention, monthly/pre-change timed isolated restore exercises, and Jeff as lab operator; objectives still need test evidence |
| Prerequisites | NAS/1Password support, access, capacity, entitlement/cost and independent recovery remain unverified in CO-06.05; remaining configuration/secret recovery contracts gate their dependent work |
| Notifications | Provider-neutral SMTP; separate SQLite, 30-day completed history, 15-minute RPO/two-hour RTO, eight attempts within 24 hours, increasing waits and 60-second attempts; uncertainty and possible duplicates visible |
| Upgrades | Current and immediately preceding approved releases; component-owned migrations and compatible rollback only, preserving the single SQLite writer |
| Future bucket | AWS/EKS, publication/signing/promotion, live public TLS, advanced secrets/storage/availability, live journeys and advanced email remain separately governed; $0 out-of-pocket ceiling retained |
| Acceptance | Test/fix/retest, relevant builds and checks, at least 90% server coverage in all categories, honest simulation/runtime distinctions and required human review |

### Points to keep explicit during review

- Selecting the first sprint does not install anything. Its reviewable result is tested source/tooling; real clean-install, runtime security enforcement, backup restoration and final teardown belong to later stories.
- Dates, effort estimates, exact tool pins, per-volume allocations and schema mechanics are not yet established. Several later stories require refinement or factual verification before scheduling.
- CO-01.01 and CO-01.02 carry dated acceptance. Do not reopen them as new unstarted work or mark them newly Done without current evidence.
- Demo PostgreSQL exposure and Viewer/Administrator public-browser acceptance remain separately open; dated discovery is not a fresh runtime health check. Preserve DBVisualizer tunnel access and existing database Pods/PVCs.
- Sprint 8 live activation remains incomplete and explicitly deferred. It is not a hidden prerequisite for the first source/tooling sprint.

## Historical read-only Jira findings before project creation

The connected site is [CPQ Studio Jira](https://cpqstudio.atlassian.net). The live project listing returned one visible project: **CPQ Studio (CPQ)**, a team-managed software project. The create-action project filter also returned CPQ, supporting issue creation there; no test issue was created.

| Capability checked | Observed result |
| --- | --- |
| Issue hierarchy | Epic, Story, Task and Subtask are available; Story create metadata includes the parent field |
| Required Epic/Story create fields | Project, issue type, summary and reporter; labels/description/assignee are optional |
| Execution fields | Sprint, story-point estimate, due date and start date are available; no values selected |
| Statuses | To Do, In Progress, In Review and Done; status availability does not itself authorize a transition |
| Dependencies | Blocks/is blocked by and Relates are available |
| Board | Existing SCRUM board belongs to CPQ, with an active Phase 30 — Sprint 30.6 |
| Duplicate search | No matches for the exact monitor-name phrase, work-plan filename phrase or workspace-monitor label; the query covered the accessible site and returned its final page |
| New dedicated project | A refreshed 2026-11-22 project listing still returned only CPQ. The authenticated UI reached Scrum name/key/management-type setup with Team-managed and Company-managed options, without creating a project; final permissions and key availability remain unverified |
| License and setup | Atlassian's published Free plan permits unlimited projects/work items, so a second project is not inherently an upgrade. The current billing tier could not be read because billing administration required reauthentication. The UI advertised an upgrade for configurable space permissions; no trial or upgrade was chosen |

The no-match result is a scoped search result, not proof that differently named duplicate work does not exist. Refresh project metadata and duplicate checks before publication. If the destination is a new project, rediscover its issue types/fields rather than reusing CPQ-specific IDs.

## Chosen destination

**Dedicated Workspace Monitor project — created and verified on 2026-11-25 (CO-D109).** User instruction: create a separate Workspace Monitor project. The Jira connector did not expose Jira project creation, so the authenticated Jira UI created the team-managed Scrum project; independent connector reads verified the result.

| Created resource | Verified value |
| --- | --- |
| Project | Workspace Monitor, key WM, ID 10001, software, team-managed |
| Project lead | Jeff Haynes |
| Built-in board | WM board, ID 2; [open board](https://cpqstudio.atlassian.net/jira/software/projects/WM/boards/2) |
| Backlog | [Open backlog](https://cpqstudio.atlassian.net/jira/software/projects/WM/boards/2/backlog); 128 items verified through three complete JQL pages, with no missing/duplicate source IDs |
| First sprint | Reused template sprint 78 as WM Sprint 1 — Deployment foundation; exactly WM-13, WM-19 and WM-14, future/unstarted, no dates |
| Initial work types | Epic, Story, Bug, Task and Subtask; discover current WM field metadata before import rather than reusing CPQ IDs |
| Initial workflow | To Do, In Progress, Done, as shown by the creation wizard; In Review is not established for WM |

Project creation submitted no teammate invitations, repository/Confluence connections or paid trial/upgrade. The later authorized issue import is recorded in CO-D110. Project separation does not imply private access isolation; the board listing reports isPrivate=false, and exact billing/advanced permission capabilities remain unverified.

Existing **CPQ** remains a verified technical alternative, but is not the selected destination. Preserve its active sprint, issue scope, dates, board configuration and status.

Project/board creation, issue publication and first-sprint scope setup are complete. Sprint 78 has its name, goal and three Story assignments but no dates/start. No additional permissions were changed. Configuring the sprint does not establish implementation or deployment acceptance.

## Published Jira mapping

| Source element | Published Jira representation |
| --- | --- |
| Nine CO-E epics | Nine Jira Epics, retaining the local ID in summary and description |
| 33 planned/deferred stories | Jira Stories parented to their matching Epic, with the source ID, objective, scope, acceptance tests, constraints, readiness and evidence requirements |
| Two historically accepted stories | Imported as labeled historical-reference Stories, preserving dated acceptance and requesting current regression evidence; neither is marked newly Done |
| Three approved-direction refinement tasks | PA-T01, PA-T02 and PA-T03 are Tasks under CO-E08, defining CPQ assurance, recovery evidence and guided operations; they authorize no implementation/live activation |
| Story task breakdowns | 81 Subtasks parented to their source Stories, including nine deferred future-work tasks under CO-08.03 |
| First planned sprint | CO-D111 assigned only CO-01.04/WM-13, CO-03.01/WM-19 and CO-02.01/WM-14 to future sprint 78; no dates or start |
| Prerequisites and sequencing | Verified Blocks links for explicit dependencies, with parent hierarchy kept separate; conditional integration/activation gates also remain in descriptions |
| Future work | CO-08.03 and source-defined deferred work retain future labels/readiness conditions; do not inflate the nine-row future bucket into unapproved additional stories |
| Planning decisions | Reference applicable CO-D/S9-D IDs, including the CO-D107 architecture-review gate, and preserve conditions; do not create an issue for each decision |
| Local source identity | Retain stable CO IDs and the approved plan snapshot digest; keep a local CO-to-Jira-key receipt after publication |
| Status and estimates | Propose To Do/backlog for new work with readiness/deferred labels; verify actual create results. No automatic In Progress/Done transition, invented estimate, due date or assignee |
| Documentation authority | Versioned plan/decisions retain scope authority; Jira holds execution state/ownership/sprints. Reconcile accepted scope changes back to the repository rather than silently diverging |

The original proposal held two historical stories out of a 42-item core batch. The user's later request to add all epics, stories and tasks superseded that hold: the published core is nine Epics plus all 35 Stories (44 items), with three refinement Tasks and 81 child Subtasks, for 128 verified items total. See CO-D110 and the receipt for exact keys and hierarchy.

The authenticated publishing account was used as reporter after live identity and create-field verification. Assignees remain unselected; CO-D111 subsequently assigned the three selected Stories to sprint 78 without dates or estimates. The first-sprint criteria below were preserved in the corresponding Jira descriptions. The frozen manifest, rather than this prose review, records the exact create payloads.

### Epic inventory

| Source epic | Outcome | Planned Stories imported | Historical references imported |
| --- | --- | ---: | ---: |
| CO-E01 | Preserve safe, supportable lab operation | 2 | 2 |
| CO-E02 | Build the disposable local validation environment | 5 | 0 |
| CO-E03 | Package application and supporting releases reproducibly | 4 | 0 |
| CO-E04 | Enforce identity, workload, and network boundaries | 4 | 0 |
| CO-E05 | Establish validation-only CI | 3 | 0 |
| CO-E06 | Prove backup and recovery | 5 | 0 |
| CO-E07 | Prove upgrades, rollback, and disaster-recovery procedures | 3 | 0 |
| CO-E08 | Certify the local path and prepare future cloud work | 3 | 0 |
| CO-E09 | Provide configurable email notifications | 4 | 0 |
| Total | Nine Epics | 33 | 2 |

### Complete story inventory

| Source story | Scope | Parent source epic | Published disposition |
| --- | --- | --- | --- |
| CO-01.01 | Maintain safe Kubernetes inventory-token renewal | CO-E01 | Imported historical reference; current verification pending |
| CO-01.02 | Monitor CPQ API/worker and RabbitMQ workload architecture | CO-E01 | Imported historical reference; current verification pending |
| CO-01.03 | Verify and remediate Demo PostgreSQL network exposure | CO-E01 | Backlog; retain source readiness gates |
| CO-01.04 | Automate Compose coexistence regression checks | CO-E01 | First planned sprint candidate; not started |
| CO-02.01 | Build guarded T7/Lima planning and setup tooling | CO-E02 | First planned sprint candidate; not started |
| CO-02.02 | Provision single-node `kind`, pinned Calico, and local storage | CO-E02 | Backlog; retain source readiness gates |
| CO-02.03 | Provide sequential simulation, identity, and read-only integration profiles | CO-E02 | Backlog; retain source readiness gates |
| CO-02.04 | Implement exact-run cleanup and final environment teardown | CO-E02 | Backlog; retain source readiness gates |
| CO-02.05 | Provision and verify the encrypted T7 image and Lima runtime | CO-E02 | Backlog; retain source readiness gates |
| CO-03.01 | Build the application Helm chart and local overlay | CO-E03 | First planned sprint candidate; not started |
| CO-03.02 | Coordinate independent observability, Gatus, and exporter releases | CO-E03 | Backlog; retain source readiness gates |
| CO-03.03 | Define persistence contracts for every enabled release | CO-E03 | Backlog; retain source readiness gates |
| CO-03.04 | Guard install/upgrade targets and Secret references | CO-E03 | Backlog; retain source readiness gates |
| CO-04.01 | Implement namespace and dedicated service-account/RBAC contracts | CO-E04 | Backlog; retain source readiness gates |
| CO-04.02 | Enforce default-deny ingress/egress and exact flow rules | CO-E04 | Backlog; retain source readiness gates |
| CO-04.03 | Enforce resources, Pod security, and credential-failure behavior | CO-E04 | Backlog; retain source readiness gates |
| CO-04.04 | Validate optional Ingress/TLS manifests without live exposure | CO-E04 | Backlog; retain source readiness gates |
| CO-05.01 | Implement pinned read-only GitHub Actions validation | CO-E05 | Backlog; retain source readiness gates |
| CO-05.02 | Add fail-closed vulnerability, license, and secret checks | CO-E05 | Backlog; retain source readiness gates |
| CO-05.03 | Prove required checks and then apply branch protection | CO-E05 | Backlog; retain source readiness gates |
| CO-06.01 | Define per-data-class recovery and custody contracts | CO-E06 | Backlog; retain source readiness gates |
| CO-06.02 | Exercise consistent SQLite backup and isolated restore | CO-E06 | Backlog; retain source readiness gates |
| CO-06.03 | Exercise PostgreSQL-native backup and isolated restore | CO-E06 | Backlog; retain source readiness gates |
| CO-06.04 | Recover Gatus history, approved Grafana state, and configuration | CO-E06 | Backlog; retain source readiness gates |
| CO-06.05 | Verify NAS and 1Password prerequisites without changing configuration | CO-E06 | Backlog; retain source readiness gates |
| CO-07.01 | Define version compatibility and migration ownership | CO-E07 | Backlog; retain source readiness gates |
| CO-07.02 | Exercise rolling portal and single-writer API upgrades | CO-E07 | Backlog; retain source readiness gates |
| CO-07.03 | Write and exercise maintenance and DR runbooks | CO-E07 | Backlog; retain source readiness gates |
| CO-08.01 | Run integrated clean-install and adversarial certification | CO-E08 | Backlog; retain source readiness gates |
| CO-08.02 | Record acceptance and verify complete final teardown | CO-E08 | Backlog; retain source readiness gates |
| CO-08.03 | Maintain the future AWS/EKS and artifact-publication backlog | CO-E08 | Future backlog; separate re-entry |
| CO-09.01 | Define the typed email-delivery interface and deployment configuration contract | CO-E09 | Backlog; retain source readiness gates |
| CO-09.02 | Implement configurable SMTP behind the email-delivery interface | CO-E09 | Backlog; retain source readiness gates |
| CO-09.03 | Connect rotation reminders to portal state and saved email deliveries | CO-E09 | Backlog; retain source readiness gates |
| CO-09.04 | Verify configuration portability, isolation, and delivery failure behavior | CO-E09 | Backlog; retain source readiness gates |

## First-sprint acceptance criteria for review

Copied from the accepted source snapshot; the work plan also defines shared adversarial cases and sprint exit gates.

### CO-01.04 — Automate Compose coexistence regression checks

1. Tests cover plan, preflight, status, and verify dispatch with representative healthy, unavailable, malformed, and nonzero-exit evidence. Read-only actions never select deploy or alter running services; unavailable evidence is not success.
2. Eligible tracked modifications and untracked files remain packaged. Dirty source is accepted; staging or a commit is not required. Existing archive exclusions still reject secrets and generated persistent data; use synthetic canaries, never real credentials.
3. Portal/API configuration, independent Compose source-service boundaries, SQLite persistence paths, and rollback provenance remain intact. No implicit Kubernetes application, database reset, Cloudflare action, or whole-stack restart is introduced.
4. Reviewable evidence includes passing tests, exact source/worktree provenance, affected contracts, and unresolved limitations. Simulated read-only checks are labeled as simulations; any later live read-only observation is separately labeled and dated.

### CO-03.01 — Build the application Helm chart and local overlay

1. A valid synthetic local overlay passes schema checks, Helm lint, and deterministic template rendering without a cluster, manual file edits, provider credentials, or cloud access. Exact tool and artifact identities are recorded.
2. Portal and API use immutable image digests; the API has one replica and Recreate updates, the portal one steady replica with zero-unavailable/one-surge RollingUpdate. The application retains its 1 GiB-request PVC and separate database-file layout; notification storage is a planned path, not a claimed implemented sender.
3. Templates accept protected secret references only. Ingress is disabled and application Services are private by default. Journeys remain disabled; missing enabled-provider configuration and unsupported replica/update combinations fail explicitly without fixture fallback.
4. The application chart does not take ownership of Prometheus, Grafana, Gatus, exporters, existing databases, Cloudflare resources, or independently managed releases. Namespace, service-account, resource, and security settings respect accepted boundaries; later live RBAC/NetworkPolicy enforcement remains CO-E04 work.
5. Negative render/schema tests reject mutable image identity, secret-value injection, unintended public exposure, unsafe SQLite writers, and enabled live journeys. Rendered test output contains zero synthetic secret canaries. Lint/render evidence does not claim clean-install, runtime connectivity, security enforcement, or live TLS certification.

### CO-02.01 — Build guarded T7/Lima planning and setup tooling

1. Planning performs no provisioning. Exact intended image path, mounted-volume identity, backing path, run ownership, and existing-path collisions are validated; a missing/wrong T7, symlink escape, ambiguous mount, or unrelated-file target fails before any mutating command.
2. Enforce the planned ceilings: image maximum 200 GiB, Lima at most 6 GiB RAM/four CPUs, application request 1 GiB, supporting-data budget 20 GiB. Include image/runtime overhead, free-space checks, active-profile memory, and concurrent source/restore/WAL/staging peaks; a PVC request is not treated as enforced quota.
3. Setup operations are represented through testable command adapters with exact-environment confirmation and fail-before-write guards. Test missing tools, invalid identity, low disk/memory, partial simulated setup, failure reporting, and exact-run recovery scope; never expand scope or erase retained/unrelated data to force success.
4. Use synthetic credential references and fake command/Keychain/disk/VM adapters in tests. No actual T7 image, Lima VM, kind cluster, Keychain item, synthetic runtime credential, listener, or live tunnel is created during this sprint.
5. The resulting plan inventories intended artifacts, ownership, prerequisites, costs, resource limits, and recovery/cleanup boundaries for CO-02.05. Simulated success is not proof of actual encryption, quota enforcement, provisioning, teardown, or operational recovery.

## Publication and verification procedure

1. Use the verified Workspace Monitor project WM and board 2. CO-D110 records explicit authority for the published inventory; any later additions require their applicable scope decision. Jira publication is separate from code implementation.
2. Refresh visibility, required create fields, intended reporter, parent hierarchy and duplicate searches by stable IDs and titles in the chosen project. Hold ambiguous matches for reconciliation; never bulk overwrite existing issues.
3. Create approved epics first and record verified local-ID-to-Jira-key mappings. Then create approved stories with parent, scope/acceptance criteria, applicable decisions, sanitized evidence requirements and readiness gates.
4. Read back each result and verify type, parent, content, status and stable ID before adding the next mutation. If a request times out or partially succeeds, search/read the expected stable ID and receipt before retrying; do not blindly create duplicates.
5. Add only reviewed dependency links after both endpoints exist. Confirm direction by reading back which story blocks which. Preserve conditional activation gates without turning every future prerequisite into a blocker of offline source work.
6. Keep everything in backlog by default. After a separate scheduling decision, create/select a future deployment-foundation sprint containing only the three selected stories; do not start it or alter CPQ's active sprint as a side effect of import.
7. Reconcile approved counts and verify no extra sprint/status/assignee/estimate/permission changes. Report created/matched/held/failed records with Jira links, evidence gaps and the local mapping receipt. Record partial completion honestly.
8. Do not include credentials, secret file contents, authenticated cookies, database contents, private operational diagnostics or unnecessary personal identity details in descriptions, attachments or logs. Repository-relative source paths are identifiers, not working remote URLs: the current plan is uncommitted, so do not invent GitHub links. Preserve complete approved acceptance content inline or publish an authorized snapshot through an approved channel.

## Source snapshot and remaining decisions

- Current source: [cloud-operations-work-plan.md](cloud-operations-work-plan.md), with CO-D106/107/108/109, completed publication CO-D110 and first-sprint setup CO-D111; refreshed on 2026-11-25 after recording verified sprint scope.
- Current source SHA-256: `4cf973050e194195800c834a70e0935f42f4ed8a869db52d2dab9eb2252bae7b`.
- Imported frozen source SHA-256: `a8a718f9d50acf2b3b25cd3ce9884e161f6e24f307a9505c5ebd0ce33fdfd99d`, retained with the [snapshot](jira/workspace-monitor-source-snapshot-2026-11-25.md), manifest and receipt. This differs intentionally from the current source, whose changes record completed publication rather than changing imported acceptance criteria.
- Published inventory: nine Epics, 35 Stories, three refinement Tasks and 81 Subtasks; three first-sprint candidate Stories and two historical-reference Stories are labeled explicitly.
- Destination accepted: a dedicated Workspace Monitor Jira project. No need to revisit dedicated project versus CPQ.
- Project creation complete: WM, project ID 10001, board 2, team-managed Scrum (CO-D109). First-sprint setup is verified in CO-D111: sprint 78 has the three deployment-foundation Stories, remains future/unstarted and has no dates.
- Publication verification complete: fresh WM type/create-field metadata, authenticated reporter, initial duplicate search, per-item native read-back, all parent links and descriptions, exhaustive final listing, scheduling-exception query and all 37 dependency directions passed. Remaining decisions are later ownership/scheduling, product refinement and story-specific execution gates. Exact billing/advanced permission capabilities remain unverified.
- Any source change invalidates this digest and requires refreshing this preview before publication.
- Jira creation includes the authorized project/template board/future sprint, WM-1 through WM-128 and 37 dependency links. No repository commit/push, implementation or deployment was performed by this publication.
