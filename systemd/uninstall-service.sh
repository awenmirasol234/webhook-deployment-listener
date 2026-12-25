#!/usr/bin/env bash
set -euo pipefail

SERVICE_NAME="webhook-deployment-listener.service"
SERVICE_FILE="/etc/systemd/system/$SERVICE_NAME"
RESTART_HELPER_FILE="/usr/local/sbin/webhook-deployment-listener-restart"
SUDOERS_FILE="/etc/sudoers.d/webhook-deployment-listener"

if [ "$(id -u)" -ne 0 ]; then
    echo "Run this script with sudo." >&2
    exit 1
fi

systemctl disable --now "$SERVICE_NAME" 2>/dev/null || true
rm -f "$SERVICE_FILE"
rm -f "$RESTART_HELPER_FILE"
rm -f "$SUDOERS_FILE"
systemctl daemon-reload
systemctl reset-failed "$SERVICE_NAME" 2>/dev/null || true
