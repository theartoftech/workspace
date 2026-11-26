from __future__ import annotations

import copy
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest.mock import patch

from scripts import check_application_helm as helm_check


ROOT = Path(__file__).resolve().parents[1]
CHART = ROOT / "deploy/helm/workspace-monitor"
OVERLAY = CHART / "values-local.yaml"
Manifest = dict[str, Any]


def helm(*arguments: str) -> subprocess.CompletedProcess[str]:
    executable = os.environ.get("HELM") or shutil.which("helm")
    if not executable:
        raise RuntimeError("Helm is required for the application schema/lint/render gate; no check may be skipped")
    environment = os.environ.copy()
    environment["HELM"] = executable
    return subprocess.run(
        [sys.executable, str(ROOT / "scripts/check_application_helm.py"), *arguments],
        cwd=ROOT, env=environment, check=False, capture_output=True,
        stdin=subprocess.DEVNULL, text=True, timeout=40,
    )


def parse_yaml(source: str) -> list[Manifest]:
    modules = Path(os.environ.get("WM_TEST_NODE_MODULES", str(ROOT / "node_modules")))
    parser = modules / "js-yaml"
    result = subprocess.run(
        ["node", "-e", "process.stdout.write(JSON.stringify(require(process.argv[1]).loadAll(require('fs').readFileSync(0,'utf8'))))", str(parser)],
        cwd=ROOT, input=source, capture_output=True, check=False, text=True, timeout=15,
    )
    if result.returncode != 0:
        raise RuntimeError("Declared js-yaml dependency is required to inspect rendered manifests")
    documents: list[Manifest] = json.loads(result.stdout)
    return documents


def render(values: Manifest | None = None, namespace: str = "workspace-monitor") -> subprocess.CompletedProcess[str]:
    arguments = ["template", "--namespace", namespace, "--values", str(OVERLAY)]
    if values is None:
        return helm(*arguments)
    with tempfile.TemporaryDirectory(prefix="wm-helm-negative-") as directory:
        path = Path(directory) / "values.json"
        path.write_text(json.dumps(values), encoding="utf-8")
        return helm(*arguments, "--values", str(path))


