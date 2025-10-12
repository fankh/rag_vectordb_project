#!/bin/bash

################################################################################
# RAG Application - Comprehensive Feature Test Script
# Tests all features including documents (texts, files, URLs) with logging
################################################################################

set -e  # Exit on error

# Configuration
BASE_URL="${BASE_URL:-http://localhost:8000}"
LOG_FILE="test_results_$(date +%Y%m%d_%H%M%S).log"
TEST_DATA_DIR="./test_data"
SESSION_ID="test_session_$(date +%s)"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Counters
TESTS_RUN=0
TESTS_PASSED=0
TESTS_FAILED=0
START_TIME=$(date +%s)

################################################################################
# Helper Functions
################################################################################

log() {
    local level=$1
    shift
    local message="$@"
    local timestamp=$(date '+%H:%M:%S')

    case $level in
        INFO)
            echo -e "${CYAN}[$timestamp] [INFO]${NC} $message" | tee -a "$LOG_FILE"
            ;;
        SUCCESS)
            echo -e "${GREEN}[$timestamp] [✓]${NC} $message" | tee -a "$LOG_FILE"
            ;;
        ERROR)
            echo -e "${RED}[$timestamp] [✗]${NC} $message" | tee -a "$LOG_FILE"
            ;;
        WARN)
            echo -e "${YELLOW}[$timestamp] [!]${NC} $message" | tee -a "$LOG_FILE"
            ;;
        SECTION)
            echo -e "\n${BLUE}[$timestamp] ====== $message ======${NC}" | tee -a "$LOG_FILE"
            ;;
    esac
}

run_test() {
    local test_name="$1"
    local test_func="$2"

    ((TESTS_RUN++))
    log SECTION "Test $TESTS_RUN: $test_name"

    local test_start=$(date +%s%3N)

    if $test_func; then
        local test_end=$(date +%s%3N)
        local duration=$((test_end - test_start))
        ((TESTS_PASSED++))
        log SUCCESS "$test_name - PASSED (${duration}ms)"
        return 0
    else
        local test_end=$(date +%s%3N)
        local duration=$((test_end - test_start))
        ((TESTS_FAILED++))
        log ERROR "$test_name - FAILED (${duration}ms)"
        return 1
    fi
}

http_get() {
    local endpoint="$1"
    local response=$(curl -s -w "\n%{http_code}" "$BASE_URL$endpoint")
    local body=$(echo "$response" | sed '$d')
    local status=$(echo "$response" | tail -n1)

    echo "$body" >> "$LOG_FILE"

    if [[ $status -ge 200 && $status -lt 300 ]]; then
        echo "$body"
        return 0
    else
        log ERROR "HTTP $status: $body"
        return 1
    fi
}

http_post() {
    local endpoint="$1"
    local data="$2"
    local content_type="${3:-application/json}"

    local response=$(curl -s -w "\n%{http_code}" \
        -X POST "$BASE_URL$endpoint" \
        -H "Content-Type: $content_type" \
        -d "$data")

    local body=$(echo "$response" | sed '$d')
    local status=$(echo "$response" | tail -n1)

    echo "$body" >> "$LOG_FILE"

    if [[ $status -ge 200 && $status -lt 300 ]]; then
        echo "$body"
        return 0
    else
        log ERROR "HTTP $status: $body"
        return 1
    fi
}

http_delete() {
    local endpoint="$1"
    local response=$(curl -s -w "\n%{http_code}" -X DELETE "$BASE_URL$endpoint")
    local body=$(echo "$response" | sed '$d')
    local status=$(echo "$response" | tail -n1)

    echo "$body" >> "$LOG_FILE"

    if [[ $status -ge 200 && $status -lt 300 ]]; then
        echo "$body"
        return 0
    else
        log ERROR "HTTP $status: $body"
        return 1
    fi
}

http_post_multipart() {
    local endpoint="$1"
    shift
    local curl_args=("$@")

    local response=$(curl -s -w "\n%{http_code}" \
        -X POST "$BASE_URL$endpoint" \
        "${curl_args[@]}")

    local body=$(echo "$response" | sed '$d')
    local status=$(echo "$response" | tail -n1)

    echo "$body" >> "$LOG_FILE"

    if [[ $status -ge 200 && $status -lt 300 ]]; then
        echo "$body"
        return 0
    else
        log ERROR "HTTP $status: $body"
        return 1
    fi
}

################################################################################
# Test Functions
################################################################################

