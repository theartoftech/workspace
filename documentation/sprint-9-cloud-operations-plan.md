# Sprint 9 Cloud Operations Discovery and Decision Record

Status: Sprint 9 decision and architecture phase in progress; no infrastructure or persistent-data mutation is authorized.

Date: 2026-08-18

## Review gate

Sprint 8 is not complete. Its disabled foundation is implemented, tested, and deployed, but live identities, adapters, persistent replay/restart safety, schedules, and mutations are not implemented or accepted.

Decision accepted 2026-08-18: defer Sprint 8 live activation from Sprint 9 cloud certification while keeping Sprint 8 open as a separately governed backlog item. Cloud certification must prove that disabled journeys remain isolated and do not affect existing monitoring. It must not create identities, credentials, schedules, provider adapters, persistence, or live data.

This explicit deferral satisfies the preceding-sprint review gate and allows Sprint 9 to enter its decision and architecture phase. It does not authorize infrastructure or persistent-data mutation.

## Decision log

| ID | Date | Decision | Status | Effect |
| --- | --- | --- | --- | --- |
| S9-D001 | 2026-08-18 | Defer Sprint 8 live journey activation from Sprint 9 while keeping Sprint 8 open and all journeys disabled | Accepted | Sprint 9 may proceed; journey identities, credentials, adapters, persistence, schedules, mutations, deployment, and acceptance remain separately governed Sprint 8 work |
| S9-D002 | 2026-08-18 | Keep CPQ Demo and Test PostgreSQL permanently cluster-only; use an on-demand encrypted tunnel for DBVisualizer | Accepted | Demo `LoadBalancer` exposure must be removed in a separately verified change; future cloud DB Manager access must be in-cluster or through approved private networking |
| S9-D003 | 2026-08-19 | Use a disposable local `kind` cluster with dedicated Lima runtime storage on the external T7 SSD; test/fix/retest to green, then completely tear down before Test/Demo promotion | Accepted | Store heavyweight state in a grow-on-demand APFS disk image on the exFAT T7 without reformatting it; retain only versioned artifacts and redacted certification evidence after teardown |
| S9-D004 | 2026-08-19 | Set the T7 validation APFS disk image maximum capacity to 200 GiB | Accepted | The image grows with actual use up to 200 GiB and is deleted with the disposable environment; no T7 reformat or unrelated-file change is allowed; S9-D025 adds image-only encryption |
| S9-D005 | 2026-08-19 | Use AWS as the future managed-cloud certification target | Accepted | AWS is the planned future target, but this does not authorize or require an AWS environment in the current sprint |
| S9-D006 | 2026-08-19 | Keep Docker Compose as the independent primary lab profile after Sprint 9 | Accepted | AWS is additive; lab operation, deployment, data, monitoring, identity, rollback, and recovery cannot depend on AWS or AWS credentials/connectivity |
| S9-D007 | 2026-08-19 | Set the current AWS out-of-pocket limit to absolute $0 and defer EKS certification to a future-work bucket | Accepted | Sprint 9 creates no AWS account or billable resource; local T7-backed validation remains in scope, while EKS certification requires a later cost review, explicit budget authorization, and separate infrastructure approval |
| S9-D008 | 2026-08-19 | Separate the Workspace Monitor application chart from the optional observability composition chart | Accepted | Application upgrades and rollbacks own only portal/API resources and approved application persistence; Prometheus, Grafana, Alertmanager, Blackbox, Gatus, exporters, and external monitored applications remain outside that release boundary |
| S9-D009 | 2026-08-19 | Manage Gatus and each environment's PostgreSQL exporter as independent Helm releases | Accepted | A versioned installer coordinates clean deployment while preserving separate credentials, persistence, health gates, upgrade/rollback histories, and failure boundaries for Gatus, Demo exporter, Test exporter, and the core observability release |
| S9-D010 | 2026-08-19 | Publish approved Workspace Monitor images and Helm packages as public GHCR artifacts | Superseded by S9-D011 | The proposal is retained for decision history; no GHCR publication was implemented or performed |
| S9-D011 | 2026-08-19 | Limit current GitHub Actions to validation only and defer GHCR publication, promotion, and deployment | Accepted | Sprint 9 CI may test, lint, type-check, build, scan, and validate Helm artifacts, but publishes no deployable package, has no package-write/deployment authority, and cannot mutate the lab; GHCR release publication and consumption move to future work |
| S9-D012 | 2026-08-19 | Run validation on pull requests to `main`, pushes to `main`, and manual dispatch using GitHub-hosted read-only runners | Accepted | No schedule, repository or package write, secrets, self-hosted runner, lab credential, or lab network access; newer runs may cancel obsolete in-progress runs for the same change |
| S9-D013 | 2026-08-19 | Protect `main` and require pull requests with passing validation before merge | Accepted | After the workflow is implemented and proven, normal changes use short-lived branches; direct pushes and merges with missing, pending, stale, cancelled, or failed required checks are rejected, while emergency bypass remains separately governed |
| S9-D014 | 2026-08-19 | Retain an owner-only emergency bypass for a broken CI or repository workflow | Accepted | Bypass requires a recorded reason and commit, a complete passing local validation record, and a follow-up repair pull request; it cannot waive failed application, security, coverage, or artifact-integrity gates and remains visible in GitHub audit history |
| S9-D015 | 2026-08-19 | Require all deterministic source, test, coverage, build, packaging, Helm, and secret checks before merge | Accepted | Missing or unavailable evidence fails closed; validation images are discarded, and asset-specific Helm gates become required with the change that introduces each asset |
| S9-D016 | 2026-08-19 | Block Critical vulnerabilities and unexcepted High vulnerabilities; report Medium and Low findings | Accepted | Scanner failure fails closed; High exceptions are documented, owned, justified, compensating-control-bound, and time-limited, while known-exploited, credential-exposure, and remotely exploitable application findings cannot be excepted |
| S9-D017 | 2026-08-20 | Pin Actions and downloaded CI tools immutably and review updates through pull requests | Accepted | Every Action uses a full commit SHA with a readable version comment; tools use exact versions and checksums where available; Dependabot may propose but never auto-merge updates; unverified pipe-to-shell installation is prohibited |
| S9-D018 | 2026-08-20 | Retain sanitized CI reports for 30 days and retain no deployable or runtime artifacts | Accepted | Logs/artifacts are treated as public; images, bundles, caches, credentials, databases, volumes, environment dumps, and unrestricted logs are not uploaded; permanent acceptance evidence is a small redacted repository record |
| S9-D019 | 2026-08-20 | Enforce a dependency-license allow, block, and manual-review policy | Accepted | Common permissive licenses pass; unknown, missing, non-commercial, source-available-only, SSPL, and AGPL licenses block; GPL, LGPL, MPL, dual, and custom licenses require a documented human review; scanner failure or unclassified results fail closed |
| S9-D020 | 2026-08-20 | Use a RAM-bounded hybrid local-validation model instead of duplicating the full lab stack | Accepted | Run only the minimum Workspace Monitor components needed per test; use explicit lightweight simulations for failure/mutation tests and exact temporary non-LAN tunnels for approved read-only live integration; every tunnel has a source, destination, purpose, timeout, health check, and verified teardown |
| S9-D021 | 2026-08-20 | Cap the disposable Lima environment at 6 GiB RAM and 4 CPU cores | Accepted | One validation profile runs at a time; elevated host memory pressure or approaching the VM limit stops/refuses the run; resources never increase automatically, and capacity failures require test sequencing or redesign rather than weakened workload limits or security settings |
| S9-D022 | 2026-08-20 | Limit live validation to provider-layer Gatus/Prometheus tunnels and exact TLS-verified Kubernetes API egress | Accepted | Temporary SSH tunnels reach only lab-loopback Prometheus and the internal/public-path Gatus APIs; Kubernetes uses the existing CA-verified endpoint and read-only identity; no Workspace Monitor tunnel targets applications, PostgreSQL, Grafana, or exporters |
| S9-D023 | 2026-08-20 | Expose only the temporary Workspace Monitor portal through a loopback port-forward | Accepted | Local Ingress is disabled; no provider/source tool, LoadBalancer, NodePort, LAN listener, Ingress controller, certificate, DNS, Cloudflare, or current lab route changes; optional Ingress/TLS manifests receive schema/render/policy tests and live certification remains future work |
| S9-D024 | 2026-08-20 | Keep local authentication fail-closed and use an on-demand ephemeral issuer only for automated auth tests | Accepted | The harness has no login, passwords, real identities, persistence, Cloudflare material, LAN/public listener, or permanent key; it tests synthetic roles and invalid-token cases through the production verification path, then is removed |
| S9-D025 | 2026-08-20 | Encrypt only the dedicated T7 validation disk-image container | Accepted | The T7 filesystem and all existing documents remain unencrypted and untouched; only the exact approved image and its mounted validation volume contain Lima/`kind` state, and path plus volume identity must be verified before every write or teardown deletion |
| S9-D026 | 2026-08-21 | Use only per-run synthetic secrets in the current disposable local validation environment | Accepted | Synthetic credentials exist only inside the encrypted validation image and are deleted with it; real lab, Cloudflare, PostgreSQL, and human credentials are prohibited; current Compose secrets remain unchanged; temporary read-only Kubernetes and tunnel identities remain separately bounded and verified |
| S9-D027 | 2026-08-23 | Keep the application Helm chart backend-neutral and require pre-existing Kubernetes Secret references | Accepted | The chart neither contains nor creates credential values; local validation provisions ephemeral synthetic Secrets separately, while a future integration layer may use an approved external backend/controller or CSI provider without changing application release ownership |
| S9-D028 | 2026-08-23 | Fail closed and scope readiness impact to the credential's responsibility | Accepted | Install/upgrade refuses invalid Secret references; critical identity failure makes the API unready, source-specific failure makes only that evidence unavailable, liveness remains diagnostic, and no empty, fixture, unauthenticated, stale, or indefinite cached fallback is permitted |
| S9-D029 | 2026-08-23 | Prefer AWS Secrets Manager, External Secrets Operator, and EKS Pod Identity for future AWS certification | Accepted future design | Use namespace-scoped stores and exact least-privilege environment roles with separate application, monitoring, backup, and restore authority; avoid static AWS keys and `ClusterSecretStore`; this does not authorize or install any AWS or Kubernetes resource |
| S9-D030 | 2026-08-24 | Retain a seven-day lab Kubernetes inventory token and automate safe renewal at day five | Implemented, installed, and live-tested 2026-09-20 | A daily host-local privileged timer rotates only at day five, validates exact read-only RBAC and a live read before atomic replacement, recreates only `inventory-api`, verifies source recovery, preserves the existing token on failure, emits visible failure evidence, and never exposes token material; live testing proved rollback for Kubernetes denial handling and a Snap Compose confinement failure before the direct Compose executable completed rotation |
| S9-D031 | 2026-08-24 | Limit temporary Workspace Monitor validation credentials and tunnels to eight hours | Accepted | Credentials and tunnels end earlier on completion, failure, cancellation, sleep, or teardown; cannot self-renew or run indefinitely; continuing requires a new session; startup rejects stale prior-run access and teardown proves removal without secret values; DBVisualizer is unaffected |
| S9-D032 | 2026-08-25 | Bootstrap local synthetic Secrets through a versioned plan-first, confirmation-gated workflow | Accepted | Verify the exact image, mount, Lima instance, cluster, context, namespace, and run marker before generating per-run random values; transmit values directly to Kubernetes without arguments, history, files, logs, or Helm; label ownership, verify keys, and delete only exact-run material on failure |
| S9-D033 | 2026-08-29 | Retain detailed secret-lifecycle audit only inside the disposable image and commit one redacted final acceptance record | Accepted | Exploratory and failed-run detail is deleted with the image; the final record contains revision, run identity, logical categories, validation/tool results, timestamps, and teardown proof but no values or sensitive identifiers; lab renewal metadata remains host-local for 30 days |
| S9-D034 | 2026-09-01 | Make local synthetic Secrets intentionally non-recoverable and keep the validation-image passphrase only in macOS Keychain | Accepted | Lost or corrupt synthetic material abandons the run and is regenerated cleanly; no backup, export, escrow, recovery file, cloud copy, or second passphrase exists; loss affects only the disposable image, not T7 documents, lab state, or versioned source |

