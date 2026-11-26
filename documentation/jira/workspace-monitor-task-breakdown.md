# Workspace Monitor Jira task breakdown

Published and verified on 2026-11-25 under CO-D110; see the [Jira key index](workspace-monitor-jira-index.md) and [import receipt](workspace-monitor-import-receipt-2026-11-25.json). This breaks existing stories into executable tasks and adds three planning-only tasks for CO-D108; it creates no new implementation epic or story. Jira hierarchy is Epic → Story → Subtask; the three refinement Tasks sit under CO-E08.

Source snapshot SHA-256: `a8a718f9d50acf2b3b25cd3ce9884e161f6e24f307a9505c5ebd0ce33fdfd99d`.

Inventory: 9 Epics, 35 Stories (including 2 historical references), 3 refinement Tasks and 81 Subtasks. All new items start in backlog/To Do with no assignee, estimate, date or sprint assignment. Historical records retain their dated source acceptance without a new Done claim.

## Product refinement tasks

- **PA-T01 — Refine the first CPQ application-assurance pack**: Define generated-data success/failure contracts for quote calculation, queue handoff, document worker/output and email handoff. Specify safe identity integration, invariants, correlation, cleanup, uncertainty and bounded resource use. Cover healthy HTTP with invalid outcome, failed worker, uncertain email acceptance and missing evidence. Produce reviewable implementation stories and measurable detection/operator-usefulness criteria; do not enable live journeys or mutate CPQ.
- **PA-T02 — Define recovery-evidence product acceptance**: Build on CO-E06/07 to specify evidence for the last timed successful restore, actual RPO/RTO, recovered application invariants and failed/overdue exercises. Define generated-data cases and operator presentation without asserting targets are already met. Produce refined stories without running a live backup/restore.
- **PA-T03 — Refine guided constrained operations and operator validation**: Specify the evidence-to-runbook flow: service/release identity, freshness, exact target, dry-run plan, required approval and audit. Separate hypotheses from verified causes and keep uncertainty visible. Define a generated-data usability review and compare setup/investigation effort before claiming differentiation; do not build general automatic remediation or change live permissions.

## CO-01.01 — Maintain safe Kubernetes inventory-token renewal

- **Revalidate inventory-token renewal and denied access**: Refresh the dated renewal evidence through bounded checks; verify read-only allow/deny behavior, atomic replacement and failure rollback without printing a token. Historical acceptance is not a new completed implementation.

## CO-01.02 — Monitor CPQ API/worker and RabbitMQ workload architecture

- **Revalidate CPQ worker and RabbitMQ catalog mappings**: Check the versioned CPQ Test and isolated Mailpit mappings and refresh permitted workload evidence; prove Secret access is denied. Retain the dated deployment and human acceptance as historical evidence.

## CO-01.03 — Verify and remediate Demo PostgreSQL network exposure

- **Review the owning PostgreSQL Service and tunnel contract**: Record the current owning manifest and exact proposed network change, DBVisualizer tunnel path and maintenance authority; do not change a live Pod or PVC.
- **Verify a separately approved exposure correction**: After exact procedure authorization, prove intended private access and CPQ/exporter health without database restart/replacement; record any blocked execution instead of claiming remediation.

## CO-01.04 — Automate Compose coexistence regression checks

- **Add failing read-only dispatch and failure-evidence tests**: Cover plan/preflight/status/verify with healthy, unavailable, malformed and nonzero results; prove zero deploy/Kubernetes mutation calls.
- **Test eligible worktree packaging and secret exclusions**: Use generated canaries to prove tracked modifications and eligible untracked files are packaged without a commit; secrets and persistent data remain excluded.
- **Implement minimal coexistence and persistence regression checks**: Preserve independent Compose releases, application SQLite paths, candidate provenance and rollback boundaries; fix only demonstrated contract failures.
- **Run the regression suite and retain sanitized evidence**: Rerun representative/adversarial tests and applicable builds/checks until green; record versions, source identity and limitations, distinguishing simulations from live observations.

