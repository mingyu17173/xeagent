from fastapi import APIRouter
from apps.api.v1 import chat, chat_simple, tasks, kb_chat

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(chat.router)
api_router.include_router(chat_simple.router)
api_router.include_router(tasks.router)
api_router.include_router(kb_chat.router)
