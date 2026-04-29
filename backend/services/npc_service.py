"""NPC service — query and manage NPC state."""

from typing import List, Optional

from backend.data.sample_data import NPCS, SCENE_NPC_MAP
from backend.models.schemas import NPCInfo


class NPCService:
    """Provides read access to NPC data.

    In the MVP stage this wraps in-memory sample data.
    Replace the data layer with a real database in later stages.
    """

    def list_by_scene(self, scene_id: str) -> List[NPCInfo]:
        """Return all NPCs that belong to the given scene."""
        npc_ids = SCENE_NPC_MAP.get(scene_id, [])
        return [NPCS[nid] for nid in npc_ids if nid in NPCS]

    def get(self, npc_id: str) -> Optional[NPCInfo]:
        """Return a single NPC by ID, or None if not found."""
        return NPCS.get(npc_id)


# Module-level singleton — import and use directly.
npc_service = NPCService()
