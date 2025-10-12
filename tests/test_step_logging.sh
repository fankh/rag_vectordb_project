#!/bin/bash

# Test script to demonstrate the detailed step-by-step logging

echo "==============================================="
echo "RAG Pipeline - Step-by-Step Logging Test"
echo "==============================================="
echo ""

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}[1/4]${NC} Stopping any existing server..."
pkill -f "uvicorn.*main:app" 2>/dev/null
sleep 2

echo -e "${BLUE}[2/4]${NC} Starting server with DEBUG logging..."
cd /root/development/rag_vectordb_project
source venv/bin/activate
nohup python -m uvicorn src.api.main:app --host 0.0.0.0 --port 8000 > /tmp/rag_server.log 2>&1 &
SERVER_PID=$!
echo "Server PID: $SERVER_PID"

echo -e "${BLUE}[3/4]${NC} Waiting for server startup..."
sleep 10

# Check if server is running
if curl -s http://localhost:8000/health > /dev/null; then
    echo -e "${GREEN}✓${NC} Server is healthy"
else
    echo "✗ Server failed to start. Check /tmp/rag_server.log"
    exit 1
fi

echo -e "${BLUE}[4/4]${NC} Sending test query..."
echo ""
echo "Query: 'What can Google Gemini do?'"
echo "Collection: gemini_connection_test"
echo ""

# Send query and capture response
RESPONSE=$(curl -s -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"collection":"gemini_connection_test","question":"What can Google Gemini do?","k":2}')

echo "Response:"
echo "$RESPONSE" | jq '.'

echo ""
echo "==============================================="
echo "Checking logs/app.log for STEP logs..."
echo "==============================================="
echo ""

# Give logs time to be written
sleep 2

# Extract and display STEP logs
if grep -q "STEP" logs/app.log; then
    echo -e "${GREEN}✓ Found STEP logs in logs/app.log:${NC}"
    echo ""
    tail -200 logs/app.log | jq -r 'select(.message | contains("STEP")) | "\(.timestamp) | \(.level) | \(.message)"' 2>/dev/null | tail -15
else
    echo "Checking console output instead..."
    if grep -q "STEP" /tmp/rag_server.log; then
        echo -e "${GREEN}✓ Found STEP logs in /tmp/rag_server.log:${NC}"
        echo ""
        tail -200 /tmp/rag_server.log | jq -r 'select(.message | contains("STEP")) | "\(.timestamp) | \(.level) | \(.message)"' 2>/dev/null | tail -15
    else
        echo "No STEP logs found yet. Raw log excerpt:"
        tail -30 logs/app.log | jq -r 'select(.logger == "src.rag_pipeline" or .logger == "src.vector_stores.chromadb") | "\(.level) - \(.message)"' 2>/dev/null
    fi
fi

echo ""
echo "==============================================="
echo "Test Complete!"
echo "==============================================="
echo ""
echo "To view all detailed logs:"
echo "  tail -f logs/app.log | jq -r '.message'"
echo ""
echo "To see only STEP logs:"
echo "  tail -f logs/app.log | jq -r 'select(.message | contains(\"STEP\")) | .message'"
echo ""
echo "Server is still running (PID: $SERVER_PID)"
echo "To stop: kill $SERVER_PID"
echo ""
