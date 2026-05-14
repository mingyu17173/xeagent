import sys
import requests

sys.stdout.reconfigure(encoding='utf-8')

print("测试简化版聊天接口（不使用 LangGraph）...", flush=True)

url = "http://localhost:8000/health"

try:
    print(f"测试健康检查...", flush=True)
    response = requests.get(url, timeout=10)
    
    print(f"状态码: {response.status_code}", flush=True)
    print(f"响应: {response.text}", flush=True)
    
except Exception as e:
    print(f"ERROR: {e}", flush=True)

print("\n测试完成", flush=True)
