"""npc-world backend — FastAPI application entry point.

Run with:
    uvicorn main:app --reload --host 0.0.0.0 --port 8000
"""

from __future__ import annotations

import json
import logging
from typing import List

from fastapi import FastAPI, Query, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from backend.data.sample_data import SCENES
from backend.models.schemas import (
    CommunityEvent,
    DialogueRequest,
    DialogueResponse,
    NPCInfo,
    PlayerState,
    SceneConfig,
    WSMessage,
)
from backend.services.dialogue_service import dialogue_service
from backend.services.npc_service import npc_service

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("npc-world")

# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------

app = FastAPI(
    title="npc-world backend",
    description="3DGS + Unity VR 社区型 NPC 系统后端服务",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# REST routes
# ---------------------------------------------------------------------------


@app.get("/health", tags=["System"])
def health_check() -> dict:
    """Service liveness probe."""
    return {"status": "ok", "version": "0.1.0"}


@app.get("/api/scene/init", response_model=SceneConfig, tags=["Scene"])
def scene_init(scene_id: str = Query(..., description="场景唯一标识")) -> SceneConfig:
    """Return full scene configuration including zones and anchors.

    Returns 404 JSON if the scene is not found.
    """
    scene = SCENES.get(scene_id)
    if scene is None:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail=f"Scene '{scene_id}' not found")
    return scene


@app.get("/api/npc/list", response_model=List[NPCInfo], tags=["NPC"])
def npc_list(scene_id: str = Query(..., description="场景唯一标识")) -> List[NPCInfo]:
    """Return the list of NPCs present in the given scene."""
    return npc_service.list_by_scene(scene_id)


# ---------------------------------------------------------------------------
# WebSocket route
# ---------------------------------------------------------------------------

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket) -> None:
    """Bidirectional WebSocket channel for real-time player ↔ server messaging.

    Supported client→server message types:
    - ``player_state_update``  — player position/rotation report
    - ``player_dialogue_request`` — player talks to an NPC

    Server→client message types:
    - ``npc_dialogue_response`` — NPC reply
    - ``community_event``       — scene-level event broadcast
    """
    await websocket.accept()
    logger.info("WebSocket client connected: %s", websocket.client)

    try:
        while True:
            raw = await websocket.receive_text()
            try:
                data = json.loads(raw)
                msg = WSMessage(**data)
            except Exception as exc:
                await websocket.send_text(
                    json.dumps({"type": "error", "payload": {"detail": str(exc)}})
                )
                continue

            response = await _handle_ws_message(msg)
            if response:
                await websocket.send_text(json.dumps(response))

    except WebSocketDisconnect:
        logger.info("WebSocket client disconnected: %s", websocket.client)


async def _handle_ws_message(msg: WSMessage) -> dict | None:
    """Dispatch a WebSocket message and return an optional reply dict."""

    if msg.type == "player_state_update":
        # Validate payload shape; log and ignore on error
        try:
            state = PlayerState(**msg.payload)
            logger.debug("Player state update: %s at %s", state.player_id, state.position)
        except Exception as exc:
            logger.warning("Invalid player_state_update payload: %s", exc)
        return None  # No direct reply needed for state updates

    if msg.type == "player_dialogue_request":
        try:
            req = DialogueRequest(**msg.payload)
        except Exception as exc:
            return {"type": "error", "payload": {"detail": str(exc)}}

        reply: DialogueResponse = dialogue_service.handle(req)
        return {
            "type": "npc_dialogue_response",
            "payload": reply.model_dump(),
        }

    logger.warning("Unknown WebSocket message type: %s", msg.type)
    return {"type": "error", "payload": {"detail": f"Unknown message type: {msg.type}"}}
