from langchain_openai import ChatOpenAI

print("Testing DeepSeek LLM...")

llm = ChatOpenAI(
    model="deepseek-chat",
    api_key="sk-14ffc39a75e64550b00f6e4b01d49817",
    base_url="https://api.deepseek.com"
)

try:
    print("Calling LLM...")
    response = llm.invoke("Hello, how are you?")
    print(f"Success! Response: {response.content}")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