## Measurable discovery success criteria

- Local `main`, `origin/main`, dirty-worktree contents, deployed image revision, and packaged candidate agree.
- Status, verify, unit/integration/deployment suites, lint, strict types, builds, server coverage, diff checks, Docker plan, and Helm lint/render are recorded.
- Every current persistent data path is classified by owner, consistency mechanism, capacity, recovery status, and approved mutation boundary.
- Existing chart ownership, images, RBAC, secret mounts, ingress/exposure, rollback behavior, CI, registry, signing, and backup capabilities are identified without printing secret values.
- Sprint 8 gate state, cloud threat model, recovery invariants, promotion model, failure taxonomy, acceptance criteria, and user decisions are explicit before implementation.

## Read-only evidence collected

### Source and deployed provenance

- Local branch: `main`; local `HEAD` and `origin/main`: `a72f285f06062ecd48a2e8d27348d0011f30a992`.
- The dirty worktree contains only the handed-off Sprint 8 modifications and eligible untracked files at the start of discovery. No file was reset, cleaned, excluded, or overwritten.
- Deployed and re-planned candidate: `candidate-bedf923ac6f6dae57266e745629578b35a3d3fc5ef76dab3c9030ff8d7a9382f`.
- Read-only Docker status and verify passed. Portal and inventory API were healthy; anonymous portal, monitoring API, and source-tool access failed closed.
- The Docker plan reproduced the deployed candidate exactly and validated the Compose model. No deploy command ran.