test_health_check() {
    log INFO "Checking if API server is running..."
    local response=$(http_get "/health")

    if echo "$response" | jq -e '.status == "healthy"' > /dev/null 2>&1; then
        log INFO "Server is healthy: $(echo $response | jq -r '.version')"
        return 0
    else
        log ERROR "Health check failed"
        return 1
    fi
}

test_create_collections() {
    log INFO "Creating test collections..."

    # Create collection for text tests
    local resp1=$(http_post "/collections" '{"name": "test_texts", "embedding_type": "huggingface"}')
    if ! echo "$resp1" | jq -e '.name == "test_texts"' > /dev/null 2>&1; then
        log WARN "Collection test_texts may already exist"
    fi

    # Create collection for file tests
    local resp2=$(http_post "/collections" '{"name": "test_files", "embedding_type": "huggingface"}')
    if ! echo "$resp2" | jq -e '.name == "test_files"' > /dev/null 2>&1; then
        log WARN "Collection test_files may already exist"
    fi

    # Create collection for URL tests
    local resp3=$(http_post "/collections" '{"name": "test_urls", "embedding_type": "huggingface"}')
    if ! echo "$resp3" | jq -e '.name == "test_urls"' > /dev/null 2>&1; then
        log WARN "Collection test_urls may already exist"
    fi

    # List collections
    local list_resp=$(http_get "/collections")
    local count=$(echo "$list_resp" | jq -r '.count')
    log INFO "Total collections: $count"

    return 0
}

test_add_text_documents() {
    log INFO "Adding text documents with metadata..."

    local data=$(cat <<'EOF'
{
  "collection": "test_texts",
  "texts": [
    "Python is a high-level, interpreted programming language known for its simplicity and readability. It was created by Guido van Rossum and first released in 1991.",
    "Machine learning is a subset of artificial intelligence that enables systems to learn and improve from experience without being explicitly programmed. It focuses on developing computer programs that can access data and use it to learn for themselves.",
    "Deep learning is a subset of machine learning based on artificial neural networks with multiple layers. These neural networks attempt to simulate the behavior of the human brain to learn from large amounts of data.",
    "Natural language processing (NLP) is a branch of AI that helps computers understand, interpret and manipulate human language. It draws from many disciplines including computer science and computational linguistics.",
    "Vector databases are specialized databases designed to store and efficiently search vector embeddings. They are essential for applications involving semantic search, recommendation systems, and RAG applications."
  ],
  "metadatas": [
    {"topic": "programming", "language": "python", "year": "1991"},
    {"topic": "AI", "category": "machine_learning"},
    {"topic": "AI", "category": "deep_learning"},
    {"topic": "AI", "category": "nlp"},
    {"topic": "database", "category": "vector_db"}
  ],
  "chunk_size": 500,
  "chunk_overlap": 50
}
EOF
)

    local response=$(http_post "/documents" "$data")

    local docs_added=$(echo "$response" | jq -r '.documents_added')
    local chunks=$(echo "$response" | jq -r '.chunks_created')

    log INFO "Added $docs_added documents, created $chunks chunks"

    if [[ $docs_added -gt 0 ]]; then
        return 0
    else
        return 1
    fi
}

