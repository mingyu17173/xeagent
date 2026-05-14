from typing import Any, Dict, Optional, Type
from langchain_core.tools import BaseTool
from pydantic import BaseModel, Field
import logging

logger = logging.getLogger(__name__)


class BaseSkill(BaseTool):
    """
    所有 Office Agent 技能的抽象基类。
    继承自 LangChain 的 BaseTool，确保兼容 LangGraph 的工具调用机制。
    """

    # 默认配置，子类可覆盖
    return_direct: bool = False

    def __init__(self, **kwargs: Any):
        super().__init__(**kwargs)

    async def _arun(self, **kwargs: Any) -> Any:
        """
        异步执行技能的核心逻辑。
        所有具体技能必须实现此方法（或同步的 _run）。
        此处提供统一的错误处理和日志记录框架。
        """
        try:
            logger.info(f"Executing skill: {self.name} with args: {kwargs}")
            result = await self.execute_skill(**kwargs)
            logger.info(f"Skill {self.name} executed successfully.")
            return result
        except Exception as e:
            logger.error(f"Error executing skill {self.name}: {str(e)}", exc_info=True)
            # 返回结构化错误信息，便于 LLM 理解并尝试重试或告知用户
            return {"error": f"Skill execution failed: {str(e)}"}

    def _run(self, **kwargs: Any) -> Any:
        """
        同步执行入口。默认抛出异常，强制子类使用异步或显式实现同步逻辑。
        在 FastAPI + LangGraph 异步流式场景下，主要依赖 _arun。
        """
        raise NotImplementedError("Please use async execution via _arun for better performance.")

    async def execute_skill(self, **kwargs: Any) -> Any:
        """
        子类必须实现的具体业务逻辑方法。
        将实际的业务代码与框架层面的错误处理解耦。
        """
        raise NotImplementedError("Subclasses must implement execute_skill method.")

    @property
    def schema(self) -> Dict[str, Any]:
        """
        获取工具的 JSON Schema，用于 LLM 理解参数结构。
        BaseTool 已自动处理，此处仅做预留扩展。
        """
        return super().args_schema.schema() if self.args_schema else {}
