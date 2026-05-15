from typing import TypedDict, Annotated, Sequence, List, Optional
from langgraph.graph import StateGraph, END
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage, ToolMessage
from langchain_core.runnables import RunnableConfig

from apps.services.memory_store import MemoryStore
from apps.utils.config import settings
from apps.utils.logger import logger

# 【现在可以正常导入了】
from apps.skills import SKILL_REGISTRY

class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], "对话消息历史"]
    next_step: str
    token_count: int
    session_id: str

class AgentGraph:
    def __init__(self, llm, tools: list, memory_store: MemoryStore):
        self.llm = llm
        self.tools = tools
        self.tools_map = {tool.name: tool for tool in tools}
        self.memory_store = memory_store

        self.workflow = StateGraph(AgentState)
        self._add_nodes()
        self._add_edges()
        self.app = self.workflow.compile()

    def _add_nodes(self):
        self.workflow.add_node("agent", self.call_model)
        self.workflow.add_node("tools", self.execute_tools)
        self.workflow.add_node("compress", self.compress_memory)
        self.workflow.add_node("knowledge_base_chat", self.knowledge_base_chat_node)

    def _add_edges(self):
        self.workflow.set_entry_point("agent")

        self.workflow.add_conditional_edges(
            "agent",
            self.route_after_agent,
            {
                "tools": "tools",
                "compress": "compress",
                "knowledge_base_chat": "knowledge_base_chat",
                "end": END
            }
        )

        self.workflow.add_edge("tools", "agent")
        self.workflow.add_edge("compress", END)
        self.workflow.add_edge("knowledge_base_chat", END)

    def knowledge_base_chat_node(self, state: AgentState, config: RunnableConfig = None) -> dict:
        messages = state["messages"]
        last_msg = messages[-1]
        user_question = last_msg.content

        kb_id = 1

        try:
            skill = SKILL_REGISTRY["knowledge_base_chat"]()
            result = skill.execute({
                "kb_id": kb_id,
                "question": user_question
            })
            answer = result["answer"]
        except Exception as e:
            logger.error(f"知识库技能错误: {e}")
            answer = "知识库服务异常"

        ai_msg = AIMessage(content=answer)
        new_messages = list(messages) + [ai_msg]

        return {
            "messages": new_messages,
            "next_step": "end",
            "token_count": state["token_count"]
        }

    def call_model(self, state: AgentState, config: RunnableConfig) -> dict:
        messages = state["messages"]
        session_id = state.get("session_id", "default")
        token_count = self._estimate_tokens(messages)
        user_query = messages[-1].content.lower()

        # ====================== 自动路由：知识库 ======================
        kb_keywords = [
            "知识库", "公司", "制度", "员工", "请假", "考勤",
            "薪资", "上班", "产品", "客服", "手册", "年假", "加班"
        ]
        if any(k in user_query for k in kb_keywords):
            logger.info("✅ 自动路由 → 知识库问答")
            return {
                "messages": messages,
                "next_step": "knowledge_base_chat",
                "token_count": token_count
            }

        if token_count > settings.COMPRESS_THRESHOLD:
            return {
                "messages": messages,
                "next_step": "compress",
                "token_count": token_count
            }

        try:
            combined_content = "\n".join([str(msg.content) for msg in messages])
            response = self.llm.invoke(combined_content)
        except Exception as e:
            logger.error(f"LLM调用失败: {e}")
            raise e

        new_messages = list(messages) + [response]
        return {
            "messages": new_messages,
            "next_step": "continue",
            "token_count": token_count
        }

    def route_after_agent(self, state: AgentState) -> str:
        next_step = state.get("next_step")

        if next_step == "knowledge_base_chat":
            return "knowledge_base_chat"
        if next_step == "compress":
            return "compress"

        last_message = state["messages"][-1]
        if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
            return "tools"

        return "end"

    async def execute_tools(self, state: AgentState) -> dict:
        messages = state["messages"]
        last_message = messages[-1]

        if not hasattr(last_message, 'tool_calls') or not last_message.tool_calls:
            return {"messages": messages, "next_step": "end"}

        tool_results = []
        for tool_call in last_message.tool_calls:
            tool_name = tool_call.get("name")
            tool_args = tool_call.get("args", {})
            tool_call_id = tool_call.get("id")

            if tool_name in self.tools_map:
                try:
                    tool = self.tools_map[tool_name]
                    if hasattr(tool, 'ainvoke'):
                        result = await tool.ainvoke(tool_args)
                    else:
                        result = tool.invoke(tool_args)
                except Exception as e:
                    result = str(e)
            else:
                result = f"工具 {tool_name} 不存在"

            tool_message = ToolMessage(
                content=str(result),
                tool_call_id=tool_call_id
            )
            tool_results.append(tool_message)

        new_messages = list(messages) + tool_results
        return {"messages": new_messages, "next_step": "continue"}

    def compress_memory(self, state: AgentState) -> dict:
        messages = state["messages"]
        preserve_count = settings.PRESERVE_COUNT

        system_msgs = [m for m in messages if isinstance(m, SystemMessage)]
        other_msgs = [m for m in messages if not isinstance(m, SystemMessage)]
        recent_msgs = other_msgs[-preserve_count:] if len(other_msgs) > preserve_count else other_msgs
        compressed_messages = system_msgs + recent_msgs

        return {
            "messages": compressed_messages,
            "token_count": self._estimate_tokens(compressed_messages)
        }

    def _estimate_tokens(self, messages: Sequence[BaseMessage]) -> int:
        total_chars = sum(len(str(m.content)) for m in messages)
        return total_chars // 4

    def invoke(self, input_data: dict, config: Optional[RunnableConfig] = None):
        return self.app.invoke(input_data, config=config)