## CO-02.01 — Build guarded T7/Lima planning and setup tooling

- **Test T7 volume identity and path refusal before writes**: Use fake filesystem/mount adapters for wrong/missing T7, collisions, symlink escape, ambiguous mount and unrelated-file targets; every failure occurs before mutation.
- **Implement the bounded read-only validation planner**: Plan exact run ownership, image/backing paths and resource peaks; enforce 200 GiB image, 20 GiB supporting data and 6 GiB/four-CPU ceilings without provisioning.
- **Test guarded setup adapters and partial-failure recovery**: Simulate Keychain, disk, VM and command outcomes, low space/memory and partial setup; require exact confirmation and constrain recovery to owned artifacts.
- **Publish the future provisioning plan and full test evidence**: Document prerequisites, exact artifact inventory, custody, budgets and recovery for CO-02.05; prove no real image, VM, cluster, credential, listener or tunnel was created.

## CO-02.02 — Provision single-node `kind`, pinned Calico, and local storage

- **Pin the kind, Calico and local-path installation contract**: Prepare version/checksum identities and local paths against the authorized CO-02.05 runtime; retain storage and independent-release ownership boundaries.
- **Exercise clean installation and enforced NetworkPolicy paths**: On the separately authorized disposable target, prove backing paths, positive/negative traffic tests and measured resource use; retain explicit failures and repeat to green.

## CO-02.03 — Provide sequential simulation, identity, and read-only integration profiles

- **Build sequential simulation and synthetic identity profiles**: Exercise production token verification with ephemeral generated role/invalid-token cases and minimum components; no real identities or credentials.
- **Verify bounded read-only provider integration and tunnel teardown**: Require the exact allowed endpoint contract, CA validation, non-LAN bindings and eight-hour maximum; prove expiry and cleanup without direct application/database tunnels.

## CO-02.04 — Implement exact-run cleanup and final environment teardown

- **Implement exact-run ownership and cleanup refusal tests**: Inventory artifacts and temporary access; reject wrong image, volume, run or sibling paths before cleanup, preserving canary documents and retained state.
- **Prove retained uninstall and confirmed final disposal**: Test routine uninstall/reinstall separately from explicitly confirmed final teardown; verify temporary access removal and disposal of only authorized run-owned state.

## CO-02.05 — Provision and verify the encrypted T7 image and Lima runtime

- **Complete the exact-environment provisioning admission review**: Check current capacity, T7 path/volume identity, Keychain custody, sibling protection, free space, budgets and ownership/recovery plan; obtain the exact creation boundary.
- **Provision and verify only the authorized encrypted runtime**: Use the tested tooling to establish actual encryption/backing paths and bounded Lima resources; record measured results and stop visibly on partial or unsafe state.

## CO-03.01 — Build the application Helm chart and local overlay

- **Define the application chart schema and rejection fixtures**: Test immutable image digests, replica/update combinations, required provider inputs and protected Secret references; seeded inline secrets and unsafe exposure must fail.
- **Implement application-only templates and the local overlay**: Own portal/API and approved application persistence only; keep private Services, Ingress off, journeys disabled and independently owned source releases intact.
- **Verify single-writer updates and retained application storage**: Render one API using Recreate, one steady portal with zero-unavailable/one-surge RollingUpdate and a retained 1 GiB-request PVC with separate database paths.
- **Run offline Helm lint, deterministic render and negative tests**: Record tool identities and zero retained secret canaries; unsupported values fail explicitly. Document usage and limits without claiming installation or runtime security certification.

## CO-03.02 — Coordinate independent observability, Gatus, and exporter releases

- **Define independent supporting-release overlays and ownership**: Keep observability, Gatus and each PostgreSQL exporter separate in credentials, persistence, revisions, health gates and rollback scope.
- **Verify minimum-profile coordination and isolated rollback**: Exercise only the selected profile components and prove one release failure/rollback does not replace or claim another release or monitored application.

