"""
Webhook API server for OpenClaw. Accepts HTTP POST requests and forwards them
to the OpenClaw Gateway via WebSocket (chat or skill_invoke).
"""
import asyncio
import json
import os
import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timezone

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import websockets

GATEWAY_WS = os.environ.get("OPENCLAW_GATEWAY_WS", "ws://127.0.0.1:18789")
WEBHOOK_PORT = int(os.environ.get("WEBHOOK_PORT", "8765"))
CORS_ORIGINS = os.environ.get("CORS_ORIGINS", "*").split(",") if os.environ.get("CORS_ORIGINS") else ["*"]


class TaskExecuteRequest(BaseModel):
    message: str
    session_key: str | None = None
    options: dict | None = None


class SkillInvokeRequest(BaseModel):
    skill: str
    args: str | dict


class TaskExecuteResponse(BaseModel):
    success: bool
    text: str | None = None
    error: str | None = None


def _gateway_message(msg_type: str, payload: dict, msg_id: str | None = None) -> dict:
    msg_id = msg_id or str(uuid.uuid4())
    return {
        "type": msg_type,
        "id": msg_id,
        "payload": payload,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


async def send_and_wait(msg: dict, timeout: float = 120.0) -> dict:
    """Send a message to the Gateway over WebSocket and wait for response or error."""
    msg_id = msg.get("id") or str(uuid.uuid4())
    msg["id"] = msg_id
    if "timestamp" not in msg:
        msg["timestamp"] = datetime.now(timezone.utc).isoformat()
    response_payload = None
    error_payload = None

    async with websockets.connect(GATEWAY_WS, close_timeout=5) as ws:
        await ws.send(json.dumps(msg))

        while True:
            try:
                raw = await asyncio.wait_for(ws.recv(), timeout=timeout)
            except asyncio.TimeoutError:
                return {"success": False, "error": "Gateway response timeout"}

            data = json.loads(raw)
            typ = data.get("type")
            pid = data.get("id")
            payload = data.get("payload") or {}

            if typ == "response" and pid == msg_id:
                response_payload = payload
                break
            if typ == "error":
                if pid == msg_id:
                    error_payload = payload
                    break
                # Global error
                return {"success": False, "error": payload.get("message", "Gateway error")}

    if error_payload:
        return {"success": False, "error": error_payload.get("message", "Unknown error")}
    if response_payload is not None:
        return {"success": True, "text": response_payload.get("text", "")}
    return {"success": False, "error": "No response from gateway"}


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    # Shutdown if needed
    pass


app = FastAPI(title="OpenClaw Webhook API", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/task/execute", response_model=TaskExecuteResponse)
async def task_execute(body: TaskExecuteRequest):
    """Send a chat message to the default agent and return the reply."""
    payload = {"text": body.message, "context": {}, "options": body.options or {}}
    if body.session_key:
        payload["session_key"] = body.session_key
    msg = _gateway_message("chat", payload)
    result = await send_and_wait(msg)
    return TaskExecuteResponse(
        success=result["success"],
        text=result.get("text"),
        error=result.get("error"),
    )


@app.post("/api/skill/invoke", response_model=TaskExecuteResponse)
async def skill_invoke(body: SkillInvokeRequest):
    """Invoke a skill by name with the given args."""
    args = body.args if isinstance(body.args, str) else json.dumps(body.args)
    msg = {
        "type": "skill_invoke",
        "id": str(uuid.uuid4()),
        "payload": {"skill": body.skill, "args": args},
    }
    result = await send_and_wait(msg)
    return TaskExecuteResponse(
        success=result["success"],
        text=result.get("text"),
        error=result.get("error"),
    )


def main():
    uvicorn.run(app, host="0.0.0.0", port=WEBHOOK_PORT)


if __name__ == "__main__":
    main()