class ApplicationHelmTests(unittest.TestCase):
    def successful_documents(self) -> list[Manifest]:
        result = render()
        self.assertEqual(result.returncode, 0, "Valid local overlay must render without external access")
        return parse_yaml(result.stdout)

    def deployment(self, name: str) -> Manifest:
        return next(document for document in self.successful_documents() if document["kind"] == "Deployment" and document["metadata"]["name"] == name)

    def test_local_overlay_passes_strict_lint_and_deterministic_render(self) -> None:
        result = helm("lint", "--namespace", "workspace-monitor", "--values", str(OVERLAY))
        self.assertEqual(result.returncode, 0, "Offline strict lint must pass")
        first, second = render(), render()
        self.assertEqual(first.returncode, 0)
        self.assertEqual(second.returncode, 0)
        self.assertEqual(first.stdout, second.stdout)
        self.assertNotIn("Secret\n", first.stdout)

    def test_chart_requires_explicit_inputs_and_correct_namespace(self) -> None:
        default = helm("template", "--namespace", "workspace-monitor")
        self.assertNotEqual(default.returncode, 0, "Default placeholders must not imply usable images/credentials")
        wrong = render(namespace="default")
        self.assertNotEqual(wrong.returncode, 0, "Wrong namespace must fail before installation")

    def test_owns_only_application_resources(self) -> None:
        documents = self.successful_documents()
        inventory = {(document["kind"], document["metadata"]["name"]) for document in documents}
        self.assertEqual(inventory, {
            ("Deployment", "wm-test-api"), ("Deployment", "wm-test-portal"),
            ("Service", "wm-test-api"), ("Service", "wm-test-portal"),
            ("ServiceAccount", "wm-test-api"), ("ServiceAccount", "wm-test-portal"),
            ("PersistentVolumeClaim", "wm-test-data"), ("ConfigMap", "wm-test-portal"),
        })
        for document in documents:
            self.assertEqual(document["metadata"]["namespace"], "workspace-monitor")
        chart = parse_yaml((CHART / "Chart.yaml").read_text(encoding="utf-8"))[0]
        self.assertFalse(chart.get("dependencies"), "Monitoring releases must remain independent")

    def test_fixed_replicas_and_single_writer_update_contract(self) -> None:
        api, portal = self.deployment("wm-test-api"), self.deployment("wm-test-portal")
        self.assertEqual(api["spec"]["replicas"], 1)
        self.assertEqual(api["spec"]["strategy"], {"type": "Recreate"})
        self.assertEqual(portal["spec"]["replicas"], 1)
        self.assertEqual(portal["spec"]["strategy"], {"type": "RollingUpdate", "rollingUpdate": {"maxUnavailable": 0, "maxSurge": 1}})

    def test_retains_one_application_claim_and_separate_database_paths(self) -> None:
        documents = self.successful_documents()
        claim = next(document for document in documents if document["kind"] == "PersistentVolumeClaim")
        self.assertEqual(claim["metadata"]["annotations"]["helm.sh/resource-policy"], "keep")
        self.assertEqual(claim["spec"]["resources"]["requests"]["storage"], "1Gi")
        self.assertEqual(claim["spec"]["accessModes"], ["ReadWriteOnce"])
        api = self.deployment("wm-test-api")
        pod = api["spec"]["template"]["spec"]
        container = pod["containers"][0]
        environment = {item["name"]: item for item in container["env"]}
        self.assertEqual(environment["INCIDENT_DATABASE_PATH"]["value"], "/var/lib/workspace-monitor/incidents.sqlite")
        self.assertEqual(environment["AUTH_AUDIT_DATABASE_PATH"]["value"], "/var/lib/workspace-monitor/auth.sqlite")
        self.assertNotIn("NOTIFICATION_DATABASE_PATH", environment, "Notification delivery is planned, not wired")
        self.assertEqual(claim["metadata"]["annotations"]["workspace-monitor/planned-notification-path"], "/var/lib/workspace-monitor/notifications.sqlite")
        self.assertEqual(next(volume["persistentVolumeClaim"]["claimName"] for volume in pod["volumes"] if "persistentVolumeClaim" in volume), "wm-test-data")

    def test_services_and_workloads_are_private_and_hardened(self) -> None:
        for document in self.successful_documents():
            if document["kind"] == "Service":
                self.assertEqual(document["spec"]["type"], "ClusterIP")
                self.assertNotIn("externalIPs", document["spec"])
                self.assertTrue(all("nodePort" not in port for port in document["spec"]["ports"]))
            if document["kind"] == "ServiceAccount":
                self.assertFalse(document["automountServiceAccountToken"])
            if document["kind"] != "Deployment":
                continue
            pod = document["spec"]["template"]["spec"]
            self.assertFalse(pod["automountServiceAccountToken"])
            self.assertEqual(pod["serviceAccountName"], document["metadata"]["name"])
            self.assertTrue(pod["securityContext"]["runAsNonRoot"])
            self.assertEqual(pod["securityContext"]["seccompProfile"]["type"], "RuntimeDefault")
            for container in pod["containers"] + pod.get("initContainers", []):
                self.assertRegex(container["image"], r"@sha256:[0-9a-f]{64}$")
                self.assertTrue(container["securityContext"]["readOnlyRootFilesystem"])
                self.assertFalse(container["securityContext"]["allowPrivilegeEscalation"])
                self.assertEqual(container["securityContext"]["capabilities"]["drop"], ["ALL"])
                self.assertIn("requests", container["resources"])
                self.assertIn("limits", container["resources"])
            self.assertNotIn("hostNetwork", pod)
            self.assertNotIn("hostPID", pod)

    def test_secret_files_are_materialized_without_root_or_inline_values(self) -> None:
        api = self.deployment("wm-test-api")
        pod = api["spec"]["template"]["spec"]
        self.assertEqual(pod["securityContext"]["runAsUser"], 10001)
        self.assertEqual(pod["securityContext"]["fsGroup"], 10001)
        initialized = pod["initContainers"][0]
        self.assertEqual(initialized["image"], pod["containers"][0]["image"])
        self.assertNotIn("secret-input", [mount["name"] for mount in pod["containers"][0]["volumeMounts"]])
        references = next(volume["projected"] for volume in pod["volumes"] if volume["name"] == "secret-input")
        self.assertEqual(references["defaultMode"], 0o440)
        self.assertEqual({source["secret"]["name"] for source in references["sources"]}, {"wm-synthetic-identity", "wm-synthetic-kubernetes"})
        memory = next(volume["emptyDir"] for volume in pod["volumes"] if volume["name"] == "runtime-secrets")
        self.assertEqual(memory, {"medium": "Memory", "sizeLimit": "1Mi"})
        self.assertIn("chmodSync", initialized["args"][-1])
        self.assertIn("0o400", initialized["args"][-1])
        environment = {item["name"]: item for item in pod["containers"][0]["env"]}
        for key in ("AUTH_PUBLIC_ORIGIN", "CLOUDFLARE_ACCESS_TEAM_DOMAIN", "CLOUDFLARE_ACCESS_AUDIENCE"):
            self.assertEqual(environment[key]["valueFrom"]["secretKeyRef"]["name"], "wm-synthetic-identity")
            self.assertNotIn("value", environment[key])

    def test_explicit_provider_wiring_and_protected_proxy_routes(self) -> None:
        documents = self.successful_documents()
        config = next(document for document in documents if document["kind"] == "ConfigMap")["data"]["default.conf"]
        self.assertIn("http://wm-test-api:3001", config)
        self.assertIn("http://gatus-internal.workspace-monitor-observability.svc:8080/", config)
        self.assertIn("auth_request /_auth/check", config)
        self.assertIn("Cf-Access-Jwt-Assertion $http_cf_access_jwt_assertion", config)
        self.assertIn("return 200", config)
        api = self.deployment("wm-test-api")
        environment = {item["name"]: item for item in api["spec"]["template"]["spec"]["containers"][0]["env"]}
        self.assertEqual(environment["GATUS_INTERNAL_API_URL"]["value"], "http://gatus-internal.workspace-monitor-observability.svc:8080/api/v1/endpoints/statuses")
        self.assertEqual(environment["PROMETHEUS_API_URL"]["value"], "http://prometheus.workspace-monitor-observability.svc:9090")

    def test_provider_change_rolls_portal_and_selectors_match_pods(self) -> None:
        original = self.deployment("wm-test-portal")
        changed = render({"providers": {"gatusInternal": {"baseUrl": "http://replacement.workspace-monitor-observability.svc:8080"}}})
        self.assertEqual(changed.returncode, 0)
        portal = next(document for document in parse_yaml(changed.stdout) if document["kind"] == "Deployment" and document["metadata"]["name"] == "wm-test-portal")
        self.assertNotEqual(original["spec"]["template"]["metadata"]["annotations"]["checksum/proxy-config"], portal["spec"]["template"]["metadata"]["annotations"]["checksum/proxy-config"])
        documents = self.successful_documents()
        deployments = {document["metadata"]["name"]: document for document in documents if document["kind"] == "Deployment"}
        for service in (document for document in documents if document["kind"] == "Service"):
            deployment = deployments[service["metadata"]["name"]]
            labels = deployment["spec"]["template"]["metadata"]["labels"]
            for key, value in service["spec"]["selector"].items():
                self.assertEqual(labels[key], value)
            self.assertEqual(service["spec"]["selector"], deployment["spec"]["selector"]["matchLabels"])

    def test_generated_nonroot_materializer_with_fake_filesystem(self) -> None:
        program = self.deployment("wm-test-api")["spec"]["template"]["spec"]["initContainers"][0]["args"][-1]
        harness = """
const vm = require('node:vm');
const operations = [];
let reads = 0;
const fs = {
  readFileSync(path) { operations.push(['read', path]); reads += 1; return Buffer.from(process.argv[2] === 'empty' && reads === 1 ? '' : 'generated-file'); },
  writeFileSync(path, value, options) { operations.push(['write', path, options]); },
  chmodSync(path, mode) { operations.push(['mode', path, mode]); }
};
try {
  vm.runInNewContext(process.argv[1], {require(name) { if (name !== 'node:fs') throw new Error('Unexpected module'); return fs; }}, {timeout: 1000});
  process.stdout.write(JSON.stringify({success: true, operations}));
} catch {
  process.stdout.write(JSON.stringify({success: false, operations}));
}
"""
        for scenario in ("healthy", "empty"):
            result = subprocess.run(["node", "-e", harness, program, scenario], cwd=ROOT, capture_output=True, check=False, text=True, stdin=subprocess.DEVNULL, timeout=15)
            self.assertEqual(result.returncode, 0)
            report: Manifest = json.loads(result.stdout)
            writes = [operation for operation in report["operations"] if operation[0] == "write"]
            self.assertEqual(report["success"], scenario == "healthy")
            self.assertEqual(len(writes), 3 if scenario == "healthy" else 0)
            for operation in writes:
                self.assertTrue(operation[1].startswith("/output/"))
                self.assertEqual(operation[2], {"mode": 0o400, "flag": "wx"})

    def test_rejects_unsafe_values_and_never_renders_secret_canary(self) -> None:
        negative_cases: list[Manifest] = [
            {"api": {"image": "example.invalid/api:latest"}},
            {"api": {"image": "registry.invalid//api@sha256:" + "a" * 64}},
            {"api": {"image": "api::::@sha256:" + "a" * 64}},
            {"portal": {"image": ""}},
            {"api": {"replicas": 2}}, {"portal": {"replicas": 2}},
            {"api": {"strategy": "RollingUpdate"}},
            {"portal": {"strategy": "Recreate"}},
            {"portal": {"maxUnavailable": 1}}, {"portal": {"maxSurge": 2}},
            {"service": {"type": "LoadBalancer"}}, {"service": {"nodePort": 31000}},
            {"ingress": {"enabled": True}}, {"journeys": {"enabled": True}},
            {"autoscaling": {"enabled": True}}, {"pdb": {"enabled": True}},
            {"persistence": {"size": "2Gi"}}, {"persistence": {"retain": False}},
            {"persistence": {"storageClassName": ""}},
            {"authentication": {"existingSecret": ""}},
            {"authentication": {"roleMappingKey": "../roles"}},
            {"kubernetes": {"existingSecret": "invalid/name"}},
            {"kubernetes": {"caKey": ""}},
            {"providers": {"gatusInternal": {"baseUrl": ""}}},
            {"providers": {"gatusInternal": {"baseUrl": None}}},
            {"providers": {"gatusInternal": {"enabled": False}}},
            {"providers": {"prometheus": {"baseUrl": "http://user:password@source.invalid"}}},
            {"providers": {"gatusInternal": {"baseUrl": "http://source.invalid/; return 200"}}},
            {"api": {"resources": {"limits": {"memory": "8Gi"}}}},
        ]
        canary = "WM_SYNTHETIC_SECRET_CANARY_" + os.urandom(8).hex()
        for values in copy.deepcopy(negative_cases) + [
            {"authentication": {"value": canary}},
            {"authentication": {"existingSecret": canary}},
            {"authentication": {"roleMappingKey": "../" + canary}},
            {"api": {"image": canary}},
            {"providers": {"prometheus": {"baseUrl": "http://user:" + canary + "@source.invalid"}}},
            {"api": {"env": {"TOKEN": canary}}},
            {"secrets": {"token": canary}},
        ]:
            with self.subTest(fields=list(values)):
                result = render(values)
                self.assertNotEqual(result.returncode, 0, "Unsafe values must fail schema/template validation")
                self.assertFalse(canary in result.stdout, "Rendered output leaked a generated canary")
                self.assertFalse(canary in result.stderr, "Validation diagnostics leaked a generated canary")


