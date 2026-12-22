# Webhook Listener

Starts the deployment script for the repository matched by a webhook path.

## Setup

```bash
pip install -r requirements.txt
copy .env.example .env
```

Set the secrets and deployment script paths in `.env`.

Deployment script paths must be absolute paths on the machine running the
listener. For example:

```dotenv
# Windows
NEW_REPO_DEPLOY_PATH=C:/deploy/rms/deploy.py

# Linux
NEW_REPO_DEPLOY_PATH=/opt/deploy/rms/deploy.py
```

The path must point to a Python script that the listener can access.

## Run

```bash
python listener.py
```

The listener runs on port `18765`.

## Ubuntu systemd service

From `/home/admin/webhook-listener`, install and start the service:

```bash
sudo bash install-service.sh
```

Start or restart it manually:

```bash
sudo systemctl start webhook-deployment-listener.service
sudo systemctl restart webhook-deployment-listener.service
```

Uninstall the service:

```bash
sudo bash uninstall-service.sh
```

## Logs

The listener writes plain-text logs to the console and to a daily file in
`logs/YYYY-MM-DD.log`, using the machine's local date. It keeps the current
day and the previous 29 days, removing older files when a new day starts.

Logs include listener events and HTTP response statuses. Webhook secrets and
request bodies are not logged. Deployment script output remains suppressed.

## Webhooks

Send a `POST` request with the `X-Webhook-Secret` header to:

- `/rms`
- `/queueing-system`
- `/ctu-pm`
- `/ctu-clearance`

The header must match the secret configured for that route.

## GitHub Actions deployment template

Add `WEBHOOK_URL` (for example, `https://deploy.example.com`) and
`WEBHOOK_SECRET` as repository actions secrets. The secret must match the
configured secret for the selected route. Use this as a template for
`.github/workflows/deploy.yml`; it assumes a separate workflow named `CI`
runs on `main`.

```yaml
name: Deploy

on:
  workflow_run:
    workflows:
      - CI
    types:
      - completed
    branches:
      - main

jobs:
  deploy:
    if: ${{ github.event.workflow_run.conclusion == 'success' }}
    runs-on: ubuntu-latest
    steps:
      - name: Trigger deployment
        env:
          WEBHOOK_URL: ${{ secrets.WEBHOOK_URL }}
          WEBHOOK_SECRET: ${{ secrets.WEBHOOK_SECRET }}
        run: |
          curl --fail-with-body --show-error \
            --request POST \
            --header "X-Webhook-Secret: $WEBHOOK_SECRET" \
            "$WEBHOOK_URL/rms"
```

Change `/rms` to the route you want to trigger.

The listener returns HTTP `202` when it accepts the request; it does not wait
for the deployment script to finish or confirm that deployment succeeded.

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
