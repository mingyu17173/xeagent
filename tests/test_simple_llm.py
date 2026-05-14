import sys
import asyncio

sys.stdout.reconfigure(encoding='utf-8')

print("测试简化版聊天流程（不含工具）...", flush=True)

async def test_simple_graph():
    try:
        print("1. 导入依赖...", flush=True)
        from langchain_openai import ChatOpenAI
        from apps.utils.config import settings
        from langchain_core.messages import HumanMessage
        
        print("2. 创建LLM...", flush=True)
        llm = ChatOpenAI(
            model=settings.OPENAI_MODEL,
            api_key=settings.OPENAI_API_KEY,
            base_url=settings.OPENAI_BASE_URL
        )
        
        print("3. 直接调用LLM...", flush=True)
        response = await llm.ainvoke([HumanMessage(content="你好")])
        
        print(f"4. 响应: {response.content[:100]}", flush=True)
        
        print("\n成功!", flush=True)
        return True
        
    except Exception as e:
        print(f"\n失败: {e}", flush=True)
        import traceback
        traceback.print_exc(file=sys.stdout)
        return False

result = asyncio.run(test_simple_graph())
sys.exit(0 if result else 1)
