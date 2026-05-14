import requests
import sys

print("测试简单聊天请求...", flush=True)

url = "http://localhost:8000/api/v1/chat/"
data = {"message": "你好", "session_id": "test-simple-001"}

try:
    print(f"发送请求到: {url}", flush=True)
    print(f"数据: {data}", flush=True)
    
    response = requests.post(url, json=data, timeout=60)
    
    print(f"\n状态码: {response.status_code}", flush=True)
    print(f"响应: {response.text[:1000]}", flush=True)
    
except requests.exceptions.Timeout:
    print("ERROR: 请求超时", flush=True)
except Exception as e:
    print(f"ERROR: {e}", flush=True)
    import traceback
    traceback.print_exc(file=sys.stdout)

print("\n测试完成", flush=True)
