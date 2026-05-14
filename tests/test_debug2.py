import requests
import json
import sys
import logging

logging.basicConfig(level=logging.DEBUG)

def test_simple_chat():
    """测试简单聊天（不触发工具调用）"""
    print("=== 测试简单聊天 ===")
    url = "http://localhost:8000/api/v1/chat/"
    data = {"message": "你好", "session_id": "test-simple"}
    
    try:
        response = requests.post(url, json=data, timeout=60)
        print(f"状态: {response.status_code}")
        print(f"响应: {response.text}")
        return response.status_code == 200
    except Exception as e:
        print(f"错误: {e}")
        return False

def test_tool_call():
    """测试工具调用"""
    print("\n=== 测试工具调用 ===")
    url = "http://localhost:8000/api/v1/chat/"
    data = {"message": "帮我查询今天的日程", "session_id": "test-tool"}
    
    try:
        response = requests.post(url, json=data, timeout=120)
        print(f"状态: {response.status_code}")
        print(f"响应: {response.text}")
        return response.status_code == 200
    except Exception as e:
        print(f"错误: {e}")
        return False

if __name__ == "__main__":
    print("开始测试...")
    sys.stdout.flush()
    
    # 先测试简单聊天
    simple_ok = test_simple_chat()
    sys.stdout.flush()
    
    if simple_ok:
        # 再测试工具调用
        tool_ok = test_tool_call()
        sys.stdout.flush()
    
    print("\n测试完成")