test_add_file_documents() {
    log INFO "Adding documents from files..."

    # Create sample text file
    local txt_file="$TEST_DATA_DIR/sample_doc.txt"
    cat > "$txt_file" <<'EOF'
Artificial Intelligence: A Comprehensive Overview

Artificial Intelligence (AI) refers to the simulation of human intelligence in machines that are programmed to think and learn like humans. The term may also be applied to any machine that exhibits traits associated with a human mind, such as learning and problem-solving.

History of AI:
The field of AI research was founded at a workshop at Dartmouth College in 1956. The attendees became the leaders of AI research for decades. They and their students wrote programs that were, to most people, simply astonishing: computers were learning checkers strategies, solving word problems in algebra, proving logical theorems and speaking English.

Types of AI:
1. Narrow AI (Weak AI): AI that is designed to perform a specific task, such as voice recognition.
2. General AI (Strong AI): AI that has generalized human cognitive abilities.
3. Superintelligent AI: AI that surpasses human intelligence and ability.

Applications of AI:
- Healthcare: Disease diagnosis, drug discovery, personalized medicine
- Finance: Fraud detection, algorithmic trading, risk assessment
- Transportation: Self-driving cars, traffic prediction, route optimization
- Customer Service: Chatbots, virtual assistants, sentiment analysis
- Manufacturing: Predictive maintenance, quality control, supply chain optimization

The future of AI holds immense potential for transforming various aspects of human life, but it also raises important ethical and societal questions that need to be addressed.
EOF

    # Create sample markdown file
    local md_file="$TEST_DATA_DIR/sample_doc.md"
    cat > "$md_file" <<'EOF'
# The Rise of Large Language Models

## Introduction

Large Language Models (LLMs) have revolutionized the field of natural language processing and artificial intelligence. These models, trained on vast amounts of text data, can generate human-like text, answer questions, translate languages, and perform various other language-related tasks.

## Key Developments

### GPT Series
- **GPT-1** (2018): Introduced transformer-based language modeling
- **GPT-2** (2019): Demonstrated impressive text generation capabilities
- **GPT-3** (2020): Scaled to 175 billion parameters, showing emergent abilities
- **GPT-4** (2023): Multimodal capabilities and improved reasoning

### Other Notable Models
- **BERT**: Bidirectional Encoder Representations from Transformers
- **T5**: Text-to-Text Transfer Transformer
- **LLaMA**: Meta's open-source language models
- **Gemini**: Google's multimodal AI model
- **Claude**: Anthropic's constitutional AI assistant

## Applications

1. **Content Creation**: Writing articles, stories, and marketing copy
2. **Code Generation**: Assisting developers with programming tasks
3. **Question Answering**: Providing information and explanations
4. **Translation**: Converting text between languages
5. **Summarization**: Condensing long documents into key points

## Challenges

- **Hallucinations**: Models sometimes generate false or nonsensical information
- **Bias**: Training data may contain and perpetuate societal biases
- **Resource Intensive**: Training requires significant computational power
- **Context Limitations**: Models have limited context windows
- **Interpretability**: Understanding how models make decisions

## Future Directions

The future of LLMs includes:
- Improved reasoning capabilities
- Better factual accuracy
- Reduced computational requirements
- Enhanced multimodal understanding
- Stronger alignment with human values

## Conclusion

Large Language Models represent a significant advancement in AI technology, offering powerful tools for various applications while presenting new challenges that researchers and developers continue to address.
EOF

    # Upload text file
    local resp1=$(http_post_multipart "/documents" \
        -F "collection=test_files" \
        -F "files=@$txt_file" \
        -F "chunk_size=800" \
        -F "chunk_overlap=100")

    log INFO "Uploaded text file: $(echo $resp1 | jq -r '.message')"

    # Upload markdown file
    local resp2=$(http_post_multipart "/documents" \
        -F "collection=test_files" \
        -F "files=@$md_file" \
        -F "chunk_size=800" \
        -F "chunk_overlap=100")

    log INFO "Uploaded markdown file: $(echo $resp2 | jq -r '.message')"

    return 0
}

test_add_url_documents() {
    log INFO "Adding documents from URLs..."
    log WARN "URL fetching requires network access and may be slow"

    # Note: Using example.com as it's always available
    local data=$(cat <<'EOF'
{
  "collection": "test_urls",
  "urls": ["https://example.com"],
  "chunk_size": 1000,
  "chunk_overlap": 200
}
EOF
)

    local response=$(http_post "/documents" "$data")

    if echo "$response" | jq -e '.documents_added' > /dev/null 2>&1; then
        local docs=$(echo "$response" | jq -r '.documents_added')
        log INFO "Added $docs documents from URLs"
        return 0
    else
        log WARN "URL processing may have failed (this is OK for testing)"
        return 0  # Don't fail test if URL is unreachable
    fi
}

test_query_basic() {
    log INFO "Testing basic query without session..."

    local data='{"collection": "test_texts", "question": "What is Python?", "k": 3}'
    local response=$(http_post "/query" "$data")

    local answer=$(echo "$response" | jq -r '.answer')
    local question=$(echo "$response" | jq -r '.question')

    log INFO "Q: $question"
    log INFO "A: ${answer:0:100}..."

    if [[ -n "$answer" && "$answer" != "null" ]]; then
        return 0
    else
        return 1
    fi
}

