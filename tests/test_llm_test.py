from langchain_openai import ChatOpenAI
from apps.utils.config import settings

print("测试LLM调用...")

llm = ChatOpenAI(
    model=settings.OPENAI_MODEL,
    api_key=settings.OPENAI_API_KEY,
    base_url=settings.OPENAI_BASE_URL
)

try:
    print("调用LLM...")
    response = llm.invoke("Hello")
    print(f"成功! 响应: {response.content[:100]}")
except Exception as e:
    print(f"错误: {e}")
    import traceback
    traceback.print_exc()
