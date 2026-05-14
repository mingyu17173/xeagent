from typing import TypedDict, Annotated, Sequence, List, Optional
from langgraph.graph import StateGraph, END
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage, ToolMessage
from langchain_core.runnables import RunnableConfig
import logging
from apps.services.memory_store import MemoryStore
from apps.utils.config import settings
from apps.utils.logger import get_logger

logger = get_logger(__name__)


class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], "对话消息历史"]
    next_step: str
    token_count: int
    session_id: str


class AgentGraph:
    def __init__(self, llm, tools: list, memory_store: MemoryStore):
        # 暂时不绑定工具，测试基本聊天功能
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

    def _add_edges(self):
        self.workflow.set_entry_point("agent")

        self.workflow.add_conditional_edges(
            "agent",
            self.route_after_agent,
            {
                "tools": "tools",
                "compress": "compress",
                "end": END
            }
        )

        self.workflow.add_edge("tools", "agent")
        self.workflow.add_edge("compress", END)

    def call_model(self, state: AgentState, config: RunnableConfig) -> dict:
        """调用LLM节点（同步）"""
        messages = state["messages"]
        session_id = state.get("session_id", "default")

        token_count = self._estimate_tokens(messages)

        if token_count > settings.COMPRESS_THRESHOLD:
            logger.warning(f"Token count {token_count} exceeds threshold. Triggering compression.")
            return {
                "messages": messages,
                "next_step": "compress",
                "token_count": token_count
            }

        try:
            logger.debug(f"Calling LLM with {len(messages)} messages")
            
            # 提取所有消息内容并合并为一个字符串
            combined_content = "\n".join([str(msg.content) if hasattr(msg, 'content') else str(msg) for msg in messages])
            
            logger.debug(f"Combined content for LLM: {combined_content[:100]}...")
            
            # 使用同步调用
            response = self.llm.invoke(combined_content)
            logger.debug(f"LLM response received")
        except Exception as e:
            logger.error(f"LLM invocation failed: {e}")
            raise e

        # 将响应添加到消息历史
        new_messages = list(messages) + [response]
        return {
            "messages": new_messages,
            "next_step": "continue",
            "token_count": token_count
        }

    def route_after_agent(self, state: AgentState) -> str:
        """路由逻辑"""
        last_message = state["messages"][-1]

        if state.get("next_step") == "compress":
            return "compress"

        if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
            logger.info(f"Routing to tools node, tool_calls: {last_message.tool_calls}")
            return "tools"

        return "end"

    async def execute_tools(self, state: AgentState) -> dict:
        """自定义工具执行节点，确保正确的消息格式"""
        messages = state["messages"]
        last_message = messages[-1]

        if not hasattr(last_message, 'tool_calls') or not last_message.tool_calls:
            logger.debug("No tool calls found, returning")
            return {"messages": messages, "next_step": "end"}

        logger.info(f"Found {len(last_message.tool_calls)} tool calls to execute")
        
        tool_results = []
        for tool_call in last_message.tool_calls:
            tool_name = tool_call.get("name")
            tool_args = tool_call.get("args", {})
            tool_call_id = tool_call.get("id", str(hash(str(tool_call))))
            
            logger.info(f"Processing tool call: {tool_name} with id: {tool_call_id}")

            if tool_name in self.tools_map:
                try:
                    logger.info(f"Executing tool: {tool_name} with args: {tool_args}")
                    tool = self.tools_map[tool_name]
                    # 尝试异步调用，如果失败则尝试同步调用
                    if hasattr(tool, 'ainvoke'):
                        result = await tool.ainvoke(tool_args)
                    else:
                        result = tool.invoke(tool_args)
                    logger.info(f"Tool {tool_name} executed successfully")
                except Exception as e:
                    logger.error(f"Tool {tool_name} execution failed: {e}")
                    result = str(e)
            else:
                result = f"Tool {tool_name} not found"

            # 创建正确格式的 ToolMessage
            tool_message = ToolMessage(
                content=str(result),
                tool_call_id=tool_call_id
            )
            tool_results.append(tool_message)

        # 将工具执行结果添加到消息历史
        new_messages = list(messages) + tool_results
        logger.debug(f"Tool execution complete, total messages: {len(new_messages)}")
        return {"messages": new_messages, "next_step": "continue"}

    def compress_memory(self, state: AgentState) -> dict:
        """记忆压缩节点"""
        messages = state["messages"]
        session_id = state.get("session_id", "default")

        logger.info(f"Compressing memory for session {session_id}")

        preserve_count = settings.PRESERVE_COUNT

        system_msgs = [m for m in messages if isinstance(m, SystemMessage)]
        other_msgs = [m for m in messages if not isinstance(m, SystemMessage)]

        recent_msgs = other_msgs[-preserve_count:] if len(other_msgs) > preserve_count else other_msgs

        compressed_messages = system_msgs + recent_msgs

        for msg in recent_msgs:
            if isinstance(msg, HumanMessage):
                self.memory_store.add_short_term("user", str(msg.content))
            elif isinstance(msg, AIMessage):
                self.memory_store.add_short_term("assistant", str(msg.content))

        return {
            "messages": compressed_messages,
            "token_count": self._estimate_tokens(compressed_messages)
        }

    def _estimate_tokens(self, messages: Sequence[BaseMessage]) -> int:
        total_chars = sum(len(str(m.content)) for m in messages)
        return total_chars // 4

    def invoke(self, input_data: dict, config: Optional[RunnableConfig] = None):
        """对外提供的调用接口（同步）"""
        return self.app.invoke(input_data, config=config)