### Verification baseline

| Gate | Result |
| --- | --- |
| Application test suite | 185 passed |
| Server test suite | 130 passed |
| Python/deployment suite | 64 passed |
| Server statements/lines | 98.75% |
| Server branches | 90.87% |
| Server functions | 96.84% |
| Lint, type checking, browser build, server build | Passed |
| Git diff checks | Passed |
| Helm dependency resolution, lint, template | Passed in an isolated remote temporary directory; no cluster access |

The Node wire-body integration test requires a temporary loopback listener. Its first sandboxed run failed with `EPERM`; the permitted rerun passed. This was an execution restriction, not an application assertion failure.

### Runtime state and persistence

| Data/system | Current location and observation | Current recovery state |
| --- | --- | --- |
| Catalog/config | Versioned repository content copied into the API image | Rebuild from exact source/artifact; no independent catalog database |
| Incident state/audit | Host bind mount, `incidents.sqlite` with WAL, about 49 KiB main file | No approved backup or restore exercise |
| Authentication audit | Same host directory, `auth.sqlite` with active WAL, about 28 KiB main file | No approved encrypted backup or restore exercise |
| Gatus internal | Host bind mount, SQLite plus active WAL; directory about 4.4 MiB | No approved backup or restore exercise |
| Gatus public-path | Host bind mount, SQLite plus active WAL; directory about 4.3 MiB | No approved backup or restore exercise |
| Prometheus | Docker named volume, about 345.9 MiB, 30-day/25 GB configured limit | No backup or restore exercise; may be classified as rebuildable only by decision |
| Grafana | Docker named volume, about 49.6 MiB | No backup or restore exercise; Git provisioning is incomplete as a recovery substitute |
| CPQ Demo PostgreSQL | Standalone `postgres:17` Pod, 2 GiB `local-path` RWO PVC, no owner reference | No repository backup procedure or restore exercise |
| CPQ Test PostgreSQL | Standalone `postgres:17` Pod, 2 GiB `local-path` RWO PVC, no owner reference | No repository backup procedure or restore exercise |
| Synthetic journeys | Disabled in-process evidence only; no persistent ledger | No current journey data to back up; live activation remains Sprint 8 scope |

Both PostgreSQL Pods currently run image digest `sha256:2203e6282d9e7de7c24d7da234e2a744fb325df366a3fd8ed940e8abbee39527`, but their Pod specs use the mutable tag `postgres:17`. Each is Ready and has three recorded restarts. The cluster reports no `snapshot.storage.k8s.io/v1` API. The lab host has about 679 GB free, but no `sqlite3`, `pg_dump`, `pg_basebackup`, `restic`, `borg`, `rclone`, `velero`, or AWS CLI in the deployment user's `PATH`. Tool absence does not prove the PostgreSQL container lacks native clients; cluster `pods/exec` is intentionally unavailable to the read-only inventory identity, so that capability was not probed.

Docker retains many historical application images and about 1.91 GB of build cache. No cleanup occurred. Artifact/image/build-cache retention and rollback preservation need an explicit policy.

The local T7 SSD is mounted at `/Volumes/T7` with about 896 GiB available. It is formatted as exFAT, which is unsuitable as Lima's direct runtime home because the runtime needs Unix filesystem semantics. The accepted local design stores one clearly named, encrypted, grow-on-demand APFS validation disk-image container with a 200 GiB maximum on the T7 and mounts only that image for the dedicated Lima Docker runtime and `kind` cluster. Encryption applies inside that image only: the T7 filesystem and every existing document remain unencrypted and untouched. The image passphrase remains in macOS Keychain and never enters Git, scripts, shell history, logs, or environment files. Creation, mounting, unmounting, writes, and teardown validate the exact image path and mounted-volume identity; commands must never target `/Volumes/T7` recursively or modify sibling content. T7 capacity does not increase laptop RAM, so the validation target must not duplicate the complete lab application and monitoring stack.

## Urgent pre-existing exposure requiring separate authorization

The live Demo Service `default/database-postgresql` contradicts the supplied private-ClusterIP invariant:

- Kubernetes reports `type: LoadBalancer`, cluster IP `10.43.229.141`, NodePort `31319`, external traffic policy `Cluster`, no source-range restriction, and LoadBalancer ingress `192.168.86.246`.
- Connection-only checks from the workstation LAN succeeded on both `192.168.86.246:5432` and `192.168.86.246:31319`. No authentication or database query was attempted.
- The Service has no owner reference or managed-by label. Its recorded managers are client-side `kubectl apply`, `kubectl patch`, and k3s.
- Test `cpq-test/database-postgresql` remains `ClusterIP`.

This is a high-severity private-network exposure and would become critical if routed beyond the lab or paired with compromised credentials. Sprint 9 discovery did not patch, recreate, or delete the Service and did not touch either PostgreSQL Pod or PVC.

Decision S9-D002 accepted 2026-08-18: both Demo and Test PostgreSQL must be permanently cluster-only. DBVisualizer access from the laptop will use an on-demand encrypted tunnel, and a future cloud DB Manager must run in-cluster or use approved private networking. Converting the Demo Service to `ClusterIP`, closing both LAN ports, documenting the tunnel workflow, and verifying CPQ/exporter health remain a separate test-first implementation step with an exact manifest owner and rollback record.

## Foundation gaps

1. The existing `lab-observability` Helm chart owns kube-prometheus-stack, Alertmanager, Grafana, and Blackbox Exporter only. It does not package portal/API, Gatus, inventory RBAC, PostgreSQL exporters, Ingress, TLS, external secrets, or application persistence.
2. Helm values are lab-specific: `local-path`, fixed namespace assumptions, single-cluster ServiceMonitor selection, and no environment overlay schema.
3. There are no NetworkPolicies, application PodDisruptionBudgets, autoscaling policies, application service accounts, external-secret resources, application Ingress, or Pod Security Admission namespace labels.
4. There is no repository CI workflow, container/OCI registry contract, artifact signature, attestation, SBOM, vulnerability promotion gate, or retention policy.
5. Docker deployment builds directly on the target and identifies a credential-free source archive. It does not build once, scan once, sign once, then promote an immutable registry artifact.
6. Helm keeps ten revisions and uses `--atomic`, but there is no schema compatibility declaration or certified data-preserving upgrade/rollback exercise.
7. SQLite uses WAL and explicit schema version 1. Copying the main file alone is inconsistent; no backup API, checkpoint/quiesce boundary, integrity check, encryption, or restore harness exists.
8. PostgreSQL uses standalone single-node local-path Pods/PVCs. There is no controller ownership, native backup schedule, WAL/archive policy, off-site custody, or isolated restore target.
9. No first cloud target, account, region, budget, owner, teardown behavior, or billing alert is selected.

