# Business Use Case Examples

Practical examples for implementing RAG in various business scenarios.

## Available Examples

### 1. Customer Support Knowledge Base
**File:** `customer_support_rag.py`

Build an automated customer support system that answers common questions.

**Features:**
- FAQ management with categories
- Multi-turn conversation support
- Response time tracking
- Source attribution
- Analytics dashboard

**Use Cases:**
- Technical support automation
- Product documentation Q&A
- Self-service customer portal
- Support ticket deflection

**Run Demo:**
```bash
source venv/bin/activate
python examples/business_examples/customer_support_rag.py
```

**Interactive Mode:**
```bash
python examples/business_examples/customer_support_rag.py --interactive
```

---

### 2. HR Policy Assistant
**File:** `hr_policy_assistant.py`

Employee self-service for HR policies and procedures.

**Features:**
- Company policy search
- Benefits information lookup
- PTO and leave policies
- Professional development guidelines
- Expense reimbursement rules

**Use Cases:**
- Employee onboarding
- Policy clarification
- Benefits enrollment support
- HR help desk automation

**Run Demo:**
```bash
source venv/bin/activate
python examples/business_examples/hr_policy_assistant.py
```

---

## General Usage Pattern

All examples follow this pattern:

```python
# 1. Initialize RAG with appropriate settings
rag, db = setup_<domain>_assistant()

# 2. Add domain-specific documents
add_<domain>_documents(rag)

# 3. Query the system
result = rag.query(
    question="Your question here",
    k=3,
    return_sources=True
)

# 4. Track analytics
stats = db.get_query_stats()
```

## Data Organization

### Chunk Sizes by Content Type

| Content Type | Chunk Size | Overlap | Use Case |
|--------------|-----------|---------|----------|
| FAQs | 500-800 | 100-150 | Customer Support |
| Policies | 1000-1500 | 200-300 | HR Documents |
| Technical Docs | 800-1200 | 150-250 | Product Manuals |
| Legal Documents | 1200-2000 | 250-400 | Contracts, Compliance |

### Metadata Best Practices

Always include:
```python
metadata = {
    "category": "domain_category",
    "type": "document_type",
    "version": "1.0",
    "last_updated": "2025-10-06",
    "priority": "high|medium|low"
}
```

## Creating Your Own Example

1. Copy a template example
2. Modify the document structure
3. Adjust chunk size for your content
4. Update metadata schema
5. Customize the query logic

```python
from src.rag_pipeline import RAGPipeline
from src.vector_stores import get_vector_store
from src.database.app_database import AppDatabase

def setup_your_domain():
    db = AppDatabase()
    vector_store = get_vector_store(
        store_type="chroma",
        collection_name="your_domain",
        persist_directory="./chroma_db"
    )

    rag = RAGPipeline(
        vector_store=vector_store,
        chunk_size=1000,  # Adjust for your content
        chunk_overlap=200,
        db=db,
        enable_logging=True
    )

    return rag, db

def add_your_documents(rag):
    documents = [
        {
            "text": "Your document content...",
            "metadata": {
                "category": "your_category",
                # Add relevant metadata
            }
        }
    ]

    for doc in documents:
        rag.add_texts([doc["text"]], [doc["metadata"]])
```

## More Examples Coming Soon

- **Legal Contract Analysis** - Contract review and clause extraction
- **E-commerce Product Search** - Semantic product search
- **Company Wiki** - Internal knowledge base
- **Financial Research** - Investment research assistant
- **Medical Protocols** - Healthcare procedure lookup

## See Also

- **[BUSINESS_USE_CASES.md](../../BUSINESS_USE_CASES.md)** - Complete business use case guide
- **[README.md](../../README.md)** - Main project documentation
- **[API_DOCUMENTATION.md](../../API_DOCUMENTATION.md)** - API reference

## Contributing

To add a new business example:

1. Create a new file: `<domain>_<purpose>.py`
2. Follow the existing structure
3. Include comprehensive docstrings
4. Add metadata examples
5. Update this README

---

**Last Updated:** 2025-10-06
