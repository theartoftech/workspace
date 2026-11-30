# Workspace Monitor Cloud Operations Threat Model

Status: threat-model supplement for the multi-sprint [cloud-operations work plan](cloud-operations-work-plan.md). This framing change grants no new infrastructure or persistent-data mutation authority.

This repository-scoped model supplements, and does not replace or modify, the [Sprint 8 safe synthetic journeys threat model](sprint-8-threat-model.md). Sprint 8 remains in progress. This model covers the existing Workspace Monitor runtime plus the proposed cloud delivery, backup, restore, upgrade, rollback, and disaster-recovery surfaces.

## Overview

Workspace Monitor is an authenticated operational portal and same-origin API for a development lab. It aggregates a versioned service catalog, Gatus reachability evidence, Prometheus metrics, Kubernetes topology and bounded logs/events, persistent incident operations, Cloudflare Access identity and authorization audit, private PostgreSQL observability, and a disabled synthetic-journey foundation.

The current primary runtime is one Docker Compose deployment on the lab host. A pinned monitoring Helm dependency chart exists, but it does not deploy the portal/API and is not yet a certified cloud application release. The cloud-operations program proposes a second, isolated Kubernetes deployment path while preserving the Docker Compose lab profile until an explicit replacement decision is made.

Assets requiring protection include:

- portal and monitoring availability, truthful source state, and alert integrity;
- the catalog, incident history, alert evidence, incident audit, and authentication audit;
- Cloudflare Access role mappings, Kubernetes credentials, database credentials, TLS material, external-secret references, signing keys, and workload identities;
- CPQ Demo and Test PostgreSQL data and PVCs, plus any approved Grafana, Prometheus, Gatus, and future journey evidence;
- immutable container and Helm artifacts, source provenance, SBOMs, signatures, attestations, promotion approvals, and rollback references;
- encrypted backups, backup manifests, restore authorization, retention locks, and off-site custody;
- cloud accounts, clusters, namespaces, registries, object stores, DNS/TLS configuration, billing controls, and audit logs; and
- the existing Docker Compose lab runtime while the cloud path is incomplete, unavailable, or disabled.

## Threat Model, Trust Boundaries, and Assumptions

### Trust boundaries

1. **Browser to Cloudflare Access and origin.** The browser is attacker-controlled. Cloudflare configuration remains external to this repository, and the origin must continue to validate the signed application assertion and enforce server-side roles. Ingress or TLS changes must not create a route around that validation.
2. **Developer workstation and source control to CI.** Pull requests, dependency metadata, build scripts, chart values, and generated artifacts are developer-controlled but must be treated as untrusted until tests and policy gates pass. CI runners must not inherit broad cloud or production credentials.
3. **CI to registry and chart repository.** A build may publish only immutable, content-addressed artifacts with provenance. A mutable tag is never sufficient promotion or rollback identity.
4. **Promotion controller to target cluster.** Cluster, account, region, namespace, release, environment, chart digest, and image digests are operator-controlled inputs that require exact preflight evidence and production-like confirmation. Kubeconfig defaults are not authorization to deploy.
5. **Ingress and network edge to portal/API.** Only the approved portal endpoint may be exposed. Grafana, Prometheus, Gatus, exporters, Kubernetes tools, databases, and backup endpoints remain private unless separately approved.
6. **Workloads to Kubernetes API and monitoring providers.** Each workload receives a dedicated service account with only required verbs, resources, and namespaces. A browser never chooses arbitrary Kubernetes resources, PromQL, URLs, methods, or log paths.
7. **Workloads to external-secret backend.** Kubernetes manifests contain references and policy, never secret values. Missing, stale, malformed, or unauthorized material must fail closed rather than produce empty credentials or a healthy status.
8. **Application to persistent storage.** Catalog/configuration is versioned. Incident and authentication SQLite databases, Gatus SQLite, Prometheus, Grafana, and any later journey ledger have different consistency and retention needs. An upgrade must declare schema compatibility before mounting existing data.
9. **Database backup tooling to CPQ PostgreSQL.** PostgreSQL backup credentials and operations require a separate least-privilege contract. A backup or restore must not restart, replace, expose, or mutate the current accepted database Pods/PVCs except within a separately approved maintenance and restore procedure.
10. **Backup producer to off-site custody.** Backup content and metadata cross into a higher-impact confidentiality boundary. Encryption keys must be independent of the cluster being protected, and restore authorization must be separate from routine backup execution.
11. **Restore controller to isolated target.** Restore targets are untrusted until exact identity, emptiness, isolation, and version compatibility are proven. The default restore target is a new isolated namespace or database, never the current live target.
12. **Cloud control plane to billing and teardown.** Provisioning, retention, teardown, and backup custody cross an availability and cost boundary. Teardown must not infer permission to delete retained data or backups.

