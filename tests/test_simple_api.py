import requests
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')

print("测试简化版聊天接口...", flush=True)

url = "http://localhost:8000/api/v1/chat/simple"
data = {"message": "你好，请介绍一下你自己", "session_id": "test-simple"}

try:
    print(f"发送请求到 {url}...", flush=True)
    start_time = time.time()
    response = requests.post(url, json=data, timeout=30)
    elapsed = time.time() - start_time
    
    print(f"状态码: {response.status_code}", flush=True)
    print(f"耗时: {elapsed:.2f}秒", flush=True)
    print(f"响应: {response.text}", flush=True)
    
except requests.exceptions.Timeout:
    print("ERROR: 请求超时（30秒）", flush=True)
except Exception as e:
    print(f"ERROR: {e}", flush=True)
    import traceback
    traceback.print_exc()

print("\n测试完成", flush=True)
