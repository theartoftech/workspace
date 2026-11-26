# Monitoring deployment environments

The primary upskilling deployment is one Docker Compose stack on the same Ubuntu server that runs CPQ. This is intentionally simpler than the target cloud architecture. The Helm and independent Gatus profiles remain available for later separation.

| Profile | Runtime | Default location | Persistent state | Exposure |
| --- | --- | --- | --- | --- |
| Primary lab profile | Docker Compose | `192.168.86.246` beside CPQ | Docker volumes plus `runtime/lab-docker/data` | Loopback only through the user-managed Cloudflare tunnel |
| Future cloud profile | Helm on Kubernetes | Namespace `monitoring` | Prometheus, Alertmanager, and Grafana PVCs | Defined during cloud hardening |
| Future independent probes | Docker Compose | Separate internal/external hosts | Per-host SQLite data | Deferred until independent hosts exist |

## Safety model

- `plan` renders or validates configuration without target access.
- `preflight` is read-only and verifies prerequisites and secrets.
- `deploy` is the only mutating command and requires an exact `--confirm-deploy` value.
- `status`, `verify`, and `logs` are read-only.
- There is deliberately no uninstall, purge, PVC deletion, or secret-generation command in Sprint 0.
- Remote Kubernetes synchronization contains only the deployment script and Helm chart.
- Remote Gatus synchronization contains only its script, Compose/config files, and non-secret example environment file.
- Runtime `.env` files and SQLite databases are never transferred from the workstation or committed to Git.
- Incident and authentication SQLite data stay under the host runtime data directory and are excluded from deployment archives.
- Kubernetes bearer tokens and the Cloudflare Access role mapping are read only from individually mounted host runtime files; they are never placed in Compose environment variables or synchronized archives.
- Cloudflare Access is the existing login boundary. Workspace Monitor cryptographically validates its signed application assertion; repository scripts never modify Cloudflare, DNS, tunnels, provider configuration, CPQ, or Keycloak.

## Primary single-host lab profile

The CPQ server currently has Docker 29.1.3 and standalone `docker-compose` 5.3.1. The script detects either standalone `docker-compose` or the Docker Compose plugin. The stack uses these loopback ports and does not conflict with CPQ, Keycloak, Mailpit, or ERPNet:

| Service | Host port |
| --- | ---: |
| Enterprise portal | 3100 |
| Inventory API | No host binding; proxied at portal `/api/` |
| Grafana | 3000 |
| Prometheus | 9090 |
| Blackbox Exporter | 9115 |
| Internal Gatus | 8085 |
| Public-path Gatus simulation | 8186 |

Run the remote, non-mutating plan first:

```sh
./deployment/scripts/deploy-lab-docker.sh plan \
  --host 192.168.86.246 --ssh-user jhaynes
```

The remote plan inspects an existing release without synchronizing sources; use local `plan` for current-worktree validation. On the server, prepare runtime state only under separate authorization:

```sh
ssh jhaynes@192.168.86.246
mkdir -p "$HOME/workspace-monitor/runtime/lab-docker/secrets"
mkdir -p "$HOME/workspace-monitor/runtime/lab-docker/data"
mkdir -p "$HOME/workspace-monitor/runtime/lab-docker/data/runtime-secrets"
chmod 700 "$HOME/workspace-monitor/runtime/lab-docker/secrets"
chmod 755 "$HOME/workspace-monitor/runtime/lab-docker/data/runtime-secrets"
cp "$HOME/workspace-monitor/release/deploy/compose/lab-observability/.env.example" \
  "$HOME/workspace-monitor/runtime/lab-docker/.env"
chmod 600 "$HOME/workspace-monitor/runtime/lab-docker/.env"
```

Edit `.env` and set these values to absolute server paths:

```dotenv
MONITORING_DATA_DIR=/home/jhaynes/workspace-monitor/runtime/lab-docker/data
GRAFANA_ADMIN_PASSWORD_FILE=/home/jhaynes/workspace-monitor/runtime/lab-docker/secrets/grafana_admin_password
MONITORING_ENV_FILE=/home/jhaynes/workspace-monitor/runtime/lab-docker/.env
```

