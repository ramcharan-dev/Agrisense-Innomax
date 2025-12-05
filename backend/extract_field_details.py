#!/usr/bin/env python3
"""
Extract field details and user information from /api/fields/ endpoint
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def extract_field_and_user_details():
    """Get fields and extract user details from user_id"""
    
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
        print(f"Current User ID: {current_user.get('user_id')}")
        
        # Get all fields for current user
        headers = {
            "accept": "application/json",
            "Authorization": f"Bearer {access_token}"
        }
        
        print(f"\n🔍 Getting all fields...")
        
        fields_response = requests.get(f"{BASE_URL}/api/fields/", headers=headers)
        
        if fields_response.status_code == 200:
            fields = fields_response.json()
            print(f"✅ Found {len(fields)} fields:")
            print("=" * 80)
            
            # Extract unique user_ids from fields
            unique_users = set()
            for field in fields:
                user_id = field.get('user_id')
                if user_id:
                    unique_users.add(user_id)
            
            print(f"\n👥 Found {len(unique_users)} unique user(s) in field data:")
            
            for field in fields:
                print(f"\n🌾 Field: {field.get('field_name', 'Unknown')}")
                print("-" * 40)
                
                # Extract user_id from field
                field_user_id = field.get('user_id')
                print(f"🆔 Field User ID: {field_user_id}")
                
                # Check if this is current user's field
                is_current_user = field_user_id == current_user.get('user_id')
                print(f"🔒 Is Current User: {'Yes' if is_current_user else 'No'}")
                
                # Field details
                print(f"📍 Location: {field.get('village', 'Unknown')}, {field.get('mandal', 'Unknown')}")
                print(f"📏 Area: {field.get('area_ha', 0)} ha")
                print(f"🌱 Crop: {field.get('current_crop', 'None')}")
                print(f"📅 Sowing: {field.get('sowing_date', 'Not set')}")
                print(f"📅 Harvest: {field.get('expected_harvest_date', 'Not set')}")
                print(f"🏷️  Surya: {field.get('surya_number', 'Not set')}")
                print(f"📍 GPS: ({field.get('latitude', 'N/A')}, {field.get('longitude', 'N/A')})")
                
                # User details from field response
                print(f"\n👤 User Details (from field):")
                print(f"   Name: {field.get('user_name', 'Unknown')}")
                print(f"   Phone: {field.get('user_phone', 'Unknown')}")
                print(f"   Email: {field.get('user_email', 'Unknown')}")
                print(f"   Role: {field.get('user_role', 'Unknown')}")
                print(f"   Is Owner: {'Yes' if field.get('is_owner') else 'No'}")
                
                # Field metadata
                print(f"\n📋 Metadata:")
                print(f"   Field ID: {field.get('field_id', 'Unknown')}")
                print(f"   Created: {field.get('created_at', 'Unknown')}")
                print(f"   Updated: {field.get('updated_at', 'Unknown')}")
                
                print("\n" + "=" * 80)
            
            # Show how to use user_id to get more details
            print(f"\n🎯 How to use user_id for more details:")
            print("=" * 50)
            
            for user_id in unique_users:
                print(f"\n📋 Using User ID: {user_id}")
                print(f"curl -X 'GET' \\")
                print(f"  '{BASE_URL}/api/fields/owner/{user_id}' \\")
                print(f"  -H 'accept: application/json' \\")
                print(f"  -H 'Authorization: Bearer {access_token}'")
            
            # Alternative: Get user profile
            print(f"\n👤 Get User Profile:")
            print(f"curl -X 'GET' \\")
            print(f"  '{BASE_URL}/api/profile/' \\")
            print(f"  -H 'accept: application/json' \\")
            print(f"  -H 'Authorization: Bearer {access_token}'")
            
        else:
            print(f"❌ Error getting fields: {fields_response.text}")
            
    else:
        print(f"❌ Login failed: {response.text}")

if __name__ == "__main__":
    extract_field_and_user_details()
