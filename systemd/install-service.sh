#!/usr/bin/env bash
set -euo pipefail

SERVICE_NAME="webhook-deployment-listener.service"
SCRIPT_DIRECTORY="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
SERVICE_SOURCE="$SCRIPT_DIRECTORY/$SERVICE_NAME"
SERVICE_FILE="/etc/systemd/system/$SERVICE_NAME"
RESTART_HELPER_SOURCE="$SCRIPT_DIRECTORY/webhook-deployment-listener-restart"
RESTART_HELPER_FILE="/usr/local/sbin/webhook-deployment-listener-restart"
SUDOERS_SOURCE="$SCRIPT_DIRECTORY/webhook-deployment-listener.sudoers"
SUDOERS_FILE="/etc/sudoers.d/webhook-deployment-listener"

if [ "$(id -u)" -ne 0 ]; then
    echo "Run this script with sudo." >&2
    exit 1
fi

visudo -cf "$SUDOERS_SOURCE" > /dev/null
install -m 644 "$SERVICE_SOURCE" "$SERVICE_FILE"
install -m 755 "$RESTART_HELPER_SOURCE" "$RESTART_HELPER_FILE"
install -m 440 "$SUDOERS_SOURCE" "$SUDOERS_FILE"
systemctl daemon-reload
systemctl enable --now "$SERVICE_NAME"
