import sys
import asyncio

sys.stdout.reconfigure(encoding='utf-8')

print("测试不绑定工具的 AgentGraph...", flush=True)

async def test_without_tools():
    try:
        print("1. 导入依赖...", flush=True)
        from apps.utils.config import settings
        from apps.services.memory_store import MemoryStore
        from langchain_openai import ChatOpenAI
        from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
        from langgraph.graph import StateGraph, END
        from typing import TypedDict, Annotated, Sequence
        
        print("2. 创建LLM（不绑定工具）...", flush=True)
        llm = ChatOpenAI(
            model=settings.OPENAI_MODEL,
            api_key=settings.OPENAI_API_KEY,
            base_url=settings.OPENAI_BASE_URL
        )
        
        # 创建一个简单的状态
        class SimpleState(TypedDict):
            messages: Annotated[Sequence[HumanMessage | AIMessage], "对话消息"]
        
        print("3. 创建简单工作流...", flush=True)
        workflow = StateGraph(SimpleState)
        
        async def call_llm(state):
            messages = state["messages"]
            print(f"   调用LLM，消息数量: {len(messages)}", flush=True)
            response = await llm.ainvoke(messages)
            print(f"   LLM响应成功", flush=True)
            return {"messages": list(messages) + [response]}
        
        workflow.add_node("agent", call_llm)
        workflow.set_entry_point("agent")
        workflow.add_edge("agent", END)
        
        app = workflow.compile()
        
        print("4. 执行工作流...", flush=True)
        result = await app.ainvoke({"messages": [HumanMessage(content="你好")]})
        
        print(f"5. 结果: {result['messages'][-1].content[:50]}", flush=True)
        
        print("\n成功!", flush=True)
        return True
        
    except Exception as e:
        print(f"\n失败: {e}", flush=True)
        import traceback
        traceback.print_exc(file=sys.stdout)
        return False

result = asyncio.run(test_without_tools())
sys.exit(0 if result else 1)
