# Webhook Listener

Starts the deployment script for the repository matched by a webhook path.

## Setup

```bash
pip install -r requirements.txt
copy .env.example .env
```

Set the secrets and deployment script paths in `.env`.

## Run

```bash
python listener.py
```

The listener runs on port `18765`.

## Webhooks

Send a `POST` request with the `X-Webhook-Secret` header to:

- `/rms`
- `/queueing-system`
- `/ctu-pm`
- `/ctu-clearance`

The header must match the secret configured for that route.

## Add a webhook

1. Add the route and environment variables to `config.py`:

```python
"/new-repo": {
    "secret": os.environ["NEW_REPO_WEBHOOK_SECRET"],
    "script": os.environ["NEW_REPO_DEPLOY_PATH"],
},
```

2. Add those variables to `.env` and `.env.example`.
3. Restart the listener.
