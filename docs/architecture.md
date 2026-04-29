# 系统架构文档

## 1. 项目概述

**npc-world** 是一个基于 3DGS + Unity VR 的社区型 NPC 系统。  
核心目标：在高保真 3DGS 虚拟场景中，部署若干具备身份、记忆和社会关系的 AI NPC，形成可与玩家交互的虚拟社区。

---

## 2. 总体架构

```
┌─────────────────────────────────────────────────────────────┐
│                       Unity VR 客户端                        │
│                                                             │
│  ┌──────────────┐  ┌──────────────┐  ┌───────────────────┐ │
│  │  3DGS 场景   │  │  NPC 控制器  │  │ WebSocket Client  │ │
│  │  渲染模块    │  │  (动画/导航) │  │  REST Client      │ │
│  └──────────────┘  └──────────────┘  └───────────────────┘ │
└──────────────────────────────┬──────────────────────────────┘
                               │  HTTP REST / WebSocket
┌──────────────────────────────▼──────────────────────────────┐
│                     Python FastAPI 后端                       │
│                                                             │
│  ┌────────────┐  ┌────────────┐  ┌──────────┐  ┌────────┐  │
│  │  场景服务  │  │  NPC 服务  │  │ 对话服务 │  │ 事件   │  │
│  │  Scene Svc │  │  NPC Svc   │  │ Diag Svc │  │ 总线   │  │
│  └────────────┘  └────────────┘  └──────────┘  └────────┘  │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │            Pydantic 数据模型层 (models/)              │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

---

## 3. 模块划分

### 3.1 后端模块

| 模块 | 路径 | 职责 |
|------|------|------|
| 应用入口 | `backend/main.py` | FastAPI 应用、路由注册、WebSocket 处理 |
| 数据模型 | `backend/models/` | Pydantic 模型：场景、NPC、对话、事件等 |
| NPC 服务 | `backend/services/npc_service.py` | NPC 列表查询、状态管理 |
| 对话服务 | `backend/services/dialogue_service.py` | 处理玩家对话请求，返回 NPC 回应 |
| 示例数据 | `backend/data/` | 静态 JSON 示例数据（场景、NPC、区域等） |

### 3.2 Unity 端模块（规划中）

| 模块 | 职责 |
|------|------|
| `NPCController` | 控制 NPC 动画、导航、感知 |
| `WebSocketClient` | 与后端维持 WebSocket 连接，收发消息 |
| `SceneConfig` | 场景初始化配置，锚点与区域加载 |
| `DialogueUI` | 对话 UI，显示 NPC 回应 |
| `PlayerStateReporter` | 定时上报玩家位置与状态 |

---

## 4. MVP 范围

MVP 阶段聚焦以下能力：

- [x] 后端 FastAPI 服务可独立运行
- [x] 基础 REST 接口（健康检查、场景初始化、NPC 列表）
- [x] WebSocket 接口（玩家状态更新、对话请求/响应）
- [x] Pydantic 数据模型（Scene、Zone、Anchor、NPC、PlayerState、Dialogue）
- [x] 示例数据（1 个场景、3 个区域、5 个 NPC）
- [x] Mock 对话服务（结构清晰，便于后续接 LLM）
- [ ] Unity 端实现（后续阶段）
- [ ] LLM 接入（后续阶段）
- [ ] NPC 记忆与日程（后续阶段）

---

## 5. 前后端通信设计

### 5.1 REST 接口

```
GET /health
    → { "status": "ok", "version": "0.1.0" }

GET /api/scene/init?scene_id=<id>
    → SceneConfig（含 zones、anchors 列表）

GET /api/npc/list?scene_id=<id>
    → List[NPCInfo]
```

### 5.2 WebSocket 接口

连接地址：`ws://<host>:8000/ws`

#### 客户端发送消息格式

```json
{
  "type": "player_state_update",
  "payload": {
    "player_id": "p001",
    "position": {"x": 1.0, "y": 0.0, "z": 2.0},
    "rotation": {"x": 0.0, "y": 90.0, "z": 0.0},
    "scene_id": "scene_community_01"
  }
}
```

```json
{
  "type": "player_dialogue_request",
  "payload": {
    "player_id": "p001",
    "npc_id": "npc_001",
    "message": "你好，今天天气怎么样？"
  }
}
```

#### 服务端推送消息格式

```json
{
  "type": "npc_dialogue_response",
  "payload": {
    "npc_id": "npc_001",
    "player_id": "p001",
    "message": "今天天气不错，适合出门走走。",
    "emotion": "happy",
    "animation": "talk_friendly"
  }
}
```

```json
{
  "type": "community_event",
  "payload": {
    "event_id": "evt_001",
    "event_type": "gathering",
    "location": "plaza",
    "description": "广场上开始了一场小型集会。",
    "affected_npc_ids": ["npc_001", "npc_002"]
  }
}
```

---

## 6. 数据模型概览

```
Scene
 ├── scene_id: str
 ├── name: str
 ├── zones: List[Zone]
 └── anchors: List[Anchor]

Zone
 ├── zone_id: str
 ├── name: str
 └── zone_type: str  # residential / commercial / office / leisure

Anchor
 ├── anchor_id: str
 ├── name: str
 ├── position: Vector3
 └── anchor_type: str  # seat / door / counter / board

NPC
 ├── npc_id: str
 ├── name: str
 ├── role: str
 ├── personality: str
 ├── home_zone: str
 └── current_state: NPCState

NPCState
 ├── position: Vector3
 ├── action: str
 ├── emotion: str
 └── target_npc_id: Optional[str]

PlayerState
 ├── player_id: str
 ├── position: Vector3
 ├── rotation: Vector3
 └── scene_id: str

DialogueRequest
 ├── player_id: str
 ├── npc_id: str
 └── message: str

DialogueResponse
 ├── npc_id: str
 ├── player_id: str
 ├── message: str
 ├── emotion: str
 └── animation: str

CommunityEvent
 ├── event_id: str
 ├── event_type: str
 ├── location: str
 ├── description: str
 └── affected_npc_ids: List[str]
```

---

## 7. 后续扩展方向

1. **LLM 对话接入**：将 `dialogue_service` 的 mock 替换为真实 LLM 调用（OpenAI / 本地模型）
2. **NPC 记忆系统**：引入短期/长期记忆存储（Redis + 向量数据库）
3. **日程仿真**：NPC 按时间表切换行为状态
4. **社会关系图谱**：NPC 间关系建模，影响对话与行为
5. **事件总线**：社区事件广播，驱动多 NPC 联动响应
6. **Unity 端集成**：实现 WebSocket 客户端、NPC 控制器、场景配置加载