### Actors and controlled inputs

- External attackers control unauthenticated HTTP requests, DNS traffic, public TLS handshakes, provider responses, timing, and denial-of-service pressure.
- Authenticated Viewers, Operators, and Administrators control only the actions already authorized by the origin-enforced role model. Administrator does not imply cluster, secret, backup, restore, or cloud-account authority.
- A compromised browser may attempt direct API calls, cross-site mutations, evidence poisoning, or source-tool access.
- Developers control source changes and proposed dependency versions but do not automatically control promotion.
- CI jobs and third-party actions are partially trusted execution environments and potential supply-chain attackers.
- Deployment operators control reviewed environment selections and confirmations. They may still make mistakes, use a stale context, or act on misleading output.
- Cluster workloads and providers may be compromised and return malformed, oversized, stale, sensitive, or cross-environment data.
- Backup and restore operators may have access to restricted application and identity data but do not automatically have authorization to overwrite live systems.

### Assumptions and open boundaries

- Accepted design choices are recorded in the [decision register](cloud-operations-decisions.md) and [current work plan](cloud-operations-work-plan.md); their acceptance does not establish implementation, runtime verification, or execution authority. Earlier blanket assumptions that these choices were undecided are superseded by the following boundaries.
- GitHub Actions is selected for validation only, on pull requests to `main`, pushes to `main`, and manual dispatch, with GitHub-hosted read-only runners and no secrets, lab access, deployment, or package publication (S9-D011–019). Hosted execution evidence is required before CI acceptance; branch protection follows proven checks and separate authorization.
- The disposable local target is single-node `kind` in Lima, with image-only encryption on the T7, a 200 GiB image maximum, at most 6 GiB RAM/four CPUs, a version-pinned local-path provisioner, retained RWO storage, a separate 1 GiB application request, and a 20 GiB aggregate supporting-data budget (S9-D003/004/020/021/025/049–054, CO-D104). Exact native admission, backing paths, tool pins, per-volume allocations, quota enforcement, provisioning, and teardown require their own implementation evidence and action-specific authority.
- Recovery scope, per-data-class RPO/RTO, seven-day tiered operational retention, encryption before transfer to the existing Synology NAS, independent 1Password key custody, lab ownership, and monthly timed isolated restore exercises are accepted policies (S9-D055, CO-D057–076/079–082/101–103). Exact NAS/account/access readiness and recovery contracts remain gated by CO-06.05 and CO-D077/102; accepted objectives are not proven recovery capabilities and authorize no live data copy, backup, restore, credential creation, or activation.
- AWS remains the future managed-cloud target with an absolute $0 current out-of-pocket ceiling and no AWS account/resource creation (S9-D005/007). EKS, public registry publication/signing/promotion, cloud identities/secret backends, ingress/TLS, cloud storage/backup services, and a DR target remain outside current execution scope and require the applicable separate decisions, readiness evidence, and authorization.
- The current Cloudflare Tunnel, Access, DNS, and public routing remain outside repository ownership.
- The Docker Compose lab profile remains supported and available during cloud-path work.
- The existing Sprint 8 journeys remain independently disabled. Their live identities, persistence, schedules, and mutations are outside the cloud-operations program unless explicitly added to cloud certification.
- The initial Kubernetes application release should run one API replica while it uses SQLite. Horizontal API replicas require an approved shared-data architecture or a database migration; a shared RWO SQLite PVC is not an HA design.
- Cluster snapshots alone are not assumed to be application-consistent PostgreSQL backups.
- Missing evidence, missing credentials, failed backups, failed scans, and failed policy checks are explicit failures and never healthy or promotable states.

### Security and recovery invariants

