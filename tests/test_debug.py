import requests
import sys

print("Starting test...")
sys.stdout.flush()

url = "http://localhost:8000/api/v1/chat/"
data = {"message": "Hello", "session_id": "test123"}

print(f"URL: {url}")
print(f"Data: {data}")
sys.stdout.flush()

try:
    print("Sending request...")
    sys.stdout.flush()
    
    response = requests.post(url, json=data, timeout=120)
    
    print(f"\nRequest completed")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
    sys.stdout.flush()
    
except requests.exceptions.Timeout:
    print("ERROR: Request timed out")
    sys.stdout.flush()
except requests.exceptions.RequestException as e:
    print(f"ERROR: Request failed - {e}")
    sys.stdout.flush()
except Exception as e:
    print(f"ERROR: Unexpected error - {e}")
    import traceback
    traceback.print_exc()
    sys.stdout.flush()

print("\nTest completed")
sys.stdout.flush()
