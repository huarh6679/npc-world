# npc-world

> **3DGS + Unity VR 社区型 NPC 系统** — MVP 工程骨架

## 项目目标

在基于 3D Gaussian Splatting (3DGS) 渲染的 VR 场景中，构建一套由 AI Agent 驱动的社区型 NPC 系统。  
玩家可进入虚拟社区，与具备身份、记忆、日程和社会关系的 NPC 自由交互，体验可演化的虚拟社会。

## 总体架构

```
┌─────────────────────────────────────────────────────────┐
│                      Unity VR 客户端                     │
│  3DGS 场景渲染  │  NPC 控制器  │  WebSocket / REST 通信  │
└───────────────────────────┬─────────────────────────────┘
                            │ HTTP / WebSocket
┌───────────────────────────▼─────────────────────────────┐
│                      Python 后端服务                      │
│  场景管理  │  NPC 状态管理  │  对话服务  │  事件总线      │
└─────────────────────────────────────────────────────────┘
```

详细架构说明见 [docs/architecture.md](docs/architecture.md)。

## 目录结构

```
npc-world/
├── README.md               # 本文件
├── docs/
│   └── architecture.md     # 系统架构与模块设计文档
├── backend/                # Python FastAPI 后端
│   ├── main.py             # 应用入口
│   ├── requirements.txt    # Python 依赖
│   ├── models/             # Pydantic 数据模型
│   ├── services/           # 业务逻辑层
│   └── data/               # 示例数据
└── unity/
    └── README.md           # Unity 端模块规划与接入说明
```

## 本地启动后端

### 1. 安装依赖

```bash
cd backend
pip install -r requirements.txt
```

### 2. 启动服务

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 3. 查看自动生成的 API 文档

浏览器访问：<http://localhost:8000/docs>

### 4. 健康检查

```bash
curl http://localhost:8000/health
```

## 主要接口

| 类型 | 路径 | 说明 |
|------|------|------|
| REST | `GET /health` | 服务健康检查 |
| REST | `GET /api/scene/init?scene_id=` | 初始化场景数据 |
| REST | `GET /api/npc/list?scene_id=` | 获取场景 NPC 列表 |
| WS   | `/ws` | 实时双向通信（玩家状态 / 对话） |

## 开发路线

1. **MVP（当前）**：后端骨架 + 模拟数据 + 基础通信接口
2. **阶段二**：接入 LLM 对话服务，NPC 记忆与日程系统
3. **阶段三**：多 NPC 社区事件总线，关系网络
4. **阶段四**：Unity 3DGS 场景集成，VR 交互打磨
