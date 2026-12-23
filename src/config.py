from pathlib import Path
from src.webhook_config import load_webhooks

PORT = 18765
HOST = "127.0.0.1"
REQUEST_TIMEOUT = 10
PROJECT_DIRECTORY = Path(__file__).resolve().parent.parent
WEBHOOKS_FILE = PROJECT_DIRECTORY / "webhooks.json"

if not WEBHOOKS_FILE.is_file():
    raise FileNotFoundError(
        f"Webhook configuration not found: {WEBHOOKS_FILE}. "
        "Copy webhooks.example.json to webhooks.json and configure it."
    )

WEBHOOKS = load_webhooks(WEBHOOKS_FILE)
