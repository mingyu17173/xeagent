import sys
import asyncio

# 设置标准输出编码
sys.stdout.reconfigure(encoding='utf-8')

print("1. 导入依赖...", flush=True)

try:
    from langchain_openai import ChatOpenAI
    from apps.utils.config import settings
    print("   OK 导入成功", flush=True)
except Exception as e:
    print(f"   ERR 导入失败: {e}", flush=True)
    sys.exit(1)

print("\n2. 测试LLM连接...", flush=True)

try:
    llm = ChatOpenAI(
        model=settings.OPENAI_MODEL,
        api_key=settings.OPENAI_API_KEY,
        base_url=settings.OPENAI_BASE_URL
    )
    print("   OK 创建LLM实例成功", flush=True)
except Exception as e:
    print(f"   ERR 创建LLM实例失败: {e}", flush=True)
    sys.exit(1)

print("\n3. 测试LLM调用...", flush=True)

async def test_llm():
    try:
        print("   调用LLM...", flush=True)
        response = await llm.ainvoke("Hello")
        content = response.content[:50].replace('\n', ' ')
        print(f"   OK LLM响应成功: {content}", flush=True)
        return True
    except Exception as e:
        print(f"   ERR LLM调用失败: {e}", flush=True)
        import traceback
        traceback.print_exc(file=sys.stdout)
        return False

result = asyncio.run(test_llm())
sys.exit(0 if result else 1)
