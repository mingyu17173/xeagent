import requests
import json
import traceback

url = "http://localhost:8000/api/v1/chat/"
data = {"message": "你好", "session_id": "test_session"}

print(f"Sending request to: {url}")
print(f"Request data: {json.dumps(data)}")
print("-" * 50)

try:
    response = requests.post(url, json=data, timeout=60)
    print(f"Status Code: {response.status_code}")
    print(f"Response Headers: {dict(response.headers)}")
    print(f"Response Text: {response.text[:500]}")
except requests.exceptions.RequestException as e:
    print(f"Request Exception: {e}")
    traceback.print_exc()
except Exception as e:
    print(f"Unexpected Exception: {e}")
    traceback.print_exc()