- Exactly one immutable release identity binds source revision, image digests, chart digest, SBOM, vulnerability result, signature, attestation, and tested configuration.
- Production-like deployment accepts no floating image tag, unverified chart dependency, or registry tag as a rollback identity.
- Rendered manifests, diffs, diagnostics, CI output, evidence APIs, metrics labels, and support bundles contain no secret value or reusable assertion.
- Every deploy or restore preflight prints non-secret target identity and refuses ambiguity. Mutation requires exact environment and release confirmation distinct from a plan command.
- Restore defaults to a new isolated target, verifies that it is empty, and cannot overwrite a live namespace, PVC, or database without a separate destructive confirmation and maintenance boundary.
- Backup success requires a complete manifest, encryption, checksum verification, consistency evidence, bounded retention classification, and a successfully exercised restore. File creation alone is not success.
- SQLite backup captures a consistent database state through an approved online-backup or quiesced procedure; copying only the main file while WAL writes continue is prohibited.
- PostgreSQL backup uses a version-compatible native logical or physical procedure with explicit consistency and WAL requirements. PVC file copying is not accepted as a database backup.
- Rollback preserves all approved persistent data and validates schema compatibility before mounting it. An application rollback may be blocked when a forward-only schema migration has occurred.
- Network policy denies unapproved ingress and egress. Required monitoring and identity traffic is allowlisted and tested for both availability and isolation.
- External-secret failure prevents the dependent workload from becoming Ready. Empty substitution or use of a previous untracked value is prohibited.
- Teardown deletes only resources labeled with the exact approved ephemeral environment identity and never deletes retained backups, shared DNS, shared registries, or unrelated namespaces.
- The cloud path cannot stop, replace, reconfigure, or become a dependency of the current Docker lab profile before separate acceptance.

## Attack Surface, Mitigations, and Attacker Stories

### Software supply chain and promotion

Relevant attacks include dependency substitution, compromised CI actions, untrusted pull-request code stealing credentials, tag drift, unsigned artifacts, promotion of a different digest than the tested artifact, and rollback to an unavailable or vulnerable image. Existing mitigations include locked npm dependencies, digest-pinned Docker base images, locked Helm dependency versions, strict tests, content-derived Docker lab candidates, and exact deploy confirmation. There is currently no CI workflow, OCI promotion contract, SBOM, signature, attestation, registry retention policy, or automated vulnerability gate.

Required controls include workload-identity federation rather than long-lived CI credentials; build-once/promote-by-digest semantics; pinned CI actions; least-privilege registry repositories; independent approval for production-like promotion; signed image and chart verification; artifact retention that preserves the current and rollback releases; and negative tests proving an untested or mismatched digest cannot deploy.

Attacker story: a compromised build step pushes benign content to a tested tag and later replaces the same tag with malicious content. Digest-bound promotion and admission verification reject the changed artifact.

### Deployment target confusion and partial upgrade

Relevant attacks and operator failures include using the wrong kube-context, account, namespace, release, or values overlay; Helm hooks changing data before readiness fails; and an atomic application rollback mounting a now-incompatible database. Existing scripts validate names, require exact confirmation, use Helm `--atomic`, and deliberately omit uninstall/PVC deletion. They do not yet bind confirmation to an account/cluster UID, artifact digest, values digest, or schema compatibility contract.

Attacker story: a poisoned kubeconfig changes the current context while a production confirmation still matches the namespace string. The guarded deploy must compare the approved cluster identity, account, namespace, and release tuple before mutation and reject the mismatch.

### Ingress, TLS, RBAC, and network policy

Relevant attacks include exposing internal tools or databases, bypassing Cloudflare Access, trusting the wrong issuer or hostname, granting cluster-wide list/watch/mutation, lateral movement from the portal/API, and blocking required monitoring traffic so unavailable evidence appears healthy. Existing origin authorization, loopback-only Compose bindings, bounded Kubernetes RBAC, private PostgreSQL exporters, read-only containers, dropped capabilities, and explicit no-data behavior reduce impact.

Required controls include one approved ingress surface, verified TLS hostname and issuer, no public source-tool Services, namespace-scoped service accounts, default-deny ingress and egress, explicit DNS/identity/provider/monitoring egress, NetworkPolicy tests from allowed and denied Pods, Pod Security Admission labels, seccomp, non-root execution, read-only roots, bounded resources, and disruption/availability settings consistent with storage.

Attacker story: an innocent values override changes Grafana to `LoadBalancer`. Schema validation, rendered-manifest policy, and exposure tests block the release before it reaches a cluster.

