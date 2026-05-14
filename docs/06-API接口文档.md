# 06 · API 接口文档

> 路由定义：[apps/api/v1/](../apps/api/v1/)，聚合在 [apps/api/__init__.py](../apps/api/__init__.py)。

所有业务接口统一挂载在前缀 `/api/v1` 下。FastAPI 自动生成的交互式文档：<http://localhost:8000/docs>。

---

## 一、接口总览

| 方法 | 路径 | 说明 | 对应文件 |
| ---- | ---- | ---- | -------- |
| GET | `/` | 服务信息 | `main.py` |
| GET | `/health` | 健康检查 | `main.py` |
| POST | `/api/v1/chat/` | LangGraph 对话（含工具调用） | `chat.py` |
| GET  | `/api/v1/chat/history/{session_id}` | 获取会话历史 | `chat.py` |
| DELETE | `/api/v1/chat/history/{session_id}` | 清空会话历史 | `chat.py` |
| POST | `/api/v1/chat/simple` | 直接调用 LLM（不走工具） | `chat_simple.py` |
| POST | `/api/v1/tasks/execute` | 直接执行指定技能 | `tasks.py` |
| GET  | `/api/v1/tasks/list` | 列出所有技能 | `tasks.py` |
| GET  | `/api/v1/tasks/{skill_name}` | 查询单个技能详情 | `tasks.py` |

---

## 二、系统接口

### `GET /`

```json
{ "name": "OpenSoul Agent", "version": "1.0.0", "status": "running" }
```

### `GET /health`

```json
{ "status": "healthy" }
```

---

## 三、对话接口

### 3.1 `POST /api/v1/chat/` — 完整工作流

**请求体**：
```json
{
  "message": "帮我查 ORD-12345 的订单状态",
  "session_id": "optional-uuid"
}
```

**响应体**：
```json
{
  "session_id": "d13a...",
  "message": "订单 ORD-12345 已发货，预计 2026-05-15 送达。",
  "tools_used": ["erp_query_tool"]
}
```

**处理流程**：
1. 若未传 `session_id` 自动生成 UUID。
2. 用户消息写入 `MemoryStore.short_term`。
3. 构建 `ChatOpenAI` + 加载 `SkillRegistry.get_all_tools()`。
4. 交给 `AgentGraph.invoke(...)` 运行。
5. 提取最后一条 AI 消息与 `tool_calls` 列表返回。

### 3.2 `GET /api/v1/chat/history/{session_id}`

返回短期记忆中的历史对话（按滑动窗口限制条数，默认 10）。

```json
{
  "session_id": "d13a...",
  "history": [
    {"role": "user", "content": "...", "timestamp": 1715600000.0},
    {"role": "assistant", "content": "...", "timestamp": 1715600002.5}
  ]
}
```

### 3.3 `DELETE /api/v1/chat/history/{session_id}`

清空**全部**短期记忆（当前实现不按 `session_id` 粒度隔离，后续可扩展）。

### 3.4 `POST /api/v1/chat/simple` — 简化版

直接把 `message` 传给 LLM，不加载工具、不走 LangGraph。用于测试 LLM 连通性或轻量聊天场景。

```bash
curl -X POST http://localhost:8000/api/v1/chat/simple \
  -H "Content-Type: application/json" \
  -d "{\"message\":\"给我讲个笑话\"}"
```

---

## 四、技能直调接口

### 4.1 `POST /api/v1/tasks/execute`

跳过 LLM，**直接执行**指定技能。适合：前端表单向导、自动化脚本、调试。

**请求体**：
```json
{
  "skill_name": "calendar_create",
  "parameters": {
    "summary": "产品评审",
    "start_time": "2026-05-14T10:00:00Z",
    "end_time":   "2026-05-14T11:00:00Z",
    "attendees":  ["zhangsan@example.com"]
  }
}
```

**响应体**：
```json
{
  "skill_name": "calendar_create",
  "status": "success",
  "result": {
    "status": "success",
    "event_id": "evt_123456789",
    "message": "Event 'xxx' created successfully.",
    "link": "https://calendar.example.com/..."
  }
}
```

错误场景下返回 `status: "error"` 与 `message` 字段，HTTP 状态码仍是 200（业务错误与传输错误分离）；**技能不存在**则返回 HTTP 404。

### 4.2 `GET /api/v1/tasks/list`

```json
{
  "count": 11,
  "skills": [
    {
      "name": "calendar_query",
      "description": "...",
      "args_schema": { "properties": { ... } }
    }
  ]
}
```

### 4.3 `GET /api/v1/tasks/{skill_name}`

返回单个技能的 `name / description / args_schema`，便于前端动态渲染表单。

---

## 五、错误码约定

| HTTP 状态 | 场景 |
| --------- | ---- |
| 200 | 正常（包含业务内部的 `status: "error"`） |
| 404 | 技能不存在（`/tasks/execute`、`/tasks/{name}`） |
| 422 | 请求体 Pydantic 校验失败（由 `apps/utils/exceptions.py` 兜底） |
| 500 | 内部异常（LLM 失败、IO 异常等） |

---

## 六、鉴权说明（现状）

- `apps/services/auth.py` 已提供完整 JWT + bcrypt 能力。
- 但当前路由未强制引入 `Depends(auth_service.get_current_user)`，便于开发调试。
- **生产上线前建议**：
  - 在 `chat.py` / `tasks.py` 添加鉴权依赖。
  - 在 `settings.SECRET_KEY` 中注入安全随机值（≥32 字符）。
  - 增加刷新 Token、角色粒度校验。

---

## 七、调用示例合辑

```bash
# 1. 简单对话
curl -X POST http://localhost:8000/api/v1/chat/simple \
  -H "Content-Type: application/json" \
  -d "{\"message\":\"你好\"}"

# 2. 触发 ERP 查询
curl -X POST http://localhost:8000/api/v1/chat/ \
  -H "Content-Type: application/json" \
  -d "{\"message\":\"查询 ORD-12345 订单状态\"}"

# 3. 直接调用 document_generate
curl -X POST http://localhost:8000/api/v1/tasks/execute \
  -H "Content-Type: application/json" \
  -d "{\"skill_name\":\"document_generate\",\"parameters\":{\"doc_type\":\"meeting_notes\",\"title\":\"周会\",\"content\":\"讨论发布计划\"}}"

# 4. 列出所有技能
curl http://localhost:8000/api/v1/tasks/list
```
