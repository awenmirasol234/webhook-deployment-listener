import sys
import hmac
import json
import logging
import subprocess
from pathlib import Path
from src.config import WEBHOOKS
from src.logging_config import LOGGER_NAME
from http.server import BaseHTTPRequestHandler

LOGGER = logging.getLogger(LOGGER_NAME)

def is_authorized(received_secret, expected_secret):
    return hmac.compare_digest(received_secret, expected_secret)

def execute_deployment(deploy_script):
    subprocess.Popen(
        [sys.executable, str(deploy_script)],
        cwd=deploy_script.parent,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )

class WebhookHandler(BaseHTTPRequestHandler):

    def do_POST(self):
        strategy = WEBHOOKS.get(self.path)

        if strategy is None:
            LOGGER.warning("Webhook route not found: %r", self._log_path())
            self.respond(404, "Not found")
            return

        received_secret = self.headers.get("X-Webhook-Secret", "")

        if not is_authorized(received_secret, strategy["secret"]):
            LOGGER.warning("Unauthorized webhook request: %r", self._log_path())
            self.respond(401, "Unauthorized")
            return

        deploy_script = Path(strategy["script"])

        if not deploy_script.is_file():
            LOGGER.error(
                "Deployment script not found for %r: %s",
                self._log_path(),
                deploy_script,
            )
            self.respond(500, "Deployment script not found")
            return

        try:
            execute_deployment(deploy_script)
        except OSError:
            LOGGER.exception("Deployment launch failed for %r", self._log_path())
            self.respond(500, "Deployment could not be started")
            return

        LOGGER.info("Deployment launched for %r", self._log_path())
        self.respond(202, "Deployment accepted")

    def log_message(self, format_string, *args):
        return

    def log_request(self, code="-", size="-"):
        LOGGER.info(
            "HTTP response status=%s size=%s path=%r",
            code,
            size,
            self._log_path(),
        )

    def _log_path(self):
        return self.path.split("?", 1)[0]

    def respond(self, status, message):
        body = json.dumps({"message": message}).encode()

        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
