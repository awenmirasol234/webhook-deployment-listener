# Webhook Listener

Runs a Python deployment script when an authenticated webhook request arrives.

## 1. Configure

Copy the example configuration:

```text
Windows:     copy webhooks.example.json webhooks.json
Linux/macOS: cp webhooks.example.json webhooks.json
```

Generate a secret:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Put the secret in `webhooks.json` and in the GitHub Actions secret
`WEBHOOK_SECRET`. Keep both private.

Edit `webhooks.json`:

```json
{
  "/wdl": {
    "secret": "your-secret",
    "script": "/absolute/path/to/deploy.py"
  }
}
```

Use an absolute path to a Python deployment script. Keep `webhooks.json`;
it is ignored by Git.

## 2. Run

```bash
python listener.py
```

The listener uses `127.0.0.1:18765`. Put it behind an HTTPS reverse proxy.
Do not expose port `18765` directly.

## 3. Install on Ubuntu

From `/home/admin/webhook-deployment-listener`:

```bash
sudo bash systemd/install-service.sh
```

The installer adds a restricted restart helper for the `admin` service user.

Manage the service:

```bash
sudo systemctl start webhook-deployment-listener.service
sudo systemctl restart webhook-deployment-listener.service
```

Uninstall it:

```bash
sudo bash systemd/uninstall-service.sh
```

## 4. Test the listener

Health check:

```bash
curl --fail "https://deploy.example.com/health"
```

Trigger a deployment:

```bash
curl --fail --request POST \
  --header "X-Webhook-Secret: your-secret" \
  "https://deploy.example.com/wdl"
```

Responses:

- `202`: deployment started.
- `401`: invalid secret.
- `404`: unknown route.
- `409`: deployment already running.
- `500`: deployment could not start.

Deployments run in the background. Check the logs for completion or failure.

## 5. GitHub Actions

Create these repository secrets:

- `WEBHOOK_URL`, without a trailing slash, such as
  `https://deploy.example.com`
- `WEBHOOK_SECRET`, matching `webhooks.json`

The included `.github/workflows/deploy.yml` checks `/health` and then triggers
`/wdl` after the `CI` workflow succeeds.

## 6. Logs

Follow systemd logs:

```bash
sudo journalctl -u webhook-deployment-listener.service -f
```

Follow the current application log:

```bash
tail -f logs/$(date +%F).log
```

The listener logs deployment start, completion, and failure status. It does
not log secrets, request bodies, or deployment output.

## Add or change a webhook

1. Edit `webhooks.json`.
2. Add the route, secret, and absolute script path.
3. Restart the listener:

   ```bash
   sudo systemctl restart webhook-deployment-listener.service
   ```

The listener reads `webhooks.json` at startup. Use `systemctl daemon-reload`
only after changing the systemd service file.
