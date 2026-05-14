from typing import Dict, List, Type
from apps.skills.base import BaseSkill, BaseTool, Optional
import logging

logger = logging.getLogger(__name__)


class SkillRegistry:
    """
    单例模式的技能注册中心。
    负责管理所有可用的 Skill 实例，供 LangGraph 动态加载。
    """
    _instance = None
    _skills: Dict[str, BaseSkill] = {}

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(SkillRegistry, cls).__new__(cls)
        return cls._instance

    @classmethod
    def register(cls, skill_class: Type[BaseSkill]) -> Type[BaseSkill]:
        """
        装饰器：注册技能类。
        用法: @SkillRegistry.register
              class MySkill(BaseSkill): ...
        """
        # 实例化技能（假设无参初始化，或从配置加载）
        try:
            skill_instance = skill_class()
            cls._skills[skill_instance.name] = skill_instance
            logger.info(f"Registered skill: {skill_instance.name}")
        except Exception as e:
            logger.error(f"Failed to register skill {skill_class.__name__}: {e}")

        return skill_class

    @classmethod
    def get_all_tools(cls) -> List[BaseTool]:
        """
        获取所有已注册的技能实例列表。
        用于传递给 LangGraph 的 ToolNode 或 AgentExecutor。
        """
        return list(cls._skills.values())

    @classmethod
    def get_tool_by_name(cls, name: str) -> Optional[BaseTool]:
        """
        根据名称获取特定技能。
        """
        return cls._skills.get(name)
