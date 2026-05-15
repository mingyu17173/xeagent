from .base import BaseSkill
from .knowledge_base.kd_skill import KnowledgeBaseSkill

# 技能注册表（Agent 自动加载）
SKILL_REGISTRY = {
    "knowledge_base_chat": KnowledgeBaseSkill
}

__all__ = ["BaseSkill", "SKILL_REGISTRY"]