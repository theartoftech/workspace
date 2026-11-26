from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path
from types import TracebackType


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = Path("deployment/scripts/deploy-lab-docker.sh")

# These commands only inspect generated files; none can reach Docker, SSH, or HTTP.
MOCK_COMMAND = r'''import json, os, sys
from pathlib import Path
name = Path(sys.argv[0]).name
args = sys.argv[1:]
scenario = os.environ.get("WM_SCENARIO", "healthy")
with open(os.environ["WM_COMMAND_LOG"], "a") as log:
    log.write(json.dumps([name, *args]) + "\n")
if name == "ssh":
    if scenario == "ssh-failed": sys.exit(17)
    if "cat >" in args[-1]:
        Path(os.environ["WM_ARCHIVE"]).write_bytes(sys.stdin.buffer.read())
    sys.exit(0)
if name == "git":
    if "status" in args: print(" M web/src/main.tsx\n?? web/src/new.ts")
    elif "--is-inside-work-tree" in args: print("true")
    else: print("abcdef123456")
    sys.exit(0)
if name == "stat": print("400 10001"); sys.exit(0)
if name == "df": print("Filesystem 1024-blocks Used Available Capacity Mounted on\nfixture 99999999 0 99999999 0% /"); sys.exit(0)
if name == "ss":
    if scenario == "ss-failed": sys.exit(19)
    if scenario == "malformed-listener": print("unknown listener evidence")
    elif scenario == "public-listener": print("LISTEN 0 128 0.0.0.0:3100 0.0.0.0:*")
    elif scenario.startswith("listener-"): print("LISTEN 0 128 127.0.0.1:3100 0.0.0.0:*")
    sys.exit(0)
if name == "sleep": sys.exit(0)
if name == "docker":
    if "config" in args and scenario == "config-failed": sys.exit(12)
    if "info" in args and scenario == "daemon-failed": sys.exit(13)
    if "ps" in args:
        if scenario == "ps-failed": sys.exit(14)
        if "-q" in args:
            if scenario == "missing-container": sys.exit(0)
            print("bad id\nsecond id" if scenario == "malformed-container" else "container-id")
        else: print("NAME IMAGE SERVICE STATUS")
    if "inspect" in args:
        if scenario == "inspect-failed" or scenario == "listener-inspect-failed": sys.exit(15)
        if "NetworkSettings.Ports" in " ".join(args):
            if scenario == "listener-malformed-map": print("invalid JSON")
            else: print(json.dumps({"8080/tcp": [{"HostIp": "0.0.0.0" if scenario == "listener-public-map" else "127.0.0.1", "HostPort": "3200" if scenario == "listener-wrong-port" else "3100"}]}))
            sys.exit(0)
        if "State.Health" in " ".join(args):
            print("garbage" if scenario == "malformed-health" else "healthy")
        else: print("false" if scenario == "listener-stopped" else ("maybe" if scenario == "malformed-running" else "true"))
    sys.exit(0)
if name == "curl":
    if scenario == "http-failed": sys.exit(16)
    if "--write-out" in args:
        print("n/a" if scenario == "malformed-status" else ("404" if args[-1].endswith("/auth/login") else "401"), end="")
    elif args[-1].endswith("/healthz"):
        print("not readiness" if scenario == "malformed-readiness" else "healthy")
    elif args[-1].endswith("/api/health"):
        if scenario == "malformed-grafana": print("malformed unavailable database evidence")
        elif scenario != "empty-grafana": print('{"database":"failed"}' if scenario == "failed-grafana-database" else '{"database":"ok"}')
    elif args[-1].endswith("/-/ready"):
        if scenario != "empty-prometheus": print("unavailable" if scenario == "malformed-prometheus" else "Prometheus Server is Ready.")
    elif args[-1].endswith("/-/healthy"):
        if scenario != "empty-blackbox": print("unavailable" if scenario == "malformed-blackbox" else "Healthy")
    elif args[-1].endswith("/metrics"):
        if scenario != "empty-gatus": print("invalid metric evidence" if scenario == "malformed-gatus" else '# HELP go_goroutines Goroutines.\n# TYPE go_goroutines gauge\ngo_goroutines 3')
    sys.exit(0)
raise RuntimeError("Unexpected fake command: " + name)
'''


