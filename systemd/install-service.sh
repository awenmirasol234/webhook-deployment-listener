#!/usr/bin/env bash
set -euo pipefail

SERVICE_NAME="webhook-deployment-listener.service"
SCRIPT_DIRECTORY="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
SERVICE_SOURCE="$SCRIPT_DIRECTORY/$SERVICE_NAME"
SERVICE_FILE="/etc/systemd/system/$SERVICE_NAME"

if [ "$(id -u)" -ne 0 ]; then
    echo "Run this script with sudo." >&2
    exit 1
fi

install -m 644 "$SERVICE_SOURCE" "$SERVICE_FILE"
systemctl daemon-reload
systemctl enable --now "$SERVICE_NAME"
