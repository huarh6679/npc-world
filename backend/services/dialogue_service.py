"""Dialogue service — generate NPC replies to player messages.

MVP implementation uses simple rule-based mock responses.
Replace or extend with an LLM call in later development stages.
"""

import random

from backend.models.schemas import DialogueRequest, DialogueResponse
from backend.services.npc_service import npc_service


# ---------------------------------------------------------------------------
# Mock response templates per NPC role
# ---------------------------------------------------------------------------

_ROLE_RESPONSES: dict[str, list[str]] = {
    "resident": [
        "哦，是这样啊！你今天也来社区散步？",
        "最近天气不错，适合出来走走。",
        "我刚从广场那边过来，那边挺热闹的。",
    ],
    "shopkeeper": [
        "欢迎光临！有什么需要帮忙的吗？",
        "今天新到了一批货，你要看看吗？",
        "谢谢关顾，下次再来！",
    ],
    "elder": [
        "年轻人，你好。我在这里住了二十多年了。",
        "以前这里还没有这么多楼，现在变化真大。",
        "老骨头了，就喜欢在这长椅上晒晒太阳。",
    ],
    "student": [
        "你好！你也是来玩的吗？这里好多有趣的地方！",
        "我刚刚发现了一条新路，要不要一起去探索？",
        "作业做完了，出来放松一下。",
    ],
    "guard": [
        "你好，请问有什么需要帮助的吗？",
        "这里很安全，请放心参观。",
        "如果发现什么异常，请及时告知我。",
    ],
}

_DEFAULT_RESPONSES = [
    "嗯，我在想这个问题。",
    "有意思，我没想到这一点。",
    "你说得对，我觉得也是这样。",
]

_EMOTION_MAP: dict[str, str] = {
    "resident":   "happy",
    "shopkeeper": "neutral",
    "elder":      "neutral",
    "student":    "curious",
    "guard":      "neutral",
}

_ANIMATION_MAP: dict[str, str] = {
    "resident":   "talk_friendly",
    "shopkeeper": "talk_formal",
    "elder":      "talk_slow",
    "student":    "talk_excited",
    "guard":      "talk_formal",
}


class DialogueService:
    """Generates NPC dialogue responses.

    MVP: rule-based mock.
    Extension point: swap ``_generate_reply`` for an LLM call.
    """

    def handle(self, request: DialogueRequest) -> DialogueResponse:
        npc = npc_service.get(request.npc_id)

        if npc is None:
            return DialogueResponse(
                npc_id=request.npc_id,
                player_id=request.player_id,
                message="……（这个角色好像不在这里）",
                emotion="neutral",
                animation="talk_idle",
            )

        message = self._generate_reply(npc.role, request.message)
        emotion = _EMOTION_MAP.get(npc.role, "neutral")
        animation = _ANIMATION_MAP.get(npc.role, "talk_idle")

        return DialogueResponse(
            npc_id=request.npc_id,
            player_id=request.player_id,
            message=message,
            emotion=emotion,
            animation=animation,
        )

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _generate_reply(self, role: str, player_message: str) -> str:  # noqa: ARG002
        """Pick a mock reply for the given role.

        ``player_message`` is accepted so the signature is ready for
        an LLM integration that uses the actual message content.
        """
        pool = _ROLE_RESPONSES.get(role, _DEFAULT_RESPONSES)
        return random.choice(pool)


# Module-level singleton
dialogue_service = DialogueService()