class ComposeFixture:
    def __init__(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.bin = self.root / "bin"
        self.bin.mkdir()
        self.log = self.root / "commands.jsonl"
        self.archive = self.root / "candidate.tar"
        self.runtime = self.root / "runtime"
        self.runtime.mkdir()
        self.environment = self.runtime / ".env"
        for path in (
            ".dockerignore", "package.json", "package-lock.json", "index.html", "vite.config.ts",
            "tsconfig.json", "tsconfig.app.json", "tsconfig.node.json", "tsconfig.server.json",
            "web/src/main.tsx", "shared/inventory.ts", "server/src/main.ts", "catalog/services.json",
            "deploy/portal/Dockerfile", "deploy/portal/default.conf", "deploy/inventory-api/Dockerfile",
            "deploy/kubernetes/inventory-reader-rbac.yaml", "deployment/scripts/rotate-kubernetes-inventory-token.sh",
            "deployment/scripts/install-kubernetes-token-rotation.sh", "deployment/systemd/fixture.service",
            "deployment/ENVIRONMENTS.md", "deployment/PORTAL_ROLLBACK.md", "deploy/compose/lab-observability/compose.yaml",
            "deploy/compose/lab-observability/.env.example", "probes/internal/config.yaml",
        ):
            self.write(path, "generated source\n")
        self.write(str(SCRIPT), (ROOT / SCRIPT).read_text(encoding="utf-8"))
        checker = Path("deployment/scripts/check-lab-evidence.py")
        self.write(str(checker), (ROOT / checker).read_text(encoding="utf-8"))
        self.write("runtime/data/runtime-secrets/kubernetes_inventory_token", "generated token canary")
        self.write("runtime/data/runtime-secrets/cloudflare_access_roles", "generated role canary")
        self.write("runtime/grafana-password", "generated password canary")
        self.environment.write_text("\n".join((
            "MONITORING_BIND_ADDRESS=127.0.0.1", "MONITORING_PUBLIC_HOST=monitor.jefferyhaynes.net",
            "MONITORING_PUBLIC_URL=https://monitor.jefferyhaynes.net", "MONITORING_UID=1000", "MONITORING_GID=1000",
            f"MONITORING_DATA_DIR={self.runtime / 'data'}", f"GRAFANA_ADMIN_PASSWORD_FILE={self.runtime / 'grafana-password'}",
            "CLOUDFLARE_ACCESS_TEAM_DOMAIN=https://synthetic.cloudflareaccess.com", "CLOUDFLARE_ACCESS_AUDIENCE=synthetic-audience-000000",
        )) + "\n", encoding="utf-8")
        for name in ("docker", "curl", "ss", "stat", "df", "ssh", "git", "sleep"):
            target = self.bin / name
            target.write_text(f"#!{sys.executable}\n" + MOCK_COMMAND, encoding="utf-8")
            target.chmod(0o700)

    def __enter__(self) -> ComposeFixture:
        return self

    def __exit__(self, exc_type: type[BaseException] | None, exc: BaseException | None, traceback: TracebackType | None) -> None:
        self.temporary.cleanup()

    def write(self, relative: str, content: str) -> None:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def run(self, action: str, *, remote: bool = False, scenario: str = "healthy", environment_overrides: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
        arguments = ["bash", str(self.root / SCRIPT), action]
        if action == "deploy": arguments += ["--confirm-deploy", "lab-docker"]
        if remote: arguments += ["--host", "fixture.invalid", "--ssh-user", "synthetic"]
        else: arguments += ["--runtime-dir", str(self.runtime), "--env-file", str(self.environment)]
        environment = os.environ.copy()
        environment.update({"PATH": f"{self.bin}:{os.environ['PATH']}", "WM_COMMAND_LOG": str(self.log), "WM_ARCHIVE": str(self.archive), "WM_SCENARIO": scenario, "MONITORING_VERIFY_RETRY_SECONDS": "0"})
        if environment_overrides:
            environment.update(environment_overrides)
        return subprocess.run(arguments, cwd=self.root, env=environment, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=30, check=False)

    def calls(self) -> list[list[str]]:
        return [json.loads(line) for line in self.log.read_text(encoding="utf-8").splitlines()]


class ComposeCoexistenceTests(unittest.TestCase):
    def assert_read_only(self, fixture: ComposeFixture) -> None:
        for call in fixture.calls():
            self.assertNotIn(call[0], ("kubectl", "helm"))
            self.assertFalse(set(call[1:]) & {"up", "pull", "build", "create", "down", "rm", "restart"}, call)
            if call[0] == "ssh":
                for mutation in ("mkdir", "chmod", "cat >", "rm -", "tar -x", "deploy --"):
                    self.assertNotIn(mutation, call[-1], call)
        self.assertFalse((fixture.runtime / "data/incidents").exists())
        self.assertFalse((fixture.runtime / "portal-revision").exists())

    def test_healthy_local_read_only_dispatch(self) -> None:
        for action in ("plan", "preflight", "status", "verify"):
            with self.subTest(action=action), ComposeFixture() as fixture:
                result = fixture.run(action)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assert_read_only(fixture)

    def test_read_only_actions_preserve_existing_sqlite_history_and_runtime_provenance(self) -> None:
        with ComposeFixture() as fixture:
            for path in ("incidents.sqlite", "incidents.sqlite-wal", "auth.sqlite", "auth.sqlite-shm"):
                fixture.write("runtime/data/incidents/" + path, "GENERATED-PERSISTENT-CANARY:" + path)
            fixture.write("runtime/portal-revision", "candidate-" + "a" * 64 + "\n")
            before = {str(path.relative_to(fixture.runtime)): path.read_bytes() for path in fixture.runtime.rglob("*") if path.is_file()}
            for action in ("plan", "preflight", "status", "verify"):
                result = fixture.run(action)
                self.assertEqual(result.returncode, 0, result.stderr)
            after = {str(path.relative_to(fixture.runtime)): path.read_bytes() for path in fixture.runtime.rglob("*") if path.is_file()}
            self.assertEqual(before, after)

    def test_remote_read_only_dispatch_never_synchronizes_or_changes_permissions(self) -> None:
        for action in ("plan", "preflight", "status", "verify"):
            with self.subTest(action=action), ComposeFixture() as fixture:
                result = fixture.run(action, remote=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assert_read_only(fixture)
                self.assertEqual(len(fixture.calls()), 1)
                self.assertFalse(fixture.archive.exists())

    def test_remote_command_failure_is_not_success(self) -> None:
        for action in ("plan", "preflight", "status", "verify"):
            with self.subTest(action=action), ComposeFixture() as fixture:
                result = fixture.run(action, remote=True, scenario="ssh-failed")
                self.assertNotEqual(result.returncode, 0)
                self.assert_read_only(fixture)

    def test_unavailable_malformed_and_failed_evidence_is_rejected_without_mutation(self) -> None:
        cases = (("plan", "config-failed"), ("preflight", "daemon-failed"), ("preflight", "ss-failed"), ("preflight", "malformed-listener"),
                 ("status", "missing-container"), ("status", "malformed-container"), ("status", "ps-failed"),
                 ("verify", "missing-container"), ("verify", "malformed-container"), ("verify", "ps-failed"),
                 ("verify", "inspect-failed"), ("verify", "malformed-running"), ("verify", "malformed-health"),
                 ("verify", "http-failed"), ("verify", "malformed-status"), ("verify", "malformed-readiness"))
        for action, scenario in cases:
            with self.subTest(action=action, scenario=scenario), ComposeFixture() as fixture:
                result = fixture.run(action, scenario=scenario)
                self.assertNotEqual(result.returncode, 0, f"{action}/{scenario}: {result.stdout}")
                self.assert_read_only(fixture)

    def test_portal_listener_and_published_mapping_contracts_fail_closed(self) -> None:
        for scenario in ("public-listener", "listener-public-map", "listener-wrong-port", "listener-malformed-map", "listener-inspect-failed", "listener-stopped"):
            with self.subTest(scenario=scenario), ComposeFixture() as fixture:
                result = fixture.run("preflight", scenario=scenario)
                self.assertNotEqual(result.returncode, 0, result.stdout)
                self.assert_read_only(fixture)
        with ComposeFixture() as fixture:
            result = fixture.run("preflight", scenario="listener-owned-loopback")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assert_read_only(fixture)

    def test_supporting_endpoint_body_contracts_fail_closed(self) -> None:
        for scenario in ("malformed-grafana", "empty-grafana", "failed-grafana-database", "malformed-prometheus", "empty-prometheus", "malformed-blackbox", "empty-blackbox", "malformed-gatus", "empty-gatus"):
            with self.subTest(scenario=scenario), ComposeFixture() as fixture:
                result = fixture.run("verify", scenario=scenario)
                self.assertNotEqual(result.returncode, 0, result.stdout)
                self.assert_read_only(fixture)

    def test_validator_prerequisites_fail_explicitly_without_mutation(self) -> None:
        with ComposeFixture() as fixture:
            fixture.root.joinpath("deployment/scripts/check-lab-evidence.py").unlink()
            for action in ("preflight", "verify"):
                result = fixture.run(action)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("Lab evidence validator source is missing", result.stderr)
                self.assert_read_only(fixture)
        with ComposeFixture() as fixture:
            fixture.write("no-python.bash", 'command() { if [[ "$*" == "-v python3" ]]; then return 1; fi; builtin command "$@"; }\n')
            result = fixture.run("verify", environment_overrides={"BASH_ENV": str(fixture.root / "no-python.bash")})
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Missing required command: python3", result.stderr)
            self.assert_read_only(fixture)

    def test_dirty_and_untracked_bytes_are_packaged_while_generated_secrets_and_data_are_excluded(self) -> None:
        with ComposeFixture() as fixture:
            fixture.write("web/src/main.tsx", "tracked modification canary\n")
            fixture.write("web/src/new.ts", "eligible untracked canary\n")
            excluded = ("server/.env", "server/.env.local", "server/.env.production", "server/secrets/token", "server/runtime/token", "server/runtime-secrets/token",
                        "server/incidents.sqlite", "server/incidents.sqlite-wal", "server/auth.sqlite-shm", "server/notifications.sqlite",
                        "deploy/compose/lab-observability/data/retained", "web/node_modules/private", "server/dist/generated", "web/coverage/generated")
            for path in excluded: fixture.write(path, "GENERATED-EXCLUDED-CANARY:" + path)
            result = fixture.run("deploy", remote=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            digest = hashlib.sha256(fixture.archive.read_bytes()).hexdigest()
            self.assertIn("candidate-" + digest, result.stdout)
            with tarfile.open(fixture.archive) as archive:
                names = archive.getnames()
                for path in excluded: self.assertNotIn(path, names)
                for path, expected in (("web/src/main.tsx", b"tracked modification canary\n"), ("web/src/new.ts", b"eligible untracked canary\n")):
                    member = archive.extractfile(path)
                    self.assertIsNotNone(member)
                    assert member is not None
                    self.assertEqual(member.read(), expected)
                self.assertIn("deploy/compose/lab-observability/.env.example", names)
                self.assertIn("deployment/scripts/check-lab-evidence.py", names)
            self.assertNotIn(b"GENERATED-EXCLUDED-CANARY", fixture.archive.read_bytes())
            self.assertFalse(any(call[0] == "git" for call in fixture.calls()))
            self.assertEqual(fixture.runtime.joinpath("data/runtime-secrets/kubernetes_inventory_token").read_text(), "generated token canary")


if __name__ == "__main__":
    unittest.main()
