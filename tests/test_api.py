import requests
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')

print("测试聊天接口...", flush=True)

url = "http://localhost:8000/api/v1/chat/"
data = {"message": "你好", "session_id": "test-api"}

try:
    print(f"发送请求...", flush=True)
    start_time = time.time()
    response = requests.post(url, json=data, timeout=60)
    elapsed = time.time() - start_time
    
    print(f"状态码: {response.status_code}", flush=True)
    print(f"耗时: {elapsed:.2f}秒", flush=True)
    print(f"响应: {response.text}", flush=True)
    
except requests.exceptions.Timeout:
    print("ERROR: 请求超时（60秒）", flush=True)
except Exception as e:
    print(f"ERROR: {e}", flush=True)

print("\n测试完成", flush=True)
