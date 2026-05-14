import asyncio
from langchain_openai import ChatOpenAI
from apps.utils.config import settings

async def test_llm():
    print(f"Model: {settings.OPENAI_MODEL}")
    print(f"API Key: {settings.OPENAI_API_KEY[:10]}...")
    print(f"Base URL: {settings.OPENAI_BASE_URL}")
    
    llm = ChatOpenAI(
        model=settings.OPENAI_MODEL,
        api_key=settings.OPENAI_API_KEY,
        base_url=settings.OPENAI_BASE_URL
    )
    
    try:
        print("Testing LLM...")
        response = await llm.ainvoke("Hello, how are you?")
        print(f"LLM Response: {response.content}")
    except Exception as e:
        print(f"LLM Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_llm())
