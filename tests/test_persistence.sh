#!/bin/bash

# Test script to demonstrate API persistence

echo "==================================================="
echo "Testing RAG API Persistence"
echo "==================================================="
echo ""

BASE_URL="http://localhost:8000"

echo "1. Creating a test collection..."
curl -s -X POST "$BASE_URL/collections" \
  -H "Content-Type: application/json" \
  -d '{"name": "test_persist", "embedding_type": "huggingface"}' | jq .
echo ""

echo "2. Adding documents to the collection..."
curl -s -X POST "$BASE_URL/documents" \
  -H "Content-Type: application/json" \
  -d '{
    "collection": "test_persist",
    "texts": [
      "The capital of France is Paris.",
      "Python is a popular programming language."
    ]
  }' | jq .
echo ""

echo "3. Listing collections..."
curl -s -X GET "$BASE_URL/collections" | jq .
echo ""

echo "4. Querying the collection..."
curl -s -X POST "$BASE_URL/query" \
  -H "Content-Type: application/json" \
  -d '{
    "collection": "test_persist",
    "question": "What is the capital of France?",
    "k": 2
  }' | jq .
echo ""

echo "==================================================="
echo "Now restart the server and run this again to verify"
echo "that the 'test_persist' collection still exists!"
echo "==================================================="
