#!/usr/bin/env python3
"""
Create admin user and test cross-user field access
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def create_admin_and_test():
    """Create admin user and test field access"""
    
    # Create admin user
    print("📝 Creating admin user...")
    admin_data = {
        "phone": "9999999999",
        "password": "admin123",
        "name": "Admin User",
        "role": "admin",
        "email": "admin@example.com",
        "village": "Admin Village",
        "mandal": "Admin Mandal",
        "district": "Admin District"
    }
    
    create_response = requests.post(f"{BASE_URL}/api/auth/register", json=admin_data)
    print(f"Create admin status: {create_response.status_code}")
    
    # Login as admin
    print("\n🔐 Logging in as admin...")
    login_response = requests.post(f"{BASE_URL}/api/auth/login", json={
        "phone": "9999999999",
        "password": "admin123"
    })
    
    if login_response.status_code == 200:
        token_data = login_response.json()
        admin_token = token_data.get("access_token")
        admin_user = token_data.get('user')
        
        print(f"✅ Admin login successful: {admin_user.get('name')}")
        
        # Now try to access the other user's fields
        headers = {
            "accept": "application/json",
            "Authorization": f"Bearer {admin_token}"
        }
        
        target_user_id = "b5ccc361-1269-4b75-a174-631d7b2b3d88"
        print(f"\n🔍 Admin accessing fields of user: {target_user_id}")
        
        fields_response = requests.get(f"{BASE_URL}/api/fields/owner/{target_user_id}", headers=headers)
        
        print(f"Status: {fields_response.status_code}")
        
        if fields_response.status_code == 200:
            fields = fields_response.json()
            print(f"✅ Admin can access {len(fields)} fields:")
            
            for field in fields:
                print(f"  🌾 {field.get('field_name', 'Unknown')}")
                print(f"     Owner: {field.get('user_id')}")
                print(f"     Area: {field.get('area_ha', 0)} ha")
                print()
                
            print(f"🎯 Admin curl command:")
            print(f"curl -X 'GET' \\")
            print(f"  'http://localhost:8000/api/fields/owner/{target_user_id}' \\")
            print(f"  -H 'accept: application/json' \\")
            print(f"  -H 'Authorization: Bearer {admin_token}'")
            
        else:
            print(f"❌ Admin access failed: {fields_response.text}")
    else:
        print(f"❌ Admin login failed: {login_response.text}")

if __name__ == "__main__":
    create_admin_and_test()
