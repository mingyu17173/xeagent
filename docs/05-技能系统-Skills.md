# 05 · 技能系统 Skills

> 代码位置：[apps/skills/](../apps/skills/)

技能（Skill）是 Agent 的"双手"——每一个 Skill 都是一个可被 LLM 通过 Function Call 调用的工具。本章覆盖基类、注册机制、自动加载器，以及内置 5 大类共 11 个技能的详解。

---

## 一、技能三件套

### 1.1 `BaseSkill`（抽象基类）

文件：[apps/skills/base.py](../apps/skills/base.py)

- 继承自 `langchain_core.tools.BaseTool`，天然兼容 LangChain / LangGraph 的工具调用协议。
- 定义了**模板方法**：
  - `_arun()` 处理统一的日志 + 异常兜底（将错误包装成 `{"error": ...}` 返回给 LLM，便于模型自我纠错）。
  - `execute_skill()` 为子类必须实现的业务入口。

```python
class BaseSkill(BaseTool):
    async def _arun(self, **kwargs):
        try:
            return await self.execute_skill(**kwargs)
        except Exception as e:
            return {"error": f"Skill execution failed: {e}"}

    async def execute_skill(self, **kwargs):
        raise NotImplementedError
```

### 1.2 `SkillRegistry`（注册中心）

文件：[apps/skills/registry.py](../apps/skills/registry.py)

- **单例模式**，通过类属性 `_skills: Dict[str, BaseSkill]` 存放实例。
- 暴露三类接口：
  - `@SkillRegistry.register`：装饰器方式登记技能类，**实例化并缓存**。
  - `get_all_tools()`：返回全部 Skill 实例列表（供 `AgentGraph` 加载）。
  - `get_tool_by_name(name)`：按名查找（供 `/tasks/execute` 直调）。

```python
@SkillRegistry.register
class MySkill(BaseSkill):
    name = "my_skill"
    description = "..."
```

### 1.3 `auto_load_skills`（自动加载器）

文件：[apps/skills/loader.py](../apps/skills/loader.py)

- 扫描 `apps/skills/*.py`，跳过 `__init__.py` / `base.py` / `loader.py`，对剩余文件执行 `importlib.import_module`。
- 配合 `@SkillRegistry.register` 一起使用：仅需把技能文件放入目录即自动生效。

```python
from apps.skills.loader import auto_load_skills
loaded = auto_load_skills()   # 返回成功加载的模块名列表
```

> 📌 项目目前在 `main.py` 的 `lifespan` 中采用**显式 import**触发注册；如需完全零改动扩展，可改用 `auto_load_skills()`。

---

## 二、技能总览

| 类别 | Skill name | 作用 | Args Schema |
| ---- | ---------- | ---- | ----------- |
| 日历 | `calendar_query` | 查询时间段内日程 | `CalendarQueryArgs` |
| 日历 | `calendar_create` | 创建日历事件 | `CalendarCreateArgs` |
| 邮件 | `email_send` | SMTP 发送邮件（支持 CC） | `EmailSendArgs` |
| 邮件 | `email_read` | IMAP 读取最新邮件 | `EmailReadArgs` |
| 文档 | `document_generate` | 按模板生成 Markdown 文档 | `DocumentGenerateArgs` |
| 文档 | `document_edit` | 批量替换 / 增删段落 | `DocumentEditArgs` |
| 文档 | `document_search` | 关键词 + 类型 + 日期过滤检索 | `DocumentSearchArgs` |
| 会议 | `meeting_schedule` | 创建会议并生成链接 | `MeetingScheduleArgs` |
| 会议 | `meeting_notes` | 生成纪要 + 派生行动项任务 | `MeetingNotesArgs` |
| 会议 | `task_track` | 任务查询 / 更新 / 列表 | `TaskTrackArgs` |
| ERP | `erp_query_tool` | 订单状态 / 库存查询 | `ErpQueryArgs` |

---

## 三、日历技能 `calendar_skill.py`

- **CalendarQuerySkill**：支持 ISO 8601 时间、默认查询未来 1 小时；当前实现返回 mock 数据，生产接入时替换 `mock_events` 的获取逻辑即可。
- **CalendarCreateSkill**：接收 `summary / start_time / end_time / description / attendees`，返回事件 ID 与链接。

