# Development Lab Monitor — Delivery History and Sprint Planning

Cloud-ready operations are now planned through the multi-sprint [cloud-operations work plan](cloud-operations-work-plan.md), with epics and stories selected for future sprints. The completed and historical sprint records below remain intact. Initial planning closed on 2026-11-15 (CO-D106): the first planned sprint is Deployment foundation, selecting CO-01.04, CO-03.01, and CO-02.01 for source/tooling work; implementation has not started. Actual local provisioning remains unscheduled in CO-02.05.

## Planning assumptions

- Sprint length: two weeks.
- Delivery model: one reviewable increment at the end of every sprint.
- Review boundary: implementation may be prepared and validated locally, but no lab or cloud deployment occurs without an explicit deploy decision.
- Product direction: an enterprise operations console using the approved Relay Studio-like density and the existing fall color direction; it is an application, not a marketing site.
- Initial deployment: one Docker Compose stack on the existing CPQ lab server. This is an accepted upskilling-only co-location exception.
- Lab ingress: a user-managed Cloudflare tunnel for `monitor.jefferyhaynes.net`; tunnel credentials and policy remain outside this repository.
- Vantage limitation: the lab's public-path probe checks public URLs from the CPQ host and must never be described as independent external monitoring.
- Cloud intent: every application component must remain portable to managed Kubernetes or a comparable container platform.
- Quality gate: test-driven development, strict types, explicit failures, no committed credentials, and at least 90% coverage for server code.
- Scope discipline: a sprint does not begin until the preceding sprint's review findings are accepted, fixed, or explicitly deferred.

## Release milestones

| Milestone | Sprints | Reviewable outcome |
| --- | --- | --- |
| Monitoring foundation | 0 | Catalog, telemetry stack, probes, and guarded deployment automation |
| Enterprise monitoring MVP | 1–3 | Application shell, lab portal deployment, live deployment inventory, and traffic/performance dashboards |
| Operations workspace | 4–6 | Infrastructure topology, incident operations, and correlated logs/events |
| Enterprise controls | 7–8 | SSO/RBAC, PostgreSQL observability, and safe synthetic business journeys |
| Cloud-ready release | Future sprints; not yet assigned | Reproducible cloud deployment, backups, upgrades, and operational certification |

## Sprint portfolio

| Sprint | Name | Status | Demonstration at review |
| ---: | --- | --- | --- |
| 0 | Foundation and delivery guardrails | Complete and deployed | Render the stack, validate probes, and show deployment plans without mutating a target |
| 1 | Enterprise application shell | Deployed with Sprint 1.1 | Navigate the approved enterprise shell using fixture data |
| 1.1 | Portal packaging and lab deployment | Deployed and user-verified | Build and run the hardened fixture portal beside the monitoring stack, then review the reversible Cloudflare cutover |
| 2 | Live deployment inventory | Deployed and user-verified | See current status for CPQ, OAuth, Mailpit, and ERPNet from one screen |
| 3 | Traffic and performance | Complete, deployed, and user-verified | Inspect real request rate, errors, saturation, and latency graphs |
| 4 | Infrastructure topology | Complete, deployed, and user-verified | Drill from an environment into workloads, nodes, and dependencies |
| 5 | Alerts and incident operations | Complete, deployed, and user-verified | Persist, triage, acknowledge, silence, declare, and resolve alert-driven incidents |
| 6 | Logs and event correlation | Complete, deployed, and user-verified | Move from a failed service to relevant logs and Kubernetes events |
| 7 | Enterprise identity and access | Deployed and automatically verified; human acceptance in progress | Validate Cloudflare Access identity and verify role-scoped actions and audit records |
| 7.1 | PostgreSQL observability | Complete, deployed, and user-verified | Diagnose database availability, saturation, contention, and growth without exposing PostgreSQL publicly |
| 8 | Safe synthetic journeys | Foundation deployed; live activation explicitly deferred | Keep the disabled foundation isolated while separately tracking live identities, adapters, persistence, schedules, and acceptance |
| — | Cloud-ready operations work program | Epic/story planning in progress; sprint assignments pending | Deliver independently accepted stories from the cloud-operations work plan |

## Sprint 0: Foundation and delivery guardrails

### Status

Complete, deployed as the current lab monitoring foundation, and verified.

### Objective

Establish a dependable monitoring substrate and a guarded, repeatable path for reviewing and deploying it.

### Deliverables

- Strict service catalog and JSON Schema.
- Pinned Docker Compose stack for Prometheus, Grafana, Blackbox Exporter, node-exporter, cAdvisor, and two Gatus processes.
- Pinned `kube-prometheus-stack` Helm chart retained as the future cloud deployment path.
- One direct CPQ demo Prometheus scrape.
- Internal Gatus checks and a clearly labeled same-host public-path simulation.
- Status and metrics collection without a mandatory notification integration; delivery remains deferred until its destinations and credential workflow are explicitly approved.
- Single-host Docker, Kubernetes, and independent Gatus deployment scripts with plan, preflight, deploy, status, and verify boundaries.
- Environment and secret preparation runbook.

### Acceptance criteria

- Catalog validation reports six services, seven internal probes, and three external probes.
- Unit tests and strict type checking pass.
- Helm dependency resolution, lint, and template rendering pass with locked versions.
- Internal and external Compose files render successfully.
- The single-host lab Compose model passes both Compose v2 plugin and standalone `docker-compose` validation.
- The pinned Gatus image accepts both configurations while running as a non-root user.
- The CPQ metrics endpoint returns Prometheus text successfully.
- Deployment commands refuse mutation without exact target confirmation.
- Remote synchronization excludes `.env`, credentials, runtime databases, and Git metadata.
- `plan`, `preflight`, and `status` are non-mutating.

### Review gate

Approve or revise retention, resource limits, the cAdvisor host-access exception, secret ownership, Cloudflare Access policy, and loopback exposure rules before executing any deploy command. Kubernetes storage remains a separate cloud-path review.

## Sprint 1: Enterprise application shell

### Status

Implemented and tested locally. Fixture mode is enabled; no monitoring backend or lab deployment was changed.

### Objective

Turn the approved mockup direction into a responsive enterprise web application shell without coupling it to live monitoring systems yet.

### Deliverables

- Frontend architecture decision record and scaffold.
- Fall-color enterprise design tokens with accessible contrast.
- Left navigation, environment selector, global time range, command/search surface, alert indicator, and operator menu.
- Overview, Deployments, Infrastructure, Performance, Incidents, and Settings routes.
- Reusable cards, status badges, tables, chart frames, empty states, errors, skeletons, and stale-data indicators.
- Fixture-driven demo and visual regression baseline.

### Work items

- Convert the approved mockups into a canonical desktop shell at 1440×900 and a usable tablet layout.
- Define typography, spacing, density, semantic health colors, focus states, and chart palette.
- Add keyboard navigation, skip links, landmark structure, and reduced-motion support.
- Define frontend test, coverage, accessibility, lint, type-check, and production-build gates.
- Add a typed data-provider boundary so fixtures can be replaced by live APIs in Sprint 2.

### Acceptance criteria

- A reviewer can navigate every primary route without a backend.
- The result reads as an enterprise operations console rather than a landing page or slide.
- Loading, empty, partial failure, stale, unauthorized, and no-data states are visible and testable.
- No fixture can be mistaken for live data; fixture mode is labeled globally.
- Keyboard and automated accessibility checks pass for primary navigation.
- The production bundle builds reproducibly.

### Non-goals

- Live Prometheus, Gatus, Kubernetes, or log queries.
- Authentication or role enforcement.
- Production packaging and deployment to the lab; this is explicitly owned by Sprint 1.1.

## Sprint 1.1: Portal packaging and lab deployment

### Status

Implemented, deployed, tested, and user-verified before Sprint 2 began. The production image, Compose service, guarded deployment path, automated verification, and rollback runbook remain the Sprint 2 deployment baseline.

### Objective

Package the fixture-backed enterprise portal as a hardened container, add it to the existing CPQ-server Docker Compose profile, and provide a guarded, reversible transition of `monitor.jefferyhaynes.net` from Grafana to the portal.

### Target topology

| Component | Container port | Host binding | Public exposure after cutover |
| --- | ---: | --- | --- |
| Enterprise portal | 8080 | `127.0.0.1:3100` | `monitor.jefferyhaynes.net` through the user-managed Cloudflare tunnel and Access policy |
| Grafana | 3000 | `127.0.0.1:3000` | No longer the root destination; remains internal until a separate hostname is reviewed |
| Prometheus and other operator tools | Existing ports | Loopback | No change |

The portal remains fixture-backed in this increment. Its global fixture banner must remain visible after deployment.

### Deliverables

- Multi-stage portal Dockerfile that builds the tested Vite bundle and serves only production assets from a pinned, unprivileged web-server image.
- Web-server configuration with SPA fallback, `/healthz`, compression, immutable caching for hashed assets, no-cache handling for `index.html`, and reviewed security headers.
- `portal` service in the primary lab Compose stack with a read-only root filesystem, dropped capabilities, `no-new-privileges`, bounded CPU/memory, tmpfs runtime paths, and loopback-only port `3100`.
- Existing guarded lab deployment script extended to synchronize the portal build context and support `plan`, `preflight`, `deploy`, `status`, `verify`, and `logs` without weakening exact-confirmation behavior.
- Automated contract tests for the Docker build, Compose service, port isolation, health check, security controls, remote synchronization exclusions, and deployment-script command surface.
- Cloudflare cutover and rollback runbook. Tunnel credentials, account identifiers, and Access policies stay outside Git and remain user-managed.
- Image/build provenance recorded from the Git commit so an operator can identify and reproduce the deployed portal.

### Work items

- Write failing infrastructure-contract tests before adding the Dockerfile, web-server configuration, Compose service, and script changes.
- Build the portal image locally and on the deployment path; verify that development dependencies and source files are absent from the runtime image.
- Serve `/`, every primary SPA route, static assets, and `/healthz` directly from the container.
- Add remote preflight checks for Docker/Compose capacity, port `3100` availability, required source files, and the existing monitoring runtime configuration.
- Extend verification to check container health, the loopback portal URL, fixture disclosure, representative deep-link routing, existing Grafana health on `3000`, and all monitoring containers.
- Document the explicit Cloudflare sequence: deploy and verify on `3100`, change the tunnel origin, verify public TLS/Access/application behavior, then retain the old Grafana origin as the immediate rollback value.
- Document container and tunnel rollback separately. Application rollback restores the prior portal image; tunnel rollback points `monitor.jefferyhaynes.net` back to `http://localhost:3000`.

### Acceptance criteria

