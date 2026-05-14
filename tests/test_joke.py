import requests
import sys

print("测试不需要工具的简单对话...", flush=True)

url = "http://localhost:8000/api/v1/chat/"
data = {"message": "给我讲一个笑话", "session_id": "test-joke"}

try:
    print(f"发送请求...", flush=True)
    response = requests.post(url, json=data, timeout=30)
    
    print(f"状态码: {response.status_code}", flush=True)
    print(f"响应: {response.text}", flush=True)
    
except requests.exceptions.Timeout:
    print("ERROR: 请求超时", flush=True)
except Exception as e:
    print(f"ERROR: {e}", flush=True)
    import traceback
    traceback.print_exc(file=sys.stdout)

print("\n测试完成", flush=True)
