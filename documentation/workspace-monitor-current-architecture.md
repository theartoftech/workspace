# Workspace Monitor — Current Architecture and Features

Baseline date: **2026-11-22**. This document describes the current source and observed lab placement, before further implementation or Jira publication. The [capacity, product and Jira review](lab-capacity-product-and-jira-review.md) answers the associated readiness questions. [Sanitized observation evidence](evidence/2026-11-22-lab-capacity.json) records the measurements and their limits.

## Evidence boundaries

| Evidence class | What this baseline establishes |
| --- | --- |
| Source-verified | Local main at committed revision 189a921, catalog, API/React routes, adapters, Compose/Nginx assets and existing ADRs; uncommitted planning changes are preserved |
| Runtime-observed today | Compose container names/placements/image tags and health where Docker reports it; host memory/CPU/disk, existing Prometheus range-query results and cAdvisor restart metadata |
| Historical acceptance | Earlier deployment and human checks remain dated records; no full application/server test suite or public-browser role matrix was rerun for this documentation task |
| Planned or unverified | Notification delivery, real restore certification, application Helm/local validation environment and future cloud path; current Kubernetes allocatable/reservation inventory, llmserver capacity and exact Jira billing tier remain unverified |

Portal and API containers were tagged candidate-21fb2ed1dc9291686d7ccd4cde3602abc598609e625f2569613bc2681681674b and Docker reported their health checks healthy. That establishes container liveness evidence, not service-inventory health, business correctness or complete runtime acceptance.

## System context and deployment

The application stack is React 19, TypeScript, Vite, React Router 7 and Recharts, with a validating MonitoringProvider boundary over shared browser-safe evidence types. A same-origin Node API assembles provider evidence behind Nginx. SQLite holds operational state; Prometheus/Gatus/Grafana remain independently owned source tools rather than application databases.

![Current lab architecture](diagrams/workspace-monitor-current-topology.svg)

[Editable draw.io source](diagrams/workspace-monitor-current-topology.drawio) · [Mermaid source](diagrams/workspace-monitor-current-topology.mmd) · [PNG rendering](diagrams/workspace-monitor-current-topology.png).

The monitoring plane runs as Docker Compose services on **cpqserver**, alongside k3s application workloads. **ERPNext was observed as Docker containers on cpqserver**, so the lab is not one uniform Kubernetes deployment. Open WebUI is another observed Docker co-tenant. The separately named llmserver is not currently a catalog service, and its resources were not accessible through existing noninteractive authentication.

Cloudflare Access and Tunnel provide the public access path and are managed outside this repository. Nginx serves the React portal on a loopback-bound host port (3100) and proxies same-origin API/auth requests to the internal Node service. The Node API has no published Compose host port. Grafana and Prometheus have separate loopback-bound host interfaces; Gatus tool proxies use an API authentication subrequest. These are source deployment defaults, not a new public-exposure scan.

Both the monitoring and application stacks share a physical failure domain. More containers or namespaces on that host do not create host-level redundancy. No cloud runtime or cloud account is required for the current lab, and none was created.

| Compose component | Current role | Source memory cap |
| --- | --- | ---: |
| portal | Nginx, React application, same-origin routing and authenticated SPA/tool access | 128 MiB |
| inventory-api | Typed monitoring, identity and incident operations API | 128 MiB |
| prometheus | Metrics, fixed recording/alert rules and local time series | 2 GiB |
| grafana | Provisioned data source and dashboard investigation | 512 MiB |
| gatus-internal | Private/internal endpoint readiness checks and history | 128 MiB |
| gatus-public-path | Public URL checks originating on cpqserver, with independent history | 128 MiB |
| blackbox-exporter | Network/probe telemetry support | 128 MiB |
| node-exporter | Host metrics through read-only host filesystem mounts | 128 MiB |
| cadvisor | Docker/container telemetry through privileged host integration | 256 MiB |

These nine source caps total **3.5 GiB**; they are not measured consumption or a reservation for the rest of the host. cAdvisor is a privileged exception to the application-container hardening model and currently has a restart/capacity finding. See the capacity review before adding workload.

## Monitored application scope

The versioned catalog has **six services**, not six isolated deployment units.

| Service | Catalog mapping | What is not established by that mapping |
| --- | --- | --- |
| CPQ Demo | default/application readiness and workload evidence | Full quote/calculation/output correctness |
| CPQ Test | cpq-test/application plus email-api, email-worker, document-api, document-worker and RabbitMQ StatefulSet in cpq-test-services | Queue depth, broker durability, job completion, output content or actual email delivery |
| OAuth / Keycloak | Demo/Test Keycloak Pods and discovery probes | Live synthetic identities or Keycloak tokens accepted by CPQ |
| Mailpit | default, cpq-test and isolated cpq-test-services Mailpit workloads plus an API probe | A configured external SMTP provider or recipient inbox receipt |
| ERPNet / ERPNext | Ping probes with no catalog Kubernetes workload mapping; Docker placement observed today | ERP business transactions or inferred Kubernetes ownership |
| Portfolio | public-site/public-website Deployment and internal/public home-page probes | End-user rendering or independent external-user experience |