test_query_with_session() {
    log INFO "Testing query with session tracking..."
    log INFO "Session ID: $SESSION_ID"

    # First query in session
    local data1=$(cat <<EOF
{
  "collection": "test_texts",
  "question": "What is machine learning?",
  "k": 3,
  "session_id": "$SESSION_ID"
}
EOF
)

    local resp1=$(http_post "/query" "$data1")
    local answer1=$(echo "$resp1" | jq -r '.answer')
    log INFO "Q1: What is machine learning?"
    log INFO "A1: ${answer1:0:80}..."

    # Second query in same session
    local data2=$(cat <<EOF
{
  "collection": "test_texts",
  "question": "How does it differ from deep learning?",
  "k": 3,
  "session_id": "$SESSION_ID"
}
EOF
)

    local resp2=$(http_post "/query" "$data2")
    local answer2=$(echo "$resp2" | jq -r '.answer')
    log INFO "Q2: How does it differ from deep learning?"
    log INFO "A2: ${answer2:0:80}..."

    # Third query in same session
    local data3=$(cat <<EOF
{
  "collection": "test_texts",
  "question": "What are vector databases used for?",
  "k": 3,
  "session_id": "$SESSION_ID"
}
EOF
)

    local resp3=$(http_post "/query" "$data3")
    local answer3=$(echo "$resp3" | jq -r '.answer')
    log INFO "Q3: What are vector databases used for?"
    log INFO "A3: ${answer3:0:80}..."

    if [[ -n "$answer1" && -n "$answer2" && -n "$answer3" ]]; then
        return 0
    else
        return 1
    fi
}

test_query_with_sources() {
    log INFO "Testing query with source documents..."

    local data=$(cat <<'EOF'
{
  "collection": "test_texts",
  "question": "Explain natural language processing",
  "k": 2,
  "return_sources": true
}
EOF
)

    local response=$(http_post "/query" "$data")

    local answer=$(echo "$response" | jq -r '.answer')
    local sources_count=$(echo "$response" | jq '.sources | length')

    log INFO "Answer: ${answer:0:80}..."
    log INFO "Source documents returned: $sources_count"

    if [[ $sources_count -gt 0 ]]; then
        echo "$response" | jq -r '.sources[0].content' | head -c 100 >> "$LOG_FILE"
        return 0
    else
        return 1
    fi
}

test_query_file_collection() {
    log INFO "Testing query on file collection..."

    local data='{"collection": "test_files", "question": "What are the types of AI?", "k": 3, "return_sources": true}'
    local response=$(http_post "/query" "$data")

    local answer=$(echo "$response" | jq -r '.answer')
    local sources=$(echo "$response" | jq '.sources | length')

    log INFO "Answer: ${answer:0:100}..."
    log INFO "Sources: $sources"

    if [[ -n "$answer" && "$answer" != "null" ]]; then
        return 0
    else
        return 1
    fi
}

test_database_verification() {
    log INFO "Verifying database logging..."

    # Run Python script to check database
    python3 <<'PYTHON_SCRIPT'
import sys
sys.path.insert(0, '.')

from src.database.app_database import AppDatabase

db = AppDatabase(db_path="./sqlite/data.sqlite3")

# Get database info
info = db.get_database_size()
print(f"✓ Database size: {info['size_mb']} MB")
print(f"✓ Collections: {info['counts']['collections']}")
print(f"✓ Sessions: {info['counts']['sessions']}")
print(f"✓ Contexts: {info['counts']['contexts']}")
print(f"✓ Prompts: {info['counts']['prompts']}")
print(f"✓ Query history: {info['counts']['query_history']}")

# Get query stats
query_stats = db.get_query_stats()
print(f"\n✓ Total queries logged: {query_stats['total_queries']}")
print(f"✓ Average k value: {query_stats['average_k']}")

# Get prompt stats
prompt_stats = db.get_prompt_stats()
print(f"\n✓ Total prompts logged: {prompt_stats['total_prompts']}")
print(f"✓ Average duration: {prompt_stats['average_duration_ms']:.2f}ms")

# Check if session exists
session_id = sys.argv[1] if len(sys.argv) > 1 else None
if session_id:
    session = db.get_session(session_id)
    if session:
        print(f"\n✓ Session '{session_id}' found")
        print(f"  Created: {session['created_at']}")
        print(f"  Last activity: {session['last_activity']}")

        # Get session contexts
        contexts = db.get_contexts(session_id, limit=10)
        print(f"  Contexts saved: {len(contexts)}")
    else:
        print(f"\n✗ Session '{session_id}' not found")
        sys.exit(1)

sys.exit(0)
PYTHON_SCRIPT

    local exit_code=$?

    if [[ $exit_code -eq 0 ]]; then
        return 0
    else
        return 1
    fi
}

test_list_collections() {
    log INFO "Listing all collections..."

    local response=$(http_get "/collections")
    local count=$(echo "$response" | jq -r '.count')

    log INFO "Total collections: $count"
    echo "$response" | jq -r '.collections[]' | while read -r col; do
        log INFO "  - $col"
    done

    if [[ $count -gt 0 ]]; then
        return 0
    else
        return 1
    fi
}

