import logging
import json
import os
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from apps.skills.base import BaseSkill
from apps.skills.registry import SkillRegistry
from utils.logger import logger
from datetime import datetime, timedelta


class MeetingScheduleArgs(BaseModel):
    """会议安排参数"""
    title: str = Field(..., description="会议标题")
    start_time: str = Field(..., description="开始时间 (ISO 8601 格式)")
    end_time: str = Field(..., description="结束时间 (ISO 8601 格式)")
    description: Optional[str] = Field(None, description="会议描述")
    attendees: List[str] = Field(default_factory=list, description="参会者邮箱列表")
    meeting_link: Optional[str] = Field(None, description="会议链接")


class MeetingNotesArgs(BaseModel):
    """会议纪要生成参数"""
    meeting_id: str = Field(..., description="会议ID")
    content: str = Field(..., description="会议讨论内容或要点")
    decisions: Optional[List[str]] = Field(default_factory=list, description="关键决策")
    action_items: Optional[List[Dict[str, str]]] = Field(default_factory=list, description="行动项: [{'task': '任务描述', 'assignee': '负责人', 'due_date': '截止日期'}]")


class TaskTrackArgs(BaseModel):
    """任务跟踪参数"""
    task_id: Optional[str] = Field(None, description="任务ID（查询时必填）")
    action: str = Field(..., description="操作类型: 'query', 'update', 'list'")
    status: Optional[str] = Field(None, description="任务状态: 'pending', 'in_progress', 'completed'")
    progress: Optional[int] = Field(None, description="进度百分比 0-100")


class MeetingReminderArgs(BaseModel):
    """会议智能提醒参数"""
    action: str = Field(
        "list_upcoming",
        description="操作类型: 'list_upcoming'(查询即将开始会议) | 'send_reminder'(生成提醒文案)"
    )
    minutes_before: int = Field(
        15,
        description="提醒提前量（分钟），默认15分钟",
        ge=1,
        le=1440,
    )
    meeting_id: Optional[str] = Field(
        None,
        description="会议ID（send_reminder 动作必填）",
    )


class MeetingStore:
    """会议数据存储（模拟）"""
    def __init__(self, storage_path: str = "meetings"):
        self.storage_path = storage_path
        self.meetings_file = os.path.join(storage_path, "meetings.json")
        self.tasks_file = os.path.join(storage_path, "tasks.json")
        self._ensure_storage()
        self._load_data()

    def _ensure_storage(self):
        if not os.path.exists(self.storage_path):
            os.makedirs(self.storage_path)

    def _load_data(self):
        try:
            if os.path.exists(self.meetings_file):
                with open(self.meetings_file, 'r', encoding='utf-8') as f:
                    self.meetings = json.load(f)
            else:
                self.meetings = {}
        except Exception:
            self.meetings = {}

        try:
            if os.path.exists(self.tasks_file):
                with open(self.tasks_file, 'r', encoding='utf-8') as f:
                    self.tasks = json.load(f)
            else:
                self.tasks = {}
        except Exception:
            self.tasks = {}

    def _save_meetings(self):
        try:
            with open(self.meetings_file, 'w', encoding='utf-8') as f:
                json.dump(self.meetings, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"Failed to save meetings: {e}")

    def _save_tasks(self):
        try:
            with open(self.tasks_file, 'w', encoding='utf-8') as f:
                json.dump(self.tasks, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"Failed to save tasks: {e}")

    def save_meeting(self, meeting_id: str, meeting_data: Dict[str, Any]):
        self.meetings[meeting_id] = meeting_data
        self._save_meetings()

    def get_meeting(self, meeting_id: str) -> Optional[Dict[str, Any]]:
        return self.meetings.get(meeting_id)

    def list_meetings(self) -> List[Dict[str, Any]]:
        return list(self.meetings.values())

    def save_task(self, task_id: str, task_data: Dict[str, Any]):
        self.tasks[task_id] = task_data
        self._save_tasks()

    def get_task(self, task_id: str) -> Optional[Dict[str, Any]]:
        return self.tasks.get(task_id)

    def list_tasks(self, meeting_id: Optional[str] = None) -> List[Dict[str, Any]]:
        if meeting_id:
            return [t for t in self.tasks.values() if t.get("meeting_id") == meeting_id]
        return list(self.tasks.values())


_meeting_store = MeetingStore()