class GuardedHelmCheckTests(unittest.TestCase):
    def test_failed_command_discards_partial_manifests_and_raw_diagnostics(self) -> None:
        canary = "GENERATED_REJECTED_INPUT_" + os.urandom(8).hex()
        completed = subprocess.CompletedProcess(["helm"], 17, canary, canary)
        for action in ("lint", "template"):
            with self.subTest(action=action), patch.object(helm_check.subprocess, "run", return_value=completed) as command, patch("sys.stdout", new_callable=io.StringIO) as output, patch("sys.stderr", new_callable=io.StringIO) as errors:
                result = helm_check.main([action, "--helm", "/fake/helm", "--values", str(OVERLAY)])
            self.assertEqual(result, 1)
            self.assertEqual(output.getvalue(), "")
            self.assertFalse(canary in errors.getvalue(), "Raw rejected data escaped guarded diagnostics")
            self.assertIn("validation failed", errors.getvalue())
            options = command.call_args.kwargs
            self.assertEqual(options["env"]["KUBECONFIG"], os.devnull)
            self.assertIs(options["stdin"], subprocess.DEVNULL)
            self.assertEqual(options["timeout"], 30)
            self.assertTrue(options["capture_output"])
            self.assertEqual(command.call_args.args[0][1], action)

    def test_tool_unavailable_or_timeout_and_invalid_arguments_fail_without_input_echo(self) -> None:
        canary = "GENERATED_REJECTED_INPUT_" + os.urandom(8).hex()
        for failure in (FileNotFoundError(canary), subprocess.TimeoutExpired([canary], 30, canary, canary)):
            with self.subTest(kind=type(failure).__name__), patch.object(helm_check.subprocess, "run", side_effect=failure), patch("sys.stdout", new_callable=io.StringIO) as output, patch("sys.stderr", new_callable=io.StringIO) as errors:
                result = helm_check.main(["template", "--helm", "/fake/helm", "--values", str(OVERLAY)])
            self.assertEqual(result, 1)
            self.assertEqual(output.getvalue(), "")
            self.assertFalse(canary in errors.getvalue(), "Tool failure diagnostic exposed supplied values")
        with patch.object(helm_check.subprocess, "run") as command, patch("sys.stdout", new_callable=io.StringIO) as output, patch("sys.stderr", new_callable=io.StringIO) as errors:
            result = helm_check.main(["deploy", "--unsupported-argument", canary])
        self.assertEqual(result, 1)
        self.assertEqual(output.getvalue(), "")
        self.assertFalse(canary in errors.getvalue())
        command.assert_not_called()


if __name__ == "__main__":
    unittest.main()
