import requests
import json
import sys

print("Testing DeepSeek API directly...")

url = "https://api.deepseek.com/v1/chat/completions"
headers = {
    "Content-Type": "application/json",
    "Authorization": "Bearer sk-14ffc39a75e64550b00f6e4b01d49817"
}
data = {
    "model": "deepseek-chat",
    "messages": [{"role": "user", "content": "Hello"}]
}

print(f"URL: {url}")

try:
    response = requests.post(url, headers=headers, json=data, timeout=30)
    print(f"\nStatus: {response.status_code}")
    
    # 处理Unicode编码问题
    response_json = response.json()
    content = response_json.get("choices", [{}])[0].get("message", {}).get("content", "")
    print(f"Response content (safe): {content.encode('utf-8', errors='replace').decode('utf-8')}")
    
except requests.exceptions.Timeout:
    print("\nERROR: Request timed out")
except Exception as e:
    print(f"\nERROR: {e}")
    import traceback
    traceback.print_exc()
