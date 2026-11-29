# Release target preflight — WM-22 / WM-76–77

The [guard library](../src/lab_observability/release_guard.py) validates supplied release and protected-reference metadata, then supports one explicitly confirmed **fake** install/upgrade boundary. It implements no native Kubernetes client, credential getter, Helm installation, upgrade, rollback, cleanup, or live collector. This is local source/simulation evidence, not native admission or deployment authorization.

Run the source contract tests with:

```sh
python3 -m unittest discover -s tests -p test_release_guard.py
```

The [test fixture constructors](../tests/test_release_guard.py) demonstrate the typed interface. They use invented target identities and digest-shaped images under `render.invalid`; these identify no published artifact. A future native integration must independently collect and verify actual metadata and artifact bytes, pass the remaining runtime admission gates, and obtain the existing exact-action authorization. Restamping these fixtures is not evidence.

## Measurable acceptance

- `build_preflight` is read-only. It requires exactly one fresh target snapshot, aged zero through 300 seconds; missing, duplicate, naive-time, future and stale observations refuse.
- All six reviewed target fields must match: context, cluster UID, namespace, namespace UID, release and run ownership. The application namespace is exactly `workspace-monitor`. Unsafe names and ambiguous shapes refuse without echoing their contents.
- The existing `candidate-<sha256>` provenance format, chart digest, validated-values digest and both immutable image identities are bound to the request. Image grammar follows the application chart's closed schema. The supplied artifact identity must match exactly; the guard does not itself hash or attest external artifact bytes.
- Install expects revision zero and no previous release. Upgrade expects the exact positive reviewed revision within signed 64-bit bounds and a valid immutable previous-artifact identity, which remains attached to the fake operation for bounded recovery review. It never installs dependencies, replaces SQLite persistence, changes independent Compose/supporting releases, or performs recovery automatically.
- Six distinct protected-reference purposes are mandatory: public origin, team domain, audience, roles, Kubernetes token and CA. Their names/keys must match the references in the supplied validated-artifact metadata. Identity and Kubernetes references each use one separate pre-existing Secret. Missing, duplicate, aliased, malformed, wrong-name, wrong-namespace or wrong-run metadata refuses before dispatch.
- The separate preflight observer supplies Secret name, namespace, run label, UID, resource version, protected-status attestation and **key names only**. Every referenced key must exist. No Secret value field or value-getter exists. `protected` is an observer attestation, not a Kubernetes API property or proof of enforced RBAC. Native verification must establish the independent bootstrap/installer custody and protection; the application identity receives no Secret-read authority.
- The reviewed plan digest binds target, artifacts, exact references, existing release identity and Secret metadata, including UID/resource version. Fresh independent reinspection immediately before fake dispatch detects any drift. Wrong/altered confirmation, forged plans and repeated confirmations refuse. An attempted boundary consumes its fake confirmation, including an uncertain failure; a new reviewed observation is required to proceed.
- Every refusal in the adversarial tests dispatches zero mutating fake calls. Generated credential canaries in inputs and adapter diagnostics never appear in bounded errors or results. The library emits neither stdout/stderr nor manifests. Forged nonserializable plan fields and oversized revision integers produce bounded refusals. Only logical success/failure messages are returned; untrusted adapter exceptions and output are suppressed.

The fake observer's one-use journal exists only in memory. It is not durable replay protection or a substitute for checking actual native release revision/state. Native partial upgrades, Secret access/protection, data retention, runtime readiness, image pulls, persistence survival and rollback compatibility remain unverified. Existing [application Helm schema/policy tests](../tests/test_application_helm.py) and [Compose coexistence tests](../tests/test_lab_compose_coexistence.py) remain independent required gates.