PostgreSQL is a dependency of CPQ Demo/Test, not a seventh service. Two namespace-specific exporters expose approved aggregate PostgreSQL metrics to Prometheus, with separate credential custody. The accepted lab connection setting is sslmode=disable with server SSL off; do not describe it as database TLS. Query text/pg_stat_statements and public exporter/database access are not part of the approved collection contract. The earlier Demo Service exposure finding still requires a fresh authorized recheck; this baseline does not assert both databases are currently private ClusterIP Services.

The monitor represents CPQ print/email workers and RabbitMQ as workload dependencies. It does not currently reconstruct the end-to-end path from a quote through enqueue, worker execution and verified output. That missing semantic evidence is relevant to product differentiation.

## Monitoring evidence workflow

![Source evidence to portal workflow](diagrams/workspace-monitor-evidence-flow.svg)

[Editable draw.io source](diagrams/workspace-monitor-evidence-flow.drawio) · [Mermaid source](diagrams/workspace-monitor-evidence-flow.mmd) · [PNG rendering](diagrams/workspace-monitor-evidence-flow.png).

1. The catalog defines allowed services, environments, probes and workload mappings.
2. Gatus supplies internal/public-path probe observations; Kubernetes supplies workload evidence. The inventory aggregator preserves availability, freshness and partial-source status.
3. Separate readers assemble Prometheus performance/PostgreSQL evidence, Kubernetes topology, and bounded pod logs/events. They are not one universal telemetry ingestion pipeline.
4. Authenticated API routes return typed evidence; the browser provider validates the payload before page assembly. Live mode does not silently substitute fixtures.
5. A healthy readiness probe with missing Kubernetes evidence can produce a **degraded** service. That is a monitoring-evidence gap, not proof that the application itself is down.
6. Both Gatus instances run on cpqserver. The public-path probe travels the public URL path from that host; it is not an independent internet vantage point or availability guarantee from another region.

Logs are fetched on demand from catalog-scoped Pods/containers and Kubernetes Events, with bounded discovery/streams/entries, query limits, redaction and omission evidence. Correlation IDs can help investigation; they do not constitute distributed tracing, complete message lineage or a persistent log-search platform.

## Identity and incident workflow

![Identity and incident operations workflow](diagrams/workspace-monitor-incident-identity-flow.svg)

[Editable draw.io source](diagrams/workspace-monitor-incident-identity-flow.drawio) · [Mermaid source](diagrams/workspace-monitor-incident-identity-flow.mmd) · [PNG rendering](diagrams/workspace-monitor-incident-identity-flow.png).

The origin validates the signed Cloudflare Access JWT, including issuer/audience/expiry requirements, and derives the exact user/role from the protected runtime mapping. Credentials/assertions and mapping contents are outside the browser data contract and this baseline. Browser-supplied actor or role is rejected.

| Role | Implemented authority |
| --- | --- |
| Viewer | Authenticated evidence reads |
| Operator | Viewer reads plus approved incident declare/acknowledge/silence/resolve operations |
| Administrator | Operator authority plus bounded authentication-audit reads |

Mutation checks include same-origin controls and optimistic expectedVersion handling. Incidents persist state, operator reasons and audit in incidents.sqlite. Authentication/authorization audit uses separate auth.sqlite with bounded retention. These are Workspace Monitor stores; SQLite is not limited to JobTracker in this lab.

The configured background inventory evaluation interval is 30 seconds. Health conditions can open/update/recur incidents, and recovery records condition recovery. **A recovered condition does not automatically resolve the incident**; operator resolution is still required. The incident system does not perform Kubernetes remediation, CPQ mutations or infrastructure rollback.

Operator public-login/logout acceptance is recorded historically. Viewer and Administrator public-browser acceptance remains open. PostgreSQL Prometheus rules are not yet a general ingestion path into persistent monitor incidents; do not assume every Prometheus alert appears in the incident timeline.

## Current feature inventory

| Route or capability | Implemented source behavior | Status or limit |
| --- | --- | --- |
| / | Operational overview and catalog/source evidence | Live evidence with partial/unavailable states |
| /deployments | Service readiness and mapped workload evidence | No deployment execution or CI promotion |
| /infrastructure | Kubernetes topology and node/workload context | Read-only and catalog scoped |
| /performance | Fixed Prometheus metrics and PostgreSQL dependency evidence | Missing/unsupported metrics remain explicit; no query-text DBM |
| /incidents | Persistent incidents, reasons, timeline, runbooks and guarded transitions | Operator actions; no automatic remediation |
| /logs | Bounded pod logs and Kubernetes event correlation | Redacted, on demand, no persistent log warehouse |
| /journeys | Four versioned journey definitions and disabled evidence view | All disabled; no live adapters, scheduler, manual-run API or persistent claims |
| /settings | Session/governance and existing settings presentation | No SMTP configuration editor or secret administration |
| /services/:id | Catalog-specific service detail and source context | PostgreSQL remains a dependency, not a new service |
| Origin identity | Signed Access assertion verification, exact role mapping, audit and logout | No human credential or Access-cookie reuse for synthetics |
| Kubernetes token maintenance | Versioned rotation scripts and systemd timer assets | Earlier installation verified historically; runtime timer status not rechecked today |
| Deployment provenance | Eligible worktree candidate packaging and guarded Compose workflow | A commit is not required before deploy; runtime actions need separate authority |

