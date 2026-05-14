import sys
import asyncio

sys.stdout.reconfigure(encoding='utf-8')

print("测试工具调用流程...", flush=True)

async def test_tool_call():
    try:
        from apps.core.graph import AgentGraph
        from apps.skills.registry import SkillRegistry
        from apps.utils.config import settings
        from apps.services.memory_store import MemoryStore
        from langchain_openai import ChatOpenAI
        from langchain_core.messages import HumanMessage

        print("1. 初始化LLM...", flush=True)
        llm = ChatOpenAI(
            model=settings.OPENAI_MODEL,
            api_key=settings.OPENAI_API_KEY,
            base_url=settings.OPENAI_BASE_URL
        )

        print("2. 获取工具...", flush=True)
        tools = SkillRegistry.get_all_tools()
        print(f"   已加载 {len(tools)} 个工具", flush=True)

        print("3. 创建AgentGraph...", flush=True)
        memory_store = MemoryStore()
        graph = AgentGraph(llm=llm, tools=tools, memory_store=memory_store)

        print("4. 执行图（触发工具调用）...", flush=True)
        input_data = {
            "messages": [HumanMessage(content="帮我查询今天的日程安排")],
            "session_id": "test-tool-call"
        }

        print("   调用ainvoke...", flush=True)
        result = await graph.ainvoke(input_data)

        print("5. 处理结果...", flush=True)
        if result.get("messages"):
            last_message = result["messages"][-1]
            if hasattr(last_message, "content"):
                print(f"   响应: {last_message.content[:200]}", flush=True)
            if hasattr(last_message, "tool_calls") and last_message.tool_calls:
                print(f"   工具调用: {last_message.tool_calls}", flush=True)

        print("\n测试成功!", flush=True)
        return True

    except Exception as e:
        print(f"\n测试失败: {e}", flush=True)
        import traceback
        traceback.print_exc(file=sys.stdout)
        return False

result = asyncio.run(test_tool_call())
sys.exit(0 if result else 1)