## Recommended cloud-ready architecture

### Release ownership

Use separate lifecycle boundaries:

1. `workspace-monitor` application chart owns portal, API, internal Services, one operations-data PVC, service accounts/RBAC, NetworkPolicies, PodDisruptionBudget where meaningful, Pod Security settings, external-secret references, and the single approved Ingress.
2. `workspace-monitor-observability` remains an optional environment composition chart for pinned Prometheus/Grafana/Alertmanager/Blackbox dependencies and approved Gatus/exporter integrations. Do not make application upgrade/rollback depend on replacing the monitoring substrate.
3. CPQ, Keycloak, Mailpit, ERPNext, Portfolio, PostgreSQL databases/PVCs, Cloudflare, DNS, and the external-secret backend remain external dependencies unless a later ADR explicitly transfers ownership.

Keep a base values schema plus reviewed overlays such as `lab-docker` documentation, `local-validation`, and one exact managed-cloud environment. Overlays contain non-secret references only. Validate values and rendered manifests against JSON Schema and policy tests.

### Application availability and persistence

Run portal statelessly with at least two replicas only after the target availability decision. Run API as one replica while it owns SQLite, with a PDB that does not pretend one replica is highly available. Either accept that boundary with a tested restore RTO or separately migrate operational state to a managed transactional database before enabling multiple API writers.

Use a dedicated PVC for incident/authentication data with an approved storage class, encryption, expansion behavior, and retention annotation. Preserve exact UID/GID and mode requirements during restore. Do not co-mount Prometheus, Grafana, or backup credentials into the API.

### Network and ingress

Expose only portal Ingress. Keep API behind the same origin and internal Service. Default-deny ingress and egress, then allow DNS, the exact identity/JWKS origin, approved monitoring providers, approved Kubernetes API access, and portal-to-API traffic. Grafana, Prometheus, Gatus, exporters, database Services, and backup endpoints remain `ClusterIP` with no Ingress, LoadBalancer, NodePort, host port, or Cloudflare route.

Terminate TLS through the selected controller/issuer with hostname validation and explicit renewal evidence. Cloudflare Access remains an external prerequisite unless an ADR changes the identity boundary. Origin authorization tests remain mandatory even when edge Access is present.

For current local validation, the application chart keeps Ingress disabled and exposes only the temporary portal through a bounded `kubectl port-forward` listener on laptop `127.0.0.1`. No provider or source-tool interface is forwarded. The overlay prohibits Ingress, `LoadBalancer`, `NodePort`, host networking, LAN listeners, certificate creation, DNS changes, and Cloudflare changes. Optional Ingress/TLS values are schema-, render-, and policy-tested without installing a controller or certificate; a live Ingress/TLS exercise remains in the future EKS certification bucket. The existing Docker Compose portal and `monitor.jefferyhaynes.net` route remain unchanged.

Local authentication remains enabled and fail-closed. Ordinary loopback access receives no trusted assertion, so protected API calls return `401`. Only the automated authentication profile starts a tiny ephemeral issuer: it creates a per-run signing key in memory, serves only the corresponding JWKS inside the validation network, and produces short-lived synthetic Viewer, Operator, and Administrator assertions for the exact local audience. Tests exercise the production signature, audience, lifetime, role, missing-token, malformed-token, expired-token, and wrong-signature paths. The harness has no login page, password, real email, user database, persistent volume, Cloudflare credential/assertion/cookie, LAN/public listener, or authentication-disabled mode and is removed immediately after the profile completes. Real Cloudflare browser acceptance remains a separate lab test.

### Secrets

For current local validation, generate synthetic credentials per run, keep them only inside the encrypted validation image, and delete them with the environment. Real lab, Cloudflare, PostgreSQL, human, and cloud credentials are prohibited. The existing Compose secret-file workflow remains unchanged. Temporary live-integration identities are separately time-bounded, read-only, allow-listed, and subject to teardown verification.

The application Helm chart is backend-neutral: it contains only non-secret names and keys for pre-existing Kubernetes Secrets, rejects literal sensitive values, and never creates or owns credential values. Local validation provisions ephemeral synthetic Secrets outside the application release. A separate future integration layer may use an approved external-secret controller, CSI provider, and workload identity without changing the application chart or its rollback boundary; no backend or controller is installed in the current local environment. Application, monitoring, backup, signing, and restore identities remain separate, and backup decryption authority cannot be available to ordinary workloads or untrusted pull-request CI.

For future AWS/EKS certification, the preferred—but not currently authorized—external integration is AWS Secrets Manager synchronized through a separately managed External Secrets Operator using EKS Pod Identity. Use namespace-scoped `SecretStore` and `ExternalSecret` resources and least-privilege AWS roles restricted to exact environment paths. Application, monitoring, backup, and restore responsibilities use separate roles. Static AWS access keys and `ClusterSecretStore` are prohibited unless a later reviewed exception demonstrates necessity. This preference creates no current AWS account, secret, role, controller, or cluster resource and must be revalidated against supported versions, security findings, and cost at future re-entry.

Secret failure is explicit and responsibility-scoped. Install and upgrade preflight rejects missing references, keys, namespaces, and invalid formats. Application-critical identity failure makes the API unready and protected requests fail closed; provider-specific credential failure leaves the process available for diagnostics but marks only that source unavailable and prevents affected services from appearing healthy. Liveness does not trigger a destructive restart loop while the process can report the failure. Rejection, revocation, and expiry take effect when observed, and replacement requires a verified reload or controlled rollout. Empty values, fixtures, unauthenticated operation, previous rejected credentials, and indefinite in-process caching are prohibited fallbacks.

The current lab Kubernetes inventory identity keeps its seven-day token lifetime. The installed host-local systemd timer checks daily and rotates only when the credential is at least five days old, retaining a two-day recovery margin. Before replacement, it verifies the exact allow/deny RBAC contract and a real Kubernetes read without printing the token. It then atomically replaces the credential, recreates only `inventory-api`, and verifies container health plus Kubernetes source availability. Any pre-replacement failure preserves the existing token and running API; any later failure restores the prior token, attempts the scoped container recovery, and emits explicit bounded evidence. Token values cannot enter Git, CI, process arguments visible to other users, logs, diagnostics, or command output. Live installation on 2026-09-20 exercised two failed attempts without losing the prior file: expected `kubectl auth can-i` denial exit status and Snap Compose confinement were corrected, after which the exact deployed candidate was recreated, Kubernetes returned HTTP 200, and the standard lab verifier passed.

