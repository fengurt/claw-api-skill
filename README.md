# Webhook API Skill for OpenClaw

Control OpenClaw remotely via a structured HTTP API. Build web dashboards, automation scripts, or integrate with any app that can send POST requests.

## Features

- **Structured API** — `POST /api/task/execute` and `POST /api/skill/invoke` instead of natural-language chat
- **Lightweight** — FastAPI server, minimal dependencies
- **Ready-made UI** — Included HTML control page for browser-based remote control
- **CORS-enabled** — Call from any web page or app

## Requirements

- Python 3.10+
- OpenClaw with Gateway running (default port 18789)

## Installation

```bash
git clone https://github.com/fengurt/claw-api-skill.git
cd claw-api-skill
pip install -r requirements.txt
```

Or install into OpenClaw skills:

```bash
ln -s "$(pwd)" ~/.openclaw/workspace/skills/webhook-api
# Then refresh skills in OpenClaw
```

## Quick Start

1. Ensure OpenClaw Gateway is running.
2. Start the webhook server:

   ```bash
   python server.py
   # Or: ./run.sh
   ```

3. Open `examples/remote-control.html` in a browser, or call the API:

   ```bash
   curl -X POST http://localhost:8765/api/task/execute \
     -H "Content-Type: application/json" \
     -d '{"message": "list files in my home directory"}'
   ```

## API Reference

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/task/execute` | POST | Send a chat message to the agent |
| `/api/skill/invoke` | POST | Invoke a skill by name |
| `/health` | GET | Health check |

### POST /api/task/execute

**Request:**
```json
{
  "message": "your instruction",
  "session_key": "optional",
  "options": {}
}
```

**Response:**
```json
{
  "success": true,
  "text": "Agent reply...",
  "error": null
}
```

### POST /api/skill/invoke

**Request:**
```json
{
  "skill": "email-assistant",
  "args": "check for urgent emails"
}
```

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `WEBHOOK_PORT` | 8765 | HTTP server port |
| `OPENCLAW_GATEWAY_WS` | ws://127.0.0.1:18789 | Gateway WebSocket URL |
| `CORS_ORIGINS` | * | Allowed CORS origins (comma-separated) |

For Gateway auth, append `?token=YOUR_TOKEN` to `OPENCLAW_GATEWAY_WS`.

## Security

- Run on trusted networks only, or bind to localhost and use a reverse proxy with authentication.
- Restrict `CORS_ORIGINS` in production.
- If the Gateway uses auth, set the token in the WebSocket URL.

## Troubleshooting

**"Cannot reach server"** — Ensure the webhook server is running (`python server.py`) and the URL in the HTML matches (e.g. `http://localhost:8765`).

**"Gateway response timeout"** — OpenClaw Gateway may not be running, or the agent is taking too long. Check that OpenClaw is started and the Gateway is on port 18789.

**CORS errors** — Set `CORS_ORIGINS` to include your page's origin, or use `*` for development.

## License

MIT
