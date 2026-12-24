import hmac
import json
import logging
from pathlib import Path
from src.deployment import DEPLOYMENTS
from src.logging_config import LOGGER_NAME
from src.config import REQUEST_TIMEOUT, WEBHOOKS
from http.server import BaseHTTPRequestHandler

LOGGER = logging.getLogger(LOGGER_NAME)

def is_authorized(received_secret, expected_secret):
    return hmac.compare_digest(received_secret, expected_secret)

def route_from_request_target(request_target):
    return request_target.split("?", 1)[0]

class WebhookHandler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(REQUEST_TIMEOUT)

    def do_GET(self):
        route = route_from_request_target(self.path)

        if route == "/health":
            self.respond_json(200, {"status": "ok"})
            return

        strategy = WEBHOOKS.get(route)

        if strategy is None:
            self.respond(404, "Not found")
            return

        received_secret = self.headers.get("X-Webhook-Secret", "")

        if not is_authorized(received_secret, strategy["secret"]):
            self.respond(401, "Unauthorized")
            return

        self.respond_json(200, {"status": DEPLOYMENTS.status(route)})

    def do_POST(self):
        route = route_from_request_target(self.path)
        strategy = WEBHOOKS.get(route)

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
            launched = DEPLOYMENTS.launch(route, deploy_script)
        except OSError:
            LOGGER.exception("Deployment launch failed for %r", self._log_path())
            self.respond(500, "Deployment could not be started")
            return

        if not launched:
            LOGGER.warning("Deployment already running for %r", self._log_path())
            self.respond(409, "Deployment already running")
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
        return route_from_request_target(self.path)

    def respond(self, status, message):
        self.respond_json(status, {"message": message})

    def respond_json(self, status, payload):
        body = json.dumps(payload).encode()

        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