The 2026-09-20 CPQ Test architecture alignment keeps one CPQ Test catalog service while adding read-only evidence for its Email and Document API/worker Deployments and RabbitMQ StatefulSet in `cpq-test-services`; the isolated Mailpit Deployment maps to the existing Mailpit catalog service. The namespace receives the same bounded inventory, topology, event, and pod-log RoleBinding as the other catalog namespaces. This does not authorize RabbitMQ management access, queue inspection, message operations, broker credentials, queue-depth/dead-letter metrics, application mutations, or Secret reads. Those capabilities require a separate private metrics and threat-model decision.

Workspace Monitor local-validation credentials, Kubernetes integration identities, and SSH tunnels have an eight-hour hard maximum and terminate earlier on successful completion, failure, cancellation, laptop sleep, connectivity loss, or environment teardown. They cannot use indefinite background execution or automatic renewal; a longer session requires a new explicit run and newly issued credentials. Preflight rejects stale listeners, credentials, processes, and ownership markers from a prior run. Teardown records secret-free evidence that access paths and temporary material are gone. This boundary does not govern the separately documented operator-controlled DBVisualizer tunnel.

Local Secret bootstrap is versioned and separates a read-only `plan` from a confirmation-gated `bootstrap`. Plan output contains only target identity, logical Secret names, required keys, and intended ownership. Bootstrap verifies the exact T7 image, mounted volume, Lima instance, `kind` cluster, Kubernetes context, namespace, and run marker before generating cryptographically random per-run values. Values are transmitted directly to the Kubernetes API with shell tracing disabled and cannot appear in arguments, history, temporary files, logs, Helm values, or rendered manifests. Every Secret receives exact environment and run ownership labels; installation proceeds only after name/key validation. Failure deletes only material owned by that run, and retained evidence contains validation and deletion results but no values.

Detailed secret-lifecycle audit remains inside the encrypted validation image and is deleted with that image. Ordinary exploratory and failed runs create no permanent artifact. One successful final certification run produces a small redacted repository acceptance record containing the run identifier, source revision, logical credential categories, target checks, creation/readiness/reload/expiry/deletion outcomes, timestamps, tool versions, and proof that no owned resource or listener remained. It contains no value, reusable assertion, low-entropy hash, Kubernetes Secret data, backend path, token, cookie, personal identity, or unrestricted output. Lab inventory-token renewal keeps bounded secret-free operational metadata on the host for 30 days; persistent incident creation remains governed by the later notification decision. Future AWS audit and CloudTrail retention remain deferred.

Local synthetic Secrets are intentionally non-recoverable. They are never backed up, exported, escrowed, or copied off the validation image; loss or corruption abandons the run and requires clean regeneration. The validation-image passphrase exists only in the user's macOS Keychain, with no recovery file, printed key, cloud escrow, or second copy. Loss of the Mac or Keychain can make only the disposable validation image unrecoverable and cannot affect other T7 content, the lab, or versioned source. Application and volume backups exclude credentials. Existing real lab credentials remain under their current separate recovery procedures, while future AWS secret recovery, KMS custody, and break-glass access remain deferred. Backup-encryption key custody is decided separately with backup architecture.

### Artifact and promotion model

Current Sprint 9 GitHub Actions are validation-only. They may compile the portal/API, build disposable test images, validate the application chart, and produce bounded non-deployable test/scan evidence, but they publish no container image or Helm package, receive no package-write or deployment credential, and invoke no lab or cloud deployment interface. Disposable CI images and generated credentials are destroyed with the job.

The future publication model builds portal/API images and the application chart once in a trusted release job. It produces immutable digests, SBOMs, vulnerability results, source/build provenance, signatures, and an attestation that records the tested values/policy bundle, then stores approved images and charts in public GHCR. This model is design input for the future-work bucket, not a current Sprint 9 mutation or completion gate.

Promotion stages:

1. Source tests: 185 application, 130 server, 64 deployment tests or their future supersets; server statements, branches, functions, and lines remain at least 90%.
2. Static gates: lint, strict types, builds, secret scanning, dependency/license policy, rendered-manifest policy, and chart schema/lint.
3. Current validation: compile portal/API, build disposable local test images, render/lint/policy-test the chart, and retain only bounded non-secret evidence; publish no deployable package.
4. Isolated local install: install into the disposable T7-backed target using exact locally built artifact identities; no manual file editing.
5. Adversarial certification: target mismatch, missing secrets, denied egress, unavailable providers, storage full, upgrade failure, schema mismatch, rollback, backup failure, and wrong restore target.
6. Restore certification: restore generated non-production fixture data into a new isolated target, verify application-level invariants, record RPO/RTO, and destroy it only under separate scope.
7. Promotion: a trusted identity promotes the same digests after an explicit approval. No rebuild and no mutable-tag selection.
8. Production-like deploy: exact account/cluster/namespace/release/environment and digest confirmation, followed by bounded verification and evidence capture.

The current sprint proves lab independence without AWS credentials or connectivity. Future AWS promotion and teardown must repeat that gate: with the AWS validation environment fully deleted, the Docker Compose plan, preflight, verify, rollback contracts, portal, API, and existing monitoring sources continue to operate without configuration changes or data loss.

Local validation uses a RAM-bounded hybrid integration model. Only the Workspace Monitor components and minimum supporting release required by the current test are active. Failure injection, mutations, malformed responses, and destructive cases use explicit lightweight simulated services with generated data. Approved live-lab integration is read-only and uses temporary allow-listed tunnels; each tunnel contract fixes its source, destination, service/port, purpose, lifetime, health check, owner, and teardown verification. Tunnel endpoints bind only to laptop loopback or an isolated Lima interface and must never listen on a LAN/public interface. A `kind` workload cannot assume the Mac's `127.0.0.1` is directly reachable, so implementation must prove a bounded Lima-to-loopback path without using `0.0.0.0`, host networking, or broad cluster routing. The only tunneled providers are lab-loopback Prometheus (`127.0.0.1:9090`), Gatus internal (`127.0.0.1:8085`), and Gatus public-path (`127.0.0.1:8186`) through the approved lab SSH path. Kubernetes uses exact egress to the existing `https://192.168.86.246:6443` endpoint, its private CA, and the existing bounded read-only identity; TLS hostname or CA verification cannot be weakened. Workspace Monitor validation creates no direct tunnel to CPQ, Keycloak/OAuth, Mailpit, ERPNet, Portfolio, PostgreSQL, Grafana, or exporters. The DBVisualizer PostgreSQL tunnel remains a separate operator workflow. GitHub Actions receives no lab credential or tunnel access.