## CO-03.03 — Define persistence contracts for every enabled release

- **Define per-volume budgets and retention contracts**: Allocate supporting data within 20 GiB, separate the application request, and account for source/restore/WAL/staging plus all runtime overhead inside the 200 GiB image ceiling.
- **Test storage enforcement, pressure and retained reuse**: Prove actual budget accounting rather than PVC request alone; test pressure, uninstall/reinstall/rollback and wrong-owner refusal; prohibit automatic growth or deleting retained data to free space.

## CO-03.04 — Guard install/upgrade targets and Secret references

- **Implement exact-target install and upgrade preflight**: Validate cluster/context, namespace, release, run ownership and immutable artifact identity before dispatch.
- **Test malformed or missing Secret references and wrong targets**: Reject missing/wrong key references, target mismatch and malformed inputs before mutation, without rendering values or supplying empty/fallback credentials.

## CO-04.01 — Implement namespace and dedicated service-account/RBAC contracts

- **Define least-privilege accounts and explicit read contracts**: Use dedicated identities, token mounting only where needed, exact namespaced reads and Node/Namespace-only cluster access.
- **Prove permitted reads and denied privileged operations**: Test Secret/ConfigMap access, writes, exec/attach/port-forward, RBAC/CRD and other prohibited cluster reads are denied using generated disposable identities.

## CO-04.02 — Enforce default-deny ingress/egress and exact flow rules

- **Define default-deny policies and exact required flow rules**: Name source, destination, protocol and port for DNS, portal/API, Kubernetes API, ephemeral issuer and approved providers; no unrestricted internet egress.
- **Run positive and negative network probes with cleanup**: Verify loopback portal access and each required/forbidden flow from owned ephemeral probes on the authorized disposable target; remove probes and retain results.

## CO-04.03 — Enforce resources, Pod security, and credential-failure behavior

- **Implement bounded resources and restricted workload settings**: Define typed CPU/memory limits, restricted application security settings and required identity/provider configuration boundaries.
- **Test resource pressure and credential-failure evidence**: Critical identity failure must fail readiness; source-specific failures remain explicit partial/unavailable evidence. No fallback or relaxed limits may turn failure green.

## CO-04.04 — Validate optional Ingress/TLS manifests without live exposure

- **Prepare disabled optional Ingress and TLS value contracts**: Keep local ingress disabled; validate future hostname/issuer/trust references without creating DNS, certificates, controllers or Cloudflare state.
- **Test exposure and certificate-configuration rejection**: Offline policy tests reject public source tools/exporters/databases, wrong trust/hostname inputs and unsafe TLS settings; do not claim live certificate certification.

## CO-05.01 — Implement pinned read-only GitHub Actions validation

- **Build pinned read-only validation workflow definitions**: Use approved PR/push/manual triggers, GitHub-hosted runners, immutable action/tool identities, read-only permissions and no secrets, lab access or publication.
- **Verify complete required checks and public-safe reports**: Run locked installs, applicable tests/builds/Helm gates and at least 90% server coverage in all categories; reject missing/skipped results and retain only approved sanitized 30-day reports.

## CO-05.02 — Add fail-closed vulnerability, license, and secret checks

- **Implement vulnerability, license and secret policy gates**: Enforce accepted Critical/High and license decisions with bounded documented exceptions where permitted; scan production/development dependencies and reject secret canaries.
- **Exercise scanner failures and prohibited evidence retention**: Unavailable or unclassified scans must block; prove no credentials, images, compiled bundles, databases, caches or unrestricted logs are uploaded.

## CO-05.03 — Prove required checks and then apply branch protection

