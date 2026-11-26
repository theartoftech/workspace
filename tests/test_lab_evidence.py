from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path


CHECKER = Path(__file__).resolve().parents[1] / "deployment/scripts/check-lab-evidence.py"


def check(contract: str, evidence: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(CHECKER), contract], input=evidence, capture_output=True,
                          text=True, check=False, timeout=5)


class LabEvidenceContractTests(unittest.TestCase):
    def test_exact_private_port_binding_and_no_other_published_port(self) -> None:
        expected = {"8080/tcp": [{"HostIp": "127.0.0.1", "HostPort": "3100"}]}
        self.assertEqual(check("portal-binding", json.dumps(expected)).returncode, 0)
        self.assertEqual(check("portal-binding", json.dumps({**expected, "80/tcp": None})).returncode, 0)
        for evidence in ("", "[]", "null", "{}", '{"8080/tcp":null}',
                         '{"8080/tcp":[{"HostIp":"0.0.0.0","HostPort":"3100"}],"8080/tcp":[{"HostIp":"127.0.0.1","HostPort":"3100"}]}',
                         json.dumps({**expected, "80/tcp": False}), json.dumps({**expected, "80/tcp": 0}),
                         json.dumps({**expected, "8081/tcp": [{"HostIp": "127.0.0.1", "HostPort": "3101"}]}),
                         '{"8080/tcp":[{"HostIp":"0.0.0.0","HostPort":"3100"}]}',
                         '{"8080/tcp":[{"HostIp":"127.0.0.1","HostPort":"3100"},{"HostIp":"::","HostPort":"3100"}]}'):
            with self.subTest(evidence=evidence):
                self.assertNotEqual(check("portal-binding", evidence).returncode, 0)

    def test_every_listener_row_requires_exact_loopback_and_valid_socket_shape(self) -> None:
        good = "LISTEN 0 128 127.0.0.1:3100 0.0.0.0:*"
        self.assertEqual(check("listener", good).returncode, 0)
        for evidence in ("", "unexpected", good + "\nLISTEN 0 128 [::]:3100 [::]:*", good.replace("128", "unknown"),
                         good.replace("127.0.0.1", "127.0.0.2"), good.replace("0.0.0.0:*", "malformed-peer")):
            with self.subTest(evidence=evidence):
                self.assertNotEqual(check("listener", evidence).returncode, 0)

    def test_fixed_supporting_readiness_responses_match_pinned_versions(self) -> None:
        for contract, good in (("prometheus", "Prometheus Server is Ready.\n"), ("blackbox", "Healthy")):
            self.assertEqual(check(contract, good).returncode, 0)
            for bad in ("", "healthy", "<html>unavailable</html>", "unavailable", good + "extra"):
                with self.subTest(contract=contract, bad=bad):
                    self.assertNotEqual(check(contract, bad).returncode, 0)

    def test_grafana_requires_valid_available_database_evidence(self) -> None:
        self.assertEqual(check("grafana", '{"database":"ok","version":"13.1.0"}').returncode, 0)
        for evidence in ("", "not JSON", "null", "[]", "{}", '{"database":"failed","database":"ok"}', '{"database":"ok","unexpected":NaN}', '{"database":"failed"}', '{"database":"ok","apiserver":"not ready"}', '{"database":"ok","apiserver":"ok"}'):
            with self.subTest(evidence=evidence):
                self.assertNotEqual(check("grafana", evidence).returncode, 0)

    def test_gatus_requires_valid_nonempty_prometheus_samples(self) -> None:
        valid = '# HELP go_goroutines Goroutines.\n# TYPE go_goroutines gauge\ngo_goroutines 3\ngatus_results{group="synthetic",endpoint="escaped\\\"value"} 1\nlatency_bucket{le="+Inf"} +Inf 172000\n'
        self.assertEqual(check("gatus", valid).returncode, 0)
        for evidence in ("", "# HELP only Comments\n", "unavailable evidence", 'gatus_result{endpoint="unterminated} 1',
                         'gatus_result{endpoint="a",endpoint="b"} 1', "go_goroutines unknown", "go_goroutines 1 trailing"):
            with self.subTest(evidence=evidence):
                self.assertNotEqual(check("gatus", evidence).returncode, 0)

    def test_invalid_response_contents_are_never_echoed(self) -> None:
        canary = "GENERATED-CREDENTIAL-CANARY"
        for contract in ("portal-binding", "listener", "grafana", "prometheus", "blackbox", "gatus"):
            with self.subTest(contract=contract):
                result = check(contract, canary)
                self.assertNotEqual(result.returncode, 0)
                self.assertNotIn(canary, result.stdout + result.stderr)
                self.assertEqual(result.stdout, "")


if __name__ == "__main__":
    unittest.main()
