# Data Preparation Guide for RAG Applications

## Overview

Proper data preparation is crucial for RAG application success. This guide covers how to prepare business documents for vector database storage.

---

## Table of Contents

1. [Data Collection](#data-collection)
2. [Document Cleaning](#document-cleaning)
3. [Chunking Strategies](#chunking-strategies)
4. [Metadata Design](#metadata-design)
5. [Quality Assurance](#quality-assurance)

---

## Data Collection

### Sources of Business Data

**Document Sources:**
- Internal wikis and SharePoint
- Google Docs / Microsoft Office files
- PDF documentation
- Help desk tickets and FAQs
- Email archives
- Database records
- API documentation
- Training materials

**Supported Formats:**
- ✅ PDF (.pdf)
- ✅ Word Documents (.docx)
- ✅ Text Files (.txt)
- ✅ Markdown (.md)
- ✅ URLs (web pages)
- ✅ Plain text strings

### Collection Process

```python
# Method 1: From files
documents = [
    "./data/policies/employee_handbook.pdf",
    "./data/manuals/product_guide.docx",
    "./data/faqs/customer_support.txt"
]

for doc_path in documents:
    rag.add_file(doc_path, metadata={...})

# Method 2: From URLs
urls = [
    "https://company.com/docs/api-reference",
    "https://internal-wiki.com/onboarding"
]

for url in urls:
    rag.add_url(url, metadata={...})

# Method 3: Direct text
texts = [
    "Q: How to reset password? A: Click forgot password...",
    "Product X specifications: Memory 16GB, Storage 512GB..."
]

rag.add_texts(texts, metadatas=[...])
```

---

## Document Cleaning

### Pre-processing Steps

#### 1. Remove Noise

```python
import re

def clean_document(text: str) -> str:
    """Clean document text"""

    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)

    # Remove page numbers (if pattern is consistent)
    text = re.sub(r'Page \d+ of \d+', '', text)

    # Remove headers/footers (company name, date, etc.)
    text = re.sub(r'^\s*Company Name.*$', '', text, flags=re.MULTILINE)

    # Remove special characters (keep punctuation)
    text = re.sub(r'[^\w\s\.\,\;\:\!\?\-\(\)\[\]]', '', text)

    # Fix common OCR errors
    text = text.replace('|', 'l')  # Common OCR mistake
    text = text.replace('0', 'O')  # Only in specific contexts

    return text.strip()
```

#### 2. Normalize Text

```python
def normalize_text(text: str) -> str:
    """Normalize text for consistency"""

    # Standardize line breaks
    text = text.replace('\r\n', '\n')

    # Standardize quotes
    text = text.replace('"', '"').replace('"', '"')
    text = text.replace(''', "'").replace(''', "'")

    # Normalize currency symbols
    text = text.replace('$', 'USD ')

    # Expand common abbreviations (domain-specific)
    abbreviations = {
        'FAQ': 'Frequently Asked Question',
        'PTO': 'Paid Time Off',
        'ROI': 'Return on Investment'
    }

    for abbr, full in abbreviations.items():
        text = re.sub(r'\b' + abbr + r'\b', full, text)

    return text
```

#### 3. Extract Structured Data

```python
def extract_tables(pdf_path: str) -> list:
    """Extract tables from PDFs"""
    import tabula

    tables = tabula.read_pdf(pdf_path, pages='all')

    # Convert tables to text
    table_texts = []
    for df in tables:
        text = df.to_string(index=False)
        table_texts.append(text)

    return table_texts

def extract_from_docx(docx_path: str) -> dict:
    """Extract text and tables from Word documents"""
    from docx import Document

    doc = Document(docx_path)

    # Extract paragraphs
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]

    # Extract tables
    tables = []
    for table in doc.tables:
        table_data = []
        for row in table.rows:
            row_data = [cell.text for cell in row.cells]
            table_data.append(' | '.join(row_data))
        tables.append('\n'.join(table_data))

    return {
        'paragraphs': paragraphs,
        'tables': tables
    }
```

---

## Chunking Strategies

### Why Chunking Matters

- **Too small**: Loss of context, fragmented answers
- **Too large**: Irrelevant information, poor retrieval
- **Just right**: Balanced context and precision

### Strategy 1: Fixed-Size Chunking

**Use for:** General documents, articles

```python
from langchain.text_splitter import RecursiveCharacterTextSplitter

splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200,
    separators=["\n\n", "\n", ". ", " ", ""]
)

chunks = splitter.split_text(document_text)
```

**Recommended sizes:**
- FAQs: 500-800 characters
- Articles: 1000-1500 characters
- Technical docs: 1200-1800 characters
- Legal documents: 1500-2500 characters

### Strategy 2: Semantic Chunking

**Use for:** Content with clear sections

```python
def semantic_chunking(text: str) -> list:
    """Chunk by semantic boundaries"""

    chunks = []

    # Split by headers (Markdown style)
    sections = re.split(r'\n#{1,3}\s+', text)

    for section in sections:
        if len(section) > 2000:
            # Further split large sections
            sub_chunks = splitter.split_text(section)
            chunks.extend(sub_chunks)
        else:
            chunks.append(section)

    return chunks
```

### Strategy 3: Q&A Pair Chunking

**Use for:** FAQs, documentation with Q&A format

```python
def chunk_qa_pairs(text: str) -> list:
    """Keep Q&A pairs together"""

    chunks = []

    # Pattern: Q: ... A: ...
    qa_pattern = r'Q:\s*(.+?)\s*A:\s*(.+?)(?=Q:|$)'
    matches = re.finditer(qa_pattern, text, re.DOTALL)

    for match in matches:
        question = match.group(1).strip()
        answer = match.group(2).strip()
        chunks.append(f"Q: {question}\nA: {answer}")

    return chunks
```

### Strategy 4: Sentence-Based Chunking

**Use for:** Precise retrieval requirements

```python
from langchain.text_splitter import SentenceTransformersTokenTextSplitter

splitter = SentenceTransformersTokenTextSplitter(
    chunk_overlap=50,
    tokens_per_chunk=256
)

chunks = splitter.split_text(text)
```

---

## Metadata Design

### Essential Metadata Fields

```python
metadata_template = {
    # Identification
    "document_id": "DOC-2025-001",
    "source": "employee_handbook.pdf",
    "title": "Employee Handbook 2025",

    # Categorization
    "category": "hr_policies",
    "subcategory": "benefits",
    "type": "policy",

    # Temporal
    "created_at": "2025-01-01",
    "updated_at": "2025-10-01",
    "effective_date": "2025-01-01",
    "expiry_date": "2025-12-31",

    # Content
    "language": "en",
    "page_number": 42,
    "section": "Health Benefits",

    # Business Context
    "department": "HR",
    "author": "HR Department",
    "version": "5.0",

    # Access Control
    "access_level": "employees_only",
    "confidential": False,

    # Custom Fields
    "tags": ["health", "insurance", "benefits"],
    "priority": "high",
    "region": "US"
}
```

### Metadata by Use Case

#### Customer Support
```python
{
    "category": "troubleshooting",
    "product": "Product X",
    "version": "2.0",
    "severity": "critical",
    "topic": "password_reset",
    "platform": "web",
    "last_updated": "2025-10-01"
}
```

#### HR Documents
```python
{
    "policy_type": "time_off",
    "applies_to": "all_employees",
    "effective_date": "2025-01-01",
    "department": "HR",
    "requires_approval": True,
    "version": "3.2"
}
```

#### Legal Documents
```python
{
    "document_type": "contract",
    "jurisdiction": "US-CA",
    "parties": ["Company A", "Company B"],
    "status": "active",
    "confidentiality": "high",
    "effective_date": "2024-06-01",
    "expiry_date": "2026-06-01"
}
```

#### E-commerce
```python
{
    "product_id": "SKU-12345",
    "category": "electronics",
    "brand": "BrandX",
    "price": 299.99,
    "stock_status": "in_stock",
    "rating": 4.5,
    "tags": ["wireless", "portable"]
}
```

---

## Quality Assurance

### Validation Checklist

**Before Adding to Vector DB:**

- [ ] Text is clean and readable
- [ ] No sensitive information (PII, credentials)
- [ ] Proper encoding (UTF-8)
- [ ] Chunks are meaningful (not mid-sentence)
- [ ] Metadata is complete and accurate
- [ ] Duplicates are removed
- [ ] Links and references are preserved
- [ ] Special characters are handled
- [ ] Tables are properly formatted
- [ ] Images have alt text descriptions

### Quality Checks

```python
def validate_chunk(chunk: str, metadata: dict) -> bool:
    """Validate chunk quality"""

    # Check minimum length
    if len(chunk) < 50:
        return False

    # Check for gibberish (too many special chars)
    special_char_ratio = len(re.findall(r'[^a-zA-Z0-9\s]', chunk)) / len(chunk)
    if special_char_ratio > 0.3:
        return False

    # Check metadata completeness
    required_fields = ['source', 'category', 'created_at']
    if not all(field in metadata for field in required_fields):
        return False

    # Check for PII (basic check)
    pii_patterns = [
        r'\b\d{3}-\d{2}-\d{4}\b',  # SSN
        r'\b\d{16}\b',  # Credit card
        r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'  # Email
    ]

    for pattern in pii_patterns:
        if re.search(pattern, chunk):
            print(f"Warning: Potential PII found in chunk")
            return False

    return True
```

### Testing Retrieval Quality

```python
def test_retrieval(rag, test_questions: list):
    """Test retrieval quality"""

    results = []

    for question in test_questions:
        result = rag.query(question, k=5, return_sources=True)

        # Check relevance
        sources = result.get('source_documents', [])
        relevance_score = calculate_relevance(question, sources)

        results.append({
            'question': question,
            'answer': result['answer'],
            'relevance': relevance_score,
            'sources_count': len(sources)
        })

    # Analyze results
    avg_relevance = sum(r['relevance'] for r in results) / len(results)
    print(f"Average relevance: {avg_relevance:.2f}")

    return results
```

---

## Complete Example

```python
from src.rag_pipeline import RAGPipeline
from src.vector_stores import get_vector_store

# 1. Collect documents
documents = load_documents("./data/policies/")

# 2. Clean and prepare
cleaned_docs = []
for doc in documents:
    text = clean_document(doc['text'])
    text = normalize_text(text)
    cleaned_docs.append(text)

# 3. Chunk appropriately
chunks = []
for doc_text in cleaned_docs:
    doc_chunks = semantic_chunking(doc_text)
    chunks.extend(doc_chunks)

# 4. Enrich with metadata
enriched_chunks = []
for i, chunk in enumerate(chunks):
    metadata = {
        "chunk_id": i,
        "source": "policies_2025",
        "category": "hr",
        "created_at": "2025-10-06"
    }

    # Validate
    if validate_chunk(chunk, metadata):
        enriched_chunks.append({
            'text': chunk,
            'metadata': metadata
        })

# 5. Store in vector DB
rag = RAGPipeline(
    vector_store=get_vector_store("chroma", "hr_policies"),
    chunk_size=1000,
    chunk_overlap=200
)

for item in enriched_chunks:
    rag.add_texts([item['text']], [item['metadata']])

print(f"✓ Added {len(enriched_chunks)} chunks to vector database")

# 6. Test retrieval
test_questions = [
    "What is the remote work policy?",
    "How much PTO do I get?",
    "What are the health insurance options?"
]

test_retrieval(rag, test_questions)
```

---

## Best Practices Summary

1. **Clean thoroughly** - Remove noise, normalize formatting
2. **Chunk intelligently** - Preserve context, use semantic boundaries
3. **Enrich metadata** - Add business context, enable filtering
4. **Validate quality** - Check for PII, test retrieval
5. **Monitor performance** - Track query success, iterate

---

**Last Updated:** 2025-10-06
