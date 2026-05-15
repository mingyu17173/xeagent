from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from apps.skills.registry import SkillRegistry
# 触发 KnowledgeBaseSkill 注册到 SkillRegistry
from apps.skills.knowledge_base.kd_skill import KnowledgeBaseSkill  # noqa: F401
from apps.utils.logger import logger

router = APIRouter(prefix="/kb", tags=["知识库客服系统"])


class KBChatReq(BaseModel):
    kb_id: int = Field(..., description="知识库ID")
    question: str = Field(..., description="用户问题")


class ImportTextReq(BaseModel):
    kb_id: int = Field(..., description="知识库ID")
    content: str = Field(..., description="导入文本内容")


@router.post("/chat")
async def kb_chat(req: KBChatReq):
    """知识库客服问答接口（Vue前端直接调用）"""
    skill = SkillRegistry.get_tool_by_name("knowledge_base_chat")
    if not skill:
        raise HTTPException(status_code=500, detail="knowledge_base_chat skill 未注册")

    try:
        result = await skill.ainvoke({"kb_id": req.kb_id, "question": req.question})
        return {"code": 200, "data": result}
    except Exception as e:
        logger.error(f"KB chat error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/import")
async def import_knowledge(req: ImportTextReq):
    """导入知识库文本接口"""
    try:
        from apps.skills.knowledge_base.vector_store import KBVectorStore
        vs = KBVectorStore(req.kb_id)
        vs.add_text(req.content)
        return {"code": 200, "msg": "知识库导入成功"}
    except ImportError as e:
        logger.error(f"知识库依赖缺失: {e}")
        raise HTTPException(
            status_code=500,
            detail="知识库依赖未安装，请安装 langchain-community / chromadb / sentence-transformers",
        )
    except Exception as e:
        logger.error(f"KB import error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
