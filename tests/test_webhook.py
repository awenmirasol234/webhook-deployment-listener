import sys
import types
import unittest
import importlib
from pathlib import Path
from unittest.mock import Mock, patch

config_module = types.ModuleType("src.config")
config_module.REQUEST_TIMEOUT = 10
config_module.WEBHOOKS = {}
sys.modules["src.config"] = config_module
webhook = importlib.import_module("src.webhook")

class WebhookTests(unittest.TestCase):
    def test_authorization_requires_exact_secret(self):
        self.assertTrue(webhook.is_authorized("secret", "secret"))
        self.assertFalse(webhook.is_authorized("wrong", "secret"))

    def test_route_from_request_target_removes_query_string(self):
        self.assertEqual(
            webhook.route_from_request_target("/rms?ref=main"),
            "/rms",
        )

    @patch("src.webhook.subprocess.Popen")
    def test_registry_rejects_duplicate_running_deployment(self, popen):
        process = Mock()
        process.poll.return_value = None
        popen.return_value = process
        registry = webhook.DeploymentRegistry()

        self.assertTrue(registry.launch("/rms", Path("/deploy.py")))
        self.assertFalse(registry.launch("/rms", Path("/deploy.py")))

        popen.assert_called_once()

    @patch("src.webhook.subprocess.Popen")
    def test_registry_allows_deployment_after_previous_process_finishes(self, popen):
        first_process = Mock()
        first_process.poll.return_value = 0
        second_process = Mock()
        second_process.poll.return_value = None
        popen.side_effect = [first_process, second_process]
        registry = webhook.DeploymentRegistry()

        self.assertTrue(registry.launch("/rms", Path("/deploy.py")))
        self.assertTrue(registry.launch("/rms", Path("/deploy.py")))

        self.assertEqual(popen.call_count, 2)

if __name__ == "__main__":
    unittest.main()