### Backup and recovery

- SQLite: use an application-aware online backup or an explicitly quiesced/checkpointed procedure; encrypt, checksum, and record schema/application version. Restore to a new PVC first and run SQLite integrity plus application-level audit/incident invariants.
- PostgreSQL: select a native logical or physical approach based on RPO/RTO and size. Physical recovery requires WAL/consistency design; logical recovery requires object/privilege/extension coverage and version testing. Never treat a raw PVC copy as sufficient. Do not use current lab data for the first exercise without explicit approval.
- Grafana: prefer Git-provisioned dashboards/data sources. Back up the Grafana database only for approved UI-managed state.
- Prometheus: recommend classifying raw metrics as rebuildable with optional snapshots and a longer RPO, while preserving rules/configuration in Git. The user must accept loss of historical metrics within the selected window.
- Gatus: recommend a 24-hour RPO unless history is declared operational record. Preserve configuration in Git and test whether SQLite history restoration is actually needed.
- Secrets: recover through the selected external backend's independent DR process. Application backups must not include secret values.

## Proposed RPO/RTO matrix requiring approval

| Data class | Classification | Recommended RPO | Recommended RTO | Proposed recovery method |
| --- | --- | ---: | ---: | --- |
| Catalog/config/policy | Internal | Zero after artifact publication | 30 minutes | Exact signed source/chart/image artifact |
| Incident SQLite and audit | Confidential | 15 minutes | 2 hours | Encrypted consistent SQLite backup to independent object storage; isolated restore test |
| Authentication audit SQLite | Confidential/personal | 15 minutes | 2 hours | Separate encrypted consistent SQLite backup with bounded retention and restricted restore |
| CPQ Demo PostgreSQL | Restricted | 15 minutes | 4 hours | Version-compatible native backup plus required WAL/consistency evidence; isolated restore |
| CPQ Test PostgreSQL | Restricted | 1 hour | 4 hours | Independent native backup and isolated restore; never infer coverage from Demo |
| Grafana approved state | Confidential/internal | 24 hours | 4 hours | Git provisioning plus encrypted database backup only for accepted UI state |
| Prometheus history | Internal | 24 hours, or explicitly no backup | 4 hours | Recreate from Git plus optional tested snapshot/object backup |
| Gatus history | Internal | 24 hours | 4 hours | Consistent per-store SQLite backup or accepted history loss |
| External-secret material | Restricted | Backend-defined, target 15 minutes | 2 hours | Secret-backend DR under independent identity and key custody |
| Synthetic journey evidence | Not currently persistent | Not applicable | Not applicable | Decide in Sprint 8 before activation |

These are recommendations for a small development lab, not accepted objectives. Final values must be paired with retention, encryption, off-site custody, owner, restore-test cadence, and budget.

## Restore invariants

1. A restore plan is read-only and identifies backup ID, content digest, encryption/key reference, source environment, data classification, schema/application version, creation/verification time, and expected RPO.
2. Preflight proves exact cloud account, cluster UID, namespace, release, storage class, database/PVC identity, and that the target is new and empty.
3. Restore mutation requires an exact restore-specific confirmation. Deploy confirmation is not restore authority.
4. Live overwrite is unsupported by default. It requires a separate destructive authorization, maintenance window, current backup, rollback boundary, and evidence that the selected source is correct.
5. The target starts network-isolated with no public Ingress, LoadBalancer, NodePort, external DNS, notification delivery, or synthetic mutations.
6. Secret values are resolved only inside the approved target and never enter restore plans, CI logs, shell history, rendered manifests, or evidence bundles.
7. SQLite consistency/integrity and PostgreSQL native recovery checks pass before the application reads restored data.
8. Application verification proves catalog count/version, incident state and audit linkage, authentication-audit bounds, role enforcement, source-health honesty, and absence of duplicate or fabricated records.
9. RPO and RTO are measured from recorded timestamps. A missed objective fails the exercise rather than being rounded away.
10. Promotion from isolated restore to any user-facing target is a separate decision. Teardown is also separate and never deletes retained backups implicitly.

## Failure taxonomy and required tests

| Failure | Test and acceptance behavior |
| --- | --- |
| Hidden manual dependency | Clean install in an empty target from OCI artifacts and non-secret references; no source editing or shell-created manifest |
| Secret in artifact/render/log | Seed canary secret patterns; build/render/diagnostics must fail before publication and contain zero canaries |
| Wrong account/cluster/namespace/release | Alter one identity field at a time; every mutation refuses before API write |
| Tag drift or artifact mismatch | Move a test tag; digest/signature verification rejects it |
| Vulnerable/unsigned/untested promotion | Remove each gate receipt; promotion refuses explicitly |
| Partial upgrade or incompatible schema | Inject readiness and migration failures; data remains intact and rollback state is explicit |
| Rollback loses or forks data | Create representative incident/auth records, upgrade, rollback, and compare application-level invariants |
| SQLite copy is inconsistent | Exercise active WAL writes; unsafe file copy is rejected and approved method restores consistently |
| PostgreSQL backup incomplete | Omit required roles/extensions/WAL or corrupt an object; verification rejects the backup before custody |
| Wrong or non-empty restore target | Test namespace/PVC/database mismatch and existing-data marker; restore performs zero writes |
| External secret missing/stale | Dependent Pod remains unready and no empty/fallback credential is used |
| Network policy over/under-permits | Probe every required allowed flow and representative denied flows from separate test Pods |
| Ingress exposes internal service | Render and live-scan Services/Ingress/ports; only the approved portal endpoint is reachable |
| TLS issuer/hostname mismatch | Wrong CA, SAN, expiry, and renewal failure all fail certification |
| Backup/monitoring evidence missing | Evidence becomes unavailable/stale and alerts; never healthy |
| Teardown exceeds scope | Unrelated namespace/shared resource/retained backup canaries survive; command refuses ambiguous labels |
| Cost controls fail | TTL/budget/owner labels and billing alert checks block promotion; no implicit data deletion |
| Docker lab regression | Docker plan/status/verify and representative portal flows pass throughout cloud development |

## Test-first implementation sequence

