# Workspace Monitor application chart

WM-19 / CO-03.01 source delivery. This chart is a sibling of `../lab-observability`, whose Prometheus/Grafana/Blackbox dependencies and existing configuration remain independently owned. This chart has no dependencies or hooks and renders only two Deployments, two private Services, two dedicated service accounts, a portal ConfigMap and one application PVC in the pre-existing `workspace-monitor` namespace. It creates no credentials, namespaces, monitoring releases, exporters, monitored applications, databases, Cloudflare resources, Ingress, autoscaler, or PDB.

`values.yaml` deliberately fails validation until explicit image identities, existing protected references, provider endpoints and a storage class are supplied. `values-local.yaml` is a valid **offline render fixture**: its digest-shaped image identities do not identify built/published artifacts, its Secrets and provider Services are not created, and its storage class is not installed. It is not provisioning or deployment input approved for use.

## Offline checks

Validated with Helm v4.3.2; the check requires Helm and the lockfile's declared `js-yaml` dev dependency. Tests fail explicitly when either tool is missing. Use the guarded entry point below: it permits only lint/template, uses an empty Helm state directory and `KUBECONFIG=/dev/null`, and captures tool diagnostics internally. Failed checks return a nonzero exit and a bounded error, discarding both raw diagnostics and any partial rendered output. Helm's raw schema errors can echo rejected input values; do not send raw failed Helm output to diagnostics or reports. No cluster or registry is contacted and no dependency download runs.

```sh
python3 scripts/check_application_helm.py lint \
  --values deploy/helm/workspace-monitor/values-local.yaml
python3 scripts/check_application_helm.py template \
  --values deploy/helm/workspace-monitor/values-local.yaml
npm run test:helm
```

For an explicit Helm binary, set `HELM=/absolute/path/to/helm` for the check/test command. An isolated dependency tree may be selected through `WM_TEST_NODE_MODULES=/absolute/path/to/node_modules`. These overrides change tool locations only. The Python suite discovers the same gate. Tests independently parse rendered YAML and verify the resource inventory, selectors, private exposure, secret-reference projections, database paths, retention, security settings, deterministic rendering and proxy rollout checksum. Negative cases reject malformed/mutable images, unsupported replicas/strategies/resources, missing provider configuration, inline credential fields, enabled journeys, wrong namespaces and public exposure. Generated canaries in rejected image/reference/key/URL fields and unknown credential fields remain absent from public output and diagnostics. Fake command tests prove nonzero results discard partial output, and missing tools/timeouts fail explicitly. A fake filesystem executes the generated initialization program without creating credentials or modifying runtime paths.

## Fixed application contract

| Item | Contract |
| --- | --- |
| Images | Explicit registry/repository `@sha256:` digest for portal/API; no mutable tags or artifact publication |
| API | One replica, Recreate; old and new API Pods do not intentionally overlap while opening SQLite |
| Portal | One steady replica, RollingUpdate with `maxUnavailable: 0` and `maxSurge: 1` |
| Storage | One retained ReadWriteOnce PVC requesting 1 GiB; fixed per run, no automatic expansion |
| Database layout | `/var/lib/workspace-monitor/incidents.sqlite` and `auth.sqlite`; `notifications.sqlite` is annotated as a planned path only |
| Exposure | ClusterIP Services only; Ingress disabled; no listener or tunnel created by the chart tooling |
| Identities | Separate portal/API service accounts; token automount disabled; externally provided exact read-only Kubernetes token |
| Journeys/notifications | Journeys disabled; no sender, scheduler, notification database, SMTP configuration or provider fixture fallback |
| Providers | Explicit Kubernetes HTTPS API, Prometheus HTTP(S) origin, and private Gatus HTTP origins; all are required by the current runtime |

The schema rejects unknown properties recursively. It accepts no arbitrary environment, command, volume, annotation, template, credential value, public Service or security-context override. HTTP provider origins reject credentials, paths, queries, fragments, unsupported characters and invalid port ranges. Gatus HTTP is intended for the private simulation/source boundary; TLS provider and exposure certification remain separate work.

API requests/limits are 100m CPU/128 MiB and 250m CPU/256 MiB; portal requests/limits are 25m CPU/64 MiB and 250m CPU/128 MiB. The init container uses the API limits and runs before its main container. Including one temporary portal surge, application peak requests are 150m CPU/256 MiB and peak limits are 750m CPU/512 MiB. Memory-backed writable directories are capped inside those container memory limits: API 16 MiB temporary files plus 1 MiB protected files, portal 36 MiB per Pod. These are requested limits, not measured runtime consumption; VM, Kubernetes, Calico, storage, simulations, OS and other overhead need separate admission inside the 6 GiB/four-CPU ceilings.

## Protected references and persistence

`authentication.existingSecret` names a pre-existing Secret with keys for the approved public origin, Access team domain, audience and exact role mapping. `kubernetes.existingSecret` names a separate pre-existing Secret containing the bounded read-only token and CA. Only names/keys enter values and manifests. Native projections and environment references use `optional: false`; this offline gate validates reference shapes, not actual Secret existence, content or authority. No `lookup` or cluster read occurs during rendering.

The nonroot API init container reads only the three selected projected files with mode 0440 and group 10001, then creates UID 10001/mode 0400 copies in a memory-backed volume. The main container mounts those copies read-only. This preserves `main.ts`'s owner/mode guard for the role mapping and avoids root initialization. Empty files fail initialization explicitly. A partially completed init refuses to overwrite existing copies: inspect the exact Pod failure and replace that Pod under separate runtime authority; no cleanup or automatic broader recovery is implemented. Secret-content rotation requires a separately approved controlled API restart. Changing reference names/keys changes the Pod specification. Changing portal provider configuration changes its checksum annotation and triggers its bounded rollout.

The PVC has `helm.sh/resource-policy: keep`. Actual dynamic provisioning must use the separately verified local-path storage class with a **Retain** PV policy and backing paths inside the encrypted validation image. The chart does not create a StorageClass/PV or establish that policy. A 1 GiB request does not enforce a storage quota. Reinstall must deliberately reuse the retained claim and exact release identity; routine uninstall is not final disposal. Compatibility, rollback, WAL-aware backup/restore and final exact-run teardown remain their own accepted stories. This chart introduces no database migration or reset operation.

## Evidence boundary

Lint, schema validation and deterministic rendering prove packaging contracts only. No installation, image pull/build, Pod startup, encryption, capacity/quota enforcement, NetworkPolicy, RBAC permission, Secret validity, TLS, persistence survival, backup/restore, coexistence at runtime or human acceptance is established here. `/healthz` probes establish basic process/HTTP availability; they do not certify provider health or credential readiness. Live identity/readiness/security enforcement and exact-target install guards remain CO-E04 and CO-03.04 work. Current server authentication still requires its supported Access-origin contract; this chart does not implement a new identity provider or create Cloudflare configuration.
