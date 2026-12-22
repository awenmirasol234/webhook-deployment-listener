import json
from pathlib import Path

def load_webhooks(config_path):
    config_path = Path(config_path)

    with config_path.open("r", encoding="utf-8") as config_file:
        definitions = json.load(config_file)

    if not isinstance(definitions, dict):
        raise ValueError("Webhook configuration must be a JSON object")

    webhooks = {}

    for route, definition in definitions.items():
        if not route.startswith("/"):
            raise ValueError(f"Webhook route must start with '/': {route!r}")

        if not isinstance(definition, dict):
            raise ValueError(f"Webhook definition must be an object: {route!r}")

        secret = definition["secret"]
        script = definition["script"]

        if not isinstance(secret, str) or not secret:
            raise ValueError(f"Webhook secret must be a non-empty string: {route!r}")

        if not isinstance(script, str) or not script:
            raise ValueError(
                f"Deployment script path must be a non-empty string: {route!r}"
            )

        webhooks[route] = {
            "secret": secret,
            "script": script,
        }

    return webhooks
