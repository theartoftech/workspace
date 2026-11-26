# Workspace Monitor — Lab Capacity, Product Direction and Jira Review

Review date: **2026-11-22**. Start with the [current architecture and feature baseline](workspace-monitor-current-architecture.md), including four workflow drawings. This is documentation and read-only investigation, not authority to implement, provision or publish.

## 1. Development is lab-only

Current development and validation must work with the existing lab. There is **no available cloud environment** to depend on. Preserve Docker Compose on cpqserver; use lightweight simulations and the existing guarded local-validation plan instead of duplicating the entire application stack. AWS/EKS, cloud identities, paid services, public artifact promotion and live cloud certification stay in the future bucket.

The Mac/T7 validation design is a later optional local execution path, not evidence that it is safe to start now. Adding cloud deployment assets does not replace or create a dependency for the lab. No cloud access, account or infrastructure was used in this review.

## 2. What the lab can support

Measurements are from read-only host commands and existing Prometheus queries. [Sanitized raw values and limits](evidence/2026-11-22-lab-capacity.json) accompany this report.

| Machine/resource | Observed evidence | Assessment |
| --- | --- | --- |
| cpqserver RAM | 30.70 GiB total, 22.79 GiB available in the snapshot; minimum reported availability over the queried 24-hour range was 22.05 GiB | Useful memory headroom for a bounded incremental build-out; not a guarantee under unobserved peaks |
| cpqserver CPU | Four logical CPUs; load 0.77/2.45/3.31 at observation; maximum reported 15-minute load over the queried range 4.51; average busy fraction about 43.7% | CPU contention is a more immediate constraint than RAM; parallel builds, restore jobs and co-tenants need measured limits |
| cpqserver disk | About 193.6 GiB available on the filesystem shared by root and monitor directory | Not independent duplicate capacity; reserve OS/runtime/database growth and staging headroom rather than consuming it all |
| Monitoring containers | About 760 MiB aggregate Docker-reported memory in the snapshot; source caps total 3.5 GiB | Current footprint is modest; this does not include every k3s workload or make maximum caps reserved capacity |
| cAdvisor | About 238.8 MiB of a 256 MiB cap (93.29%); restart count rose from 13,808 to 13,809 during review; a retained die event recorded exit 137 | Active reliability finding. Stabilize before relying on container metrics for admission/acceptance. Cause is unconfirmed; current OOMKilled=false does not settle previous exits |
| Mac | 16 GiB RAM/eight logical CPUs, roughly 18.8 GiB swap in use | Do not start a new 6 GiB validation VM in the observed state. Free resources and check current memory pressure first |
| T7 | About 893 GiB available | Disk room supports the planned image ceiling; external SSD space adds no RAM or CPU |
| llmserver | Existing noninteractive SSH access was denied; user previously identified password authentication | Capacity is unverified and excluded from the available resource total |
| k3s allocation/failure domains | Current privileged node allocatable/reservation read was unavailable; no new node inventory or cross-host cluster membership verified | Do not assume Kubernetes has all host-free memory available or that two named servers provide a multi-node cluster/HA |

**Conclusion:** no new server purchase or cloud account is justified for the three source/tooling stories on current evidence. The lab appears adequate for staged, limited testing, but there is not enough evidence to approve unrestricted concurrent build-out, the Mac validation VM now, full duplicated stacks, or production-style availability certification.

Admission checks for the next implementation increment must include current RAM pressure and swap trend, CPU/IO saturation during representative CPQ/worker traffic, allocatable/reserved Kubernetes capacity, disk and backup/restore peaks, and the cAdvisor failure. Prefer sequential tests and bounded worker counts. The existing 6 GiB/four-CPU VM limits are ceilings, not a requirement to consume them.

Keep the accepted T7/200 GiB and 20 GiB supporting-data boundaries. Moving validation onto cpqserver or llmserver is not automatically authorized by this assessment; hosting changes need an exact target/resource plan and must preserve PostgreSQL Pods/PVCs and co-tenants. A single cpqserver failure can take down both monitored applications and the local monitor. A second machine does not fix that unless independent collection/recovery and its resources are actually verified.

### Capacity findings to carry forward

