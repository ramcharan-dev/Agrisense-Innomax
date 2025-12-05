#!/usr/bin/env python3
"""
Quick token getter for Swagger authorization
"""

import requests
import json

def get_token_for_swagger():
    """Get JWT token for Swagger authorization"""
    
    response = requests.post('http://localhost:8000/api/auth/login', json={
        "phone": "1234678909",
        "password": "123456"
    })
    
    if response.status_code == 200:
        token_data = response.json()
        access_token = token_data.get("access_token")
        
        print("🔐 Token for Swagger Authorization:")
        print("=" * 50)
        print(f"Bearer {access_token}")
        print("=" * 50)
        print("\n📋 Copy this line and paste it in Swagger:")
        print(f"Bearer {access_token}")
        print("\n✅ Now you can test all APIs!")
        
    else:
        print(f"❌ Login failed: {response.text}")

if __name__ == "__main__":
    get_token_for_swagger()
