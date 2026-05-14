import sys

sys.stdout.reconfigure(encoding='utf-8')

print("测试LLM调用...", flush=True)

try:
    from apps.utils.config import settings
    from langchain_openai import ChatOpenAI
    
    print("1. 创建LLM...", flush=True)
    llm = ChatOpenAI(
        model=settings.OPENAI_MODEL,
        api_key=settings.OPENAI_API_KEY,
        base_url=settings.OPENAI_BASE_URL
    )
    
    print("2. 调用LLM...", flush=True)
    response = llm.invoke("你好")
    
    print(f"3. 响应: {response.content}", flush=True)
    
    print("\n成功!", flush=True)
    
except Exception as e:
    print(f"\n失败: {e}", flush=True)
    import traceback
    traceback.print_exc()
