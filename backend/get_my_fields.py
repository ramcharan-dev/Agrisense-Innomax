#!/usr/bin/env python3
"""
Get fields for the currently logged-in user
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def get_current_user_fields():
    """Get fields for the current user"""
    
    # Login
    login_data = {
        "phone": "1234678909",
        "password": "123456"
    }
    
    response = requests.post(f"{BASE_URL}/api/auth/login", json=login_data)
    
    if response.status_code == 200:
        token_data = response.json()
        access_token = token_data.get("access_token")
        current_user = token_data.get('user')
        
        print(f"✅ Logged in as: {current_user.get('name')} ({current_user.get('role')})")
        print(f"User ID: {current_user.get('user_id')}")
        
        # Get user's own fields
        headers = {
            "accept": "application/json",
            "Authorization": f"Bearer {access_token}"
        }
        
        # Use the actual user ID from login response
        user_id = current_user.get('user_id')
        print(f"\n🔍 Getting fields for user: {user_id}")
        
        fields_response = requests.get(f"{BASE_URL}/api/fields/owner/{user_id}", headers=headers)
        
        print(f"Status: {fields_response.status_code}")
        
        if fields_response.status_code == 200:
            fields = fields_response.json()
            print(f"✅ Found {len(fields)} fields:")
            
            for field in fields:
                print(f"  🌾 {field.get('field_name', 'Unknown')}")
                print(f"     Area: {field.get('area_ha', 0)} ha")
                print(f"     Crop: {field.get('current_crop', 'None')}")
                print(f"     Location: {field.get('village', 'Unknown')}")
                print()
                
            # Provide curl command
            print(f"🎯 Ready-to-use curl command:")
            print(f"curl -X 'GET' \\")
            print(f"  'http://localhost:8000/api/fields/owner/{user_id}' \\")
            print(f"  -H 'accept: application/json' \\")
            print(f"  -H 'Authorization: Bearer {access_token}'")
            
        else:
            print(f"❌ Error: {fields_response.text}")
    else:
        print(f"❌ Login failed: {response.text}")

if __name__ == "__main__":
    get_current_user_fields()
