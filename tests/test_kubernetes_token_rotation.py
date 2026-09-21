from __future__ import annotations

import os
import stat
import subprocess
import tempfile
import time
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ROTATE_SCRIPT = ROOT / "deployment/scripts/rotate-kubernetes-inventory-token.sh"
INSTALL_SCRIPT = ROOT / "deployment/scripts/install-kubernetes-token-rotation.sh"
SERVICE_UNIT = ROOT / "deployment/systemd/workspace-monitor-kubernetes-token-rotation.service"
TIMER_UNIT = ROOT / "deployment/systemd/workspace-monitor-kubernetes-token-rotation.timer"


def write_executable(path: Path, body: str) -> None:
    path.write_text(body, encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IXUSR)


def run_script(
    script: Path,
    *arguments: str,
    environment: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    process_environment = os.environ.copy()
    if environment:
        process_environment.update(environment)
    return subprocess.run(
        ["bash", str(script), *arguments],
        cwd=ROOT,
        env=process_environment,
        check=False,
        capture_output=True,
        stdin=subprocess.DEVNULL,
        text=True,
        timeout=30,
    )


class RotationHarness:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.bin = root / "bin"
        self.bin.mkdir()
        self.runtime = root / "runtime"
        self.secret_dir = self.runtime / "data" / "runtime-secrets"
        self.secret_dir.mkdir(parents=True)
        self.token = self.secret_dir / "kubernetes_inventory_token"
        self.token.write_text("old-token\n", encoding="utf-8")
        self.token.chmod(0o400)
        self.release = root / "release"
        self.stack = self.release / "deploy" / "compose" / "lab-observability"
        self.stack.mkdir(parents=True)
        (self.stack / "compose.yaml").write_text("services: {}\n", encoding="utf-8")
        (self.runtime / ".env").write_text("MONITORING_DATA_DIR=/test\n", encoding="utf-8")
        (self.runtime / "portal-revision").write_text(
            "candidate-" + ("a" * 64) + "\n",
            encoding="utf-8",
        )
        self.log = root / "commands.log"
        self.curl_input = root / "curl-input.log"
        self._write_mocks()

    def _write_mocks(self) -> None:
        write_executable(
            self.bin / "k3s",
            """#!/usr/bin/env bash
set -euo pipefail
printf 'k3s %s\n' "$*" >> "$WM_TEST_COMMAND_LOG"
if [[ " $* " == *" create token workspace-monitor-inventory "* ]]; then
    printf '%s\n' "${WM_TEST_NEW_TOKEN:-new-token}"
    exit 0
fi
if [[ " $* " == *" auth can-i "* ]]; then
    if [[ " $* " == *" create "* || " $* " == *" update "* || " $* " == *" patch "* || " $* " == *" delete "* || " $* " == *" pods/exec "* || " $* " == *" pods/attach "* || " $* " == *" secrets "* ]]; then
        result="${WM_TEST_DENIED_RESULT:-no}"
        printf '%s\n' "$result"
        [[ "$result" == "yes" ]]
        exit
    else
        printf '%s\n' "${WM_TEST_ALLOWED_RESULT:-yes}"
    fi
    exit 0
fi
exit 1
""",
        )
        write_executable(
            self.bin / "curl",
            """#!/usr/bin/env bash
set -euo pipefail
printf 'curl %s\n' "$*" >> "$WM_TEST_COMMAND_LOG"
if [[ " $* " == *" --config - "* ]]; then
    input="$(cat)"
    printf '%s\n' "$input" >> "$WM_TEST_CURL_INPUT"
    [[ "${WM_TEST_TOKEN_VALIDATION_FAIL:-0}" != 1 ]]
    exit
fi
[[ "${WM_TEST_HEALTH_FAIL:-0}" != 1 ]]
""",
        )
        write_executable(
            self.bin / "docker-compose",
            """#!/usr/bin/env bash
set -euo pipefail
printf 'docker-compose %s\n' "$*" >> "$WM_TEST_COMMAND_LOG"
[[ "${WM_TEST_COMPOSE_FAIL:-0}" != 1 ]]
""",
        )
        write_executable(
            self.bin / "docker",
            """#!/usr/bin/env bash
set -euo pipefail
printf 'docker %s\n' "$*" >> "$WM_TEST_COMMAND_LOG"
if [[ "${1:-}" == inspect && "$*" == *"State.Health"* ]]; then
    printf '%s\n' "${WM_TEST_CONTAINER_HEALTH:-healthy}"
elif [[ "${1:-}" == exec ]]; then
    printf 'kubernetes_http_status=200\n'
fi
""",
        )

    def environment(self) -> dict[str, str]:
        return {
            "PATH": f"{self.bin}:{os.environ['PATH']}",
            "WM_ROTATION_TEST_MODE": "1",
            "WM_TOKEN_FILE": str(self.token),
            "WM_RUNTIME_DIR": str(self.runtime),
            "WM_RELEASE_DIR": str(self.release),
            "WM_K3S_BIN": str(self.bin / "k3s"),
            "WM_CURL_BIN": str(self.bin / "curl"),
            "WM_COMPOSE_BIN": str(self.bin / "docker-compose"),
            "WM_DOCKER_BIN": str(self.bin / "docker"),
            "WM_EXPECTED_UID": str(os.getuid()),
            "WM_EXPECTED_GID": str(os.getgid()),
            "WM_TEST_COMMAND_LOG": str(self.log),
            "WM_TEST_CURL_INPUT": str(self.curl_input),
            "WM_HEALTH_RETRY_SECONDS": "0",
        }

    def make_due(self) -> None:
        due_time = time.time() - (6 * 24 * 60 * 60)
        os.utime(self.token, (due_time, due_time))


class KubernetesInventoryTokenRotationTests(unittest.TestCase):
    def test_help_documents_plan_verify_and_rotate(self) -> None:
        result = run_script(ROTATE_SCRIPT, "help")

        self.assertEqual(result.returncode, 0, result.stderr)
        for command in ("plan", "verify", "rotate"):
            self.assertIn(command, result.stdout)

    def test_rotation_before_day_five_is_a_non_mutating_noop(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            harness = RotationHarness(Path(temporary_directory))

            result = run_script(ROTATE_SCRIPT, "rotate", environment=harness.environment())

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("not due", result.stdout.lower())
            self.assertEqual(harness.token.read_text(encoding="utf-8"), "old-token\n")
            commands = harness.log.read_text(encoding="utf-8") if harness.log.exists() else ""
            self.assertNotIn("create token", commands)
            self.assertNotIn("docker-compose", commands)

    def test_due_rotation_validates_rbac_replaces_token_and_recreates_only_inventory_api(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            harness = RotationHarness(Path(temporary_directory))
            harness.make_due()

            result = run_script(ROTATE_SCRIPT, "rotate", environment=harness.environment())

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(harness.token.read_text(encoding="utf-8"), "new-token\n")
            self.assertEqual(stat.S_IMODE(harness.token.stat().st_mode), 0o400)
            self.assertFalse(Path(f"{harness.token}.next").exists())
            self.assertFalse(Path(f"{harness.token}.previous").exists())
            commands = harness.log.read_text(encoding="utf-8")
            for operation in ("list deployments", "list statefulsets", "get pods/log", "list nodes"):
                self.assertIn(operation, commands)
            for operation in ("create deployments", "patch deployments", "delete deployments", "create pods/exec", "create pods/attach", "list secrets"):
                self.assertIn(operation, commands)
            self.assertIn("--force-recreate inventory-api", commands)
            self.assertIn("list deployments -n cpq-test-services", commands)
            self.assertIn("list statefulsets -n cpq-test-services", commands)
            self.assertIn("get pods/log -n cpq-test-services", commands)
            self.assertIn("list secrets -n cpq-test-services", commands)
            self.assertNotIn(" portal", commands)
            self.assertIn("Bearer new-token", harness.curl_input.read_text(encoding="utf-8"))
            self.assertNotIn("new-token", commands)

    def test_permission_expansion_fails_before_minting_or_restarting(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            harness = RotationHarness(Path(temporary_directory))
            harness.make_due()
            environment = harness.environment() | {"WM_TEST_DENIED_RESULT": "yes"}

            result = run_script(ROTATE_SCRIPT, "rotate", environment=environment)

            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(harness.token.read_text(encoding="utf-8"), "old-token\n")
            commands = harness.log.read_text(encoding="utf-8")
            self.assertNotIn("create token", commands)
            self.assertNotIn("docker-compose", commands)

    def test_invalid_new_token_preserves_current_token_and_does_not_restart(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            harness = RotationHarness(Path(temporary_directory))
            harness.make_due()
            environment = harness.environment() | {"WM_TEST_TOKEN_VALIDATION_FAIL": "1"}

            result = run_script(ROTATE_SCRIPT, "rotate", environment=environment)

            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(harness.token.read_text(encoding="utf-8"), "old-token\n")
            commands = harness.log.read_text(encoding="utf-8")
            self.assertIn("create token", commands)
            self.assertNotIn("docker-compose", commands)
            self.assertFalse(Path(f"{harness.token}.next").exists())

    def test_restart_failure_restores_previous_token(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            harness = RotationHarness(Path(temporary_directory))
            harness.make_due()
            environment = harness.environment() | {"WM_TEST_COMPOSE_FAIL": "1"}

            result = run_script(ROTATE_SCRIPT, "rotate", environment=environment)

            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(harness.token.read_text(encoding="utf-8"), "old-token\n")
            self.assertFalse(Path(f"{harness.token}.next").exists())
            self.assertFalse(Path(f"{harness.token}.previous").exists())

    def test_source_never_places_token_in_command_arguments(self) -> None:
        source = ROTATE_SCRIPT.read_text(encoding="utf-8")

        self.assertNotIn("--token", source)
        self.assertNotIn("set -x", source)
        self.assertIn("--config -", source)
        self.assertIn("/snap/docker/current/usr/libexec/docker/cli-plugins/docker-compose", source)
        self.assertNotIn("/snap/bin/docker-compose", source)
        self.assertIn("process.env.NODE_EXTRA_CA_CERTS", source)
        self.assertIn("process.env.KUBERNETES_API_URL", source)
        self.assertNotIn('readFileSync("/run/secrets/kubernetes_ca"', source)


class KubernetesInventoryTokenRotationUnitTests(unittest.TestCase):
    def test_systemd_service_and_daily_persistent_timer_are_hardened(self) -> None:
        service = SERVICE_UNIT.read_text(encoding="utf-8")
        timer = TIMER_UNIT.read_text(encoding="utf-8")

        self.assertIn("Type=oneshot", service)
        self.assertIn("User=root", service)
        self.assertIn("UMask=0077", service)
        self.assertIn("NoNewPrivileges=true", service)
        self.assertIn("ProtectSystem=strict", service)
        self.assertIn("PrivateTmp=true", service)
        self.assertIn("OnCalendar=", timer)
        self.assertIn("Persistent=true", timer)
        self.assertIn("RandomizedDelaySec=", timer)

    def test_installer_requires_exact_confirmation_and_never_embeds_secrets(self) -> None:
        result = run_script(INSTALL_SCRIPT, "install")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--confirm-install lab-docker", result.stderr)
        source = INSTALL_SCRIPT.read_text(encoding="utf-8")
        self.assertNotIn("kubernetes_inventory_token=", source)
        self.assertNotIn("create token", source)


if __name__ == "__main__":
    unittest.main()