1. Accept or reject the Sprint 8 deferral recommendation and resolve the urgent Demo PostgreSQL exposure separately.
2. Create the accepted 200 GiB-maximum T7-backed disposable Lima/`kind` target only after the remaining architecture decisions and implementation authorization are approved. Add failing contract tests for values schema, exact target confirmation, secret-free rendering, resource/security contexts, Service exposure, NetworkPolicy, and immutable digests.
3. Implement the `workspace-monitor` application chart and RAM-bounded local-validation overlay only. Prove clean install, disabled-journey isolation, explicit provider failures, deterministic simulated dependencies, bounded read-only tunnel contracts, and Docker Compose non-regression without duplicating the full lab stack.
4. Define registry and CI trust boundaries. Add failing promotion-policy tests before workflows; then build, scan, SBOM, sign, attest, package, and promote by digest.
5. Implement generated-fixture SQLite backup and isolated restore. Exercise WAL activity, corruption, missing key, wrong target, version mismatch, integrity checks, timing, and retention metadata.
6. Approve PostgreSQL backup tooling and an isolated empty restore target. Test with generated non-production data before considering copied lab data. Do not change current PostgreSQL Pods/PVCs as part of this step.
7. Add external-secret references and workload identity for the selected backend. Test missing, stale, revoked, wrong-environment, and unauthorized material.
8. Add default-deny NetworkPolicies, namespace/service-account/RBAC policy, resource limits, Pod Security settings, Ingress/TLS, and exposure tests for the selected target.
9. Implement upgrade, compatibility, rollback, DR, and teardown runbooks; exercise representative data across at least one forward upgrade and supported rollback boundary.
10. Package the EKS certification design, tests, cost model, and authorization checklist as future work. Do not create an AWS account or resource in Sprint 9.

## Future work bucket: AWS EKS certification

This bucket preserves AWS as the planned managed-cloud target without making it a current lab dependency or cost. It is explicitly outside the present Sprint 9 implementation scope.

Future work includes:

- Implement the trusted release workflow that publishes approved portal/API images and Helm OCI packages to public GHCR by immutable identity, with SBOM, signature, provenance, vulnerability, retention, and promotion policy.
- Select or create a dedicated non-production AWS account, region, EKS version, registry, workload identity, secret backend, ingress/TLS path, storage classes, and AWS backup services.
- Re-estimate control-plane, compute, public IPv4, load-balancer, NAT/data-transfer, storage, logging, registry, backup, and tax costs using then-current prices.
- Require an exact out-of-pocket ceiling, funding or verified credit coverage, billing alerts, owner tags, TTL, orphan detection, and immediate teardown procedure.
- Create only an ephemeral EKS certification environment after separate infrastructure authorization; run clean-install, security, failure, upgrade, rollback, restore, observability, cost, and lab-independence gates.
- Repeat the test, diagnose, fix, and full-retest loop until all approved gates pass, then delete all disposable AWS resources and verify both zero unintended retained resources and continued lab health.
- Retain only approved redacted evidence and deliberately retained artifacts or backups; deletion of any retained data requires separate authority.

Re-entry requires all of the following:

1. The user explicitly resumes this future-work bucket.
2. A current AWS estimate demonstrates either $0 out of pocket through verified credits or a newly approved non-zero ceiling.
3. Exact account, region, ownership, billing-alert, TTL, and teardown decisions are recorded.
4. Release registry, publication/promotion CI trust, secrets, ingress/TLS, network, storage, backup/restore, and data-use decisions are accepted.
5. A reviewed plan names every resource to be created and proves that the existing Docker Compose lab remains independent.

## Decisions and explicit authorizations required

No implementation should infer answers from defaults. Record each accepted value in an ADR or environment contract.

1. **Sprint 8 gate — accepted 2026-08-18 (S9-D001):** live activation is deferred from Sprint 9 certification; Sprint 8 remains open and all journeys remain disabled.
2. **PostgreSQL network boundary — accepted 2026-08-18 (S9-D002):** Demo and Test remain cluster-only; Demo must be changed from `LoadBalancer` to `ClusterIP` without restarting or replacing its Pod/PVC, and DBVisualizer uses an on-demand encrypted tunnel.
3. **First isolated target — accepted 2026-08-20 (S9-D003, S9-D004, and S9-D025):** use a disposable local `kind` cluster with a dedicated Lima runtime whose heavyweight state is stored in one clearly named encrypted grow-on-demand APFS validation image with a 200 GiB maximum on `/Volumes/T7`; encryption applies only inside that image, and the T7 filesystem plus existing documents remain untouched. Exact image-path and mounted-volume identity checks guard every write and teardown action. Repeat test/fix/full-retest to green, then delete only the validated environment image before Test/Demo promotion while retaining versioned artifacts and redacted evidence elsewhere.
   **Integration model — accepted 2026-08-20 (S9-D020 through S9-D022):** do not duplicate the full lab stack. Activate only minimum monitor components per test, use lightweight explicit simulations for failure/mutation/destructive tests, and use temporary exact non-LAN tunnels for approved read-only lab integration. Each tunnel requires a fixed contract and verified teardown. Lima has a hard ceiling of 6 GiB RAM and 4 CPU cores, runs one validation profile at a time, and refuses startup under unsafe host memory pressure. It never increases resources automatically or weakens workload limits/security settings to force a pass. The live allowlist is lab-loopback Prometheus and both Gatus APIs over SSH plus exact CA-verified read-only Kubernetes API egress; applications, databases, Grafana, and exporters are not direct tunnel targets.
