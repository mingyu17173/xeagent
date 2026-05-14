import sys
import asyncio

sys.stdout.reconfigure(encoding='utf-8')

print("测试绑定工具后的LLM调用...", flush=True)

async def test_with_tools():
    try:
        print("1. 导入依赖...", flush=True)
        from apps.utils.config import settings
        from langchain_openai import ChatOpenAI
        from langchain.tools import tool
        
        print("2. 创建测试工具...", flush=True)
        @tool
        def test_tool(query: str) -> str:
            """测试工具"""
            return f"工具响应: {query}"
        
        print("3. 创建LLM并绑定工具...", flush=True)
        llm = ChatOpenAI(
            model=settings.OPENAI_MODEL,
            api_key=settings.OPENAI_API_KEY,
            base_url=settings.OPENAI_BASE_URL
        )
        
        llm_with_tools = llm.bind_tools([test_tool])
        
        print("4. 调用绑定工具的LLM（字符串输入）...", flush=True)
        response = await llm_with_tools.ainvoke("Hello")
        print(f"   响应: {response.content[:50]}", flush=True)
        
        print("\n成功!", flush=True)
        return True
        
    except Exception as e:
        print(f"\n失败: {e}", flush=True)
        import traceback
        traceback.print_exc(file=sys.stdout)
        return False

result = asyncio.run(test_with_tools())
sys.exit(0 if result else 1)
