import requests

url = "http://localhost:8000/api/v1/chat/"
headers = {"Content-Type": "application/json"}
data = {"message": "Hello", "session_id": "test123"}

print("Sending request to:", url)
print("Data:", data)

try:
    response = requests.post(url, headers=headers, json=data, timeout=60)
    print("\nStatus Code:", response.status_code)
    print("Response:", response.text)
except Exception as e:
    print("Error:", str(e))
    import traceback
    traceback.print_exc()
