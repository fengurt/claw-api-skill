---
name: webhook-api
description: Exposes a local HTTP API (FastAPI) so remote web pages can control OpenClaw via structured POST requests. Use when setting up remote control, web dashboards, or integrating OpenClaw with external apps via webhooks. Start the server with the included script and call POST /api/task/execute or POST /api/skill/invoke.
---

# Webhook API Skill

This skill runs a lightweight HTTP server that accepts structured API requests and forwards them to the OpenClaw Gateway (WebSocket). A remote HTML page or any HTTP client can control OpenClaw by sending POST requests to this server.

## Quick start

1. Install dependencies: `pip install -r requirements.txt`
2. Ensure OpenClaw Gateway is running (default port 18789).
3. Start the webhook server: `python server.py` (default port 8765).
4. From a browser or app: `POST http://<this-machine>:8765/api/task/execute` with JSON body `{"message": "your instruction"}`.

## API endpoints

### POST /api/task/execute

Sends a chat message to the default agent. OpenClaw processes it and returns the agent's reply.

**Request body (JSON):**
- `message` (string, required): Instruction or question for the agent.
- `session_key` (string, optional): Session key; omit for default session.
- `options` (object, optional): e.g. `{"model": "claude-opus-4-6", "no_memory": false}`.

**Response (JSON):**
- `success` (boolean)
- `text` (string): Agent reply text.
- `error` (string, optional): Present if `success` is false.

### POST /api/skill/invoke

Invokes a specific skill by name.

**Request body (JSON):**
- `skill` (string, required): Skill name (e.g. `email-assistant`).
- `args` (string or object, required): Arguments for the skill.

**Response (JSON):**
- `success` (boolean)
- `text` (string): Skill/agent output.
- `error` (string, optional): Present if `success` is false.

### GET /health

Returns `{"status": "ok"}` if the server is running. Useful for probes.

## Configuration

- **Port**: Set `WEBHOOK_PORT` (default `8765`).
- **Gateway URL**: Set `OPENCLAW_GATEWAY_WS` (default `ws://127.0.0.1:18789`). Use `ws://host:18789?token=...` if auth is enabled.
- **CORS**: Origins allowed via `CORS_ORIGINS` (default `*`). Restrict in production.

## Security

- Run the server only on networks you trust, or bind to localhost and use a reverse proxy with auth.
- If the Gateway uses auth, set the token in `OPENCLAW_GATEWAY_WS`.
- Restrict `CORS_ORIGINS` for production.

## Example: remote HTML control

See `examples/remote-control.html` for a minimal page that calls `POST /api/task/execute` so you can control OpenClaw from a browser.
