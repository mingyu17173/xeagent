import requests
import json
import sys

def main():
    print("Testing chat API...")
    
    url = "http://localhost:8000/api/v1/chat/"
    data = {"message": "Hello", "session_id": "test_session"}
    
    try:
        response = requests.post(url, json=data, timeout=60)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"Session ID: {result.get('session_id')}")
            content = result.get('message', '')
            print(f"Response: {content.encode('utf-8', errors='replace').decode('utf-8')}")
            if result.get('tools_used'):
                print(f"Tools Used: {result['tools_used']}")
        else:
            print(f"Error: {response.text.encode('utf-8', errors='replace').decode('utf-8')}")
            
    except requests.exceptions.Timeout:
        print("ERROR: Request timed out")
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