- `docker compose config --quiet` and the repository's standalone-Compose compatibility checks pass.
- A clean production image builds reproducibly from the reviewed commit and starts healthy without root privileges.
- `curl -fsS http://127.0.0.1:3100/healthz` succeeds on the CPQ server.
- Direct requests to `/`, `/deployments`, `/infrastructure`, `/performance`, `/incidents`, and `/settings` return the portal rather than a web-server 404.
- The deployed UI visibly states that data is fixture-backed and does not imply live monitoring.
- Grafana remains healthy on loopback port `3000`; Prometheus, Gatus, exporters, CPQ, OAuth, Mailpit, and ERPNet are not interrupted by the portal deployment.
- The portal stays within its reviewed CPU and memory limits during startup and representative navigation.
- Deployment still requires `--confirm-deploy lab-docker`; plan, preflight, status, verify, and logs remain non-mutating.
- Remote synchronization excludes `.env`, secrets, runtime databases, coverage output, `node_modules`, and local build artifacts.
- The Cloudflare cutover occurs only after local verification and an explicit operator decision. Public verification confirms TLS, Access protection, fixture disclosure, and primary-route navigation.
- Both container rollback and tunnel-origin rollback are documented and exercised in a non-destructive review.

### Failure modes to test

- Port `3100` is occupied or unavailable.
- The portal image fails to build, start, or become healthy within the bounded timeout.
- A deep link returns 404 because SPA fallback is missing.
- The portal becomes public before Cloudflare Access is active.
- The tunnel is changed before local verification completes.
- Grafana is accidentally stopped, exposed publicly, or overwritten by the portal service.
- A partial deployment leaves an unhealthy new container while the existing monitoring stack is still running.
- Rollback references a missing image or an undocumented prior tunnel origin.

### Review gate

Approve the portal port, resource limits, base-image pin, web security headers, Cloudflare Access policy, Grafana disposition, and rollback procedure before running the mutating deployment command or changing the tunnel origin.

### Non-goals

- Live monitoring data or a server API; Sprint 2 owns those integrations.
- Portal authentication or role enforcement; Cloudflare Access is the temporary lab boundary until Sprint 7.
- A public Grafana hostname.
- Kubernetes deployment, registry promotion, multi-host availability, or independent failure domains; the cloud-operations program owns cloud operational hardening.

## Sprint 2: Live deployment inventory

Status: implemented and tested locally on 2026-08-12, then deployed, automatically verified, and human-tested through the production UI on 2026-08-13. The initial accepted deployment operated in explicit partial mode. The current deployment has catalog, both Gatus collectors, Kubernetes inventory, and Prometheus evidence available; all six catalog services were healthy during final Sprint 4 acceptance.

### Objective

Replace overview fixtures with a trustworthy, read-only deployment inventory and health model.

### Deliverables

- Typed server/API adapter for the catalog, Gatus, and Kubernetes health summaries.
- Environment and deployment overview with current state, last check, version, endpoint, and ownership.
- Internal-versus-external reachability comparison.
- Data freshness, source attribution, and partial-source failure indicators.
- Service detail summary with direct links to source tools.

### Work items

- Define normalized health states: healthy, degraded, failing, unknown, paused, and stale.
- Preserve source timestamps instead of manufacturing a current timestamp in the UI.
- Add request deadlines, bounded concurrency, and explicit upstream error mapping.
- Redact credentials and sensitive headers from diagnostics.
- Add contract tests using representative Gatus, Kubernetes, and catalog responses.

### Acceptance criteria

- CPQ demo/test, OAuth, Mailpit, and ERPNet appear from the catalog without hard-coded UI records.
- Internal and external probe disagreement is displayed as diagnostic information, not averaged away.
- One failed upstream does not erase healthy data from other sources.
- Stale or unavailable data can never appear healthy.
- Server code meets the 90% coverage gate, including timeout and malformed-upstream paths.
- The API and UI are read-only in this program.

## Sprint 3: Traffic and performance

### Status

Complete, deployed, automatically verified, and human-tested. The live performance workspace uses the bounded Prometheus adapter and includes Portfolio request totals and request rate.

### Objective

Add real Prometheus-backed traffic, error, latency, and resource visualizations.

### Deliverables

- Prometheus query adapter with allow-listed query templates.
- Global time range and refresh controls.
- Request rate, error rate, latency percentiles, JVM/process, CPU, memory, pod restart, and saturation panels.
- Service and environment filters.
- Graph legends, units, thresholds, tooltips, no-data states, and query-error states.

### Acceptance criteria

- Graphs use server timestamps and clearly show query windows and resolution.
- Traffic, latency, and error panels are backed by recorded or live Prometheus fixtures in tests.
- Arbitrary PromQL cannot be submitted through public API parameters.
- Expensive ranges are bounded and down-sampled.
- Zero traffic is distinguishable from missing telemetry.
- CPQ demo performance can be correlated to its pod/resource state.

## Sprint 4: Infrastructure topology

### Status

Complete, deployed, automatically verified, and human-tested on 2026-08-14. Acceptance covered three namespaces, one ready node, 14 healthy workloads, 38 returned resources, environment filtering, resource search and details, and service-to-workload deep links.

### Objective

Let operators understand how deployments map to clusters, namespaces, workloads, pods, nodes, storage, and dependencies.

### Deliverables

- Environment topology view.
- Node, namespace, deployment, StatefulSet, pod, service, PVC, and ingress inventory.
- Dependency edges for CPQ, OAuth, Mailpit, ERPNet, Prometheus, and probe nodes.
- Resource pressure, restart, scheduling, and storage-capacity indicators.
- Drill-down drawer with source labels and recent Kubernetes events.

### Acceptance criteria

- Operators can move from an unhealthy catalog service to its Kubernetes workload when a mapping exists.
- Missing mappings are shown explicitly and can be corrected in catalog metadata.
- Crash loops, pending pods, failed mounts, and node pressure have distinct explanations.
- Large inventories remain searchable and usable without rendering every object at once.
- Kubernetes access remains read-only, fixed-resource allow-listed, and namespace-bounded.

## Sprint 5: Alerts and incident operations

### Status

Complete, deployed, automatically verified, and human-tested in the lab on 2026-08-14. Human acceptance confirmed persistent operator incident creation, live source and identity disclosure, audit evidence, and stale-version conflict handling that rejected a conflicting silence without saving it. Notification delivery remains explicitly unconfigured. The deployed Sprint 6 runtime still uses one server-configured lab operator identity; the locally tested Sprint 7 candidate replaces it with validated Cloudflare Access identity and continues to reject browser-selected actor fields.

### Objective

Provide a focused operational workflow for active problems without becoming a full ticketing system.

### Deliverables

- Persistent incident storage and a bounded incident API.
- Live alert ingestion or server-owned alert evaluation with explicit source health.
- Active and resolved alert inbox.
- Active/resolved, environment, severity, and text triage controls with service, owner, source, start time, and evidence context.
- Persistent acknowledgement, declaration, resolution, and bounded silence workflows.
- Runbook associations and an append-only audit history.
- Incident timeline assembled from monitoring events, state transitions, and operator annotations.
- An explicit unconfigured notification state; destination selection, delivery, and credential storage require a separate approved design.

### Acceptance criteria

- An acknowledged, declared, or resolved incident and its audit history survive an application restart without duplication or loss.
- Every state change validates the current state, requires confirmation, actor identity, and reason, and writes exactly one timestamped audit record.
- Invalid, repeated, stale, or out-of-order transitions fail explicitly and do not partially mutate incident or audit state.
- Silence scope and expiration are shown before submission; expired silences stop suppressing alerts without erasing their history.
- Duplicate alerts are grouped without losing per-source evidence, and a failed alert source cannot produce a false resolved or healthy state.
- Missing notification configuration is explicit. If delivery is later approved, delivery failure remains visible and never marks an incident resolved.
- Representative alert, acknowledgement, silence-expiry, declaration, resolution, restart, duplicate-delivery, malformed-input, and partial-source sequences pass deterministic tests.
- Server coverage remains at least 90%, including persistence failures and invalid transition branches.

### Local verification

- Alert evaluation groups a repeated service-health fingerprint while preserving per-source evidence and occurrence counts.
- Recovery remains active for operator review; later alert recurrence and post-resolution evidence produce audited recurrence or reopening transitions.
- Declarations and acknowledgement, declaration, silence, expiration, and resolution transitions commit incident state and exactly one audit record in one SQLite transaction.
- Optimistic versions reject stale operators; unsupported, repeated, malformed, oversized, and out-of-order commands do not partially mutate state.
- Incident reads are non-mutating. Evaluation runs at startup and on a non-overlapping bounded interval.
- Server coverage is 99.21% statements/lines, 92.78% branches, and 98.54% functions across 81 tests.

### Post-sprint operational follow-up

- Confirm the host-mounted database remains intact across a subsequent container replacement and restart.
- Define and test a recoverable SQLite backup/restore procedure before treating the lab incident database as durable operational recordkeeping.
- Keep notification delivery unconfigured until destinations, credentials, retry semantics, and failure disclosure are explicitly approved.

### Failure modes to test

- Incident storage is unavailable, read-only, full, corrupt, or at an unsupported schema version.
- The process stops between an incident transition and its audit write; recovery must not leave one without the other.
- The same alert is delivered repeatedly, or resolution arrives before firing evidence because of retry or clock skew.
- Two operators submit conflicting transitions from stale incident versions.
- Actor identity is absent, malformed, or supplied through an untrusted header.
- A silence is overbroad, has no bounded expiration, expires during downtime, or is evaluated with a skewed clock.
- One alert source times out or returns malformed or oversized data while other sources remain valid.
- Runbook metadata points to an unknown service, unsafe URL, missing target, or stale association.
- Notification configuration is absent, rejected, or unavailable; credentials or sensitive destination data must not enter API responses, logs, audit records, or committed files.
- Unsupported methods, oversized fields, invalid filters, and unbounded history requests are rejected without partial mutation.

## Sprint 6: Logs and event correlation

### Status

Complete, deployed, and user-verified on 2026-08-15. The namespace-bounded `pods/log` rule was reviewed and applied separately to the existing inventory service account; the deployment script did not apply or change RBAC. Deployment verification and the Sprint 6 human acceptance script passed after correcting k3s pod-log content negotiation.

### Objective

Add bounded log search and correlate application, probe, and Kubernetes evidence around a failure.

### Deliverables

- Selected log backend and collection architecture.
- Time-bounded service/pod log viewer.
- Search by environment, service, pod, severity, and correlation ID.
- Kubernetes event stream and links from metrics/alerts into the relevant time window.
- Downloadable redacted diagnostic bundle.

### Implemented architecture

- Uses the Kubernetes Pod Log API as the bounded lab source; no durable log aggregation or retention backend is implied.
- Resolves catalog `Deployment` and `StatefulSet` mappings to pods through server-read selectors and resolves catalog `Pod` mappings by exact name. The browser cannot select namespaces, arbitrary resource paths, label selectors, or Kubernetes query parameters.
- Restricts windows to 15 minutes, 1 hour, 6 hours, or 24 hours; caps pods at 8, current/previous container streams at 16, returned lines at 500, relevant events at 5 per object and 50 overall, each upstream log body at 64 KiB, and Kubernetes concurrency at 4 by default.
- Retrieves previous logs only for containers with observed restarts. One stream or event-source failure produces an explicit partial result and omission instead of erasing successful evidence.
- Redacts credential URLs, bearer values, sensitive headers, common key/value secrets, and common JSON secret fields before the browser response or diagnostic export is assembled.
- Links service details, performance correlation, and selected incidents to `/logs` while preserving the selected global range in the URL.
- Generates diagnostic JSON only from a server response that declares redaction. The bundle retains sources, omissions, filters-applied flags, caps, and truncation metadata.

