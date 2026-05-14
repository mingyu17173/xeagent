from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
import logging

from apps.skills.registry import SkillRegistry

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/tasks", tags=["tasks"])


class SkillExecuteRequest(BaseModel):
    skill_name: str = Field(..., description="技能名称")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="技能执行参数")


class SkillExecuteResponse(BaseModel):
    skill_name: str
    status: str
    result: Any
    message: Optional[str] = None


@router.post("/execute", response_model=SkillExecuteResponse)
async def execute_skill(request: SkillExecuteRequest):
    """
    直接执行指定的技能
    """
    logger.info(f"Executing skill: {request.skill_name} with params: {request.parameters}")

    skill = SkillRegistry.get_tool_by_name(request.skill_name)
    if not skill:
        raise HTTPException(status_code=404, detail=f"Skill '{request.skill_name}' not found")

    try:
        result = await skill.ainvoke(request.parameters)
        return SkillExecuteResponse(
            skill_name=request.skill_name,
            status="success",
            result=result
        )
    except Exception as e:
        logger.error(f"Skill execution failed: {e}", exc_info=True)
        return SkillExecuteResponse(
            skill_name=request.skill_name,
            status="error",
            result=None,
            message=str(e)
        )


@router.get("/list")
async def list_skills():
    """
    列出所有可用的技能
    """
    tools = SkillRegistry.get_all_tools()
    return {
        "count": len(tools),
        "skills": [
            {
                "name": tool.name,
                "description": tool.description,
                "args_schema": tool.args_schema.schema() if hasattr(tool, "args_schema") and tool.args_schema else None
            }
            for tool in tools
        ]
    }


@router.get("/{skill_name}")
async def get_skill_info(skill_name: str):
    """
    获取指定技能的信息
    """
    skill = SkillRegistry.get_tool_by_name(skill_name)
    if not skill:
        raise HTTPException(status_code=404, detail=f"Skill '{skill_name}' not found")

    return {
        "name": skill.name,
        "description": skill.description,
        "args_schema": skill.args_schema.schema() if hasattr(skill, "args_schema") and skill.args_schema else None
    }
