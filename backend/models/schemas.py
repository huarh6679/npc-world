"""Pydantic data models for npc-world backend."""

from __future__ import annotations

from typing import List, Optional
from pydantic import BaseModel


# ---------------------------------------------------------------------------
# Primitives
# ---------------------------------------------------------------------------

class Vector3(BaseModel):
    x: float = 0.0
    y: float = 0.0
    z: float = 0.0


# ---------------------------------------------------------------------------
# Scene models
# ---------------------------------------------------------------------------

class Anchor(BaseModel):
    """A named interaction point inside a scene (seat, door, counter, etc.)."""

    anchor_id: str
    name: str
    position: Vector3
    anchor_type: str  # seat / door / counter / board / other


class Zone(BaseModel):
    """A semantic area within a scene (residential, commercial, etc.)."""

    zone_id: str
    name: str
    zone_type: str  # residential / commercial / office / leisure / plaza


class SceneConfig(BaseModel):
    """Full configuration for a scene returned by /api/scene/init."""

    scene_id: str
    name: str
    description: str = ""
    zones: List[Zone] = []
    anchors: List[Anchor] = []


# ---------------------------------------------------------------------------
# NPC models
# ---------------------------------------------------------------------------

class NPCState(BaseModel):
    """Dynamic runtime state of an NPC."""

    position: Vector3 = Vector3()
    action: str = "idle"         # idle / walking / talking / sitting
    emotion: str = "neutral"     # neutral / happy / sad / curious / angry
    target_npc_id: Optional[str] = None


class NPCInfo(BaseModel):
    """Static identity + current state of an NPC."""

    npc_id: str
    name: str
    role: str                    # e.g. "shopkeeper", "resident", "guard"
    personality: str             # brief description, e.g. "friendly and curious"
    home_zone: str               # zone_id of the NPC's primary location
    current_state: NPCState = NPCState()


# ---------------------------------------------------------------------------
# Player models
# ---------------------------------------------------------------------------

class PlayerState(BaseModel):
    """State reported by the Unity client via WebSocket."""

    player_id: str
    position: Vector3 = Vector3()
    rotation: Vector3 = Vector3()
    scene_id: str


# ---------------------------------------------------------------------------
# Dialogue models
# ---------------------------------------------------------------------------

class DialogueRequest(BaseModel):
    """A player's dialogue message directed at a specific NPC."""

    player_id: str
    npc_id: str
    message: str


class DialogueResponse(BaseModel):
    """An NPC's reply to the player."""

    npc_id: str
    player_id: str
    message: str
    emotion: str = "neutral"
    animation: str = "talk_idle"  # animation hint for Unity


# ---------------------------------------------------------------------------
# Community event models
# ---------------------------------------------------------------------------

class CommunityEvent(BaseModel):
    """A scene-level event that may affect multiple NPCs."""

    event_id: str
    event_type: str          # gathering / announcement / incident / weather
    location: str            # zone_id or anchor_id
    description: str
    affected_npc_ids: List[str] = []


# ---------------------------------------------------------------------------
# WebSocket message envelope
# ---------------------------------------------------------------------------

class WSMessage(BaseModel):
    """Generic WebSocket message envelope used by both client and server."""

    type: str
    payload: dict