### Acceptance criteria

- An operator can move from a failed health probe to relevant logs without rebuilding the time filter.
- Queries have enforced time, row, and concurrency limits.
- Secret and token patterns are redacted before UI display or export.
- Log-backend failure does not break health and metrics screens.
- Diagnostic bundles declare included sources, omissions, and redactions.

### Failure modes to test

- The Kubernetes token is missing, empty, expired, or lacks `pods/log` while ordinary inventory and events remain readable.
- A Deployment or StatefulSet selector is missing or malformed, maps no current pods, or maps more pods than the server cap.
- A pod has multiple containers, a restarted container has no previous log, or one container returns unauthorized, timeout, oversized, or malformed text.
- Log lines omit timestamps, use nanosecond timestamps, exceed the per-line display bound, contain JSON secrets, or contain credentials in headers, URLs, and key/value forms.
- Search text, correlation IDs, pod names, environment/service relationships, ranges, severities, duplicate parameters, and unsupported parameters are invalid or oversized.
- Events are missing timestamps, outside the selected window, unrelated to the mapped workload, over the event cap, or unavailable while log streams remain valid.
- A result contains zero matching lines because of filters; the UI must distinguish that from an unavailable source and never display missing evidence as zero activity.
- Browser diagnostic export is unavailable or receives evidence without the required redaction declaration.

### Non-goals

- Durable, multi-node log aggregation, indexing, retention, backup, or deleted-pod history.
- Arbitrary Kubernetes log access, shell access, exec, attach, watch, mutation, or cluster-wide namespace enumeration.
- Notification destinations, notification credentials, enterprise identity, or application RBAC.

## Sprint 7: Enterprise identity and access

### Status

Implemented, deployed, and automatically verified on 2026-08-16. Cryptographic validation of the existing Cloudflare Access application assertion, exact host-provisioned roles, authenticated incident attribution, browser role awareness, authentication audit, reverse-proxy protection, and deployment guardrails are complete. Public-browser acceptance confirmed Cloudflare login, the configured Operator identity, and the corrected logout flow. Viewer and Administrator role-matrix checks remain open before Sprint 7 can be marked fully accepted. No repository-managed Cloudflare configuration was changed.

### Objective

Reuse the existing Cloudflare Access login boundary, validate its signed identity at the origin, and enforce least-privilege operator roles.

### Deliverables

- RS256 validation of the exact Cloudflare Access team issuer and Workspace Monitor application audience through rotating remote JWKS.
- Explicit rejection of malformed, expired, premature, excessive-lifetime, wrong-issuer, wrong-audience, wrong-type, organization, and service assertions.
- Exact host-only email-to-display-name Viewer, Operator, and Administrator mappings with no wildcards or domain grants.
- Server-side authorization for every incident mutation and the administrator-only authentication-audit API.
- Same-origin mutation checks, bounded assertion lifetime and clock skew, Access logout, and fail-closed signing-key retrieval.
- Safe same-origin identity endpoint plus browser read-only behavior for Viewers without treating UI hiding as authorization.
- Authentication and authorization audit records with bounded, secret-free metadata; authenticated incident audit attribution for successful operations.
- Nginx authentication enforcement for pages, assets, monitoring APIs, and proxied source tools while retaining only public `/healthz`.
- Deployment preflight for the mandatory team domain, audience, persistent audit storage, and an individually mounted UID/GID `10001`, mode-`0400` role-mapping file.

### Acceptance criteria

- Anonymous requests cannot access protected pages, assets, monitoring APIs, incident data, or proxied source tools.
- Authenticated Viewers can read monitoring evidence but cannot declare, acknowledge, silence, or resolve incidents.
- Operators can run only the existing approved incident commands; Administrators add only the authentication-audit read capability.
- Every mutation derives actor ID, display name, and role from the newly validated Access assertion; browser actor or role fields are rejected.
- Expired, malformed, incorrectly signed, wrong-audience, wrong-issuer, wrong-type, service, organization, or unmapped assertions fail closed.
- Signing-key endpoint failure returns an explicit unavailable state and never falls back to the configured lab actor or grants access.
- Authorization failures reveal no assertions, cookies, raw claims, signing keys, upstream details, or protected evidence.
- Authentication audit records actor, action, outcome, reason code, and bounded metadata; incident audit records the authenticated actor for successful mutations.
- Server coverage remains at least 90%; automated deployment verification proves anonymous fail-closed behavior and human acceptance proves all three configured roles.

### Failure modes to test

- Missing, malformed, oversized, expired, premature, wrong-key, wrong-algorithm, wrong-issuer, or wrong-audience assertions.
- Organization and service tokens, invalid subjects/emails/timestamps, and clock skew outside the approved tolerance.
- The remote Access JWKS endpoint is unavailable, times out, rotates keys, or returns no matching key.
- The role mapping is missing, corrupt, incorrectly owned, too permissive, duplicated, wildcarded, empty, oversized, or does not contain the identity.
- Viewer and anonymous clients call every mutation directly; browser payloads add actor/role fields; origin/fetch-site headers are missing or cross-site.
- Authentication and authorization errors attempt to place assertions, cookies, personal claims, signing keys, provider details, or unbounded values in responses and audit records.

### Deployment decisions still required

- Approve the exact existing Cloudflare Access team domain and Workspace Monitor application audience.
- Approve exact individual Viewer, Operator, and Administrator email/display-name mappings with no wildcard grants.
- Approve secure role-file transfer, atomic replacement, emergency removal, audit-database backup, and API restart procedures.
- Confirm Cloudflare configuration remains outside this repository and neither CPQ nor Keycloak requires a change.
- Identify human test users for all three roles and explicitly authorize deployment after the mapping file is provisioned.

See [ADR 0007](adr/0007-enterprise-identity-access.md) for the complete architecture and failure contract.

## Sprint 7.1: PostgreSQL observability

### Status

Complete, deployed, automatically verified, and human-tested on 2026-08-16. Independent PostgreSQL 17 services for CPQ Demo (`default`) and CPQ Test (`cpq-test`) now have separate `pg_read_all_stats`-only monitoring roles, namespace-local Secrets, hardened private exporters, allowlisted Prometheus evidence, recording and alert rules, and bounded portal panels. Both exporters were Ready with no restarts and reported `pg_up == 1`; the existing database pods remained available without replacement. Deployment verification passed, and public-browser acceptance confirmed current PostgreSQL evidence for both CPQ environments without adding PostgreSQL to the application service catalog. ERPNext/MariaDB and Keycloak storage remain out of scope.

### Objective

Add direct, least-privilege PostgreSQL health and performance evidence so operators can distinguish database failures from application and synthetic-journey failures.

### Deliverables

- A pinned PostgreSQL exporter deployed on private networking beside each explicitly approved PostgreSQL instance.
- A dedicated read-only monitoring database role with only the minimum exporter permissions and separately provisioned credentials.
- Private Prometheus scrape configuration with no public PostgreSQL, exporter, browser-tool, or Cloudflare tunnel exposure.
- Environment- and service-scoped metrics for exporter/database availability, connection utilization, transaction rate, lock waits, deadlocks, long-running transactions, database size/growth, and replication lag where replication exists.
- Bounded Workspace Monitor performance evidence and incident rules for the approved database signals, with honest unavailable, partial, stale, and no-data states.
- Deployment preflight, verification, rollback, and credential-rotation guidance that does not print connection strings or credentials.
- An explicit decision on whether `pg_stat_statements` is justified; it remains disabled unless its operational overhead and query-privacy implications are approved.

### Acceptance criteria

- Each approved PostgreSQL instance produces a current `pg_up` signal and the bounded metrics approved for its topology.
- Prometheus and the exporter reach PostgreSQL only over approved private paths; no new public hostname, LoadBalancer, tunnel, or browser route is created.
- The monitoring role cannot create, update, delete, truncate, execute application mutations, manage roles, or read application row data beyond explicitly required statistics views.
- Workspace Monitor identifies the affected environment and database dependency without exposing hosts, usernames, connection strings, queries, bind values, schema contents, or credentials.
- Connection saturation, sustained lock contention, deadlocks, unavailable exporters, unavailable databases, stale scrapes, and excessive metric cardinality have explicit and tested behavior.
- A missing or invalid monitoring credential fails only the affected database evidence and never causes live mode to use fixtures or treat the database as healthy.
- Existing PostgreSQL, CPQ, Keycloak, Grafana, Prometheus, Gatus, and portal workloads remain available during a guarded deployment and rollback exercise.
- Automated tests, lint, type checks, builds, deployment contracts, and accessibility checks pass; server coverage remains at least 90%.

### Failure modes to test

- PostgreSQL is unreachable, restarting, read-only, overloaded, or rejects the monitoring connection.
- The exporter is unavailable, times out, returns malformed metrics, or reports a stale scrape.
- Credentials are missing, expired, rotated, incorrectly owned, over-privileged, or accidentally included in a diagnostic path.
- One environment fails while other database evidence remains valid and clearly labeled partial.
- Metrics are absent because a feature such as replication or a statistics extension is not enabled.
- Lock, database, table, or query labels create unsafe cardinality or reveal sensitive identifiers.
- Alert thresholds flap during short maintenance windows or remain silently healthy after evidence disappears.

### Accepted deployment decisions

- CPQ Demo and CPQ Test are the complete initial PostgreSQL scope and remain independently credentialed and monitored.
- Each exporter is namespace-local and private. The existing trusted single-node lab transport uses explicitly accepted `sslmode=disable`; future TLS hardening must use verified certificates and `verify-full` rather than silently weakening validation.
- Each database role receives only `CONNECT`, `pg_read_all_stats`, bounded timeouts, and a connection limit of two. Credentials remain namespace-local and outside Git and deployment archives.
- Prometheus retains only the approved metric allowlist and catalog service/environment labels. Database, schema, host, username, connection, application, and query labels are not exposed to the portal.
- `pg_stat_statements`, query text, table/index/WAL collectors, and replication collectors remain disabled. Notification delivery and persistent incident ingestion of these alert rules remain unconfigured.
- Rotation, revocation, rollback, and any later PostgreSQL TLS work remain explicit operator procedures rather than deployment-script side effects.

See [ADR 0008](adr/0008-postgresql-observability.md), the [Sprint 7.1 operator runbook](../deployment/POSTGRESQL_OBSERVABILITY.md), and the [human acceptance record](sprint-7.1-human-test-script.md).

### Non-goals

