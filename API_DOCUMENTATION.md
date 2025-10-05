# RAG API - Simplified Documentation

## Quick Reference

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/health` | GET | Health check |
| `/collections` | POST | Create collection (optional) |
| `/collections` | GET | List collections |
| `/collections/{name}` | DELETE | Delete collection |
| `/documents` | POST | Add text/files/URLs (auto-creates collection) |
| `/query` | POST | Ask questions |

## Base URL
```
http://localhost:8000
```

---

## 1. Add Documents (Text, Files, or URLs)

**POST /documents**

The main unified endpoint - supports text, files, URLs, or any combination! Auto-creates collection.

### Add Text

```bash
curl -X POST "http://localhost:8000/documents" \
  -F "collection=my_docs" \
  -F 'texts=["Python is great.", "AI is awesome."]'
```

### Upload Files

```bash
curl -X POST "http://localhost:8000/documents" \
  -F "collection=my_docs" \
  -F "files=@document.pdf" \
  -F "files=@notes.txt"
```

### Fetch URLs

```bash
curl -X POST "http://localhost:8000/documents" \
  -F "collection=my_docs" \
  -F 'urls=["https://www.wcoomd.org/en/topics/nomenclature/instrument-and-tools/hs_convention.aspx"]'
```

### Mix Text, Files, and URLs

```bash
curl -X POST "http://localhost:8000/documents" \
  -F "collection=my_docs" \
  -F 'texts=["Some text"]' \
  -F 'urls=["https://example.com/article"]' \
  -F "files=@doc.pdf"
```

### Parameters

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| collection | string | ✅ Yes | - | Collection name |
| texts | JSON array | ⚠️ One required | null | `["text1", "text2"]` |
| files | file(s) | ⚠️ One required | null | PDF, TXT, DOCX, MD |
| urls | JSON array | ⚠️ One required | null | `["https://url1.com"]` |
| metadatas | JSON array | ❌ No | null | `[{"key": "val"}]` for texts |
| chunk_size | int | ❌ No | 1000 | Chunk size (100-4000) |
| chunk_overlap | int | ❌ No | 200 | Overlap (0-1000) |

**Note:** Must provide at least one of: `texts`, `files`, or `urls`.

### Response

```json
{
  "collection": "my_docs",
  "documents_added": 3,
  "chunks_created": 15,
  "message": "Added 2 text document(s); Added URL 'https://example.com/article' (saved PDF: ./data/https___example_com_article.pdf); Added file 'doc.pdf'"
}
```

### URL Feature Details:

When you provide URLs, the endpoint will:
1. Fetch the webpage content
2. Convert HTML to clean text using BeautifulSoup and html2text
3. Add the content to your collection with chunking
4. **Automatically save a PDF copy to `./data/` directory**

---

## 2. Query (Ask Questions)

**POST /query**

```bash
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{
    "collection": "my_docs",
    "question": "What is Python?",
    "k": 4,
    "return_sources": true
  }'
```

### Parameters

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| collection | string | ✅ Yes | - | Collection to query |
| question | string | ✅ Yes | - | Your question |
| k | int | ❌ No | 4 | Number of chunks to retrieve |
| return_sources | bool | ❌ No | false | Return source documents |

### Response

```json
{
  "question": "What is Python?",
  "answer": "Python is a high-level programming language...",
  "collection": "my_docs",
  "sources": [
    {
      "content": "Python is a programming language...",
      "metadata": {"source": "docs"}
    }
  ]
}
```

---

## 3. List Collections

**GET /collections**

```bash
curl -X GET "http://localhost:8000/collections"
```

### Response

```json
{
  "collections": ["my_docs", "research"],
  "count": 2
}
```

---

## 4. Create Collection (Optional)

**POST /collections**

**Only needed for custom embeddings!** Otherwise, skip this - collections auto-create.

```bash
curl -X POST "http://localhost:8000/collections" \
  -H "Content-Type: application/json" \
  -d '{"name": "premium", "embedding_type": "openai"}'
```

### Parameters

| Field | Type | Required | Default |
|-------|------|----------|---------|
| name | string | ✅ Yes | - |
| embedding_type | string | ❌ No | huggingface |

**embedding_type:** `huggingface` (free) or `openai` (requires API key)

---

## 5. Delete Collection

**DELETE /collections/{name}**

```bash
curl -X DELETE "http://localhost:8000/collections/my_docs"
```

---

## Complete Workflow Example

```bash
# 1. Add documents - text, files, AND URLs (collection auto-created!)
curl -X POST "http://localhost:8000/documents" \
  -F "collection=knowledge" \
  -F 'texts=["FastAPI is fast.", "Python is easy."]' \
  -F 'urls=["https://fastapi.tiangolo.com/"]' \
  -F "files=@guide.pdf"

# 2. Ask questions
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"collection": "knowledge", "question": "What is FastAPI?"}'

# 3. List collections
curl -X GET "http://localhost:8000/collections"

# 4. Delete when done
curl -X DELETE "http://localhost:8000/collections/knowledge"
```

---

## Python Example

```python
import requests

# Add documents
requests.post("http://localhost:8000/documents", data={
    "collection": "docs",
    "texts": '["Python rocks!"]'
})

# Upload file
files = {"files": open("document.pdf", "rb")}
requests.post("http://localhost:8000/documents",
    data={"collection": "docs"},
    files=files
)

# Query
response = requests.post("http://localhost:8000/query", json={
    "collection": "docs",
    "question": "What is this about?",
    "return_sources": True
})
print(response.json()["answer"])
```

---

## Interactive Docs

Visit http://localhost:8000/docs for Swagger UI - test everything in your browser!

---

## Persistence

✅ **Everything persists automatically!**
- Collections survive server restarts
- Documents and vectors saved to `./chroma_db/`
- No manual backup needed

---

## Error Codes

| Code | Meaning |
|------|---------|
| 200 | Success |
| 201 | Created |
| 400 | Bad request (check parameters) |
| 404 | Collection not found |
| 500 | Server error |

---

## Tips

1. **Start simple:** Just use `/documents` + `/query`
2. **Chunk size:** 500-1000 for precise answers
3. **k parameter:** Start with 4, increase for complex questions
4. **File types:** PDF, TXT, DOCX, MD supported
5. **Free tier:** Uses HuggingFace (no API key) + Gemini (free quota)
