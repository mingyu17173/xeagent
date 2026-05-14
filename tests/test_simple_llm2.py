import sys
import asyncio

sys.stdout.reconfigure(encoding='utf-8')

print("测试不使用 LangGraph 的简化实现...", flush=True)

async def test_simple():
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
        
        print("3. 直接调用LLM...", flush=True)
        response = await llm.ainvoke("你好，请简单介绍一下你自己")
        
        print(f"4. 响应: {response.content}", flush=True)
        
        print("\n成功!", flush=True)
        return True
        
    except Exception as e:
        print(f"\n失败: {e}", flush=True)
        import traceback
        traceback.print_exc(file=sys.stdout)
        return False

result = asyncio.run(test_simple())
sys.exit(0 if result else 1)
