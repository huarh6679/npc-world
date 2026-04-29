# Unity 端接入说明

## 模块规划

本文档描述 Unity 客户端的计划模块与后端接入步骤，供后续并行开发参考。

---

## 规划模块

### 1. `SceneConfig`
- **职责**：从后端获取场景配置（Zone 列表、Anchor 列表），初始化 Unity 场景对象。
- **接口**：`GET /api/scene/init?scene_id=<id>`
- **建议实现**：
  - 启动时通过 UnityWebRequest 调用接口
  - 将 JSON 反序列化为 C# 数据类
  - 按 Anchor 位置实例化场景互动点

### 2. `NPCController`
- **职责**：管理单个 NPC 实体的导航、动画、感知和对话状态。
- **子组件**：
  - `NPCIdentity`：存储 NPC 静态属性（ID、名字、角色、性格）
  - `NPCState`：当前动态状态（位置、行为、情绪）
  - `NPCNavigation`：基于 NavMesh 的寻路
  - `NPCAnimationController`：根据 action/emotion 切换 Animator 状态
  - `NPCPerception`：检测玩家进入触发范围

### 3. `WebSocketClient`
- **职责**：维持与后端的 WebSocket 长连接，收发 JSON 消息。
- **连接地址**：`ws://<host>:8000/ws`
- **发送消息类型**：
  - `player_state_update`：定时上报玩家位置/朝向
  - `player_dialogue_request`：玩家发起对话
- **接收消息类型**：
  - `npc_dialogue_response`：NPC 回应，触发对话 UI 和动画
  - `community_event`：社区事件，触发 NPC 联动响应

### 4. `DialogueUI`
- **职责**：展示 NPC 对话气泡/面板，支持文字渐显、语音播放。
- **输入**：`npc_dialogue_response` 消息
- **后续扩展**：接入 TTS，支持口型同步（LipSync）

### 5. `PlayerStateReporter`
- **职责**：定时（如每 0.5s）通过 WebSocketClient 上报本地玩家的位置和朝向。
- **数据格式**：
  ```json
  {
    "type": "player_state_update",
    "payload": {
      "player_id": "<唯一ID>",
      "position": { "x": 0.0, "y": 0.0, "z": 0.0 },
      "rotation": { "x": 0.0, "y": 0.0, "z": 0.0 },
      "scene_id": "scene_community_01"
    }
  }
  ```

---

## 接入步骤

1. **启动后端服务**
   ```bash
   cd backend
   pip install -r requirements.txt
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

2. **Unity 项目设置**
   - Unity 版本建议：2022.3 LTS 或以上
   - 引入 XR Interaction Toolkit（VR 交互）
   - 引入 NavMesh Surface（NPC 寻路）
   - 引入 3DGS 渲染插件（如 UnityGaussianSplatting 等）

3. **场景初始化流程**
   ```
   Start → SceneConfig.FetchFromServer() → 实例化 Zone/Anchor 对象
         → NPCController.InitAll(npcList) → 等待玩家输入
   ```

4. **对话流程**
   ```
   玩家靠近 NPC → NPCPerception 触发 → 玩家按键/手势
               → WebSocketClient.Send(player_dialogue_request)
               → 收到 npc_dialogue_response
               → DialogueUI.Show(message) + NPCAnimationController.Play(animation)
   ```

5. **社区事件响应**
   ```
   后端推送 community_event
   → WebSocketClient 接收
   → 广播至所有 NPCController
   → 受影响的 NPC 切换行为状态（如移向事件发生地点）
   ```

---

## 数据结构（C# 参考）

```csharp
[Serializable]
public class Vector3Data { public float x, y, z; }

[Serializable]
public class NPCInfo {
    public string npc_id;
    public string name;
    public string role;
    public string personality;
    public string home_zone;
    public NPCState current_state;
}

[Serializable]
public class NPCState {
    public Vector3Data position;
    public string action;
    public string emotion;
}

[Serializable]
public class DialogueResponse {
    public string npc_id;
    public string player_id;
    public string message;
    public string emotion;
    public string animation;
}
```

---

## 后续规划

- [ ] 实现 WebSocketClient（基于 NativeWebSocket 或 WebSocketSharp）
- [ ] 实现 SceneConfig 初始化流程
- [ ] 实现 NPCController 基础动画状态机
- [ ] 实现 DialogueUI 气泡组件
- [ ] 接入 3DGS 渲染场景
- [ ] VR 手势触发对话
