# ChromaDB CLI - Quick Reference Guide

A command-line tool for manually searching and inspecting ChromaDB collections.

## Setup

```bash
# Make sure you're in the project directory
cd /root/development/rag_vectordb_project

# Activate virtual environment
source venv/bin/activate
```

## Commands

### 1. List All Collections

```bash
python chromadb_cli.py list
```

**Output:**
```
============================================================
ChromaDB Collections (9 found)
============================================================
1. services_test (2 documents)
2. gemini_connection_test (3 documents)
3. quick_test_col (0 documents)
...
```

### 2. Show Collection Information

```bash
python chromadb_cli.py info <collection_name>
```

**Example:**
```bash
python chromadb_cli.py info gemini_connection_test
```

**Output:**
```
============================================================
Collection: gemini_connection_test
============================================================

Document count: 3
Has documents: True

Showing first 5 documents:
------------------------------------------------------------

[1] Content (preview):
  Google Gemini is a powerful large language model...
  Metadata: None
```

### 3. Semantic Search (Most Useful!)

```bash
python chromadb_cli.py search <collection_name> "<query>" --k <number>
```

**Examples:**
```bash
# Search for Python-related content
python chromadb_cli.py search my_documents "Python" --k 3

# Search for FastAPI information
python chromadb_cli.py search gemini_connection_test "FastAPI" --k 2

# Search for AI concepts
python chromadb_cli.py search my_documents "machine learning" --k 5
```

**Output:**
```
============================================================
Searching: gemini_connection_test
Query: FastAPI
Top K: 2
============================================================

Found 2 results:

[1] Score: 0.6846
Content: FastAPI is a modern, fast web framework...
Metadata: {}
------------------------------------------------------------
[2] Score: 1.6660
Content: ChromaDB is an open-source embedding...
Metadata: {}
```

**Note:** Lower scores = better match (distance metric)

### 4. Export Collection to JSON

```bash
python chromadb_cli.py export <collection_name> <output_file>
```

**Example:**
```bash
python chromadb_cli.py export my_documents backup.json
```

**Output:**
```
Exporting collection 'my_documents' to backup.json...
✓ Exported 20 documents to backup.json
```

### 5. Execute Raw SQL Queries

```bash
python chromadb_cli.py sql "<SQL_query>"
```

**Examples:**
```bash
# List all collections
python chromadb_cli.py sql "SELECT * FROM collections"

# Count collections
python chromadb_cli.py sql "SELECT name, COUNT(*) as count FROM collections GROUP BY name"

# Get collection IDs
python chromadb_cli.py sql "SELECT id, name FROM collections"

# Check table schema
python chromadb_cli.py sql "PRAGMA table_info(collections)"
```

**Output:**
```
============================================================
Executing SQL Query
============================================================
Query: SELECT name, COUNT(*) as count FROM collections GROUP BY name

name | count
------------------------------------------------------------
my_documents | 1
gemini_connection_test | 1
...

Total rows: 9
```

### 6. Use Custom ChromaDB Directory

```bash
python chromadb_cli.py --persist-dir /path/to/chroma_db list
python chromadb_cli.py --persist-dir ./backup/chroma_db info my_collection
```

## Common Use Cases

### Find Similar Documents

```bash
# Find documents similar to a concept
python chromadb_cli.py search my_docs "neural networks" --k 5

# Find documents about a specific topic
python chromadb_cli.py search research "climate change" --k 10
```

### Debug Collection Content

```bash
# Check what's in a collection
python chromadb_cli.py info my_collection

# See all documents
python chromadb_cli.py export my_collection view.json
cat view.json | jq '.documents[]' | head -20
```

### Verify Data After Upload

```bash
# 1. Upload via API
curl -X POST "http://localhost:8000/documents" \
  -F "collection=test" \
  -F 'texts=["New document"]'

# 2. Verify it's there
python chromadb_cli.py info test
python chromadb_cli.py search test "New document" --k 1
```

### Database Inspection

```bash
# See all collections
python chromadb_cli.py list

# Check database structure
python chromadb_cli.py sql "SELECT name FROM sqlite_master WHERE type='table'"

# Get collection metadata
python chromadb_cli.py sql "SELECT id, name, topic FROM collections"
```

## Advanced Examples

### Search Multiple Collections

```bash
# Create a script
for collection in $(python chromadb_cli.py list | grep -oP '\d+\. \K\w+'); do
    echo "=== Searching $collection ==="
    python chromadb_cli.py search "$collection" "Python" --k 1
done
```

### Export All Collections

```bash
# Backup all collections
for collection in $(python chromadb_cli.py list | grep -oP '\d+\. \K\w+'); do
    python chromadb_cli.py export "$collection" "backup_${collection}.json"
done
```

### Find Which Collection Contains Specific Content

```bash
# Search all collections for a term
for collection in $(python chromadb_cli.py list | grep -oP '\d+\. \K\w+'); do
    echo "=== $collection ==="
    python chromadb_cli.py search "$collection" "your search term" --k 1 | grep -A5 "Score:"
done
```

## Alternative Methods

### Using Python Script Directly

```python
from src.utils.chromadb_helper import ChromaDBHelper

helper = ChromaDBHelper(persist_directory="./chroma_db")

# List collections
collections = helper.list_all_collections()
print(collections)

# Search manually
from src.vector_stores.chromadb import ChromaDBStore

store = ChromaDBStore(
    collection_name="my_docs",
    persist_directory="./chroma_db"
)

results = store.similarity_search("Python", k=5)
for doc in results:
    print(doc.page_content)
```

### Using Existing Examples

```bash
# Run the ChromaDB access examples
python examples/chromadb_sqlite_access.py

# Run RAG with database logging examples
python examples/rag_with_database_logging.py
```

### Using SQLite CLI Directly

```bash
# Install sqlite3 if needed
apt-get install sqlite3

# Open ChromaDB database
sqlite3 ./chroma_db/chroma.sqlite3

# Run SQL commands
sqlite> .tables
sqlite> SELECT * FROM collections;
sqlite> .quit
```

## Tips

1. **Lower score = better match** - Distance-based scoring
2. **Use --k parameter** to control number of results
3. **Quotes are important** - Always quote your search queries
4. **Export before deleting** - Backup collections before removal
5. **Search is semantic** - It understands meaning, not just keywords

## Troubleshooting

### ModuleNotFoundError
```bash
# Make sure virtual environment is activated
source venv/bin/activate
```

### Collection not found
```bash
# List all collections first
python chromadb_cli.py list

# Use exact collection name (case-sensitive)
python chromadb_cli.py info "My_Collection"
```

### No results found
```bash
# Check if collection has documents
python chromadb_cli.py info my_collection

# Try broader search terms
python chromadb_cli.py search my_collection "general term" --k 10
```

## Help

```bash
# General help
python chromadb_cli.py --help

# Command-specific help
python chromadb_cli.py search --help
python chromadb_cli.py sql --help
```

---

**Created:** 2025-10-06
**Tool:** chromadb_cli.py
**Location:** /root/development/rag_vectordb_project/chromadb_cli.py