### Secrets and identity

Relevant attacks include secret values in values files, rendered manifests, CI logs, shell tracing, image layers, diagnostics, metrics, backup manifests, or Terraform/Helm state; an external-secret outage becoming an empty password; and a cloud administrator silently gaining application Administrator privileges. Existing file-mounted lab secrets, strict ownership/mode checks, secret-free archives, bounded Access role mappings, and response redaction are strong local controls.

Required controls include an approved external-secret backend and workload identity, environment-specific secret references, policy checks that render with placeholders but never values, rotation/revocation procedures, fail-closed readiness, separate backup-key custody, and tests that inject missing, malformed, stale, and unauthorized references.

Attacker story: a troubleshooting command renders all Helm values and uploads the output. The design must make value rendering secret-free by construction, and diagnostics must redact secret identifiers when even their names are sensitive.

### Persistent data, backup, restore, and disaster recovery

Relevant attacks and failures include inconsistent SQLite copies, PostgreSQL backups without required WAL, unencrypted or incomplete backups, ransomware or cluster compromise reaching both data and keys, restore into the wrong target, malicious backup content, version incompatibility, retained sensitive data after teardown, and an untested backup that cannot restore. Existing SQLite WAL/full-synchronous settings and explicit schema-version failures protect runtime integrity but are not backup procedures. No restore has been exercised.

Required controls include per-data-class RPO/RTO, encrypted and checksummed backup manifests, independent retention/custody, native consistency mechanisms, restore-only credentials where possible, a new isolated target by default, network isolation, malware and schema validation before use, timed restore exercises, application-level evidence verification, and separate authorization for teardown and backup deletion.

Attacker story: an operator selects the Demo backup but the current context points to Test. The restore preflight must compare backup environment identity, target cluster/namespace/database identity, and an explicit restore ticket before any write.

### Availability, observability, and cost

Relevant failures include single-node local storage loss, API SQLite preventing horizontal replicas, network policies hiding evidence, alerting depending on the component it monitors, exhausted PVCs, runaway image/build cache, forgotten cloud environments, and teardown deleting shared data. Existing bounded resources and retention, partial-source semantics, disabled-by-default journeys, and separation of monitoring sources limit cascading failure.

Required controls include capacity alerts, backup-age and restore-age evidence, artifact and cloud-resource retention, expiry labels, billing alerts, automated non-destructive inventory, explicit teardown approval, independent health evidence where justified, and a documented degraded lab fallback.

Current scope decision S9-D007 sets an absolute $0 AWS out-of-pocket ceiling and defers EKS certification. The cloud-operations program therefore creates no AWS account or resource. The AWS threats and controls remain design requirements for the future-work bucket and must be re-evaluated against then-current services, prices, and authorization before provisioning.

Current scope decision S9-D011 also limits GitHub Actions to validation only. Current CI has no package-write or deployment authority, publishes no deployable image or chart, and cannot reach or mutate the lab. GHCR publication, signing, promotion, and deployment threats remain future-work design requirements and require re-evaluation before those permissions are introduced.

Decision S9-D012 further restricts current CI to GitHub-hosted runners with read-only repository permission and no secrets, self-hosted runner, lab credentials, or lab network access. Pull-request code therefore cannot cross into the lab trust boundary. Scheduled runs are disabled, and manual dispatch provides validation only.

Decision S9-D013 requires protected `main` after the validation workflow is proven. Missing, pending, stale, cancelled, or failed required checks and direct pushes must not merge. Protection cannot safely be enabled before its check names exist and pass, and any emergency bypass must be explicit, audited, bounded, and separately decided.

Decision S9-D014 permits only the repository owner to bypass protection when CI or the repository workflow itself is broken. The bypass cannot waive a failed application, security, coverage, or artifact-integrity result and requires a recorded reason and commit, complete passing local validation, retained GitHub audit evidence, and a follow-up repair pull request. Routine urgency is not an emergency condition.

Decision S9-D015 makes deterministic source, test, coverage, build, image-build, Helm, and secret-signature results mandatory before merge. A skipped, missing, incomplete, unavailable, or unparseable required result is a failure rather than an implicit pass. Disposable validation images cannot be promoted or retained as release artifacts.

