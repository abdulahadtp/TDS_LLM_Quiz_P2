#!/bin/bash
# Bash script with curl commands for testing the API
# Run this script or copy individual commands to test

BASE_URL="http://localhost:8000"
EMAIL="22f2000647@ds.study.iitm.ac.in"
SECRET="Procastination"
DEMO_URL="https://tds-llm-analysis.s-anand.net/demo"

echo "=========================================="
echo "LLM Quiz Agent API - Curl Test Commands"
echo "=========================================="
echo ""

# Test 1: Health Check
echo "1. Health Check:"
echo "curl -X GET $BASE_URL/health"
echo ""
curl -X GET "$BASE_URL/health"
echo ""
echo ""

# Test 2: Valid Request
echo "2. Valid Request (200 expected):"
echo "curl -X POST $BASE_URL/ \\"
echo "  -H \"Content-Type: application/json\" \\"
echo "  -d '{\"email\": \"$EMAIL\", \"secret\": \"$SECRET\", \"url\": \"https://example.com\"}'"
echo ""
curl -X POST "$BASE_URL/" \
  -H "Content-Type: application/json" \
  -d "{\"email\": \"$EMAIL\", \"secret\": \"$SECRET\", \"url\": \"https://example.com\"}"
echo ""
echo ""

# Test 3: Invalid Secret (403 expected)
echo "3. Invalid Secret (403 expected):"
echo "curl -X POST $BASE_URL/ \\"
echo "  -H \"Content-Type: application/json\" \\"
echo "  -d '{\"email\": \"$EMAIL\", \"secret\": \"wrong_secret\", \"url\": \"https://example.com\"}'"
echo ""
curl -X POST "$BASE_URL/" \
  -H "Content-Type: application/json" \
  -d "{\"email\": \"$EMAIL\", \"secret\": \"wrong_secret\", \"url\": \"https://example.com\"}"
echo ""
echo ""

# Test 4: Malformed JSON (400 expected)
echo "4. Malformed JSON (400 expected):"
echo "curl -X POST $BASE_URL/ \\"
echo "  -H \"Content-Type: application/json\" \\"
echo "  -d '{\"email\": \"$EMAIL\", \"secret\": \"$SECRET\", \"url\":}'"
echo ""
curl -X POST "$BASE_URL/" \
  -H "Content-Type: application/json" \
  -d '{"email": "'"$EMAIL"'", "secret": "'"$SECRET"'", "url":}'
echo ""
echo ""

# Test 5: Demo URL (Full functional test)
echo "5. Demo URL Functional Test:"
echo "⚠️  This will start background processing. Check server logs for progress."
echo "curl -X POST $BASE_URL/ \\"
echo "  -H \"Content-Type: application/json\" \\"
echo "  -d '{\"email\": \"$EMAIL\", \"secret\": \"$SECRET\", \"url\": \"$DEMO_URL\"}'"
echo ""
read -p "Run demo URL test? (y/n): " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Yy]$ ]]
then
    curl -X POST "$BASE_URL/" \
      -H "Content-Type: application/json" \
      -d "{\"email\": \"$EMAIL\", \"secret\": \"$SECRET\", \"url\": \"$DEMO_URL\"}"
    echo ""
    echo "✅ Request sent. Monitor server logs to see background processing."
fi

echo ""
echo "=========================================="
echo "Testing complete!"
echo "=========================================="


