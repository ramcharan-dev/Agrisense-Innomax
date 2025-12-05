#!/bin/bash

echo "🔐 Fertilizer Advisory System - Authentication Helper"
echo "=================================================="

# Step 1: Login and get token
echo ""
echo "Step 1: Logging in to get access token..."
LOGIN_RESPONSE=$(curl -s -X 'POST' \
  'http://localhost:8000/api/auth/login' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
    "phone": "1234678909",
    "password": "123456"
  }')

echo "Login Response:"
echo "$LOGIN_RESPONSE" | python -m json.tool 2>/dev/null || echo "$LOGIN_RESPONSE"

# Extract token
ACCESS_TOKEN=$(echo "$LOGIN_RESPONSE" | python -c "
import json, sys
try:
    data = json.load(sys.stdin)
    print(data.get('access_token', ''))
except:
    pass
")

if [ -z "$ACCESS_TOKEN" ]; then
    echo "❌ Failed to get access token"
    echo ""
    echo "Creating test user first..."
    
    # Create test user
    CREATE_RESPONSE=$(curl -s -X 'POST' \
      'http://localhost:8000/api/auth/register' \
      -H 'accept: application/json' \
      -H 'Content-Type: application/json' \
      -d '{
        "phone": "1234678909",
        "password": "123456",
        "name": "Test Farmer",
        "role": "farmer",
        "email": "test@example.com",
        "village": "Test Village",
        "mandal": "Test Mandal",
        "district": "Test District"
      }')
    
    echo "Create User Response:"
    echo "$CREATE_RESPONSE" | python -m json.tool 2>/dev/null || echo "$CREATE_RESPONSE"
    
    echo ""
    echo "Trying login again..."
    LOGIN_RESPONSE=$(curl -s -X 'POST' \
      'http://localhost:8000/api/auth/login' \
      -H 'accept: application/json' \
      -H 'Content-Type: application/json' \
      -d '{
        "phone": "1234678909",
        "password": "123456"
      }')
    
    ACCESS_TOKEN=$(echo "$LOGIN_RESPONSE" | python -c "
import json, sys
try:
    data = json.load(sys.stdin)
    print(data.get('access_token', ''))
except:
    pass
")
fi

if [ -z "$ACCESS_TOKEN" ]; then
    echo "❌ Still failed to get token. Please check server status."
    exit 1
fi

echo "✅ Access token obtained: ${ACCESS_TOKEN:0:50}..."

# Step 2: Test the fields API with authentication
echo ""
echo "Step 2: Testing authenticated API call..."
echo "Making request to: http://localhost:8000/api/fields/owner/b5ccc361-1269-4b75-a174-631d7b2b3d88"

API_RESPONSE=$(curl -s -X 'GET' \
  'http://localhost:8000/api/fields/owner/b5ccc361-1269-4b75-a174-631d7b2b3d88' \
  -H 'accept: application/json' \
  -H "Authorization: Bearer $ACCESS_TOKEN")

echo ""
echo "API Response:"
echo "$API_RESPONSE" | python -m json.tool 2>/dev/null || echo "$API_RESPONSE"

# Check if successful
if echo "$API_RESPONSE" | grep -q '"detail"'; then
    echo ""
    echo "❌ API call failed - still getting authentication error"
    echo "Debugging info:"
    echo "- Token length: ${#ACCESS_TOKEN}"
    echo "- Token starts with: ${ACCESS_TOKEN:0:20}..."
else
    echo ""
    echo "✅ API call successful!"
fi

# Step 3: Provide ready-to-use curl command
echo ""
echo "Step 3: Ready-to-use curl command:"
echo "=================================="
echo "curl -X 'GET' \\"
echo "  'http://localhost:8000/api/fields/owner/b5ccc361-1269-4b75-a174-631d7b2b3d88' \\"
echo "  -H 'accept: application/json' \\"
echo "  -H 'Authorization: Bearer $ACCESS_TOKEN'"

echo ""
echo "🎯 Authentication helper complete!"