示例：
```json
// 调用 calendar_create
{
  "summary": "项目评审",
  "start_time": "2026-05-14T10:00:00Z",
  "end_time":   "2026-05-14T11:00:00Z",
  "attendees":  ["zhangsan@example.com"]
}
```

---

## 四、邮件技能 `email_skill.py`

- **EmailSendSkill**：使用 `aiosmtplib` 异步发送；从 `settings` 读取 `SMTP_HOST / SMTP_PORT / SMTP_USER / SMTP_PASSWORD / EMAIL_SENDER`，默认 `use_tls=True`。
- **EmailReadSkill**：使用内置 `imaplib` 同步读取（⚠️ 注意同步阻塞，生产建议替换为 `aioimaplib` 或线程池），可选 `unread_only` 仅取未读。

> 提示：`.env` 未配置 SMTP/IMAP 时调用会失败并返回结构化 `error`，LLM 可据此提示用户完成配置。

---

## 五、文档技能 `document_skill.py`

内置轻量文档仓库 `DocumentStore`（默认目录 `documents/`）：

- `metadata.json` 维护 id → 元数据映射（标题 / 类型 / 时间 / 格式）。
- 每个文档以 `doc_<timestamp>.md` 单独存盘。

三个技能：

| 技能 | 说明 |
| ---- | ---- |
| `document_generate` | 按 `doc_type`（work_summary / meeting_notes / project_report / contract / other）套用内置 Markdown 模板，持久化到 `documents/` 并返回 doc_id |
| `document_edit` | 通过 `edits: [{type, location, content}]` 执行 `replace / add / delete` |
| `document_search` | 关键词匹配（标题 + 正文），支持 `doc_type / date_from / date_to / max_results` 过滤 |

---

## 六、会议技能 `meeting_skill.py`

内置轻量仓库 `MeetingStore`（默认目录 `meetings/`，双文件：`meetings.json`、`tasks.json`）。

| 技能 | 说明 |
| ---- | ---- |
| `meeting_schedule` | 生成 `mtg_<timestamp>` 会议 ID 与链接；自动保存 attendees、description |
| `meeting_notes` | 基于模板生成纪要（含参会、决策、行动项表格）；将每个 action_item 派生为 `task_<mtg>_<idx>` 存入 tasks |
| `task_track` | `action=query/update/list`；update 时可改 `status / progress`，progress 会被夹到 0-100 |

**生命周期示例**：
1. `meeting_schedule` → 获得 meeting_id 与链接。
2. 会议结束调用 `meeting_notes`，提交要点与 `action_items`。
3. 负责人通过 `task_track(update)` 推进任务。
4. 管理者通过 `task_track(list, status="pending")` 查看待办。

---

## 七、ERP 技能 `erp_skill.py`

`ErpSkill.name = "erp_query_tool"`，支持两种 `query_type`：

- `order_status`：必须传 `order_id`，示例返回 `{status: "Shipped", eta: "2026-05-15"}`。
- `inventory`：必须传 `product_code`，示例返回 `{stock: 150, warehouse: "WH-A"}`。

> 当前为 Mock 数据，预留了 `from app.services.erp_client import erp_client` 的注入点，接入真实 ERP 时替换即可。

---

## 八、技能运行时流程

```
LLM 解析用户意图
      │
      ▼
  tool_calls = [{name, args, id}]
      │
      ▼
AgentGraph.execute_tools
      │   tools_map[name].ainvoke(args)
      ▼
BaseSkill._arun
      │   (try/except + 日志)
      ▼
Concrete.execute_skill(**args)
      │
      ▼
Dict 结果 → ToolMessage → 回到 agent 节点
```

---

## 九、最佳实践

1. **name 全局唯一**：不要在多个技能里重复命名，否则注册中心会互相覆盖。
2. **description 面向 LLM**：写清楚"何时使用"+"需要的参数"，直接影响意图识别准确率。
3. **args_schema 必写**：通过 `pydantic` 显式声明参数，才能让 LLM 生成正确的 `tool_calls`。
4. **返回结构化**：`{"status": "success/error", "data": ..., "message": ...}`，便于后续节点判断。
5. **异步优先**：复用 `execute_skill` 的 async 语义，避免阻塞事件循环。
