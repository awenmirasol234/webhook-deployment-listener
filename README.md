# Webhook Listener

Starts the deployment script for the repository matched by a webhook path.

## Setup

```bash
copy webhooks.example.json webhooks.json
```

Edit `webhooks.json` with the webhook secrets and deployment script paths. This
file is local-only and is intentionally ignored by Git.

Deployment script paths must be absolute paths on the machine running the
listener. For example:

```json
{
  "/new-repo": {
    "secret": "replace-with-new-repo-webhook-secret",
    "script": "C:/deploy/rms/deploy.py"
  }
}
```

On Linux, use an absolute Linux path instead:

```json
{
  "/new-repo": {
    "secret": "replace-with-new-repo-webhook-secret",
    "script": "/opt/deploy/rms/deploy.py"
  }
}
```

Protect `webhooks.json` because it contains the webhook secrets.

The listener requires `webhooks.json` and reports a clear error if it is
missing.

The script path must point to a Python script that the listener can access.

## Run

```bash
python listener.py
```

The listener runs on port `18765`.

## Ubuntu systemd service

From `/home/admin/webhook-deployment-listener`, install and start the service:

```bash
sudo bash systemd/install-service.sh
```

Start or restart it manually:

```bash
sudo systemctl start webhook-deployment-listener.service
sudo systemctl restart webhook-deployment-listener.service
```

Uninstall the service:

```bash
sudo bash systemd/uninstall-service.sh
```

## Logs

The listener writes plain-text logs to the console and to a daily file in
`logs/YYYY-MM-DD.log`, using the machine's local date. It keeps the current
day and the previous 29 days, removing older files when a new day starts.

Logs include listener events and HTTP response statuses. Webhook secrets and
request bodies are not logged. Deployment script output remains suppressed.

View the systemd service logs:

```bash
sudo journalctl -u webhook-deployment-listener.service -f
```

View the last 100 service log entries without following:

```bash
sudo journalctl -u webhook-deployment-listener.service -n 100 --no-pager
```

Follow the current application log file:

```bash
tail -f logs/$(date +%F).log
```

## Webhooks

Send a `POST` request with the `X-Webhook-Secret` header to one of the
configured routes in `webhooks.json`.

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

1. Copy `webhooks.example.json` to `webhooks.json` if you have not already done
   so.
2. Add the route, secret, and deployment script path to `webhooks.json`:

```json
{
  "/new-repo": {
    "secret": "replace-with-new-repo-webhook-secret",
    "script": "C:/path/to/new-repo/deploy.py"
  }
}
```

3. Restart the listener.