@SkillRegistry.register
class MeetingScheduleSkill(BaseSkill):
    """会议安排技能"""
    name: str = "meeting_schedule"
    description: str = "协助用户完成会议的全流程安排，包括会议时间确定、参会人员邀请、会议资料准备、会议链接生成等。"
    args_schema: type[BaseModel] = MeetingScheduleArgs

    async def execute_skill(self, title: str, start_time: str, end_time: str,
                           description: Optional[str] = None, attendees: Optional[List[str]] = None,
                           meeting_link: Optional[str] = None) -> Dict[str, Any]:
        try:
            logger.info(f"Scheduling meeting: {title} from {start_time} to {end_time}")

            meeting_id = f"mtg_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

            if not meeting_link:
                meeting_link = f"https://meeting.example.com/{meeting_id}"

            meeting_data = {
                "meeting_id": meeting_id,
                "title": title,
                "start_time": start_time,
                "end_time": end_time,
                "description": description or "",
                "attendees": attendees or [],
                "meeting_link": meeting_link,
                "status": "scheduled",
                "created_at": datetime.now().isoformat()
            }

            _meeting_store.save_meeting(meeting_id, meeting_data)

            return {
                "status": "success",
                "meeting_id": meeting_id,
                "meeting_link": meeting_link,
                "attendees": attendees,
                "message": f"Meeting '{title}' scheduled successfully."
            }
        except Exception as e:
            logger.error(f"Failed to schedule meeting: {e}")
            return {"status": "error", "message": str(e)}


@SkillRegistry.register
class MeetingNotesSkill(BaseSkill):
    """会议纪要生成技能"""
    name: str = "meeting_notes"
    description: str = "自动生成会议纪要，记录会议内容、关键决策和行动项，并发送给参会人员。"
    args_schema: type[BaseModel] = MeetingNotesArgs

    async def execute_skill(self, meeting_id: str, content: str,
                           decisions: Optional[List[str]] = None,
                           action_items: Optional[List[Dict[str, str]]] = None) -> Dict[str, Any]:
        try:
            logger.info(f"Generating notes for meeting: {meeting_id}")

            meeting = _meeting_store.get_meeting(meeting_id)
            if not meeting:
                return {"status": "error", "message": f"Meeting {meeting_id} not found"}

            notes_content = self._generate_notes_content(meeting, content, decisions, action_items)

            meeting["notes"] = notes_content
            meeting["decisions"] = decisions or []
            meeting["action_items"] = action_items or []
            meeting["notes_generated_at"] = datetime.now().isoformat()

            _meeting_store.save_meeting(meeting_id, meeting)

            saved_tasks = []
            if action_items:
                for idx, item in enumerate(action_items):
                    task_id = f"task_{meeting_id}_{idx}"
                    task_data = {
                        "task_id": task_id,
                        "meeting_id": meeting_id,
                        "task": item.get("task", ""),
                        "assignee": item.get("assignee", ""),
                        "due_date": item.get("due_date", ""),
                        "status": "pending",
                        "progress": 0,
                        "created_at": datetime.now().isoformat()
                    }
                    _meeting_store.save_task(task_id, task_data)
                    saved_tasks.append(task_id)

            return {
                "status": "success",
                "meeting_id": meeting_id,
                "notes": notes_content,
                "action_tasks": saved_tasks,
                "message": "Meeting notes generated and distributed successfully."
            }
        except Exception as e:
            logger.error(f"Failed to generate meeting notes: {e}")
            return {"status": "error", "message": str(e)}

    def _generate_notes_content(self, meeting: Dict[str, Any], content: str,
                                decisions: Optional[List[str]], action_items: Optional[List[Dict[str, str]]]) -> str:
        notes = f"""# {meeting['title']} 会议纪要

**会议ID**: {meeting['meeting_id']}
**时间**: {meeting['start_time']} - {meeting['end_time']}
**参会人员**: {', '.join(meeting.get('attendees', [])) or '未指定'}

---

## 会议内容

{content}

"""

        if decisions:
            notes += "## 关键决策\n\n"
            for i, decision in enumerate(decisions, 1):
                notes += f"{i}. {decision}\n"
            notes += "\n"

        if action_items:
            notes += "## 行动项\n\n"
            notes += "| 任务 | 负责人 | 截止日期 | 状态 |\n"
            notes += "|------|--------|----------|------|\n"
            for item in action_items:
                notes += f"| {item.get('task', '-')} | {item.get('assignee', '-')} | {item.get('due_date', '-')} | 待处理 |\n"
            notes += "\n"

        notes += f"---\n*生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}*"
        return notes


