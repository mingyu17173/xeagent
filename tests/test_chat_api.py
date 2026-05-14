import requests
import json
import sys
import io

# 重定向输出
sys.stdout = io.TextIOWrapper(sys.stdout.detach(), encoding='utf-8', errors='replace')

print("Testing chat API...", flush=True)

url = "http://localhost:8000/api/v1/chat/"
data = {"message": "Hello", "session_id": "test_session"}

print(f"URL: {url}", flush=True)
print(f"Data: {data}", flush=True)

try:
    print("Sending request...", flush=True)
    response = requests.post(url, json=data, timeout=120)
    
    print(f"Status Code: {response.status_code}", flush=True)
    
    if response.status_code == 200:
        result = response.json()
        print(f"Session ID: {result.get('session_id')}", flush=True)
        content = result.get('message', '')
        print(f"Response: {content}", flush=True)
        if result.get('tools_used'):
            print(f"Tools Used: {result['tools_used']}", flush=True)
    else:
        print(f"Error: {response.text}", flush=True)
        
except requests.exceptions.Timeout:
    print("ERROR: Request timed out", flush=True)
except Exception as e:
    print(f"ERROR: {e}", flush=True)
    import traceback
    traceback.print_exc(file=sys.stdout)

print("Test completed", flush=True)
