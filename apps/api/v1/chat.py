from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from langchain_core.messages import HumanMessage, AIMessage
import uuid
from utils.logger import logger

from apps.services.memory_store import MemoryStore
from apps.services.auth import auth_service

router = APIRouter(prefix="/chat", tags=["chat"])


class ChatRequest(BaseModel):
    message: str = Field(..., description="用户输入的消息")
    session_id: Optional[str] = Field(None, description="会话ID，不提供则自动生成")


class ChatResponse(BaseModel):
    session_id: str
    message: str
    tools_used: Optional[List[str]] = None


memory_store = MemoryStore()


@router.post("/", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    http_request: Request
):
    """
    处理用户对话请求
    """
    session_id = request.session_id or str(uuid.uuid4())

    logger.info(f"Chat request: {request.message}, session: {session_id}")

    memory_store.add_short_term("user", request.message)

    try:
        from apps.core.graph import AgentGraph
        from apps.skills.registry import SkillRegistry
        from apps.utils.config import settings
        from langchain_openai import ChatOpenAI
        
        # 必须导入所有技能文件，确保技能被注册到 SkillRegistry
        from apps.skills.calendar_skill import CalendarQuerySkill, CalendarCreateSkill
        from apps.skills.email_skill import EmailSendSkill, EmailReadSkill
        from apps.skills.erp_skill import ErpSkill
        from apps.skills.document_skill import DocumentGenerateSkill, DocumentEditSkill, DocumentSearchSkill
        from apps.skills.meeting_skill import (
            MeetingScheduleSkill,
            MeetingNotesSkill,
            TaskTrackSkill,
            MeetingReminderSkill,
        )
        from apps.skills.knowledge_base.kd_skill import KnowledgeBaseSkill

        llm = ChatOpenAI(
            model=settings.OPENAI_MODEL,
            api_key=settings.OPENAI_API_KEY,
            base_url=settings.OPENAI_BASE_URL
        )

        tools = SkillRegistry.get_all_tools()
        logger.info(f"Loaded {len(tools)} tools: {[t.name for t in tools]}")

        graph = AgentGraph(llm=llm, tools=tools, memory_store=memory_store)

        input_data = {
            "messages": [HumanMessage(content=request.message)],
            "session_id": session_id
        }

        result = graph.invoke(input_data)

        response_message = ""
        tools_used = []

        if result.get("messages"):
            last_message = result["messages"][-1]
            if hasattr(last_message, "content"):
                response_message = last_message.content
            if hasattr(last_message, "tool_calls"):
                for tc in last_message.tool_calls:
                    tools_used.append(tc.get("name", "unknown"))

        memory_store.add_short_term("assistant", response_message)

        return ChatResponse(
            session_id=session_id,
            message=response_message,
            tools_used=tools_used if tools_used else None
        )

    except Exception as e:
        logger.error(f"Chat error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history/{session_id}")
async def get_chat_history(session_id: str):
    """
    获取指定会话的历史记录
    """
    history = memory_store.short_term.get_history()
    return {"session_id": session_id, "history": history}


@router.delete("/history/{session_id}")
async def clear_chat_history(session_id: str):
    """
    清除指定会话的历史记录
    """
    memory_store.clear_short_term()
    return {"message": "Chat history cleared", "session_id": session_id}