- Public database or exporter access, a Cloudflare database tunnel, or browser query tooling.
- Query execution, schema browsing, row inspection, database administration, or automatic remediation.
- Backup, restore, disaster recovery, storage migration, or production data retention; the cloud-operations program owns those capabilities.
- Durable database log aggregation or unrestricted slow-query capture.

## Sprint 8: Safe synthetic journeys

Status: in progress. The versioned disabled-by-default execution policy, cleanup/replay invariants, read-only evidence API, and `/journeys` view are implemented. Live identities, endpoint bindings, persistence, schedules, and application mutations remain blocked on the decisions in [ADR 0009](adr/0009-safe-synthetic-journey-foundation.md) and the [Sprint 8 threat model](sprint-8-threat-model.md).

Review-gate decision recorded 2026-08-18: the remaining live-activation work is explicitly deferred from the cloud-operations program. Sprint 8 remains open and incomplete, all four journeys remain independently disabled, and the cloud-operations program must not create journey identities, credentials, provider adapters, persistence, schedules, or live mutations.

Deferred Sprint 8 scope remains tracked as:

- approved dedicated identities and authentication contracts;
- environment-bound CPQ, Mailpit, ERPNext, and OAuth adapters;
- persistent execution claims, restart recovery, evidence retention, and orphan handling;
- scheduler, cadence, concurrency, retry, alerting, and any manual-run authorization; and
- live activation plus separate automated and human acceptance.

Re-entering this work requires its own decisions, test-first implementation, deployment authorization, and acceptance record. The deferral satisfies the preceding-sprint review gate for starting the cloud-operations program but does not mark Sprint 8 complete.

### Objective

Monitor user-relevant behavior without creating unsafe or accumulating test data.

### Deliverables

- Versioned journey definitions and runner isolation policy.
- OAuth token acquisition and CPQ authenticated-read journey.
- CPQ create/read/update/cleanup journey using dedicated synthetic records.
- Mailpit delivery confirmation journey.
- ERPNet read-only or explicitly approved reversible journey.
- Step duration, failure reason, cleanup status, and evidence views.

### Acceptance criteria

- Journeys use dedicated least-privilege identities and isolated data markers.
- Destructive or irreversible operations are prohibited by policy and tests.
- Cleanup runs after both success and recoverable failure.
- A cleanup failure raises a separate alert and records the orphan identifier.
- Secrets are unavailable to the browser and redacted from every artifact.
- Each journey can be disabled independently without editing application code.

## Cloud-ready operations work program

Status: multi-sprint epic/story planning in progress; sprint assignments are pending. The [cloud-operations work plan](cloud-operations-work-plan.md) is the active backlog. The Sprint 8 review gate was satisfied by the explicit dated deferral above; Sprint 8 remains open. No cloud, Kubernetes, secret, backup, restore, DNS/TLS, CI-credential, or persistent-data mutation is authorized. See the [cloud-operations discovery and decision record](cloud-operations-decisions.md) and [cloud-operations threat model](cloud-operations-threat-model.md).

Accepted network decision as of 2026-08-18: CPQ Demo and Test PostgreSQL must both be permanently cluster-only. Laptop investigation uses an on-demand encrypted tunnel for DBVisualizer; a future cloud DB Manager must use in-cluster or approved private-network access. The live Demo `LoadBalancer` remediation is tracked as a separate test-first implementation step and has not yet been applied.

Accepted local-validation decision as of 2026-08-19: the first isolated target is a disposable `kind` cluster backed by a dedicated Lima container runtime. All heavyweight VM, container, cluster, volume, and generated test-data storage must live in a grow-on-demand APFS disk image with a 200 GiB maximum, stored on the external T7 SSD; the existing exFAT T7 volume must not be reformatted. Implementation repeats the test, diagnose, fix, and full-retest loop until every approved gate passes. Before Test/Demo promotion, the disposable cluster, runtime, virtual disks, volumes, networks, temporary credentials, and generated data are deleted, while only versioned source/artifacts and redacted certification evidence are retained.

Accepted validation-image encryption decision as of 2026-08-20: encryption applies only inside one clearly named Workspace Monitor validation disk-image container stored on the T7. The T7 filesystem and every existing document remain unencrypted and untouched. The passphrase is held only in macOS Keychain, never Git/scripts/history/logs/environment files. Every create, mount, write, unmount, and teardown operation validates the exact image path and mounted-volume identity; recursive operations against `/Volumes/T7`, sibling-file changes, reformatting, repartitioning, and whole-drive encryption are prohibited.

Accepted RAM-bounded integration decision as of 2026-08-20: the disposable environment must not duplicate the full lab application and monitoring stack. Only the minimum Workspace Monitor components needed for the current test run locally. Failure, mutation, malformed-response, and destructive tests use explicit lightweight simulations with generated data; approved live integration is read-only through temporary allow-listed tunnels. Every tunnel fixes its source, destination, port/service, purpose, timeout, health check, owner, and teardown proof, binds only to laptop loopback or an isolated Lima interface, and must never create a LAN/public listener or broad route into k3s. GitHub Actions receives no lab credential or tunnel access.

Accepted local-resource decision as of 2026-08-20: the dedicated Lima environment has a hard ceiling of 6 GiB RAM and 4 CPU cores and runs only one validation profile at a time. Startup refuses elevated host memory pressure, approaching the VM limit stops the run with bounded diagnostics, and no script may increase resources automatically. Capacity failures require sequencing or redesign; workload resource limits and production security settings cannot be silently weakened to obtain a pass.

Accepted live-integration allowlist as of 2026-08-20: temporary SSH tunnels may reach only the lab host's loopback-bound Prometheus (`127.0.0.1:9090`), internal Gatus (`127.0.0.1:8085`), and public-path Gatus (`127.0.0.1:8186`) APIs. Kubernetes access uses exact egress to the existing `https://192.168.86.246:6443` endpoint with its private CA and bounded read-only identity; TLS verification cannot be weakened. Workspace Monitor validation creates no direct tunnel to CPQ, Keycloak/OAuth, Mailpit, ERPNet, Portfolio, PostgreSQL, Grafana, or exporters. DBVisualizer database tunneling remains a separate operator workflow.

Accepted temporary-portal access decision as of 2026-08-20: only the disposable Workspace Monitor portal is exposed, through `kubectl port-forward` bound to laptop `127.0.0.1`. Local Ingress is disabled and no provider/source tool, `LoadBalancer`, `NodePort`, host network, LAN listener, controller, certificate, DNS, Cloudflare setting, or current lab route changes. Optional Ingress/TLS configuration receives schema, render, and policy tests; live Ingress/TLS certification remains future work. The Docker Compose portal and `monitor.jefferyhaynes.net` remain unchanged.

Accepted local-authentication decision as of 2026-08-20: authentication remains enabled and fail-closed in ordinary local development. Only an automated authentication profile starts an on-demand test issuer with a per-run in-memory key and short-lived synthetic Viewer, Operator, and Administrator assertions. It exercises the production verification and invalid-token paths, has no login/password/real identity/persistence/Cloudflare material/LAN or public listener, and is deleted after the test. There is no authentication-disabled mode; real Cloudflare browser acceptance remains separate lab testing.

Accepted local-secret decision as of 2026-08-21: the disposable validation environment uses only per-run synthetic credentials stored inside the encrypted validation image and deleted with it. Real lab, Cloudflare, PostgreSQL, human, and cloud credentials are prohibited. Existing Docker Compose secret files and handling remain unchanged. Temporary Kubernetes and SSH-tunnel integration identities are separately time-bounded, read-only, allow-listed, and verified removed. Helm contains non-secret references only; installing a real external-secret backend or controller is not part of the current local environment.

Accepted Helm secret-ownership decision as of 2026-08-23: the application chart is backend-neutral and references only pre-existing Kubernetes Secret names and keys. It never contains, creates, or owns credential values. The local validation installer provisions per-run synthetic Secrets outside the application release, and a separate future integration layer may use an approved external-secret controller, CSI provider, or cloud backend without changing the application chart or its rollback boundary.

Accepted secret-failure decision as of 2026-08-23: install and upgrade refuse missing, wrong-namespace, malformed, or incomplete Secret references. An application-critical identity failure makes the API unready and protected requests fail closed; a provider-specific credential failure keeps diagnostic availability but marks that source unavailable and prevents affected services from appearing healthy. Liveness remains separate from readiness to avoid restart loops. Empty, fixture, unauthenticated, previously rejected, and indefinitely cached credentials are prohibited fallbacks, and replacement requires a verified reload or controlled rollout.

Accepted future AWS secret-architecture preference as of 2026-08-23: future EKS certification should evaluate AWS Secrets Manager with a separately managed External Secrets Operator using EKS Pod Identity. Use namespace-scoped stores and exact environment-path IAM permissions, with separate application, monitoring, backup, and restore roles. Static AWS access keys and `ClusterSecretStore` are prohibited absent a later reviewed exception. This records a preferred future design only and does not authorize or create an AWS account, IAM role, secret, EKS component, or Kubernetes resource.

Accepted and implemented lab Kubernetes-token renewal control: retain the seven-day read-only inventory token and use a daily host-local privileged timer that rotates at day five. The workflow validates exact allow/deny RBAC and a live read before atomic replacement, recreates only `inventory-api`, and verifies API health plus Kubernetes source evidence afterward. Failure before replacement preserves the current token and API; later failure atomically restores the prior token and attempts scoped container recovery. The token never enters Git, CI, process arguments, logs, diagnostics, or command output. The implementation and adversarial suite were installed and live-tested on 2026-09-20. Two real failures—expected nonzero denial status from `kubectl auth can-i` and Snap Compose confinement—left the prior credential intact before fixes; the final run rotated successfully, retained exact file ownership/mode, restored HTTP 200 Kubernetes evidence, and passed the standard lab verification.

Accepted CPQ Test architecture-alignment decision as of 2026-09-20: retain CPQ Test as one catalog service while mapping its `cpq-test/application` Deployment, the `cpq-test-services` Email and Document API/worker Deployments, and the private RabbitMQ StatefulSet as workload evidence. The isolated `cpq-test-services/mailpit` Deployment joins the existing shared Mailpit catalog service. Inventory, topology, logs, and events gain read-only access to `cpq-test-services`; no application, queue, broker, database, or Secret mutation is added. RabbitMQ management/API exposure, credentials, queue-depth and dead-letter metrics, message inspection, and administrative actions remain deferred until a separately approved private metrics design exists.

Accepted temporary validation-access lifetime as of 2026-08-24: Workspace Monitor synthetic credentials, temporary Kubernetes identities, and SSH tunnels have an eight-hour hard maximum and terminate earlier on completion, failure, cancellation, laptop sleep, connectivity loss, or teardown. They cannot self-renew or remain indefinitely in the background. Continuing requires a new explicit run with new credentials. Preflight rejects prior-run listeners, credentials, processes, or ownership markers, and teardown retains only secret-free removal evidence. The separate DBVisualizer operator tunnel is unaffected.

