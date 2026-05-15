from typing import Any, Dict, Type
from pydantic import BaseModel
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser

from apps.utils.config import settings
from apps.utils.logger import logger
from apps.skills.base import BaseSkill
from apps.skills.registry import SkillRegistry
from apps.skills.knowledge_base.schema import KBChatParams, KBChatResult


# 严格防幻觉 Prompt（核心）
_KB_PROMPT = PromptTemplate.from_template("""
你是企业内部智能客服，只能使用给定知识库内容回答，绝对禁止编造、禁止联想、禁止回答知识库以外内容。

【知识库参考内容】
{context}

【用户问题】
{question}

回答规则：
1. 仅根据上面知识库内容回答
2. 如果知识库内容为空、或者不足以回答问题，直接回复：抱歉，知识库中暂无相关答案
3. 回答简洁、通顺、专业
4. 绝对不允许编造信息
""")

# 模块级懒加载链，避开 BaseTool(pydantic v1) 字段校验冲突
_chain_singleton = None


def _get_chain():
    global _chain_singleton
    if _chain_singleton is None:
        llm = ChatOpenAI(
            api_key=settings.OPENAI_API_KEY,
            base_url=settings.OPENAI_BASE_URL,
            model=settings.OPENAI_MODEL,
            temperature=0.1,
        )
        _chain_singleton = _KB_PROMPT | llm | StrOutputParser()
    return _chain_singleton


@SkillRegistry.register
class KnowledgeBaseSkill(BaseSkill):
    """企业知识库智能问答技能：基于本地向量库 + LLM 严格防幻觉回答。"""

    name: str = "knowledge_base_chat"
    description: str = "企业知识库智能问答，基于私有知识库内容回答，禁止编造。需要 kb_id 与 question 参数。"
    args_schema: Type[BaseModel] = KBChatParams

    async def execute_skill(self, kb_id: int, question: str) -> Dict[str, Any]:
        try:
            # 延迟导入，避免 chromadb / sentence-transformers 未安装时影响主流程
            from apps.skills.knowledge_base.vector_store import KBVectorStore

            vs = KBVectorStore(kb_id)
            context = vs.search(question)

            # 知识库无命中：直接返回，不调用大模型，防幻觉
            if not context or not context.strip():
                return KBChatResult(
                    answer="抱歉，知识库中暂无相关答案",
                    context="",
                    status="success",
                ).model_dump()

            chain = _get_chain()
            answer = await chain.ainvoke({"context": context, "question": question})

            return KBChatResult(
                answer=answer,
                context=context,
                status="success",
            ).model_dump()

        except ImportError as e:
            logger.error(f"知识库依赖缺失: {e}")
            return KBChatResult(
                answer="知识库依赖未安装，请安装 langchain-community / chromadb / sentence-transformers",
                context=str(e),
                status="fail",
            ).model_dump()
        except Exception as e:
            logger.error(f"知识库问答失败: {e}", exc_info=True)
            return KBChatResult(
                answer="系统异常，请稍后重试",
                context=str(e),
                status="fail",
            ).model_dump()