| Finding | Required follow-up | Current state |
| --- | --- | --- |
| cAdvisor restart churn and near-cap memory | Bounded root-cause investigation using lifecycle/host evidence, then a reviewed fix and stability/metrics checks | Observed; no container limit/restart/configuration changed |
| Mac memory pressure | Fresh admission check after freeing resources; do not infer VM readiness from SSD space | Observed; no VM/image created |
| llmserver and k3s capacity gaps | Authenticated read-only CPU/RAM/disk/reservation inventory before assigning work there | Unverified; no access or permissions changed |
| Peak/sustained capacity | Measure the intended bounded profile while preserving existing services; retain test evidence and reject unsafe admission | Not benchmarked by this review |

## 3. Product differentiation against Datadog

### What we cannot honestly claim as unique

| Capability | Datadog evidence | Workspace Monitor today |
| --- | --- | --- |
| Service catalog and dependency views | [Catalog](https://docs.datadoghq.com/internal_developer_portal/software_catalog/) and [dependency mapping](https://docs.datadoghq.com/internal_developer_portal/use_cases/dependency_management/) provide catalog/dependency capabilities | Small explicit service catalog and mapped Kubernetes topology |
| Internal/private synthetic monitoring | [Private locations](https://docs.datadoghq.com/synthetics/platform/private_locations/) run inside private networks and can compare inside/outside paths | Internal/public-path probes; four live journeys remain disabled |
| Database monitoring | [Database Monitoring](https://docs.datadoghq.com/database_monitoring/) covers PostgreSQL and other engines, including deeper query/performance features | Bounded aggregate PostgreSQL metrics; query text intentionally excluded |
| Incident operations | [Incident Management](https://docs.datadoghq.com/service_management/incident_management/) connects incident response with monitoring evidence | Persistent local incidents, reasons/audit and manual transitions; no full on-call suite |
| Operational automation | [Workflow Automation](https://docs.datadoghq.com/actions/workflows/) supports actions, branches, monitor/manual triggers and remediation flows | Guarded deployment scripts and incident operations; no general automation platform |
| Collection failure/no-data visibility | [Private-location monitoring](https://docs.datadoghq.com/synthetics/platform/private_locations/monitoring/) exposes worker/no-data health | Explicit partial/unavailable source evidence; this is good behavior, not an exclusive invention |

Datadog has a broader existing observability product. This review found **no proven exclusive implemented capability** that supports claiming we already do something Datadog cannot. The comparison above is a documented overlap assessment, not an exhaustive proof about every Datadog feature. Private monitoring, dashboards, synthetics, audit and workflow automation alone do not differentiate us.

### Product direction approved on 2026-11-25

Following the Datadog comparison, Jeff approved the application-assurance focus (CO-D108): application-specific assurance packs, recovery evidence, and guided constrained operations. This updates the direction proposed in the 2026-11-22 review; it does not change that review's dated measurements or establish delivered capability.

**An application-assurance workspace for small teams and private deployments, packaging business correctness, recoverability and bounded operational evidence around the applications they operate.**

The opportunity is opinionated domain content and a coherent operating workflow, rather than a larger generic telemetry platform. Datadog users can build custom business tests and automation too; our hypothesis is that a focused, deployable product can make these outcomes easier to configure, safer to operate and more understandable for the target customer.

| Proposed differentiator | Concrete customer outcome | Current gap |
| --- | --- | --- |
| Application-specific assurance packs | Explain whether a valid quote can be calculated, approved, queued, rendered and delivered, and which application contract failed | CPQ identity integration, business invariants, safe test data and message/job evidence are not implemented as a complete monitor workflow |
| Recovery readiness as operational evidence | Show last successful timed restore, recovered application invariants, actual RPO/RTO result and failed/overdue exercise evidence | Accepted recovery policy exists; actual backup/restore procedures and evidence ingestion are unfinished |
| Evidence-to-action with bounded authority | Carry service/release identity, evidence freshness, cause hypotheses, exact target, dry-run plan and human approval into a constrained runbook | Some source/deploy guards exist; no unified operation-planning/approval/execution product flow |
| Self-operated monitoring plane | Keep the selected telemetry/operational records in the customer's lab or cloud account with explicit collection/redaction/retention policy | Current deployment is local but depends on external Cloudflare identity/routing; alternative identity, portable install and client operation need work |
| Small-team product packaging | A narrowly scoped install, reusable application packs and a comprehensible resource/cost envelope | Installation, resource measurements, customer validation and support economics are not yet demonstrated |

The three priorities above are approved product direction; self-operated deployment and small-team packaging support that direction. Detailed implementation scope, customer benefit, exclusive vendor-gap claims and lower total cost remain unproven. Do not activate live CPQ mutations, journeys, credentials or new database collection to validate them without their existing separate decisions.

### How to test the differentiation hypothesis

Before adding broad new epics, run a reviewed generated-data prototype around five failure scenarios: a healthy HTTP endpoint with an invalid business outcome; a blocked/failed document worker; an ambiguous email handoff; missing collection evidence; and a restored database that fails application invariants.

Proposed product-review targets are: detect every seeded scenario without false-green evidence; identify the failed business stage and supporting source; preserve uncertainty/duplicate risk; complete a permitted recovery exercise within its approved targets; and let a new operator reach a useful next action within five minutes on the seeded cases. These are candidate acceptance metrics, not measured results or accepted customer service levels.

Interview prospective small-team/private-cloud operators about recurring incidents, restoration pain, data-custody requirements, setup effort and willingness to pay. Compare the complete setup and operating effort against the equivalent configured Datadog workflow. A feature that is technically reproducible in Datadog can still support a focused product, but the benefit must be measured.

## 4. Can Jira track this in a separate project?

**Licensing supports a separate project.** Atlassian's current [Jira pricing](https://www.atlassian.com/software/jira/jira/pricing) and [plan guide](https://www.atlassian.com/software/jira/guides/more/jira-editions) list unlimited projects/work items even for the Free plan. A second software project is not inherently an upgrade requirement.

In the current authenticated Jira UI, the existing user can open **Create space**, choose the **Scrum** template, and reach name/key/management-type setup. Team-managed and company-managed choices were visible. The workflow was inspected without entering a project name/key or pressing a creation/submit action. The CPQ board was restored afterward, and no project or issues were created.

Two limits remain explicit:

- The exact account subscription tier was not read: organization billing administration required reauthentication.
- Reaching the wizard is strong setup-availability evidence, not final proof of every creation permission, key availability or post-create issue schema. Verify those at the authorized creation boundary.

Atlassian now uses “space” in parts of the UI for the Jira issue container traditionally called a project. This is distinct from an Atlassian portfolio Project. A dedicated Workspace Monitor software project/space can have its own issue-key prefix and backlog; retain the agreed dedicated destination rather than silently inserting work into CPQ. Key WM is a suggestion only, subject to availability and approval.

The [creation documentation](https://support.atlassian.com/jira-cloud-administration/docs/create-and-edit-a-project/) also identifies permission limitations on Free. Separate project organization does not itself promise private access isolation or paid permission controls. The observed wizard advertised an upgrade for configurable space permissions; no trial/upgrade was selected.

If dedicated setup is unavailable at execution time, the accepted fallback discussion is CPQ issues with stable local CO IDs and a monitor label/view, **only after an explicit destination change**. No paid upgrade or fallback is authorized by this review.

## 5. Architecture baseline comes before further work

The [current architecture document](workspace-monitor-current-architecture.md) now contains:

1. Current host/runtime topology and trust boundaries.
2. Monitoring evidence, freshness and partial-failure workflow.
3. Authentication, role checks and incident state/audit workflow.
4. Eligible-worktree deployment, verification, rollback and preservation workflow.
5. A feature/API inventory separating current source behavior, observed runtime placement, historical acceptance and planned features.

The drawings are local version-controlled SVGs with editable Mermaid sources and PNG renderings. They need no cloud diagramming account.

Review this baseline and the capacity findings **before implementation, resource creation or Jira project/issue publication**. This adds a review gate; it does not reopen the completed six-question interview or start the first planned sprint. The three source/tooling stories remain selected. Product direction was subsequently approved under CO-D108; implementation increments and any hosting change still require their applicable scope/readiness decisions.

No application/deployment code was changed, no live services were restarted, and no secrets or database contents were read. Only documentation/drawings and sanitized read-only evidence are produced by this task.
