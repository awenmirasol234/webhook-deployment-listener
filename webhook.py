import hmac
import json
from pathlib import Path
from config import WEBHOOKS
from deployment import execute_deployment
from http.server import BaseHTTPRequestHandler

def is_authorized(received_secret, expected_secret):
    return hmac.compare_digest(received_secret, expected_secret)

class WebhookHandler(BaseHTTPRequestHandler):

    def do_POST(self):
        strategy = WEBHOOKS.get(self.path)

        if strategy is None:
            self.respond(404, "Not found")
            return

        received_secret = self.headers.get("X-Webhook-Secret", "")

        if not is_authorized(received_secret, strategy["secret"]):
            self.respond(401, "Unauthorized")
            return

        deploy_script = Path(strategy["script"])

        if not deploy_script.is_file():
            self.respond(500, "Deployment script not found")
            return

        execute_deployment(deploy_script)

        self.respond(202, "Deployment accepted")

    def respond(self, status, message):
        body = json.dumps({"message": message}).encode()

        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)