Decision S9-D016 blocks every Critical vulnerability and each High vulnerability without a current owner-accepted exception. High exceptions must identify the package/version, exposure analysis, compensating control, owner, and expiration. Known-exploited vulnerabilities, credential exposure, and remotely exploitable application findings cannot be excepted. Medium and Low findings remain visible, and failed or unavailable scanning fails closed.

Decision S9-D017 reduces CI supply-chain drift by pinning every Action to a full commit SHA and every downloaded tool to an exact version with checksum verification where available. Unverified pipe-to-shell installation and automatic dependency-update merging are prohibited. Dependabot proposals remain untrusted changes and must pass normal review and complete validation.

Decision S9-D018 retains only sanitized validation reports for 30 days and treats workflow logs and artifacts as public. CI must not upload images, compiled bundles, caches, credentials, databases, volumes, environment dumps, or unrestricted logs. Permanent acceptance evidence is small, redacted, and versioned; missing or malformed required evidence fails closed.

Decision S9-D019 requires license classification for production and development dependencies. Common permissive licenses may pass automatically; unknown, missing, non-commercial, source-available-only, SSPL, and AGPL results block; GPL, LGPL, MPL, dual, and custom terms require documented human review. Scanner failure or unclassified evidence fails closed, and automated classification is not treated as legal advice.

Decision S9-D020 prevents local resource exhaustion and unintended lab coupling by prohibiting a duplicate full stack. Only minimum components run for each test; explicit lightweight simulations handle failure/mutation/destructive cases, and live-lab integration is read-only through exact temporary tunnel contracts. A tunnel must bind only to loopback or the isolated Lima network, never the LAN/public network, and must have a fixed source, destination, purpose, timeout, health check, owner, and verified teardown. GitHub Actions cannot receive lab credentials or tunnel access.

Decision S9-D021 caps Lima at 6 GiB RAM and 4 CPU cores with one active validation profile. Elevated host memory pressure prevents startup, approaching the VM limit stops the run with bounded diagnostics, and no automation may increase capacity or weaken workload limits or security settings. Resource exhaustion is an explicit failed test requiring sequencing or redesign.

Decision S9-D022 limits live integration to temporary SSH tunnels for the lab-loopback Prometheus and two Gatus APIs plus exact CA-verified egress to the existing read-only Kubernetes API. TLS verification cannot be weakened, and Workspace Monitor validation has no direct tunnel to an application, database, Grafana, or exporter. Tunnel preflight must reject an unexpected listener, destination, route, certificate, identity, or port before enabling provider traffic.

Decision S9-D023 exposes only the temporary portal through a laptop-loopback `kubectl port-forward`. Local Ingress, provider/source-tool forwarding, `LoadBalancer`, `NodePort`, host networking, LAN listeners, certificate/DNS creation, Cloudflare mutation, and lab-route changes are prohibited. Optional Ingress/TLS manifests are tested without live installation; the future certification boundary must re-evaluate controller, issuer, hostname, renewal, and exposure threats.

Decision S9-D024 keeps local authentication fail-closed and prohibits an authentication-disabled development mode. An on-demand test issuer uses a per-run in-memory key and synthetic identities only while automated role and invalid-token tests run. It has no real identity, password, persistence, Cloudflare material, or externally reachable listener and is removed afterward. Templates and runtime checks must reject this profile with non-validation environment identity, Ingress, LAN exposure, persistent storage, or an unexpected audience/issuer.

Decision S9-D025 encrypts only the dedicated validation disk-image container. The surrounding T7 exFAT filesystem and all existing documents are explicitly out of scope and remain unencrypted and untouched. The passphrase stays in macOS Keychain, and every image operation must validate the exact path and mounted-volume identity. Whole-drive encryption/reformatting/repartitioning, sibling-file mutation, broad `/Volumes/T7` targets, unresolved paths, and recursive cleanup outside the validated image are prohibited.

Decision S9-D026 prohibits real credentials in the disposable local environment. Each run generates synthetic secrets inside the encrypted validation image and deletes them with the environment; existing Compose secret files remain unchanged. Cloudflare, PostgreSQL, human, and cloud credentials cannot enter the image, manifests, CI, or evidence. Temporary Kubernetes and SSH-tunnel identities are separate, read-only, allow-listed, time-bounded integration capabilities whose creation, use, expiry, and teardown must be verified without exposing their values. No real external-secret backend or controller is installed for current local validation.

