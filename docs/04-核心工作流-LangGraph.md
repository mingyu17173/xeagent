# 04 · 核心工作流 LangGraph

> 代码位置：[apps/core/graph.py](../apps/core/graph.py)、[apps/core/state.py](../apps/core/state.py)、[apps/core/nodes.py](../apps/core/nodes.py)

本章节介绍 Agent "大脑"的核心——`AgentGraph` 状态机，以及辅助的状态模型与节点抽象。

---

## 一、AgentGraph 总览

`AgentGraph` 基于 LangGraph 的 `StateGraph` 编排出一个可循环的对话工作流：

```
             ┌─────────┐
    (start)─>│  agent  │
             └────┬────┘
                  │
      ┌───────────┼───────────┐
      ▼           ▼           ▼
  ┌──────┐   ┌────────┐    ( END )
  │tools │   │compress│
  └───┬──┘   └────┬───┘
      └──────┐    │
             ▼    ▼
         回到 agent   END
```

- **agent**：调用 LLM，决定是否需要工具、是否需要压缩。
- **tools**：执行模型请求的工具（Skill），产出 `ToolMessage` 回到 agent。
- **compress**：Token 超限时裁剪历史，并把近期消息写入短期记忆。

---

## 二、状态定义

```python
class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], "对话消息历史"]
    next_step: str           # "continue" / "compress" / "end"
    token_count: int         # 粗略估算的 token 数
    session_id: str          # 会话唯一标识
```

- **messages**：核心字段，承载 Human / AI / Tool 三类消息。
- **next_step**：配合 `route_after_agent` 决定下一跳。
- **token_count**：以 `len(content) // 4` 进行粗估，用于压缩触发。

---

## 三、节点实现

### 3.1 `call_model`（agent 节点）

- 将消息按 content 合并为单一字符串，传给 `self.llm.invoke(...)`。
- 若 `token_count > settings.COMPRESS_THRESHOLD`，把 `next_step="compress"` 写回状态，交给路由判定。
- 产出的 LLM 响应追加到 `messages`。

> 💡 当前实现是**同步**调用（`invoke`），便于兼容非原生异步的模型客户端；如果 LLM SDK 支持 `ainvoke` 可升级为异步。

### 3.2 `route_after_agent`（条件路由）

```python
if state["next_step"] == "compress":
    return "compress"
if last_message.tool_calls:
    return "tools"
return "end"
```

决定下一步走向：压缩、工具、或结束。

### 3.3 `execute_tools`（tools 节点）

- 遍历 `last_message.tool_calls`，从 `self.tools_map` 查找具体技能。
- 优先使用 `await tool.ainvoke(args)`，不支持异步才回退到 `tool.invoke`。
- 结果封装为 `ToolMessage(content=str(result), tool_call_id=...)` 追加到历史。
- 捕获任何异常并将错误信息作为工具返回值，保证流程不中断。

### 3.4 `compress_memory`（compress 节点）

- 保留所有 `SystemMessage` + 最近 `settings.PRESERVE_COUNT` 条其他消息。
- 把保留的 `HumanMessage / AIMessage` 内容写入 `memory_store.short_term`，用于后续可追溯。
- 返回压缩后的 `messages` 与重新估算的 `token_count`，流程走向 END。

---

## 四、使用示例

```python
from langchain_openai import ChatOpenAI
from apps.core.graph import AgentGraph
from apps.skills.registry import SkillRegistry
from apps.services.memory_store import MemoryStore
from langchain_core.messages import HumanMessage

# 1. 准备依赖
llm = ChatOpenAI(model="deepseek-chat", api_key="...", base_url="...")
tools = SkillRegistry.get_all_tools()
memory = MemoryStore()

# 2. 构建图
graph = AgentGraph(llm=llm, tools=tools, memory_store=memory)

# 3. 发起对话
result = graph.invoke({
    "messages": [HumanMessage(content="帮我查 ORD-12345 的订单状态")],
    "session_id": "demo-001"
})

print(result["messages"][-1].content)
```

---

## 五、`state.py` —— 扩展能力（可选）

`apps/core/state.py` 定义了一套更丰富的 Agent 状态模型，当前 `AgentGraph` 并未强制使用，属于**扩展预留**：

| 类 | 作用 |
| --- | --- |
| `EmotionalState` | 基于 Plutchik 轮的情感向量（joy/trust/fear 等）+ 能量 & 稳定性 |
| `WorkingMemoryItem` | 工作记忆条目：内容 / 来源 / 重要性 / 标签 |
| `CognitiveFocus` | 认知焦点：当前话题、剩余注意力、相关性阈值 |
| `AgentState` | 聚合以上组件 + 目标 / 动机 / 长期记忆索引 |

内置 `to_dict / from_dict`，可直接序列化到 Redis / 数据库。适合进一步落地"有情感、有目标、有长期记忆"的 Agent 时使用。

---

## 六、`nodes.py` —— 通用节点抽象（可选）

`apps/core/nodes.py` 提供了更通用的节点基类，不依赖 LangGraph，可用于业务侧自定义的 DAG/Pipeline：

- `BaseNode`：抽象基类，约束 `execute(input_data) -> output_data`。
- `ProcessNode`：示例数据处理节点（阈值过滤 + 放大）。
- `NetworkNode`：示例网络路由节点（支持挂载多个接口）。

这套抽象与 `AgentGraph` 解耦，便于构建非对话类管线（例如定时任务流水线）。

---

## 七、调试建议

1. **打开 DEBUG 日志**：`LOG_LEVEL=DEBUG`，会看到每条消息合并后的 prompt、路由决策、工具执行详情。
2. **压缩验证**：临时把 `COMPRESS_THRESHOLD` 调小（如 200），构造长对话观察 `compress` 节点触发。
3. **工具调用观察**：`tests/test_tool_flow.py`、`tests/test_tool_direct.py` 可作为切入点。
