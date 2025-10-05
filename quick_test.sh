#!/bin/bash

# Quick Test Script for RAG Application
# Tests basic functionality with detailed output

BASE_URL="http://localhost:8000"
SESSION_ID="quick_test_$(date +%s)"

echo "=========================================="
echo "RAG Application - Quick Test"
echo "=========================================="
echo "Server: $BASE_URL"
echo "Session: $SESSION_ID"
echo ""

# Test 1: Health Check
echo "[1/7] Testing health endpoint..."
HEALTH=$(curl -s "$BASE_URL/health")
echo "Response: $HEALTH"
if echo "$HEALTH" | jq -e '.status == "healthy"' > /dev/null 2>&1; then
    echo "✓ Health check passed"
else
    echo "✗ Health check failed"
    exit 1
fi
echo ""

# Test 2: List Collections
echo "[2/7] Listing collections..."
COLLECTIONS=$(curl -s "$BASE_URL/collections")
echo "Response: $COLLECTIONS" | jq '.'
echo ""

# Test 3: Create Collection
echo "[3/7] Creating test collection..."
CREATE_RESP=$(curl -s -X POST "$BASE_URL/collections" \
  -H "Content-Type: application/json" \
  -d '{"name": "quick_test_col", "embedding_type": "huggingface"}')
echo "Response: $CREATE_RESP" | jq '.'
echo ""

# Test 4: Add Text Documents
echo "[4/7] Adding text documents..."
ADD_DOCS=$(curl -s -X POST "$BASE_URL/documents" \
  -H "Content-Type: application/json" \
  -d '{
    "collection": "quick_test_col",
    "texts": ["Python is a programming language.", "AI is transforming technology."]
  }')
echo "Response: $ADD_DOCS" | jq '.'
echo ""

# Test 5: Basic Query
echo "[5/7] Running basic query..."
QUERY1=$(curl -s -X POST "$BASE_URL/query" \
  -H "Content-Type: application/json" \
  -d '{
    "collection": "quick_test_col",
    "question": "What is Python?",
    "k": 2
  }')
echo "Question: What is Python?"
echo "Answer: $(echo $QUERY1 | jq -r '.answer' | head -c 100)..."
echo ""

# Test 6: Query with Session
echo "[6/7] Running query with session tracking..."
QUERY2=$(curl -s -X POST "$BASE_URL/query" \
  -H "Content-Type: application/json" \
  -d "{
    \"collection\": \"quick_test_col\",
    \"question\": \"Tell me about AI\",
    \"k\": 2,
    \"session_id\": \"$SESSION_ID\"
  }")
echo "Question: Tell me about AI"
echo "Answer: $(echo $QUERY2 | jq -r '.answer' | head -c 100)..."
echo ""

# Test 7: Verify Database
echo "[7/7] Verifying database..."
python3 - "$SESSION_ID" <<'PYTHON'
import sys
sys.path.insert(0, '.')
from src.database.app_database import AppDatabase

db = AppDatabase()
info = db.get_database_size()
print(f"Collections: {info['counts']['collections']}")
print(f"Sessions: {info['counts']['sessions']}")
print(f"Contexts: {info['counts']['contexts']}")
print(f"Prompts: {info['counts']['prompts']}")
print(f"Query history: {info['counts']['query_history']}")

# Check session
session_id = sys.argv[1] if len(sys.argv) > 1 else None
if session_id:
    session = db.get_session(session_id)
    if session:
        print(f"\n✓ Session '{session_id}' found!")
        contexts = db.get_contexts(session_id)
        print(f"✓ Session has {len(contexts)} context(s)")
PYTHON

echo ""
echo "=========================================="
echo "Quick Test Complete!"
echo "=========================================="
echo ""
echo "Check database: python verify_database_logging.py"
echo ""