Set `MONITORING_UID` and `MONITORING_GID` from `id -u` and `id -g`. Create the Grafana password file with a password-manager-generated value, owned by that UID/GID, and mode `0640`. Grafana remains UID 472 and receives the monitoring host group as a supplementary group solely to read this file. Sprint 0 does not require SMTP or webhook credentials; notification delivery is deferred until the integration design is reviewed.

The deploy action creates `${MONITORING_DATA_DIR}/incidents` with group-write access for the unprivileged API container and stores `incidents.sqlite` and `auth.sqlite` there. Plan, preflight, status, verify, and logs do not create or modify that directory. Container replacement must preserve it. The incident database contains operational history and operator-entered reasons. The authentication database contains bounded identity and authorization audit history. Neither database may be copied into deployment archives, logs, screenshots, or Git. Notification credentials are not configured or accepted.

### Required enterprise identity decisions and runtime files

Sprint 7 is implemented locally but must not be deployed from placeholder settings. It reuses the existing Cloudflare Access application and does not require an OIDC client, client secret, callback, session key, public Keycloak route, new DNS name, or new tunnel.

From **Zero Trust → Access controls → Applications → Workspace Monitor**, copy these non-secret values without changing the application:

- the team domain, formatted as `https://<team>.cloudflareaccess.com`;
- the Workspace Monitor Application Audience (`AUD`) tag.

Set them in the remote runtime `.env`:

```dotenv
MONITORING_PUBLIC_URL=https://monitor.jefferyhaynes.net
CLOUDFLARE_ACCESS_TEAM_DOMAIN=https://<approved-team>.cloudflareaccess.com
CLOUDFLARE_ACCESS_AUDIENCE=<approved-workspace-monitor-aud-tag>
```

The default maximum accepted assertion lifetime is 86,400 seconds. If the existing Access application uses another approved duration, set `CLOUDFLARE_ACCESS_MAX_TOKEN_LIFETIME_SECONDS` in the runtime `.env` only after reviewing the 60-to-2,592,000-second bound.

Install one role-mapping file through the approved secure transfer workflow at:

`/home/jhaynes/workspace-monitor/runtime/lab-docker/data/runtime-secrets/cloudflare_access_roles`

It must be a regular file owned by UID/GID `10001` with exact mode `0400` and this strict schema:

```json
{
  "version": 1,
  "identities": [
    {
      "email": "<exact-access-verified-email>",
      "displayName": "<bounded-non-sensitive-name>",
      "role": "viewer"
    },
    {
      "email": "<exact-access-verified-email>",
      "displayName": "<bounded-non-sensitive-name>",
      "role": "operator"
    },
    {
      "email": "<exact-access-verified-email>",
      "displayName": "<bounded-non-sensitive-name>",
      "role": "administrator"
    }
  ]
}
```

Use exact individual emails only. Wildcards, domain grants, duplicates, unknown roles, extra fields, empty mappings, and more than 100 identities are rejected. The file contains personal identity mappings and authorization policy: never print it, place it in shell history, commit it, synchronize it in a deployment archive, or include it in a support artifact. Preflight runs as the unprivileged deployment user and checks existence, exact ownership/mode, and non-emptiness without reading the UID-`10001`-only content. Application startup as UID `10001` performs strict parsing and rejects invalid schema without echoing values.

To change or revoke a role, replace the file atomically and restart only `inventory-api`. The next request is evaluated from the new mapping; no application session survives as a fallback. Cloudflare signing-key rotation is handled through the approved team JWKS endpoint. Back up `auth.sqlite` only through an approved encrypted operational process.

### Required live Kubernetes evidence

The portal can still explain partial data without Kubernetes credentials, but deployment verification requires live topology and Sprint 6 log evidence. First review `deploy/kubernetes/inventory-reader-rbac.yaml`. It grants `get`/`list` only for topology resources inside the catalog namespaces `default`, `cpq-test`, `cpq-test-services`, and `public-site`, plus `get` only on the `pods/log` subresource in those same namespaces. Namespace reads are name-restricted, and cluster scope is limited to read-only node inventory. Mutation, pod exec/attach, Secret access, and watch permissions are deliberately absent.

Applying RBAC is a separate, explicit cluster mutation and is not performed by the deployment script. Apply the reviewed manifest from the workspace before deploying the monitoring release, because the deployment verifier requires live topology and log evidence:

