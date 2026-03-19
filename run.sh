#!/usr/bin/env bash
# Start the Webhook API server for OpenClaw.
# Env vars: WEBHOOK_PORT (default 8765), OPENCLAW_GATEWAY_WS (default ws://127.0.0.1:18789), CORS_ORIGINS (default *)
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [ ! -d "$SCRIPT_DIR/.venv" ]; then
  echo "Creating virtual environment..."
  python3 -m venv "$SCRIPT_DIR/.venv"
fi

source "$SCRIPT_DIR/.venv/bin/activate"
pip install -q -r "$SCRIPT_DIR/requirements.txt"

echo "Starting OpenClaw Webhook API on port ${WEBHOOK_PORT:-8765} ..."
exec python "$SCRIPT_DIR/server.py"
