from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime, timedelta, timezone
from apps.skills.base import BaseSkill
from apps.skills.registry import SkillRegistry
import logging

logger = logging.getLogger(__name__)


# 假设存在一个异步日历客户端服务，实际项目中需注入真实实现
# from app.services.calendar_client import get_calendar_client

class CalendarQueryArgs(BaseModel):
    """日历查询参数"""
    start_time: Optional[str] = Field(None,
                                      description="开始时间 (ISO 8601 格式, e.g., 2026-05-12T10:00:00Z)。默认为当前时间。")
    end_time: Optional[str] = Field(None, description="结束时间 (ISO 8601 格式)。默认为开始时间后1小时。")
    max_results: int = Field(5, description="最大返回事件数量", ge=1, le=20)


class CalendarCreateArgs(BaseModel):
    """日历创建参数"""
    summary: str = Field(..., description="会议标题")
    start_time: str = Field(..., description="开始时间 (ISO 8601 格式)")
    end_time: str = Field(..., description="结束时间 (ISO 8601 格式)")
    description: Optional[str] = Field(None, description="会议描述或备注")
    attendees: Optional[List[str]] = Field(None, description="参会者邮箱列表")


@SkillRegistry.register
class CalendarQuerySkill(BaseSkill):
    """专门用于查询日历事件的技能"""
    name: str = "calendar_query"
    description: str = "查询指定时间段内的日历事件。用于回答'我接下来有什么安排'或'某段时间是否空闲'。"
    args_schema: type[BaseModel] = CalendarQueryArgs

    async def execute_skill(self, start_time: Optional[str] = None, end_time: Optional[str] = None,
                            max_results: int = 5) -> Dict[str, Any]:
        try:
            # 解析时间，默认查询未来1小时
            now = datetime.now(timezone.utc)
            start_dt = datetime.fromisoformat(start_time.replace('Z', '+00:00')) if start_time else now
            if not end_time:
                end_dt = start_dt + timedelta(hours=1)
            else:
                end_dt = datetime.fromisoformat(end_time.replace('Z', '+00:00'))

            logger.info(f"Querying calendar from {start_dt} to {end_dt}")

            # 模拟调用底层日历服务
            # events = await get_calendar_client().list_events(start_dt, end_dt, max_results)

            # 模拟返回数据
            mock_events = [
                {
                    "summary": "团队周会",
                    "start": {"dateTime": "2026-05-12T10:00:00Z"},
                    "end": {"dateTime": "2026-05-12T11:00:00Z"}
                },
                {
                    "summary": "产品评审",
                    "start": {"dateTime": "2026-05-12T14:00:00Z"},
                    "end": {"dateTime": "2026-05-12T15:30:00Z"}
                }
            ]

            return {
                "status": "success",
                "events": mock_events[:max_results],
                "message": f"Found {len(mock_events)} events."
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}


@SkillRegistry.register
class CalendarCreateSkill(BaseSkill):
    """专门用于创建日历事件的技能"""
    name: str = "calendar_create"
    description: str = "在日历中创建新事件。需要提供标题、开始时间、结束时间。可选提供描述和参会者。"
    args_schema: type[BaseModel] = CalendarCreateArgs

    async def execute_skill(self, summary: str, start_time: str, end_time: str, description: Optional[str] = None,
                            attendees: Optional[List[str]] = None) -> Dict[str, Any]:
        try:
            logger.info(f"Creating event: {summary} from {start_time} to {end_time}")

            # 模拟调用底层日历服务
            # event_id = await get_calendar_client().create_event(...)

            return {
                "status": "success",
                "event_id": "evt_123456789",
                "message": f"Event '{summary}' created successfully.",
                "link": "https://calendar.example.com/event/evt_123456789"
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}