- **Prove all required validation checks before protection**: Record current passing checks and negative missing/stale/failed/cancelled scenarios before any branch-protection change.
- **Apply separately authorized protection and verify bypass limits**: After the proven checks and exact configuration authorization, require PRs/current checks and verify the documented owner emergency exception cannot waive application/security/integrity gates.

## CO-06.01 — Define per-data-class recovery and custody contracts

- **Specify recovery objectives, custody and remaining contracts**: Document accepted data-class RPO/RTO and retention, encryption/transfer, independent key recovery, configuration/secret contracts and named operator/approver; keep unknown values unresolved.
- **Review tool compatibility and prerequisite readiness evidence**: Use verified NAS/1Password capability from CO-06.05 and approved consistency tools; retain cost, version, quota, bootstrap and independent recovery failures as blockers before operational activation.

## CO-06.02 — Exercise consistent SQLite backup and isolated restore

- **Implement consistent generated SQLite backup and restore checks**: Exercise active WAL with separate incident/auth/notification files, isolated empty targets and application invariants; outbound sending remains disabled.
- **Test corrupt, wrong-target and unavailable-key restoration**: Reject nonempty/wrong/schema-incompatible targets, corruption and key failure; time recovery against objectives and retain monthly/pre-change evidence without copying real lab data.

## CO-06.03 — Exercise PostgreSQL-native backup and isolated restore

- **Define independent PostgreSQL-native recovery procedures**: Select compatible native consistency/recovery tooling for Demo and Test policies, complete recovery dependencies, isolated generated databases and exact target checks.
- **Exercise timed generated PostgreSQL recovery and refusal cases**: Prove independent RPO/RTO, integrity and CPQ-facing invariants; test partial/corrupt/version/wrong-target failures without accessing or replacing accepted lab database Pods/PVCs.

## CO-06.04 — Recover Gatus history, approved Grafana state, and configuration

- **Define Gatus, Grafana and configuration recovery inventories**: Separate each Gatus history, approved Grafana UI state and versioned configuration; rebuild Prometheus from source with accepted loss of historical metrics.
- **Exercise isolated source-tool restores and fresh evidence**: Restore generated state consistently, verify dashboards/provider connections and fresh probe/metric evaluation, and time recovery with credentials excluded from application backups.

## CO-06.05 — Verify NAS and 1Password prerequisites without changing configuration

- **Verify Synology identity, custody path and transfer capability**: Use permitted read-only evidence for exact NAS model/share/capacity, access and encrypted transfer; do not allocate storage or change configuration.
- **Verify 1Password automation and independent key recovery**: Confirm account entitlement, vault scope, least privilege, bootstrap support, quota/cost and independent recovery without creating credentials or exposing secret contents; report unsupported/paid prerequisites.

## CO-07.01 — Define version compatibility and migration ownership

- **Define exact current and previous release compatibility**: Record immutable application/chart/runtime/schema combinations and component-owned migration responsibilities; preserve single-writer and CPQ schema ownership boundaries.
- **Test incompatible rollback and failed migration recovery**: Refuse unsupported combinations before writes; prove guarded compatible rollback or explicit forward-fix/separately approved restore paths without assuming blanket schema compatibility.

## CO-07.02 — Exercise rolling portal and single-writer API upgrades

- **Exercise portal rollout and single-writer API updates**: Test zero-unavailable/one-surge portal updates and Recreate API maintenance against generated records and the tested compatibility matrix.
- **Inject partial upgrades and prove data-preserving recovery**: Cover interruption, incompatible schema and rollback failure; preserve incidents/auth audit and notification deadline/attempt/duplicate evidence and display maintenance honestly.

## CO-07.03 — Write and exercise maintenance and DR runbooks

- **Write exact-target maintenance and disaster-recovery runbooks**: Name lab/client approvers, prerequisites, recovery/rollback boundaries and notification evidence; include no automatic failover or public routing/Cloudflare changes.
- **Exercise monthly and pre-change recovery evidence**: Time permitted generated-data drills against accepted objectives and record invariant checks, failed/overdue exercises and operator decisions; single-node tests make no host/AZ availability claim.

