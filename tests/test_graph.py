import pytest
import asyncio
from unittest.mock import MagicMock, patch
from langchain_core.messages import HumanMessage, AIMessage

from apps.core.graph import AgentGraph, AgentState
from apps.services.memory_store import MemoryStore


class TestAgentGraph:
    """AgentGraph 单元测试"""

    @pytest.fixture
    def mock_llm(self):
        llm = MagicMock()
        llm.invoke.return_value = AIMessage(content="Mock response")
        llm.bind_tools = MagicMock(return_value=llm)
        return llm

    @pytest.fixture
    def mock_tools(self):
        tool1 = MagicMock()
        tool1.name = "test_tool"
        tool1.description = "A test tool"
        return [tool1]

    @pytest.fixture
    def memory_store(self):
        return MemoryStore(user_id="test_user")

    @pytest.fixture
    def agent_graph(self, mock_llm, mock_tools, memory_store):
        return AgentGraph(llm=mock_llm, tools=mock_tools, memory_store=memory_store)

    def test_graph_initialization(self, agent_graph, mock_llm, mock_tools):
        assert agent_graph.llm is not None
        assert agent_graph.tools == mock_tools
        assert agent_graph.tool_node is not None
        assert agent_graph.app is not None

    def test_call_model(self, agent_graph, mock_llm):
        state = AgentState(
            messages=[HumanMessage(content="Hello")],
            next_step="continue",
            token_count=100,
            session_id="test_session"
        )

        result = agent_graph.call_model(state, config={})

        assert "messages" in result
        assert "next_step" in result
        assert "token_count" in result

    def test_route_after_agent_with_tool_calls(self, agent_graph):
        message_with_tools = MagicMock()
        message_with_tools.tool_calls = [{"name": "test_tool"}]

        state = AgentState(
            messages=[message_with_tools],
            next_step="continue",
            token_count=100,
            session_id="test_session"
        )

        route = agent_graph.route_after_agent(state)
        assert route == "tools"

    def test_route_after_agent_without_tool_calls(self, agent_graph):
        message_without_tools = MagicMock()
        message_without_tools.tool_calls = None

        state = AgentState(
            messages=[message_without_tools],
            next_step="continue",
            token_count=100,
            session_id="test_session"
        )

        route = agent_graph.route_after_agent(state)
        assert route == "end"

    def test_estimate_tokens(self, agent_graph):
        messages = [
            HumanMessage(content="Hello world"),
            AIMessage(content="Hi there")
        ]

        token_count = agent_graph._estimate_tokens(messages)
        assert token_count > 0

    def test_invoke(self, agent_graph):
        input_data = {
            "messages": [HumanMessage(content="Test message")],
            "session_id": "test_session"
        }

        result = agent_graph.invoke(input_data)
        assert result is not None


class TestAgentState:
    """AgentState 单元测试"""

    def test_state_creation(self):
        state = AgentState(
            messages=[],
            next_step="start",
            token_count=0,
            session_id="test"
        )
        assert state.session_id == "test"
        assert state.token_count == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