4. **Cloud provider and cost boundary — accepted 2026-08-19 (S9-D005 and S9-D007):** AWS is the future managed-cloud certification target, but EKS certification is deferred. The current out-of-pocket ceiling is absolute $0, Sprint 9 creates no AWS account or resource, and future re-entry requires a current estimate plus explicit budget and infrastructure authorization.
5. **Lab coexistence — accepted 2026-08-19 (S9-D006):** Docker Compose remains the independent primary lab profile; AWS is additive and cannot become a lab dependency or receive lab data automatically.
6. **Registry — amended 2026-08-19 (S9-D010 and S9-D011):** current iteration may use an ephemeral T7-backed local registry, but Sprint 9 publishes no GHCR artifact. Public GHCR publication remains the recommended future design and requires separate re-entry approval plus repository names, retention, rollback count, signing/attestation technology, vulnerability/license thresholds, and promotion decisions.
7. **CI — accepted 2026-08-20 (S9-D011 through S9-D019):** GitHub Actions provides current validation only on pull requests targeting `main`, pushes to `main`, and manual dispatch. It uses GitHub-hosted runners with read-only repository permissions, no secrets, no self-hosted runner, no package-write/deployment authority, and no credentials or network access to the lab. Scheduled execution is disabled, and concurrency may cancel an obsolete in-progress run when a newer run supersedes the same change. Once the workflow is implemented and proven on a short-lived branch, protect `main`: normal changes require pull requests and current passing required checks, while direct pushes and missing, pending, stale, cancelled, or failed checks cannot merge. Do not enable protection before its required checks exist and pass. The repository owner retains an emergency bypass only for a broken CI/repository workflow; it requires a recorded reason and exact commit, complete passing local validation, GitHub audit evidence, and a follow-up repair pull request, and it cannot waive a failed application, security, coverage, or artifact-integrity gate. Required merge gates are locked `npm ci`, all application and server tests, at least 90% server statements/branches/functions/lines coverage, all Python deployment tests, lint, strict TypeScript checking, browser and server production builds, disposable portal/API image builds, applicable Helm schema/lint/render/policy tests, and repository secret-signature checks. A missing, skipped, unavailable, or incomplete required result fails closed. Validation images are discarded, and a Helm gate becomes required with the change introducing its asset. Critical vulnerabilities always block; High vulnerabilities block unless the owner accepts a documented exception naming the package/version, exposure analysis, compensating control, owner, and expiration. Known-exploited, credential-exposure, and remotely exploitable application findings cannot be excepted. Medium and Low findings are reported without blocking. Scanner failure or unavailable evidence blocks. Every GitHub Action is pinned to a full immutable commit SHA with a readable release-version comment. Downloaded tools use exact versions and verified checksums where available; unverified pipe-to-shell installers are prohibited. Dependabot may propose Action/dependency updates, but automatic merging is disabled and each update requires normal review and full validation. Sanitized test, coverage, Helm, and scan reports are retained for 30 days and treated as public. CI uploads no images, compiled bundles, caches, credentials, databases, volumes, environment dumps, or unrestricted logs; permanent acceptance evidence is a small redacted repository record. Missing or malformed required evidence blocks. Common permissive dependency licenses pass automatically; unknown, missing, non-commercial, source-available-only, SSPL, and AGPL results block; GPL, LGPL, MPL, dual, and custom licenses require a documented human review naming the dependency/version, usage, conclusion, reviewer, and date. Both production and development dependencies are scanned, and failed or unclassified license evidence blocks. Publication, promotion, workload identity, protected deployment environments, and emergency release access are future work.
8. **Chart ownership — accepted 2026-08-19 (S9-D008 and S9-D009):** `workspace-monitor` owns portal, API, approved application persistence, application Services, service accounts/RBAC, NetworkPolicies, Pod Security settings, and the approved portal Ingress. The core observability stack, Gatus, Demo PostgreSQL exporter, and Test PostgreSQL exporter are independent Helm releases coordinated by a versioned installer. Each keeps separate credentials, persistence, health gates, revision history, and rollback scope; none is implicitly upgraded or rolled back with the application or another release.
9. **Ingress/TLS — current local boundary accepted 2026-08-20 (S9-D023):** the temporary portal is reachable only through `kubectl port-forward` bound to laptop `127.0.0.1`; local Ingress is disabled, no provider/source tool is forwarded, and no controller, certificate, DNS, Cloudflare, or lab-route mutation occurs. Optional manifests receive schema/render/policy tests. The future live exercise must still decide DNS name, controller, issuer/cert-manager, origin reachability, Cloudflare relationship, certificate renewal evidence, and source-tool private access.
   **Local identity — accepted 2026-08-20 (S9-D024):** authentication is never disabled. Default local access is unauthenticated and fails closed. An on-demand in-memory test issuer exists only for automated synthetic role and invalid-token tests, then is deleted; it uses no real identity or Cloudflare material and creates no persistent or externally reachable service.
10. **Secrets — accepted through 2026-09-01 (S9-D026 through S9-D034):** use only per-run synthetic credentials inside the encrypted disposable validation image; delete them with the environment; prohibit real lab, Cloudflare, PostgreSQL, human, and cloud credentials; leave existing Compose secrets unchanged; and keep temporary read-only Kubernetes/tunnel identities separately bounded. The application chart references pre-existing Kubernetes Secret names/keys but never contains, creates, or owns credentials; local synthetic provisioning and backend integration remain separate layers. Install/upgrade rejects missing or malformed references; critical identity failure makes the API unready, while source-specific failure makes that evidence unavailable without a misleading global failure or fallback. Future AWS certification prefers AWS Secrets Manager, External Secrets Operator, EKS Pod Identity, namespace-scoped stores, and separate least-privilege roles, but authorizes no resource. The lab inventory token remains seven days; its tested host-local timer now checks daily, rotates at day five, validates the replacement, recreates only `inventory-api`, and rolls back on failure. Temporary Workspace Monitor validation access has an eight-hour maximum and cannot self-renew; DBVisualizer is outside this boundary. A versioned plan-first bootstrap verifies every target identity, generates per-run values, transmits them directly to Kubernetes, verifies expected keys, and deletes only exact-run material on failure. Detailed audits are deleted with the image; one final redacted acceptance record is retained, and lab renewal metadata remains host-local for 30 days. Synthetic Secrets have no backup or escrow, and the image passphrase exists only in macOS Keychain; loss abandons only the disposable run. Future AWS secret DR and backup-key custody remain separately deferred.
11. **Namespaces/RBAC/network:** namespace model, service accounts, allowed Kubernetes resources, cluster-scope exceptions, default-deny policy, required egress destinations, and test sources.
12. **Availability:** portal/API replicas, zones/nodes, PDBs, autoscaling, failure domains, maintenance behavior, and the accepted single-writer SQLite boundary or migration decision.
13. **Storage:** storage classes, encryption, sizes, expansion, access modes, reclaim policy, snapshot support, retention, and ownership for every PVC.
14. **Backup scope:** CPQ PostgreSQL, incident/auth SQLite, Gatus, Prometheus, Grafana, configuration, future journey evidence, and any external volumes; explicitly accept excluded data loss.
15. **Recovery objectives:** final RPO/RTO, retention generations, encryption, off-site custody, backup/restore identities, restore-test cadence, and on-call ownership for each data class.
16. **PostgreSQL:** logical versus physical tooling, WAL/archive behavior, consistency/quiescence, version compatibility, monitoring impact, and maintenance boundary.
17. **Restore data:** whether any exercise may use copied real lab data; if yes, approve classification, sanitization, isolation, retention, authorized operators, and destruction evidence.
18. **Upgrade/rollback:** application and database schema ownership, supported version window, forward-only migration policy, Helm rollback boundary, and data downgrade strategy.
19. **DR:** target region/cluster/account, recovery ownership, failover/failback behavior, DNS/Access decisions, degraded operation, exercise cadence, and evidence retention.
20. **Notifications:** destinations, credentials, retry/failure semantics, incident ownership, and whether backup/restore/cost alerts enter persistent Workspace Monitor incidents.
21. **Current cost — accepted 2026-08-19 (S9-D007):** absolute $0 out of pocket and no AWS resources in Sprint 9. A future EKS exercise must separately decide its per-exercise ceiling, estimator assumptions, verified credit treatment, required tags, orphan detection, alert thresholds, overrun authority, and teardown retention.

Explicit authorization remains required before creating accounts, registries, credentials, cloud resources, Kubernetes resources, backups, snapshots, restore targets, DNS/TLS, CI secrets, or any persistent-data mutation.