## CO-08.01 — Run integrated clean-install and adversarial certification

- **Define the integrated acceptance and failure-injection matrix**: Combine clean install, roles, denied paths, provider gaps, storage pressure, upgrades/rollback and generated-data recovery with resource and secret safeguards.
- **Run test fix and full retest through certification**: Repeat representative/adversarial suites to green on the authorized target, retain sanitized evidence and unresolved limits, and obtain required human review before promotion.

## CO-08.02 — Record acceptance and verify complete final teardown

- **Consolidate acceptance evidence and exact disposal inventory**: Record immutable artifacts, tests, timings, human decisions and the precise owned resource/data set before final teardown.
- **Verify authorized final teardown and lab coexistence**: At exact-run confirmation remove only disposable state/credentials/access, prove sibling T7 documents and retained evidence survive, and rerun lab regression checks before Test/Demo promotion.

## CO-08.03 — Maintain the future AWS/EKS and artifact-publication backlog

- **Refine deferred AWS/EKS certification environment**: Separately resume CO-08.03 with exact account/region/owner, then-current cost estimate, approved ceiling or verified credits, billing alerts, TTL, teardown and retained-data rules; current out-of-pocket ceiling is $0 and no AWS resources are authorized This task is refinement only and remains deferred; it authorizes no activation, paid service or resource creation.
- **Refine deferred Artifact publication and promotion**: Public GHCR image/Helm publication, signing, SBOM/provenance/attestation and gated promotion require exact repositories, identities, retention, security policy and separate authorization; current CI validates only This task is refinement only and remains deferred; it authorizes no activation, paid service or resource creation.
- **Refine deferred Live public Ingress/TLS**: Exact controller/issuer/hostname, certificates/renewal, exposure and failure tests require re-entry approval; no DNS/TLS/Cloudflare changes are part of current lab validation This task is refinement only and remains deferred; it authorizes no activation, paid service or resource creation.
- **Refine deferred Managed secrets and workload identity**: Environment-specific backend/identity/controller integration requires supported capability/cost and least-privilege decisions; this does not change accepted protected SMTP files or the gated NAS/1Password backup-key plan This task is refinement only and remains deferred; it authorizes no activation, paid service or resource creation.
- **Refine deferred Storage snapshots, expansion and managed DR**: Certify an approved storage backend, encryption/consistency, retention, off-site custody and restore permissions; no current PVC snapshots, live migration, automatic expansion or failover This task is refinement only and remains deferred; it authorizes no activation, paid service or resource creation.
- **Refine deferred Multi-replica/multi-zone availability**: Requires a separately accepted state architecture, failure domains, PDB/autoscaling and compatibility plan; current API remains a single SQLite writer This task is refinement only and remains deferred; it authorizes no activation, paid service or resource creation.
- **Refine deferred Sprint 8 live journeys**: Remain incomplete and independently disabled pending identity/contracts, credentials, persistent claims/restart recovery, adapters, schedules and separate activation authority This task is refinement only and remains deferred; it authorizes no activation, paid service or resource creation.
- **Refine deferred Advanced email integration**: SMTP OAuth, provider HTTP API adapters, hot reload and portal settings editing wait for a separately accepted need; no provider or account selected This task is refinement only and remains deferred; it authorizes no activation, paid service or resource creation.
- **Refine deferred Additional lab or client scope**: llmserver backup/catalog inclusion, other volumes, a future cloud DB Manager and hosted multi-tenancy require their own scope/access/cost decisions; laptop DBVisualizer access remains a supported tunnel requirement This task is refinement only and remains deferred; it authorizes no activation, paid service or resource creation.

## CO-09.01 — Define the typed email-delivery interface and deployment configuration contract

