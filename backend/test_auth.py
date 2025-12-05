"""
Authentication Test Script
Test the JWT authentication flow
"""

import requests
import json

def test_authentication():
    """Test the complete authentication flow"""
    base_url = "http://localhost:8000"
    
    print("🔐 Testing Authentication Flow")
    print("=" * 50)
    
    # Test 1: Login with valid credentials
    print("\n1. Testing Login...")
    try:
        login_data = {
            "phone": "1234678909",
            "password": "123456"
        }
        
        response = requests.post(f"{base_url}/api/auth/login", json=login_data)
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            token_data = response.json()
            access_token = token_data.get("access_token")
            print(f"   ✅ Login successful!")
            print(f"   Token type: {token_data.get('token_type')}")
            print(f"   User role: {token_data.get('user', {}).get('role')}")
            
            # Test 2: Use token to access protected endpoint
            print("\n2. Testing Protected Endpoint...")
            headers = {"Authorization": f"Bearer {access_token}"}
            
            # Test user info endpoint
            me_response = requests.get(f"{base_url}/api/auth/me", headers=headers)
            print(f"   Status: {me_response.status_code}")
            
            if me_response.status_code == 200:
                user_data = me_response.json()
                print(f"   ✅ Protected endpoint accessible!")
                print(f"   User: {user_data.get('name')} ({user_data.get('role')})")
                
                # Test 3: Test leaf scan endpoint with authentication
                print("\n3. Testing Leaf Scan Endpoint...")
                # This would require an actual image file
                print(f"   📝 Leaf scan endpoint should work with proper authentication")
                
            else:
                print(f"   ❌ Protected endpoint failed: {me_response.text}")
                
        else:
            print(f"   ❌ Login failed: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("   ❌ Cannot connect to server. Make sure server is running on localhost:8000")
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
    
    # Test 4: Test without authentication
    print("\n4. Testing Without Authentication...")
    try:
        me_response = requests.get(f"{base_url}/api/auth/me")
        print(f"   Status: {me_response.status_code}")
        
        if me_response.status_code == 401:
            print("   ✅ Correctly rejects unauthenticated requests")
        else:
            print(f"   ❌ Should reject unauthenticated requests: {me_response.text}")
            
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")

def test_token_validation():
    """Test token validation with invalid tokens"""
    base_url = "http://localhost:8000"
    
    print("\n🔍 Testing Token Validation")
    print("=" * 30)
    
    # Test invalid token
    print("\n1. Testing Invalid Token...")
    headers = {"Authorization": "Bearer invalid_token_here"}
    
    try:
        response = requests.get(f"{base_url}/api/auth/me", headers=headers)
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 401:
            print("   ✅ Correctly rejects invalid token")
        else:
            print(f"   ❌ Should reject invalid token: {response.text}")
            
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
    
    # Test missing token
    print("\n2. Testing Missing Token...")
    try:
        response = requests.get(f"{base_url}/api/auth/me")
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 401:
            print("   ✅ Correctly rejects missing token")
        else:
            print(f"   ❌ Should reject missing token: {response.text}")
            
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")

if __name__ == "__main__":
    test_authentication()
    test_token_validation()
    
    print("\n🎯 Authentication Test Complete!")
    print("If all tests pass, the authentication system is working correctly.")