Accepted local Secret-bootstrap decision as of 2026-08-25: a versioned read-only plan precedes confirmation-gated bootstrap. Before generation, bootstrap verifies the exact T7 image, mounted volume, Lima instance, `kind` cluster, context, namespace, and run marker. It creates cryptographically random synthetic values and transmits them directly to Kubernetes with shell tracing disabled, never through command arguments, shell history, temporary files, logs, Helm values, or rendered manifests. Every Secret has exact environment/run ownership labels; Helm starts only after required names and keys validate. Failure removes only exact-run material, and evidence contains no values.

Accepted secret-audit retention decision as of 2026-08-29: detailed lifecycle evidence exists only within the encrypted disposable image and is deleted with it; ordinary exploratory and failed runs leave no permanent artifact. The successful final certification run produces one small redacted repository record containing source/run identity, logical credential categories, validation outcomes, timestamps, tool versions, and teardown proof, but no values, sensitive identifiers, reusable assertions, low-entropy hashes, Secret data, backend paths, or unrestricted output. Lab inventory-token renewal keeps secret-free host metadata for 30 days. Future AWS audit retention remains deferred.

Accepted synthetic-secret recovery and key-custody decision as of 2026-09-01: local synthetic Secrets are intentionally non-recoverable and are never backed up, exported, escrowed, or copied off the validation image. Loss or corruption abandons the run and triggers clean regeneration. The validation-image passphrase exists only in the user's macOS Keychain, with no recovery file, printed key, cloud escrow, or second copy. Losing it affects only the disposable image, not other T7 documents, the lab, or source. Existing real lab credentials remain separately managed; future AWS secret DR and backup-encryption key custody remain separate decisions.

Accepted local namespace decision as of 2026-11-06: use `workspace-monitor` for portal/API resources and `workspace-monitor-observability` for supporting observability, simulations, and test infrastructure in the disposable Kubernetes environment. This creates separate application and supporting-service security boundaries without the operational overhead of a namespace for every independent release. Service-account, RBAC, cluster-scope exception, NetworkPolicy, egress, and test-source decisions remain open.

Accepted local service-account decision as of 2026-11-06: every workload or independently managed release receives its own Kubernetes service account. Portal, API, Gatus, Prometheus, exporters, and test infrastructure do not share identities. Automatic service-account token mounting is disabled unless the workload requires Kubernetes API access, and each identity receives only its exact approved permissions. Allowed resources, cluster-scope exceptions, NetworkPolicy, egress, and test-source decisions remain open.

Accepted local namespaced-RBAC decision as of 2026-11-06: in only `workspace-monitor` and `workspace-monitor-observability`, the API may `get`, `list`, and `watch` Pods, Pod logs, Deployments, StatefulSets, ReplicaSets, Services, Ingresses, PVCs, and Events. This exact allowlist supports current inventory, topology, event, and log features. Secrets, ConfigMaps, exec/attach, port-forwarding, writes, and administrative resources remain prohibited. Cluster-scope exceptions, NetworkPolicy, egress, and test-source decisions remain open.

Accepted local cluster-RBAC decision as of 2026-11-06: the API may `get`, `list`, and `watch` Nodes and Namespaces through a narrow ClusterRole. PersistentVolumes, StorageClasses, RBAC objects, CRDs, admission resources, other cluster-scoped resources, and every cluster-level write remain prohibited. NetworkPolicy, egress, and test-source decisions remain open.

Accepted local default-deny decision as of 2026-11-06: both disposable-environment namespaces deny ingress and egress by default. Every permitted connection must be documented and allowed explicitly; omitted or unexpected namespace, cluster, or outbound traffic remains blocked. Required egress destinations and test-source decisions remain open.

Accepted local egress decision as of 2026-11-06: every allowed outbound flow names its exact source workload, destination, protocol, and port. Approved categories are DNS, portal-to-API, API-to-Kubernetes API, API-to-ephemeral test issuer/JWKS, and explicitly approved simulated or tunneled monitoring providers. No workload receives general internet access or unrestricted HTTPS egress. The test-source decision remains open.

Accepted local test-source decision as of 2026-11-06: browser and API tests reach the temporary portal only through the approved laptop `127.0.0.1` port-forward. Short-lived labeled test Pods with a dedicated service account run positive and negative NetworkPolicy probes and are deleted after each run. No permanent in-cluster test runner or GitHub-to-lab network path exists. The local NetworkPolicy-enforcing plugin remains to be selected.

Accepted local network-enforcement decision as of 2026-11-06: a version-pinned Calico installation enforces NetworkPolicies in the disposable `kind` cluster. The default `kind` network alone is not accepted as policy enforcement. Positive and negative flow tests must pass within the existing 6 GiB RAM ceiling; Cilium and Antrea are not added to the current validation path.

Accepted the cloud-operations program application-persistence decision as of 2026-11-09: retain Workspace Monitor's persistent `incidents.sqlite` and `auth.sqlite` databases and run exactly one API replica. Migrating these stores to PostgreSQL and horizontally replicating the API remain future work. Gatus retains its independently managed SQLite persistence and does not change the Workspace Monitor API replica boundary.

Accepted local portal-replica decision as of 2026-11-09: run one steady-state stateless portal replica. A rolling update may create one temporary surge Pod and must return to one replica. Tests cover restart, replacement, and failed-rollout recovery without representing a single-node disposable environment as node-level high availability.

Accepted local node-topology decision as of 2026-11-09: use one Lima-hosted `kind` node for both the control plane and workloads. This preserves the 6 GiB resource ceiling and validates workload restart, replacement, upgrades, and rollback, but it does not certify resilience to loss of a node, VM, laptop, storage device, or availability zone.

Accepted local disruption-budget decision as of 2026-11-09: the single-node profile has no active PodDisruptionBudget. A PDB cannot create availability for a single replica and would instead block voluntary maintenance. Chart support may be enabled only in a future environment with at least two safe replicas distributed across real failure domains.

Accepted local autoscaling decision as of 2026-11-09: horizontal autoscaling is disabled. Portal and API use fixed one-replica deployments with tested CPU and memory requests and limits. API autoscaling is prohibited while it owns single-writer SQLite, and any future autoscaling configuration remains disabled until a multi-node persistence and availability architecture is separately approved.

Accepted local maintenance-rollout decision as of 2026-11-12: the stateless portal uses `RollingUpdate` with `maxUnavailable: 0` and `maxSurge: 1`. The single-writer API uses `Recreate` so old and new versions never open `incidents.sqlite` or `auth.sqlite` concurrently. A brief, visible API maintenance interval is accepted, and certification must exercise failed-upgrade rollback without data loss.

Accepted local storage-provisioning decision as of 2026-11-12: use a version-pinned local-path provisioner for dynamically provisioned `ReadWriteOnce` PVCs inside the Lima VM. All backing storage must be contained in the encrypted APFS validation image on the T7, and implementation must verify that path before provisioning. Capacity, expansion, reclaim policy, snapshot support, retention, and per-volume ownership remain separate decisions.

Accepted local persistent-data retention decision as of 2026-11-12: routine Helm uninstall preserves PVCs, and their PVs use a `Retain` reclaim policy. Reinstall and rollback tests must exercise preserved data. Confirmed final teardown deletes only exact-run storage inside the validated disposable environment; retention during testing does not exempt that storage from the agreed complete final teardown.

Accepted local application-volume layout decision as of 2026-11-12: keep `incidents.sqlite` and `auth.sqlite` as separate files on one application-owned PVC, matching the current Compose layout. Supporting monitoring releases retain independent storage outside the application PVC. Application-volume capacity remains to be decided.

Accepted local application-volume capacity decision as of 2026-11-12: request 1 GiB initially for generated incident and authentication-audit test data, including WAL activity. Images, supporting monitoring data, and restore targets use separate storage within the encrypted T7 validation image. A PVC request is not evidence of an enforced disk quota; implementation must verify provisioner quota enforcement separately. Expansion remains to be decided.

Accepted local application-volume growth decision as of 2026-11-12: capacity is fixed for each disposable test run. If testing requires more capacity, stop, review the storage requirement, and start a fresh run with an explicitly revised capacity. Preserve existing evidence until deliberate run disposal under the agreed evidence-retention rules. Automatic expansion is prohibited, and larger-volume data migration testing remains deferred.

Accepted local snapshot-scope decision as of 2026-11-12: certify recovery using database-consistent backups, including consistent SQLite backups, and restore generated data into isolated empty targets. Volume-snapshot infrastructure and snapshot recovery are deferred to future storage certification. This decision authorizes no backup, snapshot, restore target, or access to current lab data.

Accepted the cloud-operations program recovery-scope decision as of 2026-11-12: recovery procedures cover incident/authentication SQLite, Gatus history, approved Grafana state, versioned configuration, and separate CPQ Demo and Test PostgreSQL recovery. Prometheus is rebuilt from versioned configuration after storage failure; loss of historical metrics is explicitly accepted. Initial exercises use generated data. This decision authorizes no access to or copying, backup, or restoration of live lab data; tooling, recovery objectives, retention, custody, and execution authorization remain separate decisions.

Accepted cloud, cost, and coexistence decision as of 2026-08-19: AWS is the future managed-cloud certification target, but the EKS certification environment is deferred to the cloud-operations program future-work bucket. The current AWS out-of-pocket ceiling is absolute $0, and the cloud-operations program creates no AWS account or billable AWS resource. The AWS path remains additive and independently deployable; Docker Compose is the primary lab profile and must operate normally when AWS is unavailable, unconfigured, unauthenticated, or fully torn down. The cloud-operations program must not make lab startup, deployment, monitoring, identity, storage, rollback, or recovery depend on AWS, must not automatically copy lab data into AWS, and must not replace the lab profile without a later explicit decision.

Accepted Helm ownership decision as of 2026-08-19: use separate release boundaries. The `workspace-monitor` application chart owns the portal, API, approved application persistence, application Services, service accounts/RBAC, NetworkPolicies, Pod Security settings, and approved portal Ingress. Prometheus, Grafana, Alertmanager, Blackbox, Gatus, exporters, and monitored applications remain outside application upgrade and rollback, with an optional observability composition chart providing independently managed integration.

Accepted supporting-release decision as of 2026-08-19: Gatus, the Demo PostgreSQL exporter, and the Test PostgreSQL exporter are independently managed Helm releases rather than embedded dependencies of the application or core observability release. A versioned installation workflow coordinates them without merging credentials, persistent data, health gates, Helm revision histories, or rollback boundaries.

Amended CI and artifact decision as of 2026-08-19: current GitHub Actions are validation-only. They may run tests, coverage, lint, strict type checks, builds, security scans, and Helm validation, but publish no deployable image or chart, receive no package-write or deployment authority, and cannot reach or mutate the lab. Iterative local validation may use an ephemeral T7-backed registry. Public GHCR publication, signing, attestation, promotion, and deployment are deferred to the future-work bucket; no such publication has occurred.

