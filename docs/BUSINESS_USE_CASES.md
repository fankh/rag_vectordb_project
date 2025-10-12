# RAG Application for Custom Business Areas

## Table of Contents
- [Overview](#overview)
- [What Data to Save in Vector Database](#what-data-to-save-in-vector-database)
- [Business Use Cases](#business-use-cases)
- [Data Processing Workflow](#data-processing-workflow)
- [Best Practices](#best-practices)
- [Implementation Examples](#implementation-examples)

---

## Overview

This RAG (Retrieval-Augmented Generation) application can be customized for various business areas by:
1. **Storing relevant business documents** in the vector database
2. **Organizing data with proper metadata** for efficient retrieval
3. **Setting up domain-specific queries** for accurate answers
4. **Tracking usage and analytics** for continuous improvement

---

## What Data to Save in Vector Database

### 1. **Customer Support & Service**

**Data Types:**
- ✅ FAQs and knowledge base articles
- ✅ Product manuals and guides
- ✅ Troubleshooting documentation
- ✅ Past support ticket resolutions
- ✅ Common customer questions and answers
- ✅ Product specifications

**Metadata to Include:**
```json
{
  "category": "troubleshooting",
  "product": "ProductX",
  "version": "2.0",
  "priority": "high",
  "language": "en",
  "last_updated": "2025-01-15"
}
```

**Collection Organization:**
- `customer_support_faq` - Frequently asked questions
- `product_manuals` - Product documentation
- `troubleshooting_guides` - Technical solutions
- `support_tickets_resolved` - Historical resolutions

---

### 2. **Human Resources (HR)**

**Data Types:**
- ✅ Company policies and procedures
- ✅ Employee handbooks
- ✅ Benefits documentation
- ✅ Training materials
- ✅ Onboarding guides
- ✅ Compliance documents
- ✅ Performance review templates

**Metadata to Include:**
```json
{
  "document_type": "policy",
  "department": "HR",
  "effective_date": "2025-01-01",
  "applies_to": "all_employees",
  "confidential": false,
  "version": "3.2"
}
```

**Collection Organization:**
- `hr_policies` - Company policies
- `employee_benefits` - Benefits information
- `training_materials` - Training content
- `onboarding_docs` - New hire resources

---

### 3. **Legal & Compliance**

**Data Types:**
- ✅ Contracts and agreements
- ✅ Legal precedents and case law
- ✅ Compliance regulations
- ✅ Terms and conditions
- ✅ Privacy policies
- ✅ Regulatory documents

**Metadata to Include:**
```json
{
  "document_type": "contract",
  "jurisdiction": "US-CA",
  "effective_date": "2024-06-01",
  "expiry_date": "2026-06-01",
  "parties": ["CompanyA", "CompanyB"],
  "status": "active",
  "confidentiality": "high"
}
```

**Collection Organization:**
- `legal_contracts` - All contracts
- `compliance_regulations` - Regulatory docs
- `legal_precedents` - Case references
- `privacy_policies` - Privacy documentation

---

### 4. **E-commerce & Retail**

**Data Types:**
- ✅ Product catalogs and descriptions
- ✅ Pricing information
- ✅ Inventory specifications
- ✅ Product reviews and ratings
- ✅ Shipping and return policies
- ✅ Supplier documentation

**Metadata to Include:**
```json
{
  "product_id": "SKU12345",
  "category": "electronics",
  "brand": "BrandX",
  "price": 299.99,
  "stock_status": "in_stock",
  "rating": 4.5,
  "tags": ["wireless", "portable", "2024"]
}
```

**Collection Organization:**
- `product_catalog` - Product information
- `product_reviews` - Customer reviews
- `policies_shipping` - Shipping/returns
- `supplier_docs` - Supplier information

---

### 5. **Internal Knowledge Base / Company Wiki**

**Data Types:**
- ✅ Process documentation
- ✅ Best practices guides
- ✅ Technical specifications
- ✅ Project documentation
- ✅ Meeting notes and decisions
- ✅ Department guides

**Metadata to Include:**
```json
{
  "department": "engineering",
  "project": "Project Alpha",
  "author": "team_lead",
  "status": "published",
  "tags": ["api", "architecture", "microservices"],
  "last_updated": "2025-10-01",
  "access_level": "internal"
}
```

**Collection Organization:**
- `engineering_docs` - Technical documentation
- `process_guides` - Standard procedures
- `project_docs` - Project-specific info
- `meeting_notes` - Decision records

---

### 6. **Healthcare & Medical**

**Data Types:**
- ✅ Medical protocols and procedures
- ✅ Drug information and interactions
- ✅ Patient care guidelines
- ✅ Research papers and studies
- ✅ Clinical trial data
- ✅ Medical equipment manuals

**Metadata to Include:**
```json
{
  "document_type": "protocol",
  "specialty": "cardiology",
  "evidence_level": "high",
  "publication_date": "2024-12-01",
  "source": "medical_journal",
  "peer_reviewed": true
}
```

---

### 7. **Financial Services**

**Data Types:**
- ✅ Financial regulations and compliance
- ✅ Investment research reports
- ✅ Risk assessment documents
- ✅ Audit reports
- ✅ Market analysis
- ✅ Financial procedures

**Metadata to Include:**
```json
{
  "report_type": "market_analysis",
  "sector": "technology",
  "date": "2025-Q1",
  "analyst": "analyst_id",
  "risk_level": "medium",
  "classification": "internal"
}
```

---

## Data Processing Workflow

### Step 1: Data Collection

```python
# Collect business documents from various sources
sources = [
    "./data/policies/*.pdf",
    "./data/manuals/*.docx",
    "./data/faqs/*.txt",
    "https://company-wiki.internal/docs",
]
```

### Step 2: Document Preparation

**Clean and preprocess:**
- Remove headers/footers that repeat
- Extract text from tables and images (OCR if needed)
- Normalize formatting
- Remove sensitive information (PII redaction)

### Step 3: Chunking Strategy

**Choose appropriate chunk size based on content:**

```python
# For technical documentation - smaller chunks
chunk_size = 500
chunk_overlap = 100

# For narrative content - larger chunks
chunk_size = 1500
chunk_overlap = 300

# For FAQs - question-answer pairs
# Keep each Q&A as a single chunk
```

### Step 4: Metadata Enrichment

**Add business context:**

```python
metadata = {
    "source": "employee_handbook_2025.pdf",
    "department": "HR",
    "page": 42,
    "section": "Benefits",
    "category": "health_insurance",
    "last_updated": "2025-01-01",
    "author": "HR Department",
    "version": "5.0",
    "access_level": "employees_only"
}
```

### Step 5: Vector Storage

**Organize into collections:**

```python
from src.rag_pipeline import RAGPipeline
from src.vector_stores import get_vector_store

# Create collection for HR documents
vector_store = get_vector_store(
    store_type="chroma",
    collection_name="hr_policies_2025",
    persist_directory="./chroma_db"
)

rag = RAGPipeline(
    vector_store=vector_store,
    chunk_size=1000,
    chunk_overlap=200
)

# Add documents with metadata
rag.add_texts(
    texts=document_chunks,
    metadatas=metadata_list
)
```

### Step 6: Query Interface Setup

**Create domain-specific queries:**

```python
# Customer support query
result = rag.query(
    question="How do I reset my password?",
    k=5,  # Retrieve top 5 relevant chunks
    return_sources=True
)

# Filter by metadata
filtered_results = rag.query(
    question="What are the health insurance options?",
    k=3,
    metadata_filter={"category": "health_insurance"}
)
```

### Step 7: Analytics and Monitoring

**Track usage:**

```python
from src.database.app_database import AppDatabase

db = AppDatabase()

# Log queries
db.log_query(
    collection_name="hr_policies_2025",
    query="health insurance options",
    k=5,
    results_count=5,
    duration_ms=250
)

# Get statistics
stats = db.get_query_stats()
print(f"Total queries: {stats['total_queries']}")
print(f"Average response time: {stats['average_duration_ms']}ms")
```

---

## Best Practices

### 1. **Data Quality**

✅ **Clean your data:**
- Remove duplicates
- Fix formatting issues
- Standardize terminology
- Validate accuracy

✅ **Version control:**
- Track document versions
- Archive outdated content
- Maintain update history

### 2. **Chunking Strategy**

✅ **Context preservation:**
- Keep related information together
- Maintain paragraph/section coherence
- Use semantic boundaries

✅ **Chunk size guidelines:**
| Content Type | Chunk Size | Overlap |
|--------------|-----------|---------|
| FAQs | 300-500 | 50-100 |
| Technical docs | 800-1200 | 150-250 |
| Legal documents | 1000-1500 | 200-300 |
| Product descriptions | 400-800 | 100-150 |

### 3. **Metadata Design**

✅ **Required fields:**
- `source` - Document source
- `created_at` - Creation timestamp
- `updated_at` - Last update timestamp
- `category` - Content category

✅ **Optional but recommended:**
- `department` - Responsible department
- `access_level` - Access permissions
- `language` - Document language
- `tags` - Searchable tags
- `version` - Document version

### 4. **Collection Organization**

✅ **Separate by:**
- **Domain** - customer_support, hr, legal
- **Time period** - policies_2025, contracts_2024
- **Access level** - public, internal, confidential
- **Language** - docs_en, docs_es, docs_fr

### 5. **Security Considerations**

✅ **Access control:**
- Implement user authentication
- Role-based access to collections
- Audit logs for sensitive queries
- Redact PII before storage

✅ **Data privacy:**
- Comply with GDPR/CCPA
- Encrypt sensitive data
- Regular security audits
- Data retention policies

### 6. **Performance Optimization**

✅ **Indexing:**
- Use appropriate vector dimensions
- Index frequently queried fields
- Regular index maintenance

✅ **Caching:**
- Cache common queries
- Store frequently accessed results
- Invalidate cache on updates

### 7. **Quality Assurance**

✅ **Testing:**
- Test with real user queries
- Validate answer accuracy
- Measure response relevance
- A/B test different chunking strategies

✅ **Monitoring:**
- Track query patterns
- Monitor response times
- Analyze failed queries
- User feedback collection

---

## Implementation Examples

### Example 1: Customer Support Knowledge Base

```python
from src.rag_pipeline import RAGPipeline
from src.vector_stores import get_vector_store
from src.database.app_database import AppDatabase

# Initialize
db = AppDatabase()
vector_store = get_vector_store(
    store_type="chroma",
    collection_name="customer_support_kb"
)

rag = RAGPipeline(
    vector_store=vector_store,
    llm_provider="gemini",
    llm_model="gemini-2.0-flash",
    chunk_size=800,
    chunk_overlap=150,
    db=db,
    enable_logging=True
)

# Add FAQs
faqs = [
    {
        "text": "Q: How do I reset my password?\nA: Click 'Forgot Password' on the login page, enter your email, and follow the reset link sent to you.",
        "metadata": {"category": "account", "type": "faq", "priority": "high"}
    },
    {
        "text": "Q: How do I cancel my subscription?\nA: Go to Settings > Billing > Cancel Subscription. You'll retain access until the end of your billing period.",
        "metadata": {"category": "billing", "type": "faq", "priority": "high"}
    }
]

for faq in faqs:
    rag.add_texts([faq["text"]], [faq["metadata"]])

# Query
result = rag.query(
    question="I forgot my password, what should I do?",
    k=3,
    return_sources=True
)

print(f"Answer: {result['answer']}")
```

### Example 2: HR Policy Assistant

```python
# Load company policies
policy_docs = [
    "./data/hr/employee_handbook.pdf",
    "./data/hr/benefits_guide.pdf",
    "./data/hr/code_of_conduct.pdf"
]

rag = RAGPipeline(
    vector_store=get_vector_store(
        store_type="chroma",
        collection_name="hr_policies"
    ),
    chunk_size=1200,
    chunk_overlap=250
)

# Add policies with metadata
for policy_file in policy_docs:
    docs_added = rag.add_file(
        file_path=policy_file,
        metadata={
            "department": "HR",
            "year": "2025",
            "type": "policy",
            "confidential": False
        }
    )

# Query
answer = rag.query(
    question="What is the remote work policy?",
    k=5
)
```

### Example 3: E-commerce Product Search

```python
# Add product catalog
products = [
    {
        "text": "Wireless Bluetooth Headphones - Premium sound quality with active noise cancellation. 30-hour battery life. Comfortable over-ear design.",
        "metadata": {
            "product_id": "WBH-001",
            "category": "electronics",
            "price": 199.99,
            "brand": "AudioPro",
            "in_stock": True,
            "rating": 4.5
        }
    }
]

rag = RAGPipeline(
    vector_store=get_vector_store(
        store_type="chroma",
        collection_name="product_catalog"
    ),
    chunk_size=500,
    chunk_overlap=100
)

for product in products:
    rag.add_texts([product["text"]], [product["metadata"]])

# Search products
result = rag.query(
    question="I need headphones with good battery life",
    k=10
)
```

---

## Advanced Patterns

### Pattern 1: Multi-Collection Search

```python
# Search across multiple collections
collections = ["policies_2025", "policies_2024", "faq_current"]

all_results = []
for collection in collections:
    rag = get_rag_instance(collection)
    results = rag.query(question, k=3)
    all_results.extend(results)

# Rank and deduplicate results
final_answer = aggregate_and_rank(all_results)
```

### Pattern 2: Metadata Filtering

```python
# Filter by department and date
result = rag.query(
    question="What are the travel expense policies?",
    k=5,
    metadata_filter={
        "department": "finance",
        "year": "2025",
        "status": "active"
    }
)
```

### Pattern 3: Session-Based Conversation

```python
# Track conversation context
session_id = "user123_session"

rag = RAGPipeline(
    vector_store=vector_store,
    session_id=session_id,
    db=db,
    enable_logging=True
)

# Multi-turn conversation
questions = [
    "What are the health insurance options?",
    "Which one covers dental?",
    "How much does it cost per month?"
]

for q in questions:
    answer = rag.query(q, k=3)
    print(f"Q: {q}\nA: {answer}\n")
```

---

## Next Steps

1. **Choose your use case** from the examples above
2. **Prepare your data** following the best practices
3. **Set up collections** with appropriate metadata
4. **Test with sample queries** to validate accuracy
5. **Deploy and monitor** for continuous improvement

For code examples, see:
- `examples/business_examples/` - Business-specific implementations
- `examples/rag_with_database_logging.py` - Full logging example
- `chromadb_cli.py` - Manual data inspection tool

---

**Created:** 2025-10-06
**Last Updated:** 2025-10-06
