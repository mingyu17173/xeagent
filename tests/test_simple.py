import requests

url = "http://localhost:8000/api/v1/chat/"
data = {"message": "Hello", "session_id": "test123"}

try:
    resp = requests.post(url, json=data, timeout=60)
    print("Status:", resp.status_code)
    print("Response:", resp.text)
except Exception as e:
    print("Error:", str(e))
