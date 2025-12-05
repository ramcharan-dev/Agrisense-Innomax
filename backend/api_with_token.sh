#!/bin/bash

# Store token in variable
TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJiNWNjYzM2MS0xMjY5LTRiNzUtYTE3NC02MzFkN2IyYjNkODgiLCJyb2xlIjoiZmFybWVyIiwiZXhwIjoxNzMzMTU0NjY3fQ.xyz123abc..."

# Make API call with token
curl -X 'GET' \
  'http://localhost:8000/api/fields/owner/b5ccc361-1269-4b75-a174-631d7b2b3d88' \
  -H 'accept: application/json' \
  -H "Authorization: Bearer $TOKEN"