- **Define typed provider-neutral SMTP deployment inputs**: Specify explicit unconfigured/invalid/enabled states, TLS/authentication, sender/recipients and protected read-only credential file references without a vendor or mailbox default.
- **Test secret-file validation and controlled restart procedure**: Reject absent/invalid/permissive references and contents, prove sanitized portal status and document exact delivery-owner restart/authentication verification; no settings editor or fallback secret source.

## CO-09.02 — Implement configurable SMTP behind the email-delivery interface

- **Implement verified-TLS SMTP and bounded attempt outcomes**: Use dedicated synthetic credentials and one 60-second deadline across DNS/connect/TLS/auth/submission/final response; classify failure and uncertain acceptance explicitly.
- **Test durable bounded retries and controlled credential activation**: Exercise eight-attempt/24-hour limits, increasing waits, cancellation, possible duplicates and delivery-owner restart with preserved state; no live sending, OAuth/API adapter or credential-manager requirement.

## CO-09.03 — Connect rotation reminders to portal state and saved email deliveries

- **Persist reminder identity, deadlines and portal due state**: Use separate notifications.sqlite; preserve 14/7/1-day and daily-overdue rules, deployment recipients, original deadline, attempt count and next retry across restarts.
- **Test expiry, rotation suppression and restored retry reconciliation**: Use 5/15-minute and 1/2/4/6/8-hour successive waits; reject a ninth/late attempt, retain possible duplicates and 30-day completed history, and reconcile restores with sending disabled.

## CO-09.04 — Verify configuration portability, isolation, and delivery failure behavior

- **Verify two independent SMTP deployment configurations**: Exercise generated configurations without application edits or cross-deployment credential/recipient leakage; reject invalid TLS, revoked credentials and incomplete setup.
- **Exercise delivery persistence and recovery failure boundaries**: Test lost acceptance responses, timeout/expiry/exhaustion, restarts, SQLite locks/full/corrupt state and restored consumed budgets; prove no blind replay, secret leakage or false inbox-delivery claim.

## Dependency mapping

Blocks links follow the source delivery sequence and explicit prerequisites. Conditional live execution/activation permissions stay in descriptions rather than blocking unrelated offline source work.

- CO-01.04 blocks CO-03.01.
- CO-03.01 blocks CO-02.01.
- CO-02.01 blocks CO-02.05.
- CO-02.05 blocks CO-02.02.
- CO-02.02 blocks CO-02.03.
- CO-02.02 blocks CO-02.04.
- CO-05.01 blocks CO-05.03.
- CO-05.02 blocks CO-05.03.
- CO-06.05 blocks CO-06.01.
- CO-06.01 blocks CO-06.02.
- CO-06.01 blocks CO-06.03.
- CO-06.01 blocks CO-06.04.
- CO-07.01 blocks CO-07.02.
- CO-07.01 blocks CO-07.03.
- CO-09.01 blocks CO-09.02.
- CO-09.01 blocks CO-09.03.
- CO-09.02 blocks CO-09.03.
- CO-09.03 blocks CO-09.04.
- CO-08.01 blocks CO-08.02.
- CO-02.02 blocks CO-08.01.
- CO-02.03 blocks CO-08.01.
- CO-02.04 blocks CO-08.01.
- CO-03.02 blocks CO-08.01.
- CO-03.03 blocks CO-08.01.
- CO-03.04 blocks CO-08.01.
- CO-04.01 blocks CO-08.01.
- CO-04.02 blocks CO-08.01.
- CO-04.03 blocks CO-08.01.
- CO-04.04 blocks CO-08.01.
- CO-05.01 blocks CO-08.01.
- CO-05.02 blocks CO-08.01.
- CO-06.02 blocks CO-08.01.
- CO-06.03 blocks CO-08.01.
- CO-06.04 blocks CO-08.01.
- CO-07.02 blocks CO-08.01.
- CO-07.03 blocks CO-08.01.
- CO-09.04 blocks CO-08.01.