Accepted validation trigger and trust-boundary decision as of 2026-08-19: run the same validation gates for pull requests targeting `main`, pushes to `main`, and manual dispatch on GitHub-hosted runners. Workflows have read-only repository permission, no secrets, no package or deployment write authority, no self-hosted runner, and no lab credentials or network access. Scheduled execution is disabled, and newer runs may cancel obsolete in-progress runs for the same change.

Accepted protected-branch decision as of 2026-08-19: after the validation workflow is implemented and proven, protect `main` and require short-lived-branch pull requests with current passing required checks. Direct pushes and merges with missing, pending, stale, cancelled, or failed checks are rejected. Branch protection must not be enabled before the required workflow exists and passes; emergency bypass behavior remains a separate decision.

Accepted emergency-bypass decision as of 2026-08-19: the repository owner retains a bypass only to recover a broken CI or repository workflow. Each use requires a recorded reason and exact commit, complete passing local validation, retained GitHub audit evidence, and a follow-up pull request restoring the normal path. A bypass cannot waive failed application, security, coverage, or artifact-integrity gates.

Accepted required-gate decision as of 2026-08-19: merge requires locked dependency installation; all application, server, and Python deployment tests; at least 90% server statements, branches, functions, and lines coverage; lint; strict TypeScript checking; browser and server production builds; disposable portal and API image builds; applicable Helm schema, lint, render, and policy tests; and repository secret-signature checks. Missing, skipped, unavailable, or incomplete evidence fails closed. Validation images are discarded, and each Helm gate becomes required with the change introducing its asset.

Accepted vulnerability decision as of 2026-08-19: Critical vulnerabilities always block, and High vulnerabilities block unless the repository owner accepts a documented, time-limited exception identifying the package and version, exposure analysis, compensating control, owner, and expiration. Known-exploited, credential-exposure, and remotely exploitable application findings cannot be excepted. Medium and Low findings are reported without blocking. A failed or unavailable scanner is a blocking failure rather than a clean result.

Accepted CI pinning decision as of 2026-08-20: every GitHub Action uses a full immutable commit SHA with a readable release-version comment. Downloaded CI tools use exact versions and verified checksums where available, and unverified pipe-to-shell installation is prohibited. Dependabot may propose Action and dependency updates through normal pull requests, but cannot auto-merge them; each update requires review and the complete validation suite.

Accepted CI evidence-retention decision as of 2026-08-20: sanitized test, coverage, Helm, and security-scan reports are retained for 30 days and treated as public. Workflows upload no images, compiled bundles, dependency caches, credentials, databases, volumes, environment dumps, or unrestricted logs. Permanent acceptance evidence is stored as a small redacted repository record. Missing, failed, or malformed required evidence blocks its gate.

Accepted dependency-license decision as of 2026-08-20: common permissive licenses are automatically allowed. Unknown, missing, non-commercial, source-available-only, SSPL, and AGPL licenses block. GPL, LGPL, MPL, dual, and custom licenses require documented human review identifying the dependency/version, usage, conclusion, reviewer, and date. Both production and development dependencies are scanned, scanner failure or unclassified evidence blocks, and automated results are not represented as legal advice.

### Objective

Turn the reviewed product into a reproducible, supportable deployment for the lab and future cloud environments.

### Deliverables

- Application Helm chart and environment value overlays.
- Ingress/TLS, external secret integration, network policies, resource limits, and pod security settings.
- Validation-only GitHub Actions for test, coverage, lint, type, build, security, and Helm gates, plus a versioned future publication/promotion design.
- Database/volume backup and restore procedures.
- Upgrade, rollback, disaster-recovery, and version-compatibility runbooks.
- Local isolated Kubernetes validation and a versioned future AWS/EKS certification plan with cost and authorization gates.

### Acceptance criteria

- A clean environment can be installed from versioned artifacts without manual file editing.
- Production-like deployment requires exact environment and release confirmation.
- Upgrade and rollback complete without losing catalog, alert, or audit data.
- Backup restoration is exercised, timed, and documented.
- Secrets remain outside Git, images, rendered manifests, and CI logs.
- Security, availability, observability, and cost review findings are resolved or explicitly accepted.
- Docker Compose lab plan, preflight, deployment, verification, rollback, and persistent-data behavior remain supported and pass regression testing without AWS credentials or connectivity.
- The program completes without AWS credentials, connectivity, accounts, or resources, and the lab portal and all existing monitoring evidence remain available and unchanged.

### Deferred future work: AWS EKS certification

GHCR release publication/promotion and actual EKS provisioning/certification are not the cloud-operations program completion requirements. Re-entry requires the user's explicit authorization, accepted artifact naming/retention/signing/promotion contracts, a current AWS cost estimate covered by verified credits or a newly approved spending ceiling, exact account/region/ownership and teardown decisions, and accepted release CI, secret, ingress/TLS, network, storage, backup/restore, and data-use contracts. The future exercise must be ephemeral, repeat the test/fix/full-retest loop to green, delete all disposable AWS resources, verify no unintended billable resources remain, and prove the Docker Compose lab stayed independent and healthy.

Accepted application recovery-point decision as of 2026-11-12 (CO-D057, story CO-06.01): incident and authentication-audit history have a 15-minute RPO. Recovery must retain records to within 15 minutes before storage failure. This is a planning objective requiring backup and restore verification, not evidence of existing coverage; recovery time, custody, retention, and execution authority remain separate decisions.

Accepted application recovery-time decision as of 2026-11-12 (CO-D058, story CO-06.01): the API and incident/authentication-audit records have a two-hour RTO measured from failure through detection, restoration, and verification of availability and recovered records. Timed recovery exercises must demonstrate the target; this planning decision does not establish current recovery capability or authorize execution.

Accepted CPQ Demo recovery-point decision as of 2026-11-12 (CO-D059, story CO-06.01): CPQ Demo PostgreSQL has a 15-minute RPO. Recovery must retain data to within 15 minutes before failure, independently verified through generated-data exercises under CO-06.03. Demo recovery time, CPQ Test objectives, tooling, custody, and live execution authority remain separate decisions; this planning objective does not establish existing backup coverage.

Accepted CPQ Demo recovery-time decision as of 2026-11-12 (CO-D060, story CO-06.01): CPQ Demo PostgreSQL has a four-hour RTO measured from failure through detection, database restoration, and verification that CPQ Demo can use the recovered database. Timed generated-data exercises under CO-06.03 must demonstrate this objective. CPQ Test objectives and live execution authority remain separate; the target does not establish existing recovery capability.

Accepted CPQ Test recovery-point decision as of 2026-11-12 (CO-D061, story CO-06.01): CPQ Test PostgreSQL has a one-hour RPO. Recovery must retain data to within one hour before failure, demonstrated independently of Demo using generated-data exercises under CO-06.03. Test recovery time, tooling, custody, and live execution authority remain separate decisions; the target does not establish existing backup coverage.

Accepted CPQ Test recovery-time decision as of 2026-11-12 (CO-D062, story CO-06.01): CPQ Test PostgreSQL has a four-hour RTO measured from failure through detection, database restoration, and verification that CPQ Test can use the recovered database. Timed generated-data exercises under CO-06.03 must demonstrate this independently of Demo. Tooling, custody, and live execution authority remain separate decisions; the target does not establish existing recovery capability.

Accepted Gatus recovery-point decision as of 2026-11-12 (CO-D063, story CO-06.01): each internal and public-path Gatus probe-history store has a one-hour RPO. Each store must recover records to within one hour before failure, independently demonstrated using generated-data exercises under CO-06.04. Gatus recovery time, tooling, custody, and live execution authority remain separate decisions; the target does not establish existing backup coverage.

Accepted Gatus recovery-time decision as of 2026-11-12 (CO-D064, story CO-06.01): both internal and public-path Gatus instances have a four-hour RTO measured from failure through detection, history restoration, and verification that fresh checks are running. Timed generated-data exercises under CO-06.04 must demonstrate recovery independently for both instances. Tooling, custody, and live execution authority remain separate decisions; the target does not establish existing recovery capability.

Accepted Grafana recovery-point decision as of 2026-11-12 (CO-D065, story CO-06.01): approved Grafana UI-managed state, including saved dashboard changes, has a 24-hour RPO. Recover Git-managed configuration from versioned source and independently verify approved UI-state recovery using generated data under CO-06.04. Grafana recovery time, tooling, custody, and execution authority remain separate decisions; the target does not establish existing backup coverage.

Accepted Grafana recovery-time decision as of 2026-11-12 (CO-D066, story CO-06.01): Grafana and its approved state have a four-hour RTO measured from failure through detection, state restoration, and verification that dashboard access and data-source connections work. Timed generated-data exercises under CO-06.04 must demonstrate this target. Tooling, custody, and live execution authority remain separate decisions; the target does not establish existing recovery capability.

Accepted Prometheus recovery-time decision as of 2026-11-12 (CO-D067, story CO-06.01): Prometheus has a four-hour rebuild RTO measured from failure through detection, rebuild from versioned configuration, and verification of fresh metric collection and monitoring-rule evaluation. Historical metrics are not restored, consistent with the accepted history-loss decision. Timed exercises under CO-06.04 must demonstrate the target; execution authority remains separate, and the target does not establish existing recovery capability.

Accepted operational backup-retention decision as of 2026-11-12 (CO-D068, story CO-06.01): provide a seven-day historical recovery window for in-scope operational lab backups. Backup frequency, retained generations, custody, and pruning rules remain separate decisions. Generated-data backups in the disposable environment are still deleted at confirmed final teardown. This planning policy authorizes no live backup or deletion and does not establish existing recovery coverage.

Accepted operational backup-generation decision as of 2026-11-12 (CO-D069, story CO-06.01): retain recovery points meeting each data class's RPO for the latest 24 hours, then one daily point for the remaining days of the seven-day window. Preserve all base backups, incremental segments, and WAL dependencies needed to restore retained points. Backup destination, acquisition schedule, pruning implementation, and execution authority remain separate decisions. Disposable generated-data exercise backups remain subject to confirmed final teardown.

Accepted operational backup-destination design as of 2026-11-13 (CO-D070, story CO-06.01): use a separate, always-on existing NAS or computer independent of cpqserver for unattended operational lab backups. Select and verify the exact device, storage path, capacity, and availability before implementation. Device access, encryption, custody, and execution authority remain separate decisions. This design authorizes no purchase, cloud storage, credentials, live backup, or deletion; disposable validation backups retain their final-teardown boundary.

Accepted operational backup-device type as of 2026-11-13 (CO-D071, story CO-06.01): use an existing always-on NAS independent of cpqserver. Its make/model, exact device identity, storage path, capacity, and capabilities remain to be identified and verified. No vendor, protocol, account, storage configuration, or execution authority is inferred; disposable validation backups retain their final-teardown boundary.

User-identified operational backup NAS vendor as of 2026-11-13 (CO-D072, story CO-06.01): Synology. Exact model, DSM version, device name/address, storage path, capacity, availability, and capabilities remain to be identified and verified before model-specific tooling or access selection. Encryption policy and custody are separate decisions; this records no configuration authority.