```sh
scp deploy/kubernetes/inventory-reader-rbac.yaml \
  jhaynes@192.168.86.246:/tmp/workspace-monitor-rbac.yaml
ssh -t jhaynes@192.168.86.246 \
  'sudo k3s kubectl apply -f /tmp/workspace-monitor-rbac.yaml'
ssh jhaynes@192.168.86.246 \
  'rm -f /tmp/workspace-monitor-rbac.yaml'
ssh -t jhaynes@192.168.86.246 \
  'sudo k3s kubectl auth can-i --as=system:serviceaccount:monitoring:workspace-monitor-inventory list deployments -n default'
ssh -t jhaynes@192.168.86.246 \
  'sudo k3s kubectl auth can-i --as=system:serviceaccount:monitoring:workspace-monitor-inventory list nodes'
ssh -t jhaynes@192.168.86.246 \
  'sudo k3s kubectl auth can-i --as=system:serviceaccount:monitoring:workspace-monitor-inventory get pods/log -n default'
ssh -t jhaynes@192.168.86.246 \
  'sudo k3s kubectl auth can-i --as=system:serviceaccount:monitoring:workspace-monitor-inventory list statefulsets -n cpq-test-services'
ssh -t jhaynes@192.168.86.246 \
  'sudo k3s kubectl auth can-i --as=system:serviceaccount:monitoring:workspace-monitor-inventory get pods/log -n cpq-test-services'
```

All five authorization checks must return `yes`. Mutation checks such as `create`, `update`, `patch`, and `delete`, and access checks for `pods/exec`, `pods/attach`, and Secrets must remain `no`. Issue a bounded token and install it so only the inventory container UID can read it:

```sh
ssh -t jhaynes@192.168.86.246 \
  "sudo sh -c 'mkdir -p /home/jhaynes/workspace-monitor/runtime/lab-docker/data/runtime-secrets && k3s kubectl --namespace monitoring create token workspace-monitor-inventory --duration=168h | install -o 10001 -g 10001 -m 0400 /dev/stdin /home/jhaynes/workspace-monitor/runtime/lab-docker/data/runtime-secrets/kubernetes_inventory_token'"
```

The Compose profile connects to `https://192.168.86.246:6443`, an address present in the lab k3s API certificate, and mounts its server CA from `/var/lib/rancher/k3s/server/tls/server-ca.crt`. If the host address changes, set `KUBERNETES_API_URL` to a DNS name or IP present in that certificate and override `KUBERNETES_HOST_CA_FILE` only when the reviewed server path differs. Do not disable TLS verification or use `host.docker.internal`, which is not covered by the lab certificate. An expired or rejected token becomes an explicit unavailable source and cannot turn workload health green.

Install the versioned automatic renewal service only after reviewing its non-mutating plan:

```sh
sudo ./deployment/scripts/install-kubernetes-token-rotation.sh plan
sudo ./deployment/scripts/install-kubernetes-token-rotation.sh install \
  --confirm-install lab-docker
sudo ./deployment/scripts/install-kubernetes-token-rotation.sh verify
```

The persistent systemd timer checks daily, but `rotate` is a non-mutating no-op until the current seven-day credential reaches age five days. A due run validates the approved allow/deny RBAC contract, mints and live-validates a replacement without exposing it, atomically replaces the file, recreates only `inventory-api`, and verifies the mounted credential from inside that container. Pre-replacement failure leaves the current file and container untouched. A later failure restores the previous file and attempts a scoped recreation. The timer never deploys the portal, changes Cloudflare, modifies monitored workloads, or expands Kubernetes permissions.

Read-only operator checks:

```sh
sudo /usr/local/sbin/workspace-monitor-rotate-kubernetes-inventory-token verify
systemctl status workspace-monitor-kubernetes-token-rotation.timer --no-pager
systemctl status workspace-monitor-kubernetes-token-rotation.service --no-pager
journalctl -u workspace-monitor-kubernetes-token-rotation.service -n 50 --no-pager
```

The host uses the direct Snap-packaged Compose executable rather than `/snap/bin/docker-compose`; the launcher requires capabilities intentionally absent from the hardened service. A failed run is visible in systemd and retains recovery evidence only while needed for rollback. Never paste token contents into diagnostics or delete `.next`, `.previous`, or `.rotation.lock` artifacts without first determining whether a rotation process is active and which file is the last validated credential.

### Portfolio request metrics prerequisite

