#!/bin/bash

# Step 1: Login and get token
echo "🔐 Getting authentication token..."
LOGIN_RESPONSE=$(curl -s -X 'POST' \
  'http://localhost:8000/api/auth/login' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
    "phone": "1234678909",
    "password": "123456"
  }')

echo "Login Response: $LOGIN_RESPONSE"

# Extract token (requires jq for JSON parsing)
ACCESS_TOKEN=$(echo $LOGIN_RESPONSE | jq -r '.access_token')

if [ "$ACCESS_TOKEN" == "null" ] || [ -z "$ACCESS_TOKEN" ]; then
    echo "❌ Failed to get access token"
    exit 1
fi

echo "✅ Access token obtained: ${ACCESS_TOKEN:0:20}..."

# Step 2: Use token to access protected endpoint
echo ""
echo "🔍 Testing authenticated API call..."
API_RESPONSE=$(curl -s -X 'GET' \
  'http://localhost:8000/api/fields/owner/b5ccc361-1269-4b75-a174-631d7b2b3d88' \
  -H 'accept: application/json' \
  -H "Authorization: Bearer $ACCESS_TOKEN")

echo "API Response: $API_RESPONSE"

# Check if successful
if echo "$API_RESPONSE" | jq -e '.detail' > /dev/null 2>&1; then
    echo "❌ API call failed"
else
    echo "✅ API call successful"
fi
