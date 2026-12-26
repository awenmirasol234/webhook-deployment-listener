import io
import sys
import types
import unittest
import importlib
from pathlib import Path
from email.message import Message
from unittest.mock import Mock, patch


config_module = types.ModuleType("src.config")
config_module.REQUEST_TIMEOUT = 10
config_module.WEBHOOKS = {}
sys.modules["src.config"] = config_module
webhook = importlib.import_module("src.webhook")


class WebhookTests(unittest.TestCase):
    def make_handler(self, path, secret=None):
        handler = webhook.WebhookHandler.__new__(webhook.WebhookHandler)
        handler.path = path
        handler.headers = Message()

        if secret is not None:
            handler.headers["X-Webhook-Secret"] = secret

        handler.respond = Mock()
        handler.respond_json = Mock()
        return handler

    def test_health_request_returns_ok(self):
        handler = self.make_handler("/health")

        handler.do_GET()

        handler.respond_json.assert_called_once_with(
            200,
            {"status": "ok"},
        )

    def test_root_request_returns_service_status(self):
        handler = self.make_handler("/")

        handler.do_GET()

        handler.respond_json.assert_called_once_with(
            200,
            {
                "service": "Webhook Deployment Listener",
                "status": "ok",
                "health": "/health",
            },
        )

    def test_health_request_ignores_query_string(self):
        handler = self.make_handler("/health?check=ready")

        handler.do_GET()

        handler.respond_json.assert_called_once_with(
            200,
            {"status": "ok"},
        )

    def test_deployment_route_get_returns_not_found(self):
        handler = self.make_handler("/rms", "secret")

        with patch.dict(
            webhook.WEBHOOKS,
            {"/rms": {"secret": "secret", "script": "/deploy.py"}},
            clear=True,
        ):
            handler.do_GET()

        handler.respond.assert_called_once_with(404, "Not found")

    def test_authorization_requires_exact_secret(self):
        self.assertTrue(webhook.is_authorized("secret", "secret"))
        self.assertFalse(webhook.is_authorized("wrong", "secret"))

    def test_authorization_rejects_non_ascii_secret(self):
        self.assertFalse(webhook.is_authorized("héllo", "secret"))

    def test_route_from_request_target_removes_query_string(self):
        self.assertEqual(
            webhook.route_from_request_target("/rms?ref=main"),
            "/rms",
        )

    def test_unknown_route_returns_not_found(self):
        handler = self.make_handler("/unknown", "secret")

        with patch.dict(webhook.WEBHOOKS, {}, clear=True):
            handler.do_POST()

        handler.respond.assert_called_once_with(404, "Not found")

    def test_invalid_secret_returns_unauthorized(self):
        handler = self.make_handler("/rms", "wrong")

        with patch.dict(
            webhook.WEBHOOKS,
            {"/rms": {"secret": "correct", "script": "/deploy.py"}},
            clear=True,
        ):
            handler.do_POST()

        handler.respond.assert_called_once_with(401, "Unauthorized")

    def test_missing_secret_returns_unauthorized(self):
        handler = self.make_handler("/rms")

        with patch.dict(
            webhook.WEBHOOKS,
            {"/rms": {"secret": "correct", "script": "/deploy.py"}},
            clear=True,
        ):
            handler.do_POST()

        handler.respond.assert_called_once_with(401, "Unauthorized")

    @patch.object(Path, "is_file", return_value=False)
    def test_missing_deployment_script_returns_server_error(self, is_file):
        handler = self.make_handler("/rms", "secret")

        with patch.dict(
            webhook.WEBHOOKS,
            {"/rms": {"secret": "secret", "script": "/deploy.py"}},
            clear=True,
        ):
            handler.do_POST()

        is_file.assert_called_once_with()
        handler.respond.assert_called_once_with(500, "Deployment script not found")

    @patch.object(Path, "is_file", return_value=True)
    def test_running_deployment_returns_conflict(self, is_file):
        handler = self.make_handler("/rms?ref=main", "secret")

        with patch.dict(
            webhook.WEBHOOKS,
            {"/rms": {"secret": "secret", "script": "/deploy.py"}},
            clear=True,
        ), patch.object(webhook.DEPLOYMENTS, "launch", return_value=False) as launch:
            handler.do_POST()

        launch.assert_called_once_with("/rms", Path("/deploy.py").resolve())
        handler.respond.assert_called_once_with(409, "Deployment already running")

    @patch.object(Path, "is_file", return_value=True)
    def test_valid_webhook_returns_accepted(self, is_file):
        handler = self.make_handler("/rms", "secret")

        with patch.dict(
            webhook.WEBHOOKS,
            {"/rms": {"secret": "secret", "script": "/deploy.py"}},
            clear=True,
        ), patch.object(webhook.DEPLOYMENTS, "launch", return_value=True) as launch:
            handler.do_POST()

        launch.assert_called_once_with("/rms", Path("/deploy.py").resolve())
        handler.respond.assert_called_once_with(202, "Deployment accepted")

    @patch.object(Path, "is_file", return_value=True)
    def test_launch_failure_returns_server_error(self, is_file):
        handler = self.make_handler("/rms", "secret")

        with patch.dict(
            webhook.WEBHOOKS,
            {"/rms": {"secret": "secret", "script": "/deploy.py"}},
            clear=True,
        ), patch.object(
            webhook.DEPLOYMENTS,
            "launch",
            side_effect=OSError("process error"),
        ):
            handler.do_POST()

        handler.respond.assert_called_once_with(
            500,
            "Deployment could not be started",
        )

    def test_respond_writes_json_response(self):
        handler = webhook.WebhookHandler.__new__(webhook.WebhookHandler)
        handler.send_response = Mock()
        handler.send_header = Mock()
        handler.end_headers = Mock()
        handler.wfile = io.BytesIO()

        handler.respond(202, "Deployment accepted")

        self.assertEqual(
            handler.wfile.getvalue(),
            b'{"message": "Deployment accepted"}',
        )
        handler.send_response.assert_called_once_with(202)
        handler.end_headers.assert_called_once_with()

    def test_respond_json_writes_json_response(self):
        handler = webhook.WebhookHandler.__new__(webhook.WebhookHandler)
        handler.send_response = Mock()
        handler.send_header = Mock()
        handler.end_headers = Mock()
        handler.wfile = io.BytesIO()

        handler.respond_json(200, {"status": "ok"})

        self.assertEqual(
            handler.wfile.getvalue(),
            b'{"status": "ok"}',
        )
        handler.send_response.assert_called_once_with(200)
        handler.send_header.assert_any_call("Content-Type", "application/json")
        handler.send_header.assert_any_call(
            "Content-Length",
            str(len(b'{"status": "ok"}')),
        )
        handler.end_headers.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