Deploy the portfolio repository before this monitoring release. Its Kubernetes manifest adds a pinned Nginx exporter sidecar and a separate `public-website-metrics` ClusterIP Service. The Nginx status listener binds only to pod loopback; neither the status endpoint nor exporter is added to the public website LoadBalancer.

Prometheus resolves that private Service through k3s CoreDNS. `KUBERNETES_CLUSTER_DNS` defaults to the standard k3s address `10.43.0.10`; set it explicitly in the runtime `.env` if the cluster uses another service CIDR. Deployment readiness checks source-tool endpoint availability; authenticated portfolio-series validation remains separate acceptance evidence.

After the Kubernetes and identity prerequisites are provisioned, run the read-only preflight:

```sh
./deployment/scripts/deploy-lab-docker.sh preflight \
  --host 192.168.86.246 --ssh-user jhaynes
```

Deploy only after reviewing plan and preflight output:

```sh
./deployment/scripts/deploy-lab-docker.sh deploy \
  --host 192.168.86.246 --ssh-user jhaynes \
  --confirm-deploy lab-docker
```

Read-only operations:

```sh
./deployment/scripts/deploy-lab-docker.sh status \
  --host 192.168.86.246 --ssh-user jhaynes
./deployment/scripts/deploy-lab-docker.sh verify \
  --host 192.168.86.246 --ssh-user jhaynes
./deployment/scripts/deploy-lab-docker.sh logs \
  --host 192.168.86.246 --ssh-user jhaynes --tail 200
```

### Portal deployment and Cloudflare tunnel

The deployment command creates an explicit credential-free source archive, tags the portal and inventory API with the same `candidate-<sha256>` content revision, verifies that digest on the server before replacing the release directory, and binds only the portal to `127.0.0.1:3100`. It leaves Grafana running on `127.0.0.1:3000` and never changes Cloudflare configuration. Preflight rejects insufficient build capacity and an unrelated listener on port `3100`.

Local `plan` validates the current worktree. Remote plan, preflight, status, verify, and logs inspect the existing remote release without source synchronization, permission changes, or initialization. Only an authorized deploy packages eligible tracked modifications and untracked files; staging and a commit are not required. Runtime environment variants, SQLite/database files and their sidecars, secrets, and persistent data are excluded from that archive. The reviewed Compose `.env.example` is included explicitly for planning. Status fails if any required service has missing, malformed, unavailable, or non-running container evidence. These checks do not prove authenticated browser acceptance or business outcomes.

Preflight and verify require Python 3 with the standard library and the packaged `deployment/scripts/check-lab-evidence.py` validator; the repository supports Python 3.11 or later. Missing tooling or validator source fails explicitly. No dependency is installed by deployment commands. An occupied port 3100 must have only `127.0.0.1:3100` listener rows and match the running Compose portal's exact Docker `8080/tcp` publication. This compares read-only metadata observations; it does not claim privileged socket-process attribution or eliminate changes between observation and deployment.