Principal read endpoints are /api/v1/session, /api/v1/auth-check, /api/v1/inventory, /api/v1/services/:id, /api/v1/performance, /api/v1/topology, /api/v1/logs, /api/v1/journeys and incident reads. Authentication audit is Administrator-only. Incident POST operations and /auth/logout are the intentional guarded mutations. Health endpoints indicate liveness, not overall evidence correctness.

The journey definitions are oauth-cpq-read, cpq-record-lifecycle, mailpit-delivery and erpnext-read. Runtime startup constructs DisabledSyntheticJourneyService; an in-process runner and safe evidence/cleanup tests are foundation code, not enabled external execution. No notifications.sqlite, SMTP delivery, persistent job/retry scheduler or approved restore service is currently wired into startup.

## Persistence and trust boundaries

| Asset | Current owner and location class | Protection or caveat |
| --- | --- | --- |
| Service catalog/configuration | Versioned source included in application packaging | No independent catalog database |
| incidents.sqlite and auth.sqlite | Shared host-mounted application data directory; separate files | WAL-aware consistency required for future backups; no backups exercised by this review |
| Gatus histories | Separate internal/public-path host data stores | Independent retention/recovery assets |
| Prometheus TSDB and Grafana state | Separate Docker volumes | Prometheus source settings: 30 days/25 GB retention; future validation budgets are different |
| CPQ PostgreSQL data | Separate application-owned Pods/PVCs in Demo/Test namespaces | Never restart, replace, migrate, truncate, copy or restore without the separately approved boundary |
| Runtime secrets/CA files | Protected mounts and external operator-managed configuration | No contents read, copied or committed |
| Notification evidence | Planned separate notifications.sqlite | No database file or live sender implemented |

The application API reads the Kubernetes API using a bounded read-only identity and configured CA trust. That identity does not own cluster resources. PostgreSQL exporters, host exporters and cAdvisor have distinct permissions; they must not be represented as the browser/API role model. All current monitoring/incident/authentication state is hosted in the lab; Cloudflare identity/routing remains an external dependency, so this is not a fully air-gapped product.

## Current change/deployment workflow

![Current deployment and preservation workflow](diagrams/workspace-monitor-deployment-flow.svg)

[Editable draw.io source](diagrams/workspace-monitor-deployment-flow.drawio) · [Mermaid source](diagrams/workspace-monitor-deployment-flow.mmd) · [PNG rendering](diagrams/workspace-monitor-deployment-flow.png).

Plan/preflight/status/verify operate without changing running application state. Deploy is the explicit mutating Compose action with exact lab-docker confirmation. It packages the eligible current worktree, including eligible untracked files, and identifies the candidate with a SHA-256. Application replacement preserves incident/auth data and co-tenant services; compatible prior-release rollback is a guarded recovery procedure, not a database reset.

Application Helm packaging, guarded T7/Lima tooling, real validation provisioning, CI checks, notifications and restore certification belong to later work-plan stories. AWS/EKS, artifact publication and live synthetic activation remain separately deferred. **Review this current architecture/features baseline before implementation or Jira project/issue creation.**

## Source references

- [Runtime wiring](../server/src/main.ts), [API/auth checks](../server/src/api.ts), [identity](../server/src/auth.ts), [JWT verification](../server/src/cloudflare-access.ts).
- [Catalog](../catalog/services.json), [inventory](../server/src/inventory.ts), [performance](../server/src/prometheus.ts), [topology](../server/src/topology.ts), [logs](../server/src/logs.ts), [incidents](../server/src/incidents.ts), [synthetic foundation](../server/src/synthetic.ts).
- [Browser provider](../web/src/data/provider.ts), [portal routes](../web/src/app/App.tsx), [Nginx](../deploy/portal/default.conf), [Compose](../deploy/compose/lab-observability/compose.yaml), [Prometheus collection](../deploy/compose/lab-observability/config/prometheus.yaml).
- [Deployment environments](../deployment/ENVIRONMENTS.md), [PostgreSQL observability](../deployment/POSTGRESQL_OBSERVABILITY.md), [rollback](../deployment/PORTAL_ROLLBACK.md), [ADRs](adr/0001-frontend-architecture.md), [work plan](cloud-operations-work-plan.md).
