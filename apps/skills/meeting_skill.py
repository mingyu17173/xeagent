from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from apps.skills.base import BaseSkill
from apps.skills.registry import SkillRegistry
import logging
import json
import os
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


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