Decision S9-D027 keeps the application chart independent of secret-backend technology. It accepts only references to pre-existing Kubernetes Secret names and keys and cannot render or create credential values. Local synthetic Secret provisioning and any future external-secret controller, CSI provider, workload identity, or cloud backend operate outside the application Helm release. This prevents application upgrades or rollbacks from deleting, replacing, disclosing, or silently changing credential ownership.

Decision S9-D028 makes secret failure fail closed without turning every provider fault into a process crash. Preflight rejects missing, malformed, incomplete, and wrong-namespace references. Critical identity loss makes the API unready and protected operations unavailable; a source credential failure instead produces explicit unavailable evidence and cannot contribute healthy status. Liveness remains available for bounded diagnostics when the process is functioning. Rejected, revoked, expired, empty, synthetic-fixture outside validation, unauthenticated, previous untracked, and indefinitely cached values cannot become fallbacks; replacement requires verified reload or controlled rollout evidence.

Decision S9-D029 records AWS Secrets Manager, a separately managed External Secrets Operator, and EKS Pod Identity as the preferred future AWS integration. Namespace-scoped stores and exact environment-path IAM roles limit blast radius, while separate application, monitoring, backup, and restore roles prevent authority collapse. Static AWS keys and cluster-wide stores are prohibited without a later exception review. The design remains unimplemented and must be revalidated for supported versions, controller supply-chain risk, IAM behavior, and cost before any future authorization.

Decision S9-D030 retains a seven-day lab inventory token and now uses an installed daily host-local timer that rotates at day five so validation and recovery have a two-day margin. The privileged workflow proves the replacement token's exact read-only permissions and API usability before atomically replacing the current file, then recreates only `inventory-api` and verifies source recovery. Failure before replacement cannot disturb the valid credential or running API; later failure restores the prior file and attempts bounded container recovery. Token material is prohibited from arguments visible to other users, logs, diagnostics, Git, and CI. Timer compromise, permission expansion, partial replacement, restart failure, repeated renewal, silent expiry, Kubernetes denial exit semantics, and runtime-tool confinement are mandatory adversarial cases. The 2026-09-20 live exercise demonstrated safe rollback for both an RBAC-check interpretation defect and Snap Compose confinement before completing a verified rotation through the direct versioned Compose executable.

Decision S9-D031 limits temporary Workspace Monitor validation credentials and tunnels to eight hours, with earlier termination on completion, failure, cancellation, sleep, connectivity loss, or teardown. Indefinite background processes and automatic renewal are prohibited. Preflight must detect stale listeners, credentials, processes, and ownership markers rather than inheriting them, while teardown proves their removal without retaining values. Re-entry after timeout requires a fresh explicit run and new material. The operator-controlled DBVisualizer tunnel remains separately governed.

Decision S9-D032 makes local Secret bootstrap a versioned, plan-first operation rather than manual YAML editing. Exact image, volume, runtime, cluster, context, namespace, and run ownership checks precede generation. Cryptographically random values flow directly to the Kubernetes API with tracing disabled and cannot appear in process arguments, history, temporary files, logs, values, or renders. Labels constrain rollback and teardown to exact-run objects. Wrong-target confirmation, symlink/path substitution, tracing re-enable, partial creation, duplicate ownership, malformed key sets, interrupted cleanup, and evidence leakage are mandatory adversarial cases.

Decision S9-D033 keeps detailed secret-lifecycle audit within the encrypted disposable image and destroys it with the environment. Only a successful final certification run yields a permanent redacted repository record, limited to revision/run identity, logical categories, outcomes, timestamps, tool versions, and teardown proof. Values, reusable assertions, low-entropy hashes, Secret data, backend paths, tokens, cookies, personal identity, and unrestricted output are prohibited. Lab renewal metadata is bounded to 30 days on the host. Audit tampering, metadata re-identification, failed-run residue, premature deletion, and false teardown proof are mandatory tests.

Decision S9-D034 intentionally provides no recovery path for local synthetic Secrets. No backup, export, escrow, second passphrase, recovery file, or cloud copy exists; lost or corrupt material abandons the disposable run. The image passphrase remains only in macOS Keychain, so loss can affect the validation image but not sibling T7 content, lab systems, or source. Backup paths must prove they exclude credentials. Passphrase disclosure, Keychain lookup ambiguity, unintended export, backup inclusion, wrong-image unlock, and claims of recoverability are mandatory failure cases. Future AWS and backup-key recovery remain separately governed.

