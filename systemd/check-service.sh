#!/usr/bin/env bash
set -e

SERVICE_NAME="webhook-deployment-listener.service"
HEALTH_URL="http://127.0.0.1:18765/health"

systemctl is-active --quiet "$SERVICE_NAME"
curl --fail --silent --show-error "$HEALTH_URL" > /dev/null

echo "Service is running and healthy."