Accepted operational backup-encryption policy as of 2026-11-13 (CO-D073, story CO-06.01): encrypt backups in the backup tool before authenticated encrypted transfer to the NAS. The dedicated backup area stores encrypted backup contents; additional NAS folder encryption is not required by this decision, and existing NAS documents/settings remain outside its scope. Tooling, runtime key handling, and independent recovery-key custody remain separate decisions. This operational backup key is distinct from the disposable validation-image passphrase. The policy authorizes no key creation, credential provisioning, backup, or NAS configuration change.

Accepted operational backup recovery-key custody as of 2026-11-13 (CO-D074, story CO-06.01): use an existing password manager accessible independently of cpqserver and the NAS, with recovery access tested against accepted RTOs. Identify the manager and recovery-access procedure separately; unattended runtime-key handling remains to be decided. No additional offline recovery copy is selected. This operational key remains distinct from the disposable validation-image passphrase, and this policy authorizes no key creation, vault write, account, or automation integration.

Accepted operational backup runtime-key approach as of 2026-11-13 (CO-D075, story CO-06.01): retrieve the encryption key from the existing password manager for each unattended run, subject to verification of supported automation and least-privilege access. A failed retrieval fails the backup visibly with secret-free evidence and no persistent local-key fallback; failed runs do not establish recovery points. Manager identity, tooling, bootstrap credentials, access scope, cost, and independent recovery access remain unresolved. This planning choice authorizes no integration or credential creation.

User-identified operational backup key manager as of 2026-11-13 (CO-D076, story CO-06.01): 1Password. Existing account type, permissions, eligible vault scope, automation bootstrap credentials, quotas, incremental cost, and independent recovery access require verification. Official service-account documentation was reviewed as discovery evidence in the decision register; no integration design, subscription change, vault, service account, or token creation is authorized by identifying the manager.

Open 1Password account verification as of 2026-11-13 (CO-D077, story CO-06.01): the user is unsure of the subscription type. Automation entitlement, quota, and incremental cost remain unverified; do not infer an account type, upgrade, integration authority, or local-key fallback. Continue refining policy while account verification remains a prerequisite to implementing runtime retrieval.

Accepted read-only lab discovery scope as of 2026-11-13 (CO-D078): the lab setup includes the actual cpqserver and llmserver machines. Existing cpqserver host configuration resolves llmserver to 192.168.86.40; SSH authentication for checked existing usernames failed, so llmserver internals remain unverified. Complete host discovery through authenticated access without assuming a separate configuration file or adding new backup/monitoring scope.

llmserver access clarification as of 2026-11-13: the user reconfirms its SSH username as `jhaynes` (lowercase j) with password authentication. The earlier capital-J clarification is superseded. Noninteractive authentication could not supply the required password, so read-only host metadata discovery awaits a user-terminal password-authenticated check; passwords are not requested through chat.

Read-only lab discovery update as of 2026-11-14: the user supplied cpqserver's authenticated Kubernetes resource-name inventory and llmserver's host diagnostic output. Neither output verifies an existing 1Password-to-NAS automation integration; host package/runtime observations and remaining evidence limits are recorded in the cloud-operations decision register. A separate read-only Service recheck confirms Demo PostgreSQL remains LoadBalancer on TCP 5432 with NodePort 31319, while Test remains ClusterIP. The existing CO-01.03 exposure-remediation story remains open. No database, Service, credentials, or host configuration was changed; account entitlement, exact NAS identity, and vault/access design remain unresolved.

Accepted backup vault/access design as of 2026-11-14 (CO-D079, story CO-06.01): use a dedicated custom vault containing only approved backup encryption keys, with read-only access for backup automation. The identity has no access to other vaults and no write, delete, share, or vault-creation permissions. Verify existing 1Password account support and exact vault/authentication boundaries before implementation; bootstrap credential protection remains separate from the per-run backup encryption key. This planning choice creates no vault, account, or token.

Accepted 1Password bootstrap-token protection as of 2026-11-15 (CO-D080, story CO-06.01): use encrypted systemd service credentials on cpqserver, delivering the authentication token to the backup service at activation. Keep credential material outside Git, images, deployment archives, and diagnostics. Binding, isolation, recovery, and runtime delivery require verification; do not fall back to a plaintext token file or cached backup encryption key on failure. Continue per-run backup-key retrieval from 1Password. Token rotation cadence and recovery remain separate decisions; this planning choice creates no credentials or services.

Accepted 1Password automation-token rotation cadence as of 2026-11-15 (CO-D081, story CO-06.01): target rotation every 90 days, verifying the encrypted replacement credential and key retrieval before retiring the old token. This concerns the 1Password authentication token only; backup encryption keys and the Kubernetes inventory-token schedule are unchanged. Operator-assisted versus automated execution, ownership/reminders, expiration/overlap behavior, and recovery remain separate decisions. The backup identity stays read-only, and this policy authorizes no live rotation.

Accepted 1Password automation-token rotation method as of 2026-11-15 (CO-D082, story CO-06.01): operator-assisted. Reminders prompt the operator to rotate the token in 1Password; a guarded server procedure installs the encrypted replacement and verifies key retrieval/backup access before the old token is retired. The backup identity stays read-only without token-management authority. Reminder channels/timing, ownership, overlap/recovery behavior, and implementation authority remain separate decisions; no live rotation or external notification is performed by accepting this policy.

Accepted 1Password rotation-reminder channels as of 2026-11-15 (CO-D083, stories CO-06.01 and CO-07.03): show rotation status/due dates in the authenticated portal and send email reminders containing only approved status/date metadata, never credentials. This choice applies to the 90-day operator-assisted authentication-token workflow. Timing, sender/recipient, credentials, retries/failure behavior, ownership, cost, and implementation authority remain separate decisions; no email or service configuration is performed by accepting the channel design.

Accepted rotation-reminder timing as of 2026-11-15 (CO-D084, stories CO-06.01 and CO-07.03): remind 14, 7, and 1 day before the planned 90-day token rotation date, then daily while overdue. Keep portal due/overdue status until successful rotation is verified; acknowledgment, starting rotation, or failed replacement does not clear it. Sender/recipient, delivery time/timezone, retry/deduplication implementation, and execution authority remain separate decisions. No reminder is scheduled or sent by accepting this policy.

Accepted rotation-reminder recipient as of 2026-11-15 (CO-D085, stories CO-06.01 and CO-07.03): Jeff only, with the exact email address supplied and verified through runtime configuration outside Git and images before activation. No backup operator or shared mailbox is selected, and reminder receipt grants no vault/server access. Sender/transport, delivery time/timezone, retries/failure evidence, ownership procedures, and activation remain separate decisions; no email is sent by accepting this policy.

Superseded email-transport assumption from 2026-11-15 (CO-D086): the assumption of an available existing email provider is withdrawn by CO-D088. Authenticated certificate/hostname-verified TLS remains a requirement, while the provider-neutral configuration contract and initial transport breadth are planned in CO-E09. No provider, account, credential, or message was created.

Withdrawn provider assumption from 2026-11-15 (CO-D087): the user clarifies that no email provider has been set up. Google Workspace/Gmail is not selected or configured. Earlier provider research remains reference material only; CO-D088 governs current email planning.

Accepted configurable-email requirement as of 2026-11-15 (CO-D088): support provider-neutral email delivery configured separately for lab and client deployments. No hardcoded provider, sender, recipient, or client credentials; actual addresses and protected credential references are deployment configuration. Jeff-only recipients remain a lab setting. Unconfigured email is disclosed and core monitoring/portal reminders stay available; invalid enabled configuration and failed delivery cannot report success or silently fall back. CO-E09 adds stories for typed configuration/interface, selected transport, reminder integration, and portability/failure tests. CO-D089 selects configurable SMTP first with API adapters deferred; CO-D090 selects deployment configuration first with sanitized portal status and deferred administrator editing. No provider setup, credential creation, email sending, or hosted multi-tenant operation is authorized.

Accepted initial email transport scope as of 2026-11-15 (CO-D089, stories CO-09.01 and CO-09.02): configurable SMTP first, with per-deployment connection, verified TLS, supported authentication, sender/recipient, and protected credential-reference settings. Keep email delivery separate from reminder logic, with no hardcoded provider. Provider API adapters are deferred until a concrete separately accepted need. CO-D090 selects deployment configuration first with sanitized portal status. CO-D091 selects dedicated SMTP credentials first. CO-D092 selects protected secret files. Mechanism details, file access/ownership, schema/update-activation behavior, actual deployment provider/account, activation, and live delivery verification remain separate decisions; no provider setup, credentials, or messages are created by this scope selection.

Accepted initial SMTP configuration-management approach as of 2026-11-15 (CO-D090, story CO-09.01): deployment configuration first. Per-deployment inputs and protected credential references are authoritative; the portal shows sanitized configuration and delivery status without editing SMTP settings or receiving credential values. Administrator editing UI is deferred. Keep real addresses/credentials outside Git/images, validate enabled configuration before activation, and CO-D091 selects dedicated SMTP credentials first; CO-D092 selects protected secret files; define schema, external custody, file ownership/access, and controlled reload/rollout behavior separately. No live configuration is changed by this planning choice.

Accepted initial SMTP authentication scope as of 2026-11-15 (CO-D091, stories CO-09.01 and CO-09.02): dedicated SMTP username and service-specific credential, including a permitted provider-issued SMTP secret or app password, over certificate/hostname-verified TLS. Verify each provider/account's compatibility; ordinary human mailbox passwords and TLS downgrade are not selected. OAuth-based SMTP authentication remains deferred until a separately accepted need. CO-D092 selects protected secret files. External custody, mechanism details, lifecycle, and update activation remain separate decisions; no account, credential, or message is created, and the backup-key-only vault is not broadened.

Accepted SMTP credential-delivery source as of 2026-11-15 (CO-D092, stories CO-09.01 and CO-09.02): deployments supply protected SMTP username/secret files with read-only application access and least-privilege permissions; configuration carries file references, not secret values. Validate file presence, readability, bounds, and permissions without raw environment-secret or empty-credential fallback. Values remain outside Git, images, rendered manifests, browser APIs, command arguments, and diagnostics. Deployments may use their own secret backends to materialize files; no 1Password dependency or backup-vault expansion is introduced. CO-D093 selects controlled delivery-component restart with authentication verification; detailed file ownership/schema and platform activation/recovery procedure remain implementation decisions; no credentials or mounts are created.

Accepted SMTP credential-update activation as of 2026-11-15 (CO-D093, stories CO-09.01 and CO-09.02): validate updated deployment inputs/protected files, restart or roll out only the SMTP-owning component, and verify actual consumption of the new files plus SMTP authentication. Preserve approved persistent data and single-writer/Recreate boundaries if the API owns delivery. A brief affected-component interruption is accepted; automatic hot reload is deferred. Failed activation stays explicit without whole-stack restarts, restart loops, stale-success evidence, or secret-source fallback. Platform mount/recreation behavior and recovery procedures require tests before live use; no component is restarted by accepting this policy.