## Data Classification

| Class | Workspace Monitor examples | Minimum handling |
| --- | --- | --- |
| Restricted | Database contents and dumps, credentials, tokens, role mappings, Access assertions/cookies, backup encryption keys, secret-backend values, copied real lab data | Encrypted in transit and at rest, least privilege, no logs/rendered manifests, independent restore authorization, bounded retention and audited deletion |
| Confidential | Authentication audit, incident audit/reasons, encrypted backup manifests, cluster/account topology, identity metadata, detailed administrative logs | Authenticated role-scoped access, encryption, bounded retention, no public exposure, redacted diagnostics |
| Internal | Catalog, sanitized monitoring evidence, low-cardinality metrics, bounded redacted logs/events, artifact metadata, cost estimates | Authenticated access unless explicitly approved, integrity checks, no secret or personal values |
| Public | `/healthz`, explicitly approved public documentation, published artifact signatures/SBOMs when policy allows | Must reveal no protected evidence, version-sensitive exploit detail, identity, or infrastructure secrets |

Backups inherit the highest classification of any included data. Encryption does not downgrade classification.

## Failure Taxonomy

| Class | Required behavior |
| --- | --- |
| Target identity failure | Refuse mutation; report the non-secret mismatch and require a new reviewed plan |
| Artifact identity/signature failure | Refuse build promotion, deployment, and rollback |
| Vulnerability/policy gate failure | Refuse promotion unless an explicit, scoped, expiring exception is recorded |
| Secret resolution failure | Workload remains unready; no empty value, fixture, or previous untracked fallback |
| Ingress/TLS/RBAC/network failure | Fail certification; preserve existing lab monitoring and expose no new endpoint |
| Partial Helm upgrade | Roll back only application resources when safe; preserve PVCs and report schema/rollback state explicitly |
| Schema incompatibility | Refuse startup or rollback before writing; require an approved migration/recovery path |
| Backup consistency/encryption/checksum failure | Mark backup failed and non-restorable; never promote it to retention custody |
| Restore target ambiguity or non-empty target | Refuse restore before any write |
| Restore validation failure | Keep the isolated target unavailable to users; preserve evidence for bounded review |
| Missing/stale backup or monitoring evidence | Explicit unavailable/stale state and alert; never healthy |
| Cost/expiry policy failure | Block new environment promotion and raise an ownership action; do not delete data implicitly |
| Teardown scope mismatch | Refuse teardown; retained backup and persistent-data deletion always requires separate authority |

## Severity Calibration (Critical, High, Medium, Low)

- **Critical:** unauthenticated public or cross-environment access to a database or backup; exposure of reusable cloud/cluster/database credentials; arbitrary cluster mutation from the portal; restore or teardown that destroys current CPQ/PostgreSQL/PVC data; supply-chain compromise that can promote a malicious artifact to a production-like target without an independent gate.
- **High:** a database, exporter, Prometheus, Grafana, Kubernetes tool, or secret endpoint exposed beyond its approved private boundary; wrong-cluster deployment or restore with restricted-data access; unsigned/tag-drifted promotion; backup encryption or authorization bypass; rollback that corrupts incident/authentication data; NetworkPolicy or RBAC that permits unintended lateral movement.
- **Medium:** bounded loss of monitoring history within an accepted RPO; stale backup or restore evidence; a failed external secret or monitoring source shown ambiguously but not as healthy; excessive artifact/cloud retention that creates material cost without data exposure; confidential operational metadata in an administrator-only diagnostic artifact.
- **Low:** inaccurate non-security cost estimates, cosmetic runbook defects, harmless label drift, or timing precision errors that do not affect target selection, authorization, data integrity, restore correctness, exposure, or alert state.

Severity rises when an issue crosses environment boundaries, reaches restricted data, changes persistent state, bypasses an independent approval, or affects the only viable recovery copy. It falls when exploitation requires already-approved cluster-admin and backup-deletion authority and no privilege, confidentiality, integrity, availability, recovery, or cost boundary is crossed.

Repository: https://github.com/theartoftech/workspace.git
Version: candidate-bedf923ac6f6dae57266e745629578b35a3d3fc5ef76dab3c9030ff8d7a9382f
