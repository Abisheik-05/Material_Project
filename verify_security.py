import requests

BASE_URL = "http://127.0.0.1:8000"

def test_unauthorized():
    print("Testing unauthorized access to /predict...")
    response = requests.post(f"{BASE_URL}/predict", json={"composition": "NaCl"})
    if response.status_code == 401:
        print("SUCCESS: Received 401 Unauthorized as expected")
    else:
        print(f"FAILED: Received {response.status_code} instead of 401")

def test_authorized():
    print("\nTesting authorized access...")
    # Login
    login_data = {"email": "test3@example.com", "password": "secure123"}
    login_response = requests.post(f"{BASE_URL}/api/auth/login", json=login_data)
    
    if login_response.status_code != 200:
        print(f"FAILED: Login failed with {login_response.status_code}")
        return

    token = login_response.json().get("access_token")
    print("Login successful, token obtained.")

    # Call protected route
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.post(f"{BASE_URL}/predict", json={"composition": "NaCl"}, headers=headers)
    
    if response.status_code == 200:
        print("SUCCESS: Access granted with valid token")
        print(f"Result: {response.json()}")
    else:
        print(f"FAILED: Access denied with {response.status_code}")
        print(response.text)

if __name__ == "__main__":
    test_unauthorized()
    test_authorized()
