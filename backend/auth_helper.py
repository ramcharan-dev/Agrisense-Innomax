#!/usr/bin/env python3
"""
Fertilizer Advisory System - Authentication Helper
Automatically handles login and makes authenticated API calls
"""

import requests
import json
import sys

BASE_URL = "http://localhost:8000"

def login_and_get_token():
    """Login and get JWT token"""
    print("🔐 Logging in to get access token...")
    
    login_data = {
        "phone": "1234678909",
        "password": "123456"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/auth/login", json=login_data)
        
        if response.status_code == 200:
            token_data = response.json()
            access_token = token_data.get("access_token")
            print(f"✅ Login successful!")
            print(f"User: {token_data.get('user', {}).get('name')} ({token_data.get('user', {}).get('role')})")
            return access_token
        else:
            print(f"❌ Login failed: {response.status_code}")
            print(f"Response: {response.text}")
            
            # Try to create user first
            print("\n📝 Creating test user...")
            create_data = {
                "phone": "1234678909",
                "password": "123456",
                "name": "Test Farmer",
                "role": "farmer",
                "email": "test@example.com",
                "village": "Test Village",
                "mandal": "Test Mandal", 
                "district": "Test District"
            }
            
            create_response = requests.post(f"{BASE_URL}/api/auth/register", json=create_data)
            print(f"Create user response: {create_response.status_code}")
            
            if create_response.status_code == 201:
                print("✅ User created successfully, trying login again...")
                # Try login again
                login_response = requests.post(f"{BASE_URL}/api/auth/login", json=login_data)
                if login_response.status_code == 200:
                    token_data = login_response.json()
                    return token_data.get("access_token")
            
            return None
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. Make sure server is running on localhost:8000")
        return None
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return None

def test_authenticated_api(token, user_id="b5ccc361-1269-4b75-a174-631d7b2b3d88"):
    """Test authenticated API call"""
    print(f"\n🔍 Testing authenticated API call...")
    print(f"Endpoint: /api/fields/owner/{user_id}")
    
    headers = {
        "accept": "application/json",
        "Authorization": f"Bearer {token}"
    }
    
    try:
        response = requests.get(f"{BASE_URL}/api/fields/owner/{user_id}", headers=headers)
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ API call successful!")
            print(f"Found {len(data)} fields")
            
            # Display field info
            for field in data[:3]:  # Show first 3 fields
                print(f"  - {field.get('field_name', 'Unknown')} ({field.get('area_ha', 0)} ha)")
                
        elif response.status_code == 401:
            print("❌ Authentication failed - invalid token")
        elif response.status_code == 403:
            print("❌ Access forbidden - insufficient permissions")
        elif response.status_code == 404:
            print("❌ Not found - user or fields not found")
        else:
            print(f"❌ Error: {response.text}")
            
        return response.status_code == 200
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

def main():
    print("🌾 Fertilizer Advisory System - Authentication Helper")
    print("=" * 60)
    
    # Step 1: Get token
    token = login_and_get_token()
    
    if not token:
        print("\n❌ Failed to get authentication token")
        print("Please check:")
        print("1. Server is running on localhost:8000")
        print("2. Database is accessible")
        print("3. User credentials are correct")
        sys.exit(1)
    
    # Step 2: Test API
    success = test_authenticated_api(token)
    
    if success:
        print(f"\n🎯 Success! Here's your ready-to-use curl command:")
        print("=" * 50)
        print(f"curl -X 'GET' \\")
        print(f"  'http://localhost:8000/api/fields/owner/b5ccc361-1269-4b75-a174-631d7b2b3d88' \\")
        print(f"  -H 'accept: application/json' \\")
        print(f"  -H 'Authorization: Bearer {token}'")
        
        print(f"\n📝 Token (copy this):")
        print(f"{token}")
    else:
        print("\n❌ API test failed")
        sys.exit(1)

if __name__ == "__main__":
    main()