@SkillRegistry.register
class TaskTrackSkill(BaseSkill):
    """任务跟踪技能"""
    name: str = "task_track"
    description: str = "对会议中分配的任务进行跟踪，定期提醒任务负责人，更新任务进度，确保任务按时完成。"
    args_schema: type[BaseModel] = TaskTrackArgs

    async def execute_skill(self, task_id: Optional[str] = None, action: str = "list",
                           status: Optional[str] = None, progress: Optional[int] = None) -> Dict[str, Any]:
        try:
            logger.info(f"Task track action: {action}, task_id: {task_id}")

            if action == "query":
                if not task_id:
                    return {"status": "error", "message": "task_id is required for query action"}
                task = _meeting_store.get_task(task_id)
                if not task:
                    return {"status": "error", "message": f"Task {task_id} not found"}
                return {"status": "success", "task": task}

            elif action == "update":
                if not task_id:
                    return {"status": "error", "message": "task_id is required for update action"}
                task = _meeting_store.get_task(task_id)
                if not task:
                    return {"status": "error", "message": f"Task {task_id} not found"}
                if status:
                    task["status"] = status
                if progress is not None:
                    task["progress"] = max(0, min(100, progress))
                task["updated_at"] = datetime.now().isoformat()
                _meeting_store.save_task(task_id, task)
                return {"status": "success", "task": task, "message": "Task updated successfully."}

            elif action == "list":
                tasks = _meeting_store.list_tasks()
                if status:
                    tasks = [t for t in tasks if t.get("status") == status]
                return {"status": "success", "tasks": tasks, "count": len(tasks)}

            else:
                return {"status": "error", "message": f"Unknown action: {action}"}
        except Exception as e:
            logger.error(f"Failed to track task: {e}")
            return {"status": "error", "message": str(e)}


@SkillRegistry.register
class MeetingReminderSkill(BaseSkill):
    """会议智能提醒技能：查询即将开始的会议，或为指定会议生成提醒文案。"""

    name: str = "meeting_reminder"
    description: str = (
        "会议智能提醒。可查询未来一段时间内即将开始的会议（list_upcoming），"
        "或为指定会议生成可推送的提醒文案（send_reminder）。"
    )
    args_schema: type[BaseModel] = MeetingReminderArgs

    async def execute_skill(
        self,
        action: str = "list_upcoming",
        minutes_before: int = 15,
        meeting_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        try:
            now = datetime.now()
            window_end = now + timedelta(minutes=minutes_before)

            if action == "list_upcoming":
                upcoming = []
                for m in _meeting_store.list_meetings():
                    start_str = m.get("start_time")
                    if not start_str:
                        continue
                    try:
                        start_dt = datetime.fromisoformat(start_str.replace("Z", "+00:00"))
                        # 去除时区以便与 now 比较
                        if start_dt.tzinfo is not None:
                            start_dt = start_dt.replace(tzinfo=None)
                    except Exception:
                        continue
                    if now <= start_dt <= window_end and m.get("status") != "cancelled":
                        upcoming.append({
                            "meeting_id": m.get("meeting_id"),
                            "title": m.get("title"),
                            "start_time": m.get("start_time"),
                            "attendees": m.get("attendees", []),
                            "meeting_link": m.get("meeting_link"),
                            "minutes_until_start": int((start_dt - now).total_seconds() // 60),
                        })
                upcoming.sort(key=lambda x: x.get("start_time") or "")
                return {
                    "status": "success",
                    "count": len(upcoming),
                    "meetings": upcoming,
                    "message": f"未来 {minutes_before} 分钟内共 {len(upcoming)} 场会议。",
                }

            elif action == "send_reminder":
                if not meeting_id:
                    return {"status": "error", "message": "send_reminder 需要提供 meeting_id"}
                meeting = _meeting_store.get_meeting(meeting_id)
                if not meeting:
                    return {"status": "error", "message": f"Meeting {meeting_id} not found"}

                attendees = meeting.get("attendees", []) or []
                reminder_text = (
                    f"会议提醒：《{meeting.get('title')}》将于 {meeting.get('start_time')} 开始。\n"
                    f"会议链接：{meeting.get('meeting_link') or '未提供'}\n"
                    f"参会人：{', '.join(attendees) if attendees else '未指定'}\n"
                    f"请提前准备并准时参加。"
                )

                meeting.setdefault("reminders", []).append({
                    "sent_at": now.isoformat(),
                    "minutes_before": minutes_before,
                    "recipients": attendees,
                })
                _meeting_store.save_meeting(meeting_id, meeting)

                return {
                    "status": "success",
                    "meeting_id": meeting_id,
                    "recipients": attendees,
                    "reminder_text": reminder_text,
                    "message": "提醒文案已生成，可配合 email_send 技能推送。",
                }

            else:
                return {"status": "error", "message": f"Unknown action: {action}"}
        except Exception as e:
            logger.error(f"Failed to handle meeting reminder: {e}", exc_info=True)
            return {"status": "error", "message": str(e)}
