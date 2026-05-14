import pytest
import asyncio
from unittest.mock import MagicMock, AsyncMock, patch

from apps.skills.base import BaseSkill
from apps.skills.registry import SkillRegistry
from apps.skills.calendar_skill import CalendarQuerySkill, CalendarCreateSkill
from apps.skills.email_skill import EmailSendSkill, EmailReadSkill
from apps.skills.erp_skill import ErpSkill
from apps.skills.document_skill import DocumentGenerateSkill, DocumentEditSkill, DocumentSearchSkill
from apps.skills.meeting_skill import MeetingScheduleSkill, MeetingNotesSkill, TaskTrackSkill


class TestSkillRegistry:
    """技能注册中心测试"""

    def test_register_skill(self):
        class TestSkill(BaseSkill):
            name: str = "test_skill"
            description: str = "A test skill"

            async def execute_skill(self, **kwargs):
                return {"status": "success"}

        SkillRegistry.register(TestSkill)
        assert "test_skill" in SkillRegistry._skills

    def test_get_tool_by_name(self):
        skill = SkillRegistry.get_tool_by_name("calendar_query")
        assert skill is not None
        assert skill.name == "calendar_query"

    def test_get_all_tools(self):
        tools = SkillRegistry.get_all_tools()
        assert len(tools) > 0


class TestCalendarSkills:
    """日历技能测试"""

    @pytest.fixture
    def calendar_query_skill(self):
        return CalendarQuerySkill()

    @pytest.fixture
    def calendar_create_skill(self):
        return CalendarCreateSkill()

    @pytest.mark.asyncio
    async def test_calendar_query(self, calendar_query_skill):
        result = await calendar_query_skill.execute_skill(
            max_results=5
        )
        assert result["status"] == "success"
        assert "events" in result

    @pytest.mark.asyncio
    async def test_calendar_create(self, calendar_create_skill):
        result = await calendar_create_skill.execute_skill(
            summary="Test Meeting",
            start_time="2026-05-12T10:00:00Z",
            end_time="2026-05-12T11:00:00Z"
        )
        assert result["status"] == "success"
        assert "event_id" in result


class TestEmailSkills:
    """邮件技能测试"""

    @pytest.fixture
    def email_send_skill(self):
        return EmailSendSkill()

    @pytest.fixture
    def email_read_skill(self):
        return EmailReadSkill()

    @pytest.mark.asyncio
    async def test_email_send_with_mock(self, email_send_skill):
        with patch("aiosmtplib.send", new_callable=AsyncMock):
            result = await email_send_skill.execute_skill(
                to="test@example.com",
                subject="Test Subject",
                body="Test Body"
            )
            assert result["status"] == "success"


class TestErpSkill:
    """ERP技能测试"""

    @pytest.fixture
    def erp_skill(self):
        return ErpSkill()

    @pytest.mark.asyncio
    async def test_erp_order_query(self, erp_skill):
        result = await erp_skill.execute_skill(
            query_type="order_status",
            order_id="ORD-12345"
        )
        assert result["status"] == "success"
        assert result["data"]["order_id"] == "ORD-12345"

    @pytest.mark.asyncio
    async def test_erp_inventory_query(self, erp_skill):
        result = await erp_skill.execute_skill(
            query_type="inventory",
            product_code="PROD-001"
        )
        assert result["status"] == "success"
        assert result["data"]["product_code"] == "PROD-001"

    @pytest.mark.asyncio
    async def test_erp_missing_params(self, erp_skill):
        result = await erp_skill.execute_skill(
            query_type="order_status"
        )
        assert "error" in result


class TestDocumentSkills:
    """文档技能测试"""

    @pytest.fixture
    def doc_generate_skill(self):
        return DocumentGenerateSkill()

    @pytest.fixture
    def doc_search_skill(self):
        return DocumentSearchSkill()

    @pytest.mark.asyncio
    async def test_document_generate(self, doc_generate_skill):
        result = await doc_generate_skill.execute_skill(
            doc_type="work_summary",
            title="周报",
            content="本周完成了xxx工作"
        )
        assert result["status"] == "success"
        assert "doc_id" in result
        assert "content" in result

    @pytest.mark.asyncio
    async def test_document_search(self, doc_search_skill):
        result = await doc_search_skill.execute_skill(
            query="测试"
        )
        assert result["status"] == "success"
        assert "results" in result


class TestMeetingSkills:
    """会议技能测试"""

    @pytest.fixture
    def meeting_schedule_skill(self):
        return MeetingScheduleSkill()

    @pytest.fixture
    def task_track_skill(self):
        return TaskTrackSkill()

    @pytest.mark.asyncio
    async def test_meeting_schedule(self, meeting_schedule_skill):
        result = await meeting_schedule_skill.execute_skill(
            title="项目评审会",
            start_time="2026-05-12T10:00:00Z",
            end_time="2026-05-12T11:00:00Z",
            attendees=["user1@example.com"]
        )
        assert result["status"] == "success"
        assert "meeting_id" in result
        assert "meeting_link" in result

    @pytest.mark.asyncio
    async def test_task_track_list(self, task_track_skill):
        result = await task_track_skill.execute_skill(
            action="list"
        )
        assert result["status"] == "success"
        assert "tasks" in result


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
