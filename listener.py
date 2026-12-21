import hmac
import json
import os
import subprocess
import sys
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from zoneinfo import ZoneInfo
from dotenv import load_dotenv

ENV_FILE = Path(__file__).resolve().with_name(".env")
load_dotenv(ENV_FILE)

PORT = 18765
WEBHOOK_PATH = "/rms"
SECRET = os.environ["WEBHOOK_SECRET"]
DEPLOY_SCRIPT = Path(__file__).resolve().with_name("deploy.py")
LOG_DIR = DEPLOY_SCRIPT.parent / "logs"
PHILIPPINES_TIMEZONE = ZoneInfo("Asia/Manila")

class WebhookHandler(BaseHTTPRequestHandler):

    def do_POST(self):
        if self.path != WEBHOOK_PATH:
            self.respond(404, "Not found")
            return

        received_secret = self.headers.get("X-Webhook-Secret", "")

        if not hmac.compare_digest(received_secret, SECRET):
            self.respond(401, "Unauthorized")
            return

        if not DEPLOY_SCRIPT.is_file():
            self.respond(500, "Deployment script not found")
            return

        LOG_DIR.mkdir(exist_ok=True)
        log_date = datetime.now(PHILIPPINES_TIMEZONE).strftime("%Y-%m-%d")
        log_file = LOG_DIR / f"{log_date}.log"

        with log_file.open("a") as log:
            subprocess.Popen(
                [sys.executable, str(DEPLOY_SCRIPT)],
                cwd=DEPLOY_SCRIPT.parent,
                stdout=log,
                stderr=subprocess.STDOUT,
                start_new_session=True
            )

        self.respond(202, "Deployment accepted")

    def respond(self, status, message):
        body = json.dumps({"message": message}).encode()

        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

server = HTTPServer(("0.0.0.0", PORT), WebhookHandler)
print(f"Webhook listener running on port {PORT}", flush=True)
server.serve_forever()