The readiness response contracts follow the pinned supporting service sources: [Prometheus 3.13.1](https://github.com/prometheus/prometheus/blob/v3.13.1/web/web.go) returns `Prometheus Server is Ready.`, [Blackbox Exporter 0.28.0](https://github.com/prometheus/blackbox_exporter/blob/v0.28.0/main.go) returns `Healthy`, and [Grafana 13.1.0](https://github.com/grafana/grafana/blob/v13.1.0/pkg/api/http_server.go) reports a JSON `database` value of `ok` with no API-server failure field. [Gatus 5.34.0](https://github.com/TwiN/gatus/blob/v5.34.0/api/api.go) serves Prometheus text exposition; verify requires valid nonempty samples. Empty, malformed, ambiguous JSON, and contradictory evidence fails without echoing response contents. Gatus metrics availability does not prove that its monitored endpoints succeed. These checks provide container/readiness/scrape evidence, not provider-wide health or business correctness.

Before Sprint 1.1 cutover, the user-managed tunnel continues to route `monitor.jefferyhaynes.net` to `http://localhost:3000` on the CPQ host. Grafana is configured with `https://monitor.jefferyhaynes.net` as its public root URL. Protect the hostname with Cloudflare Access before public use. Do not store tunnel tokens, credentials, account IDs, or Access policy secrets in this repository.

The implemented deployment and operator-controlled cutover sequence is intentionally reversible:

1. Deploy the portal and inventory API containers without changing Cloudflare.
2. Verify `/healthz`, anonymous `401` responses for all primary pages and monitoring/incident/log/source APIs, removal of direct-OIDC bootstrap routes, resource limits, and existing Grafana/monitoring health over loopback.
3. Confirm that the Cloudflare Access policy is active for `monitor.jefferyhaynes.net`.
4. Change the user-managed tunnel origin from `http://localhost:3000` to `http://localhost:3100`.
5. Through the public TLS origin, complete human acceptance with dedicated Viewer, Operator, and Administrator mappings: prove Viewer read-only behavior, Operator incident commands and attribution, Administrator audit access, Cloudflare logout, expiry behavior, and source/redaction disclosure.
6. If verification fails, restore the tunnel origin to `http://localhost:3000`; this tunnel rollback is independent of container rollback.

The repository script automates steps 1 and 2 only. It cannot manufacture a signed Cloudflare Access assertion for verification. Steps 3–6 remain explicit operator actions. Deployment is not authorized until the team/audience/mapping decisions above are approved and the runtime file is provisioned. See [PORTAL_ROLLBACK.md](PORTAL_ROLLBACK.md) for the exact image/API and tunnel rollback procedures. Live inventory always identifies partial and unavailable sources; preview-only routes retain their fixture disclosure.

The public-path Gatus process runs on the same host. It validates DNS, TLS, reverse-proxy, and public URL behavior, but it cannot detect loss of the server, LAN, ISP, host Docker daemon, or host power independently.

## Future Kubernetes monitoring stack

The remote k3s host needs Helm 3, `kubectl`, access to the intended cluster, the `monitoring` namespace, and the Grafana bootstrap Secret.

Review locally:

```sh
./deployment/scripts/deploy-monitoring-k8s.sh plan
```

Provision the namespace and Secret separately through the lab's secret workflow. The expected Secret is `lab-observability-grafana-admin` in namespace `monitoring`, with non-empty `admin-user` and `admin-password` keys.

Read-only remote preflight:

```sh
./deployment/scripts/deploy-monitoring-k8s.sh preflight \
  --host 192.168.86.246 --ssh-user jhaynes
```

Intentional deployment after review:

```sh
./deployment/scripts/deploy-monitoring-k8s.sh deploy \
  --host 192.168.86.246 --ssh-user jhaynes \
  --confirm-deploy monitoring
```

Read-only follow-up:

```sh
./deployment/scripts/deploy-monitoring-k8s.sh status \
  --host 192.168.86.246 --ssh-user jhaynes
./deployment/scripts/deploy-monitoring-k8s.sh verify \
  --host 192.168.86.246 --ssh-user jhaynes
```

## Future independent Gatus nodes

Review either node locally with its non-secret example environment:

```sh
./deployment/scripts/deploy-gatus.sh plan --vantage internal
./deployment/scripts/deploy-gatus.sh plan --vantage external
```

Before remote preflight, create the remote runtime directory and its `.env` through a secure channel. For example, the internal node expects `/home/<user>/workspace-monitor/runtime/gatus/internal/.env` when the default remote root is used. Set file mode `0600`, use the Docker host's non-root UID/GID, and replace every placeholder.

Read-only remote preflight:

```sh
./deployment/scripts/deploy-gatus.sh preflight --vantage internal \
  --host <internal-probe-host> --ssh-user <user>
./deployment/scripts/deploy-gatus.sh preflight --vantage external \
  --host <external-probe-host> --ssh-user <user>
```

Intentional deployment after review:

```sh
./deployment/scripts/deploy-gatus.sh deploy --vantage internal \
  --host <internal-probe-host> --ssh-user <user> \
  --confirm-deploy internal
./deployment/scripts/deploy-gatus.sh deploy --vantage external \
  --host <external-probe-host> --ssh-user <user> \
  --confirm-deploy external
```

## Rollback boundary

Helm keeps ten release revisions, so a reviewed Kubernetes rollback can use `helm rollback` outside this script. Gatus configuration rollback is performed by deploying a previously reviewed repository revision. Automated rollback commands are deferred until a sprint defines exact state-preservation and confirmation behavior; adding a convenient destructive shortcut before then would be unsafe.
