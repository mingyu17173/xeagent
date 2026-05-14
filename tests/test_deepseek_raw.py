import requests
import json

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
print(f"Headers: {headers}")
print(f"Data: {data}")

try:
    response = requests.post(url, headers=headers, json=data, timeout=30)
    print(f"\nStatus: {response.status_code}")
    print(f"Response: {response.text}")
except requests.exceptions.Timeout:
    print("\nERROR: Request timed out")
except Exception as e:
    print(f"\nERROR: {e}")
    import traceback
    traceback.print_exc()
