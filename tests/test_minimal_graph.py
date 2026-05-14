import sys
import asyncio

sys.stdout.reconfigure(encoding='utf-8')

print("测试最小化 LangGraph 工作流...", flush=True)

async def test_minimal():
    try:
        print("1. 导入依赖...", flush=True)
        from apps.utils.config import settings
        from langchain_openai import ChatOpenAI
        
        print("2. 创建LLM...", flush=True)
        llm = ChatOpenAI(
            model=settings.OPENAI_MODEL,
            api_key=settings.OPENAI_API_KEY,
            base_url=settings.OPENAI_BASE_URL
        )
        
        print("3. 创建最小化工作流...", flush=True)
        from langgraph.graph import StateGraph, END
        
        workflow = StateGraph(dict)
        
        async def node(state):
            print(f"   Node called with: {state}", flush=True)
            result = await llm.ainvoke(state.get("input", ""))
            print(f"   LLM result: {result.content[:30]}", flush=True)
            return {"output": result.content}
        
        workflow.add_node("test", node)
        workflow.set_entry_point("test")
        workflow.add_edge("test", END)
        
        app = workflow.compile()
        
        print("4. 执行工作流...", flush=True)
        result = await app.ainvoke({"input": "Hello"})
        
        print(f"5. Result: {result}", flush=True)
        
        print("\n成功!", flush=True)
        return True
        
    except Exception as e:
        print(f"\n失败: {e}", flush=True)
        import traceback
        traceback.print_exc(file=sys.stdout)
        return False

result = asyncio.run(test_minimal())
sys.exit(0 if result else 1)
