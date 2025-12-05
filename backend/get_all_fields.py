#!/usr/bin/env python3
"""
Get all fields for the current user with complete details
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def get_all_my_fields():
    """Get all fields for current user with complete details"""
    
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
        
        # Get all fields for current user
        headers = {
            "accept": "application/json",
            "Authorization": f"Bearer {access_token}"
        }
        
        print(f"\n🔍 Getting all fields for current user...")
        
        # Use the /api/fields/ endpoint for current user
        fields_response = requests.get(f"{BASE_URL}/api/fields/", headers=headers)
        
        print(f"Status: {fields_response.status_code}")
        
        if fields_response.status_code == 200:
            fields = fields_response.json()
            print(f"✅ Found {len(fields)} fields:")
            print("=" * 80)
            
            for i, field in enumerate(fields, 1):
                print(f"\n🌾 Field #{i}: {field.get('field_name', 'Unknown')}")
                print("-" * 40)
                print(f"📍 Location: {field.get('village', 'Unknown')}, {field.get('mandal', 'Unknown')}, {field.get('district', 'Unknown')}")
                print(f"📏 Area: {field.get('area_ha', 0)} hectares")
                print(f"🌱 Current Crop: {field.get('current_crop', 'None')}")
                print(f"📅 Sowing Date: {field.get('sowing_date', 'Not set')}")
                print(f"📅 Expected Harvest: {field.get('expected_harvest_date', 'Not set')}")
                print(f"🏷️  Surya Number: {field.get('surya_number', 'Not set')}")
                print(f"📍 Coordinates: ({field.get('latitude', 'N/A')}, {field.get('longitude', 'N/A')})")
                
                # Owner information
                print(f"\n👤 Owner Details:")
                print(f"   Name: {field.get('user_name', 'Unknown')}")
                print(f"   Phone: {field.get('user_phone', 'Unknown')}")
                print(f"   Email: {field.get('user_email', 'Unknown')}")
                print(f"   Role: {field.get('user_role', 'Unknown')}")
                print(f"   Is Owner: {'Yes' if field.get('is_owner') else 'No'}")
                
                # Field metadata
                print(f"\n📋 Field Metadata:")
                print(f"   Field ID: {field.get('field_id', 'Unknown')}")
                print(f"   User ID: {field.get('user_id', 'Unknown')}")
                print(f"   Created: {field.get('created_at', 'Unknown')}")
                print(f"   Updated: {field.get('updated_at', 'Unknown')}")
                
                print("\n" + "=" * 80)
                
            # Provide curl command
            print(f"\n🎯 Ready-to-use curl command:")
            print(f"curl -X 'GET' \\")
            print(f"  'http://localhost:8000/api/fields/' \\")
            print(f"  -H 'accept: application/json' \\")
            print(f"  -H 'Authorization: Bearer {access_token}'")
            
            # Show raw JSON option
            print(f"\n📄 Raw JSON response:")
            print(f"curl -X 'GET' '{BASE_URL}/api/fields/' -H 'Authorization: Bearer {access_token}' | python -m json.tool")
            
        else:
            print(f"❌ Error: {fields_response.text}")
            
    else:
        print(f"❌ Login failed: {response.text}")

if __name__ == "__main__":
    get_all_my_fields()
