import requests
import json
import sys

print("Testing meeting creation...", flush=True)

url = "http://localhost:8000/api/v1/chat/"
data = {
    "message": "创建一个明天下午3点的周会，时长1小时，邀请IT部门所有人",
    "session_id": "test-session-002"
}

try:
    print(f"Sending request: {data['message']}", flush=True)
    response = requests.post(url, json=data, timeout=180)
    
    print(f"\nStatus Code: {response.status_code}", flush=True)
    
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
    print("ERROR: Request timed out after 180 seconds", flush=True)
except Exception as e:
    print(f"ERROR: {e}", flush=True)
    import traceback
    traceback.print_exc(file=sys.stdout)

print("\nTest completed", flush=True)
