import os
import sys
import logging
from contextlib import asynccontextmanager
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app):
    logger.info("Starting OpenSoul Agent...")
    from apps.skills.registry import SkillRegistry
    from apps.skills.calendar_skill import CalendarQuerySkill, CalendarCreateSkill
    from apps.skills.email_skill import EmailSendSkill, EmailReadSkill
    from apps.skills.erp_skill import ErpSkill
    from apps.skills.document_skill import DocumentGenerateSkill, DocumentEditSkill, DocumentSearchSkill
    from apps.skills.meeting_skill import MeetingScheduleSkill, MeetingNotesSkill, TaskTrackSkill

    logger.info(f"Registered skills: {list(SkillRegistry._skills.keys())}")
    logger.info("OpenSoul Agent is running. Ready for interaction.")
    yield
    logger.info("Shutting down OpenSoul Agent...")


def create_app():
    from fastapi import FastAPI
    from fastapi.middleware.cors import CORSMiddleware
    from apps.api import api_router

    app = FastAPI(
        title="OpenSoul Agent API",
        description="企业级办公智能Agent系统API",
        version="1.0.0",
        lifespan=lifespan
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(api_router)

    @app.get("/")
    async def root():
        return {
            "name": "OpenSoul Agent",
            "version": "1.0.0",
            "status": "running"
        }

    @app.get("/health")
    async def health():
        return {"status": "healthy"}

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn
    from apps.utils.config import settings

    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )
