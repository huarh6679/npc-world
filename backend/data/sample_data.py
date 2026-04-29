"""
Sample data for the MVP.

This module provides in-memory fixture data so the service layer can
function without a database.  Replace or augment with real persistence
in later development stages.
"""

from backend.models.schemas import (
    Anchor,
    NPCInfo,
    NPCState,
    SceneConfig,
    Vector3,
    Zone,
)

# ---------------------------------------------------------------------------
# Zones
# ---------------------------------------------------------------------------

ZONES = [
    Zone(zone_id="zone_plaza",      name="社区广场",   zone_type="plaza"),
    Zone(zone_id="zone_residential", name="居民区",     zone_type="residential"),
    Zone(zone_id="zone_commercial",  name="商业街",     zone_type="commercial"),
]

# ---------------------------------------------------------------------------
# Anchors
# ---------------------------------------------------------------------------

ANCHORS = [
    Anchor(
        anchor_id="anchor_bench_01",
        name="广场长椅 A",
        position=Vector3(x=5.0, y=0.0, z=3.0),
        anchor_type="seat",
    ),
    Anchor(
        anchor_id="anchor_board_01",
        name="社区公告栏",
        position=Vector3(x=0.0, y=0.0, z=8.0),
        anchor_type="board",
    ),
    Anchor(
        anchor_id="anchor_counter_01",
        name="便利店柜台",
        position=Vector3(x=-6.0, y=0.0, z=2.0),
        anchor_type="counter",
    ),
]

# ---------------------------------------------------------------------------
# Scene
# ---------------------------------------------------------------------------

SCENES: dict[str, SceneConfig] = {
    "scene_community_01": SceneConfig(
        scene_id="scene_community_01",
        name="阳光社区",
        description="一个充满生活气息的现代社区，居民们在这里工作、休闲与交流。",
        zones=ZONES,
        anchors=ANCHORS,
    )
}

# ---------------------------------------------------------------------------
# NPCs
# ---------------------------------------------------------------------------

NPCS: dict[str, NPCInfo] = {
    "npc_001": NPCInfo(
        npc_id="npc_001",
        name="李明",
        role="resident",
        personality="热情开朗，喜欢和人聊天，对社区事务很关心",
        home_zone="zone_residential",
        current_state=NPCState(
            position=Vector3(x=3.0, y=0.0, z=1.0),
            action="walking",
            emotion="happy",
        ),
    ),
    "npc_002": NPCInfo(
        npc_id="npc_002",
        name="王芳",
        role="shopkeeper",
        personality="勤劳务实，说话直接，对顾客友好",
        home_zone="zone_commercial",
        current_state=NPCState(
            position=Vector3(x=-6.0, y=0.0, z=2.0),
            action="idle",
            emotion="neutral",
        ),
    ),
    "npc_003": NPCInfo(
        npc_id="npc_003",
        name="张老伯",
        role="elder",
        personality="经历丰富，喜欢讲故事，偶尔有些唠叨",
        home_zone="zone_plaza",
        current_state=NPCState(
            position=Vector3(x=5.0, y=0.0, z=3.0),
            action="sitting",
            emotion="neutral",
        ),
    ),
    "npc_004": NPCInfo(
        npc_id="npc_004",
        name="小雨",
        role="student",
        personality="好奇心强，活泼好动，对新鲜事物感兴趣",
        home_zone="zone_residential",
        current_state=NPCState(
            position=Vector3(x=1.0, y=0.0, z=5.0),
            action="walking",
            emotion="curious",
        ),
    ),
    "npc_005": NPCInfo(
        npc_id="npc_005",
        name="陈保安",
        role="guard",
        personality="尽职尽责，话不多，但观察力敏锐",
        home_zone="zone_plaza",
        current_state=NPCState(
            position=Vector3(x=0.0, y=0.0, z=0.0),
            action="idle",
            emotion="neutral",
        ),
    ),
}

# ---------------------------------------------------------------------------
# NPC–Scene mapping
# ---------------------------------------------------------------------------

SCENE_NPC_MAP: dict[str, list[str]] = {
    "scene_community_01": list(NPCS.keys()),
}