test_analytics() {
    log INFO "Running analytics check..."

    # Run Python script for detailed analytics
    python3 <<'PYTHON_SCRIPT'
import sys
sys.path.insert(0, '.')

from src.database.app_database import AppDatabase

db = AppDatabase()

print("\n" + "="*70)
print("DATABASE ANALYTICS")
print("="*70)

# Query statistics by collection
query_stats = db.get_query_stats()
print(f"\nQuery Statistics:")
print(f"  Total: {query_stats['total_queries']}")
print(f"  Avg k: {query_stats['average_k']}")

if query_stats['by_collection']:
    print(f"\n  By Collection:")
    for col in query_stats['by_collection']:
        print(f"    - {col['collection_name']}: {col['count']} queries, "
              f"avg {col['avg_duration']:.0f}ms")

# Prompt statistics
prompt_stats = db.get_prompt_stats()
print(f"\nPrompt Statistics:")
print(f"  Total: {prompt_stats['total_prompts']}")
print(f"  Avg duration: {prompt_stats['average_duration_ms']:.2f}ms")

if prompt_stats['by_model']:
    print(f"\n  By Model:")
    for model in prompt_stats['by_model']:
        print(f"    - {model['model']}: {model['count']} prompts")

# Recent queries
print(f"\nRecent Queries (last 5):")
recent = db.get_query_history(limit=5)
for q in recent:
    print(f"  - {q['query'][:60]}... (k={q['k']}, {q['duration_ms']}ms)")

print("="*70)
PYTHON_SCRIPT

    return 0
}

################################################################################
# Main Test Execution
################################################################################

main() {
    # Print header
    echo ""
    echo "==================================================================="
    echo "          RAG Application - Comprehensive Feature Test            "
    echo "==================================================================="
    echo "Test Date: $(date '+%Y-%m-%d %H:%M:%S')"
    echo "Server: $BASE_URL"
    echo "Log File: $LOG_FILE"
    echo "Session ID: $SESSION_ID"
    echo "==================================================================="
    echo ""

    # Create test data directory
    mkdir -p "$TEST_DATA_DIR"

    # Initialize log file
    echo "RAG Application Test Log - $(date)" > "$LOG_FILE"
    echo "Server: $BASE_URL" >> "$LOG_FILE"
    echo "======================================" >> "$LOG_FILE"
    echo "" >> "$LOG_FILE"

    # Check dependencies
    log INFO "Checking dependencies..."
    if ! command -v jq &> /dev/null; then
        log ERROR "jq is not installed. Please install jq to run this script."
        exit 1
    fi

    if ! command -v curl &> /dev/null; then
        log ERROR "curl is not installed. Please install curl to run this script."
        exit 1
    fi

    if ! command -v python3 &> /dev/null; then
        log ERROR "python3 is not installed. Please install python3 to run this script."
        exit 1
    fi

    log INFO "All dependencies satisfied"

    # Run tests
    run_test "Health Check" test_health_check
    run_test "Create Collections" test_create_collections
    run_test "Add Text Documents" test_add_text_documents
    run_test "Add File Documents" test_add_file_documents
    run_test "Add URL Documents" test_add_url_documents
    run_test "Basic Query" test_query_basic
    run_test "Query with Session Tracking" test_query_with_session
    run_test "Query with Sources" test_query_with_sources
    run_test "Query File Collection" test_query_file_collection
    run_test "Database Verification" test_database_verification
    run_test "List Collections" test_list_collections
    run_test "Analytics Report" test_analytics

    # Calculate duration
    END_TIME=$(date +%s)
    DURATION=$((END_TIME - START_TIME))

    # Print summary
    echo ""
    echo "==================================================================="
    echo "                         TEST SUMMARY                              "
    echo "==================================================================="
    echo -e "Total Tests:  ${CYAN}${TESTS_RUN}${NC}"
    echo -e "Passed:       ${GREEN}${TESTS_PASSED}${NC}"
    echo -e "Failed:       ${RED}${TESTS_FAILED}${NC}"
    echo -e "Duration:     ${BLUE}${DURATION}s${NC}"
    echo "==================================================================="
    echo ""

    if [[ $TESTS_FAILED -eq 0 ]]; then
        echo -e "${GREEN}✓ All tests passed!${NC}"
        echo ""
        log INFO "Full log saved to: $LOG_FILE"
        echo ""
        echo "📊 Database Location: ./sqlite/data.sqlite3"
        echo "📁 ChromaDB Location: ./chroma_db/"
        echo "📝 Test Data: $TEST_DATA_DIR/"
        echo ""
        exit 0
    else
        echo -e "${RED}✗ Some tests failed. Check $LOG_FILE for details.${NC}"
        echo ""
        exit 1
    fi
}

# Run main function
main "$@"