Accepted email delivery-recovery policy as of 2026-11-15 (CO-D094, stories CO-09.02 and CO-09.03): save pending delivery identity/intent and retry state across restarts, and retry temporary failures with increasing delays within firm attempt/time limits. Show exhausted/permanent/uncertain failures honestly in the portal; preserve underlying reminder status until verified rotation, avoid duplicate logical reminders, and suppress obsolete work after rotation. Do not store SMTP credentials in saved records or assume exactly-once delivery. CO-D095 sets a 24-hour retry window and CO-D096 caps each reminder at eight total attempts. CO-D097 selects the increasing-delay retry schedule. CO-D098 sets a 60-second total attempt timeout. Persistence, schema/backup integration, and error/outcome handling remain decisions; no broker, database migration, or live queue is created by accepting this policy.

Accepted email retry window as of 2026-11-15 (CO-D095, stories CO-09.02 and CO-09.03): allow automatic retries for 24 hours from the first saved pending-delivery time, preserving that deadline across restarts and attempts. Start no new attempt at or after expiry; retain visible failed/expired delivery and the underlying reminder until verified rotation. Earlier success, permanent failure, verified rotation, or the eight-attempt cap under CO-D096 can stop attempts sooner. Verify deadline boundaries, restart recovery, delayed processing, and obsolete reminders. CO-D096 sets eight total attempts. CO-D097 sets retry spacing. CO-D098 sets a 60-second total attempt timeout. In-progress expiry behavior, persistence/backup, and detailed uncertain-outcome contracts remain open under CO-D099; no live delivery is activated.

Accepted email attempt cap as of 2026-11-15 (CO-D096, stories CO-09.02 and CO-09.03): at most eight total attempts per logical reminder, including the initial attempt and up to seven retries. Stop at the attempt cap or the original 24-hour deadline, whichever occurs first; earlier success, permanent failure, or verified rotation can stop work sooner. Preserve consumed counts across restarts and duplicate scheduling; exhausted delivery remains visible without clearing rotation due status. Verify no ninth attempt, partially consumed budgets after restart, earlier deadline expiry, and obsolete-work suppression. CO-D097 sets retry spacing. CO-D098 sets a 60-second total attempt timeout. Persistence/recovery, and detailed ambiguous-outcome implementation remain open under CO-D099; no live sending is activated.

Accepted email retry spacing as of 2026-11-15 (CO-D097, stories CO-09.02 and CO-09.03): seven successive waits of 5 minutes, 15 minutes, 1 hour, 2 hours, 4 hours, 6 hours, and 8 hours, each measured from the preceding temporary failure. The waits total 21 hours 20 minutes before attempt durations and processing delays; the original 24-hour deadline and eight-total-attempt limit still apply. Preserve consumed budgets, the original deadline, and the next eligible retry time across restarts. Verify interval boundaries, restart during a wait, delayed expiry, and obsolete-work suppression. CO-D098 sets a 60-second total attempt timeout. Persistence/recovery, and detailed uncertain-outcome implementation remain open under CO-D099; no sender is activated.

Accepted email attempt timeout as of 2026-11-15 (CO-D098, stories CO-09.02 and CO-09.03): one 60-second elapsed-time limit covers the complete attempt, including name resolution, connection, TLS, authentication, submission, and the final SMTP acceptance response. Do not reset the timer per phase or on partial progress. Timeout cancels local attempt work, consumes an attempt, and cannot imply success; preserve the eight-attempt cap, retry spacing, and original 24-hour deadline. Verify stalls, progress without timer reset, late completion/cancellation, and budget accounting. CO-D099 selects bounded retries for uncertain acceptance with possible duplicates disclosed in the portal. Persistence/recovery, detailed outcome classification, and in-progress expiry handling remain open; no live sending is activated.

Accepted uncertain email acceptance policy as of 2026-11-15 (CO-D099, stories CO-09.02 and CO-09.03): automatically retry uncertain acceptance using the same logical reminder, consumed eight-attempt budget, original 24-hour deadline, increasing retry waits, and 60-second total attempt timeout. Accept possible duplicate messages and retain that disclosure in portal status/history even after later SMTP acceptance; do not claim confirmed duplicates, inbox delivery, or exactly-once delivery. Suppress obsolete work after verified rotation and stop on confirmed acceptance, permanent failure, expiry, or exhaustion. Verify lost acknowledgments, restart recovery of uncertain work, later acceptance with retained uncertainty, and original-limit enforcement. CO-D100 selects a separate notification SQLite file. Recovery, classification details, and history bounds remain open; no live sending is activated.

Accepted notification storage as of 2026-11-15 (CO-D100, stories CO-09.02 and CO-09.03): use a separate notifications.sqlite file on monitor persistent storage, preserving incident/authentication separation and single-writer constraints, with no new database server or broker. Store delivery identity, original retry limits, consumed attempts, next eligible time, and outcome/possible-duplicate evidence without SMTP credentials. Test restart recovery, atomic accounting, duplicate scheduling, locked/full/corrupt storage, and migration/restore behavior. Retention and recovery remain in grouped question 1; no database file, migration, backup, or live sender is created. The user accepted a six-group planning closeout, tracked in the work plan, ending with first-sprint selection and a consolidated initial backlog; routine engineering details remain implementation story work.

Accepted notification history and recovery as of 2026-11-15 (CO-D101, grouped question 1 of 6): retain 30 days of completed notification delivery records; accept a 15-minute notification-state RPO and two-hour RTO, measured from failure through detection, restoration, reconciliation, and verified operation. Retain the separate seven-day operational backup window. Prove consistent encrypted backup, timed isolated restore with sending disabled, preservation/reconciliation of rotation state and original retry budgets, possible-duplicate evidence, and history pruning without pending-work loss. These targets require implementation and test evidence; no backup, restore, or sender activation is performed. Group 1 is complete; NAS and 1Password readiness is group 2.

Accepted NAS and 1Password planning prerequisite as of 2026-11-15 (CO-D102, grouped question 2 of 6): define CO-06.05 for read-only verification of exact NAS identity/share/capacity, access/encrypted-transfer support, 1Password automation entitlement/permissions/quota/cost, bootstrap compatibility, and independent recovery access. Continue planning but block dependent operational activation until evidence passes; unknown capabilities remain unknown, including CO-D077. No purchase, upgrade, credentials, configuration changes, fallback, or operational backup/restore is authorized. Group 2 is complete; group 3 chooses backup/restore operations.

Accepted backup operations as of 2026-11-15 (CO-D103, grouped question 3 of 6): automate acquisition against accepted recovery/retention targets; select and adversarially validate compatible PostgreSQL-native recovery and consistent SQLite backup tools with existing encryption/key custody and verified NAS prerequisites. Jeff owns lab operations; client deployments designate their own owner. Exercise timed isolated generated-data recovery monthly and before major relevant storage/schema/recovery-tool changes, recording failed/overdue evidence. Readiness and remaining recovery contracts gate dependent operations. This creates no schedule, backup, real-data copy, restore, database/volume mutation, or purchase. Group 3 is complete; supporting storage is group 4.

Accepted supporting validation storage as of 2026-11-15 (CO-D104, grouped question 4 of 6): a 20 GiB aggregate budget for supporting generated monitoring data, source/restore databases, and temporary backup staging; the separate 1 GiB application request and all runtime/image overhead must still fit the existing 200 GiB encrypted T7 maximum and verified free space. Test exact per-volume allocations, concurrent restore/WAL/staging peaks, aggregate enforcement, insufficient space, and retention/reinstall/rollback behavior. Keep independent release ownership, retained data on routine uninstall, fixed capacity, and confirmed exact-run final disposal. No automatic expansion, retained-data deletion to free space, live volume mutation, NAS allocation, or sibling-document changes occur. Group 4 is complete; compatibility/migrations/rollback/DR authority is group 5.

Accepted compatibility and recovery policy as of 2026-11-15 (CO-D105, grouped question 5 of 6): support the current and immediately preceding approved release through tested immutable application/chart/runtime/schema combinations; component-owned guarded migrations preserve monitor single-writer/Recreate constraints. Refuse unsupported combinations or incompatible rollback; use a forward fix or separately approved restore/maintenance procedure when necessary. Jeff is lab restore/failover/failback authority; clients name their own operator/approver. Test failed/partial/interrupted upgrades, migration recovery, data preservation, and notification retry evidence. No CPQ schema change, PostgreSQL upgrade, automatic failover, live overwrite, routing/Cloudflare change, or actual migration/deployment is authorized. Group 5 is complete; first-sprint selection is group 6.

Accepted deployment-foundation scope and initial planning closeout as of 2026-11-15 (CO-D106, grouped question 6 of 6): select CO-01.04 Compose regression checks, CO-03.01 application Helm chart/local overlay, and CO-02.01 guarded T7/Lima planning/setup tooling. Actual encrypted-image/Lima creation is split into unscheduled CO-02.05; CO-02.02 cluster provisioning depends on that separately authorized work. The consolidated work plan records all six completed groups, nine epics/35 stories, first-sprint acceptance and adversarial tests, prerequisite and execution gates, later sequence, and future-work bucket. Dates/estimates and exact implementation details remain pending. No implementation, infrastructure, credential, backup/restore, deployment, commit, or push is performed or authorized by planning closeout; current Compose lab and incomplete Sprint 8 live activation retain their existing boundaries.

## Cross-sprint definition of done

Current prerequisite as of 2026-11-22 (CO-D107): review the source-validated architecture/features baseline and four workflow drawings before implementation or Jira creation/publication. Development uses the existing lab without cloud access. Capacity findings include cpqserver CPU contention/cAdvisor restart churn, Mac swap pressure and unverified llmserver/k3s capacity; do not provision or expand resources from this documentation review. Datadog differentiation remains a product hypothesis rather than a claimed exclusive implemented feature; Jira permits multiple projects at the published Free-plan level, while exact subscription/admin capability is not fully verified. No project, infrastructure or live data mutation is authorized.

Product direction approved as of 2026-11-25 (CO-D108): focus on application-specific assurance packs, recovery evidence, and guided constrained operations for small teams, with CPQ as the first domain example. Customer differentiation remains to be demonstrated. The first three deployment-foundation stories and existing execution boundaries remain intact; refine product stories before adding them to a sprint or Jira import. This approval records direction, not delivery or live activation.

Every sprint must satisfy all applicable items:

- Acceptance criteria are automated where practical and manually demonstrated otherwise.
- Unit, integration, end-to-end, strict type, lint, accessibility, and build gates relevant to the increment pass.
- Server coverage is at least 90%; critical authorization and destructive-action branches receive explicit tests.
- Loading, empty, stale, partial failure, timeout, malformed data, forbidden, and oversized-input behavior are considered.
- Documentation, threat assumptions, deployment notes, and rollback guidance are updated.
- No credentials, tokens, `.env` files, generated databases, or diagnostic secrets are committed.
- The sprint review records approve, revise, or defer decisions before the next sprint begins.
