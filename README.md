# Webhook Listener

Starts a Python deployment script when a configured webhook route receives an
authorized `POST` request.

## Setup

Copy the example configuration:

```bash
copy webhooks.example.json webhooks.json
```

Generate a 32-byte webhook secret.

Windows PowerShell or Command Prompt:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Linux:

```bash
openssl rand -hex 32
```

Use the generated value for `secret` in `webhooks.json` and
`WEBHOOK_SECRET` in GitHub Actions. Keep it private.

Edit `webhooks.json`:

```json
{
  "/new-repo": {
    "secret": "replace-with-webhook-secret",
    "script": "/absolute/path/to/deploy.py"
  }
}
```

Use an absolute script path on the listener machine. The script must be a
Python file the listener can access.

Protect `webhooks.json`. It contains webhook secrets and is ignored by Git.
The listener will fail with a clear error if the file is missing.

## Run

```bash
python listener.py
```

The listener runs on `127.0.0.1:18765`. Use an HTTPS reverse proxy for Internet
webhooks. Do not expose port `18765` directly because the secret is sent in an
HTTP header.

## Ubuntu systemd service

From `/home/admin/webhook-deployment-listener`, install and start the service:

```bash
sudo bash systemd/install-service.sh
```

Manage the service:

```bash
sudo systemctl start webhook-deployment-listener.service
sudo systemctl restart webhook-deployment-listener.service
```

Uninstall it:

```bash
sudo bash systemd/uninstall-service.sh
```

## Logs

Logs are written to the console and to `logs/YYYY-MM-DD.log`. The listener
keeps the current day and previous 29 days.

Secrets, request bodies, and deployment output are not logged.

Follow systemd logs:

```bash
sudo journalctl -u webhook-deployment-listener.service -f
```

Follow the current application log:

```bash
tail -f logs/$(date +%F).log
```

## Webhooks

Send a `POST` request to a configured route with the matching
`X-Webhook-Secret` header:

```bash
curl --request POST \
  --header "X-Webhook-Secret: your-secret" \
  "https://deploy.example.com/new-repo"
```

The listener returns:

- `202` when the deployment starts.
- `200` for an authenticated `GET` request with the current deployment status.
- `401` for an invalid secret.
- `404` for an unknown route.
- `409` when that route is already deploying.
- `500` when the deployment script is missing or cannot start.

The listener does not wait for the deployment to finish or confirm its result.

Check the current status of a route:

```bash
curl --request GET \
  --header "X-Webhook-Secret: your-secret" \
  "https://deploy.example.com/new-repo"
```

The response contains one of `never_run`, `running`, `succeeded`, or `failed`.
Status is kept in memory and resets when the listener restarts.

Check that the listener is available:

```bash
curl --request GET \
  "https://deploy.example.com/health"
```

The health endpoint returns `{"status":"ok"}` when the listener is running.

## GitHub Actions

Create these repository action secrets:

- `WEBHOOK_URL`, such as `https://deploy.example.com`
- `WEBHOOK_SECRET`, matching `webhooks.json`

Use this workflow after a successful `CI` workflow:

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
    env:
      WEBHOOK_URL: ${{ secrets.WEBHOOK_URL }}
      WEBHOOK_SECRET: ${{ secrets.WEBHOOK_SECRET }}

    steps:
      - name: Check deployment listener
        run: curl --fail --silent --show-error "$WEBHOOK_URL/health" > /dev/null

      - name: Trigger deployment
        run: curl --fail --show-error --request POST --header "X-Webhook-Secret: $WEBHOOK_SECRET" "$WEBHOOK_URL/new-repo"
```

Change `/new-repo` to the configured route.

## Add a webhook

1. Add a route, secret, and absolute deployment script path to
   `webhooks.json`.
2. Restart the listener to load the changes:

   ```bash
   sudo systemctl restart webhook-deployment-listener.service
   ```

The listener reads `webhooks.json` when it starts. `systemctl daemon-reload` is
not needed unless the systemd service file changes.
