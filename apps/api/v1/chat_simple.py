from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
import uuid
import logging

from apps.services.memory_store import MemoryStore
from apps.services.auth import auth_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/chat", tags=["chat"])


class ChatRequest(BaseModel):
    message: str = Field(..., description="用户输入的消息")
    session_id: Optional[str] = Field(None, description="会话ID，不提供则自动生成")


class ChatResponse(BaseModel):
    session_id: str
    message: str
    tools_used: Optional[List[str]] = None


memory_store = MemoryStore()


@router.post("/simple", response_model=ChatResponse)
async def chat_simple(
    request: ChatRequest,
    http_request: Request
):
    """
    简化版聊天接口（不使用 LangGraph）
    """
    session_id = request.session_id or str(uuid.uuid4())

    logger.info(f"Chat request: {request.message}, session: {session_id}")

    memory_store.add_short_term("user", request.message)

    try:
        from apps.utils.config import settings
        from langchain_openai import ChatOpenAI

        llm = ChatOpenAI(
            model=settings.OPENAI_MODEL,
            api_key=settings.OPENAI_API_KEY,
            base_url=settings.OPENAI_BASE_URL
        )

        # 直接调用 LLM
        response = llm.invoke(request.message)
        response_message = response.content

        memory_store.add_short_term("assistant", response_message)

        return ChatResponse(
            session_id=session_id,
            message=response_message,
            tools_used=None
        )

    except Exception as e:
        logger.error(f"Chat error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
