# RAG and Vector Database Project

A production-ready Python project with RAG (Retrieval-Augmented Generation) and multiple vector database support. Features comprehensive testing, logging, and professional development tools.

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Linting: ruff](https://img.shields.io/badge/linting-ruff-red.svg)](https://github.com/astral-sh/ruff)

---

## Table of Contents

- [Features](#features)
- [Quick Start](#quick-start)
- [Installation](#installation)
- [API Documentation](#api-documentation)
- [Development](#development)
- [Testing](#testing)
- [Project Structure](#project-structure)
- [Configuration](#configuration)
- [Recent Improvements](#recent-improvements)
- [Contributing](#contributing)
- [License](#license)

---

## Features

### Core Features
- 🚀 **FastAPI REST API** - Production-ready API with auto-documentation
- 🗄️ **Multiple Vector Databases** - ChromaDB, Qdrant, Pinecone support
- 🤖 **Flexible LLM Support** - Google Gemini, OpenAI
- 📄 **Document Processing** - PDF, TXT, DOCX, Markdown, URLs
- 🔍 **RAG Pipeline** - Complete retrieval-augmented generation
- 💾 **Persistent Storage** - Automatic collection persistence
- 💬 **Context & Session Management** - SQLite-based conversation tracking
- 📊 **Query Analytics** - Built-in prompt/response logging and statistics

### Production Features
- ✅ **Comprehensive Testing** - Unit and integration tests with pytest
- 📊 **Structured Logging** - JSON and text format support
- 🔒 **Security** - Configurable CORS, environment-based settings
- 🛠️ **Code Quality** - Black, Ruff, MyPy, pre-commit hooks
- 📝 **Type Hints** - Full type annotation support
- 🔧 **Configuration Management** - Centralized settings with pydantic
- 🗃️ **Dual Database Architecture** - ChromaDB for vectors, SQLite for application data

---

## Quick Start

### Prerequisites
- Python 3.9 or higher
- pip (Python package manager)
- Virtual environment (recommended)

### 1. Clone and Setup

```bash
# Clone the repository
git clone <repository-url>
cd rag_vectordb_project

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
# Copy environment template
cp .env.example .env

# Edit .env and add your API keys
# Minimum required: GOOGLE_API_KEY
```

### 3. Run the API

```bash
# Using Python
python -m src.api.main

# Or using Makefile
make run

# Development mode with auto-reload
make dev
```

The API will be available at `http://localhost:8000`

### 4. Interactive Documentation

Visit `http://localhost:8000/docs` for Swagger UI

---

## Installation

### Basic Installation

```bash
pip install -r requirements.txt
```

### Development Installation

```bash
# Install with development tools
pip install -r requirements-dev.txt

# Or using pyproject.toml
pip install -e ".[dev]"

# Set up pre-commit hooks
pre-commit install
```

### Environment Configuration

Create a `.env` file based on `.env.example`:

```bash
# Required for Gemini LLM
GOOGLE_API_KEY=your_api_key_here

# Optional: For OpenAI
OPENAI_API_KEY=your_openai_key_here

# Server configuration
HOST=0.0.0.0
PORT=8000

# CORS settings (comma-separated)
CORS_ORIGINS=http://localhost:3000,http://localhost:8000

# Logging
LOG_LEVEL=INFO
LOG_FORMAT=json
```

### Using Different Vector Stores

#### ChromaDB (Default - Local)
No additional setup required. Data is stored in `./chroma_db/`

#### Qdrant (Local or Remote)
```bash
# Run Qdrant locally with Docker
docker run -p 6333:6333 qdrant/qdrant

# Update .env
VECTOR_STORE_TYPE=qdrant
```

#### Pinecone (Cloud)
```bash
# Sign up at https://www.pinecone.io/
# Get your API key and add to .env
VECTOR_STORE_TYPE=pinecone
PINECONE_API_KEY=your_pinecone_key
```

---

## API Documentation

### Base URL
```
http://localhost:8000
```

### Quick Reference

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/health` | GET | Health check |
| `/collections` | POST | Create collection (optional) |
| `/collections` | GET | List collections |
| `/collections/{name}` | DELETE | Delete collection |
| `/documents` | POST | Add text/files/URLs (auto-creates collection) |
| `/query` | POST | Ask questions |

### 1. Add Documents (Text, Files, or URLs)

**POST /documents**

The main unified endpoint - supports text, files, URLs, or any combination!

#### Add Text

```bash
curl -X POST "http://localhost:8000/documents" \
  -F "collection=my_docs" \
  -F 'texts=["Python is great.", "AI is awesome."]'
```

#### Upload Files

```bash
curl -X POST "http://localhost:8000/documents" \
  -F "collection=my_docs" \
  -F "files=@document.pdf" \
  -F "files=@notes.txt"
```

#### Fetch URLs

```bash
curl -X POST "http://localhost:8000/documents" \
  -F "collection=my_docs" \
  -F 'urls=["https://example.com/article"]'
```

#### Parameters

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| collection | string | ✅ Yes | - | Collection name |
| texts | JSON array | ⚠️ One required | null | `["text1", "text2"]` |
| files | file(s) | ⚠️ One required | null | PDF, TXT, DOCX, MD |
| urls | JSON array | ⚠️ One required | null | `["https://url1.com"]` |
| metadatas | JSON array | ❌ No | null | `[{"key": "val"}]` |
| chunk_size | int | ❌ No | 1000 | Chunk size (100-4000) |
| chunk_overlap | int | ❌ No | 200 | Overlap (0-1000) |

**Note:** Must provide at least one of: `texts`, `files`, or `urls`.

### 2. Query (Ask Questions)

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

#### Parameters

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| collection | string | ✅ Yes | - | Collection to query |
| question | string | ✅ Yes | - | Your question |
| k | int | ❌ No | 4 | Number of chunks to retrieve |
| return_sources | bool | ❌ No | false | Return source documents |

### 3. Complete Workflow Example

```bash
# 1. Add documents - text, files, AND URLs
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

### Python Client Example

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

### Persistence

✅ **Everything persists automatically!**
- Collections survive server restarts
- Documents and vectors saved to `./chroma_db/`
- No manual backup needed

---

## Database Architecture

### Dual Database System

This project uses a **dual database architecture** for optimal performance and separation of concerns:

```
┌─────────────────────────────────────────────────────────┐
│                    Application Layer                     │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  ┌──────────────────────┐    ┌─────────────────────┐   │
│  │   ChromaDB SQLite    │    │  App SQLite DB      │   │
│  │  (./chroma_db/)      │    │  (./sqlite/)        │   │
│  ├──────────────────────┤    ├─────────────────────┤   │
│  │ • Vector embeddings  │    │ • Contexts          │   │
│  │ • Collections        │    │ • Prompts/responses │   │
│  │ • Document chunks    │    │ • Sessions          │   │
│  │ • Similarity search  │    │ • Query history     │   │
│  └──────────────────────┘    └─────────────────────┘   │
│         (Read-only)            (Read/Write)             │
└─────────────────────────────────────────────────────────┘
```

### Why Two Databases?

| Aspect | ChromaDB (`./chroma_db/`) | App Database (`./sqlite/`) |
|--------|---------------------------|----------------------------|
| **Purpose** | Vector embeddings | Application data |
| **Access** | Via ChromaDB API | Direct SQLite |
| **Managed by** | ChromaDB library | Your application |
| **Contains** | Vectors, collections | Contexts, prompts, logs |
| **Performance** | Optimized for similarity search | Optimized for structured queries |
| **Safety** | Don't modify directly | Full control |

### Using the Application Database

```python
from src.database.app_database import AppDatabase

# Initialize (creates ./sqlite/data.sqlite3)
db = AppDatabase()

# Save conversation context
db.save_context(
    session_id="user123",
    context="User asked about machine learning",
    metadata={"source": "chat", "language": "en"}
)

# Log LLM prompt/response
db.save_prompt(
    prompt="What is machine learning?",
    response="Machine learning is a subset of AI...",
    model="gemini-2.0-flash",
    tokens_used=150,
    duration_ms=230
)

# Log RAG queries
db.log_query(
    collection_name="my_docs",
    query="neural networks",
    k=4,
    results_count=4,
    duration_ms=45
)

# Get statistics
stats = db.get_prompt_stats()
print(f"Total prompts: {stats['total_prompts']}")
print(f"Total tokens used: {stats['total_tokens_used']}")
```

### Accessing ChromaDB's SQLite (Advanced)

```python
from src.utils.chromadb_helper import ChromaDBHelper

helper = ChromaDBHelper()

# List collections
collections = helper.list_all_collections()

# Get collection statistics
stats = helper.get_collection_stats("my_collection")

# Export documents
docs = helper.get_all_documents_from_collection("my_collection")

# Backup database
helper.backup_database("./backups/chroma_backup.sqlite3")
```

### Examples

```bash
# Application database usage examples
python examples/app_database_usage.py

# ChromaDB SQLite access examples
python examples/chromadb_sqlite_access.py
```

### Learn More

- **[CHROMADB_SQLITE_GUIDE.md](CHROMADB_SQLITE_GUIDE.md)** - Complete guide to accessing ChromaDB's SQLite
- **[QUICK_ANSWER.md](QUICK_ANSWER.md)** - Performance FAQ
- **[docs/SQLITE_PERFORMANCE_ANALYSIS.md](docs/SQLITE_PERFORMANCE_ANALYSIS.md)** - Detailed performance analysis

---

## Development

### Development Commands

```bash
# Run tests
make test              # All tests
make test-unit         # Unit tests only
make test-integration  # Integration tests only
make coverage          # With coverage report

# Code quality
make lint              # Run linters
make format            # Auto-format code

# Run application
make run               # Production mode
make dev               # Development with auto-reload

# Cleanup
make clean             # Remove generated files
```

### Code Quality Tools

- **Black**: Code formatter (line-length: 100)
- **Ruff**: Fast Python linter
- **MyPy**: Static type checker
- **isort**: Import sorter
- **pre-commit**: Automatic git hooks

### Pre-commit Hooks

```bash
# Install hooks
pre-commit install

# Run manually
pre-commit run --all-files
```

---

## Testing

### Running Tests

```bash
# All tests
pytest

# With coverage
pytest --cov=src --cov-report=html

# Using Makefile
make test
make coverage
```

### Test Structure

- `tests/test_api_*.py` - API endpoint tests
- `tests/test_rag_pipeline.py` - RAG pipeline tests
- `tests/test_vector_stores.py` - Vector store tests
- `tests/conftest.py` - Test fixtures

### Test Markers

```bash
# Unit tests only
pytest -m unit

# Integration tests only
pytest -m integration

# Slow tests
pytest -m slow
```

---

## Project Structure

```
rag_vectordb_project/
├── src/
│   ├── api/                    # FastAPI application
│   │   ├── routes/             # API route handlers
│   │   │   ├── health.py       # Health check
│   │   │   ├── collections.py  # Collection management
│   │   │   ├── documents.py    # Document upload
│   │   │   └── queries.py      # Query handling
│   │   ├── services/           # Business logic
│   │   │   ├── rag_service.py  # RAG operations
│   │   │   ├── document_service.py
│   │   │   └── query_service.py
│   │   ├── main.py             # FastAPI app
│   │   ├── models.py           # Pydantic models
│   │   ├── dependencies.py     # Dependency injection
│   │   └── persistence.py      # Data persistence
│   ├── vector_stores/          # Vector database implementations
│   │   ├── base.py             # Abstract base class
│   │   ├── chromadb.py         # ChromaDB implementation
│   │   ├── qdrant.py           # Qdrant implementation
│   │   ├── pinecone.py         # Pinecone implementation
│   │   └── factory.py          # Factory pattern
│   ├── database/               # Application database (NEW)
│   │   ├── __init__.py
│   │   └── app_database.py     # SQLite for contexts/prompts/logs
│   ├── utils/                  # Utility modules (NEW)
│   │   ├── __init__.py
│   │   └── chromadb_helper.py  # ChromaDB SQLite access helper
│   ├── rag_pipeline.py         # RAG pipeline logic
│   ├── config.py               # Configuration management
│   └── logging_config.py       # Logging setup
├── tests/                      # Test files
│   ├── conftest.py             # Test fixtures
│   ├── test_api_*.py           # API tests
│   ├── test_rag_pipeline.py    # RAG tests
│   └── test_vector_stores.py   # Vector store tests
├── examples/                   # Usage examples (NEW)
│   ├── chromadb_sqlite_access.py  # ChromaDB SQLite examples
│   └── app_database_usage.py      # AppDatabase examples
├── docs/                       # Documentation (NEW)
│   └── SQLITE_PERFORMANCE_ANALYSIS.md  # Performance guide
├── data/                       # Data directory
├── logs/                       # Application logs
├── chroma_db/                  # ChromaDB storage (vectors)
│   └── chroma.sqlite3          # ChromaDB internal database
├── sqlite/                     # Application database (NEW)
│   └── data.sqlite3            # Contexts, prompts, sessions, logs
├── pyproject.toml              # Project metadata
├── Makefile                    # Development commands
├── requirements.txt            # Production dependencies
├── requirements-dev.txt        # Development dependencies
├── .env.example                # Environment template
├── .pre-commit-config.yaml     # Pre-commit hooks
├── .ruff.toml                  # Ruff configuration
├── INSTALLATION.md             # Installation guide
├── CONTRIBUTING.md             # Contribution guidelines
├── IMPROVEMENTS.md             # Recent improvements
├── CHROMADB_SQLITE_GUIDE.md    # ChromaDB SQLite access guide (NEW)
├── QUICK_ANSWER.md             # SQLite performance FAQ (NEW)
└── README.md                   # This file
```

---

## Configuration

### Environment Variables

All configuration is managed through environment variables. See `.env.example` for the complete list.

#### Key Settings

```bash
# Application
APP_NAME=RAG Vector Database API
DEBUG=False

# Server
HOST=0.0.0.0
PORT=8000

# CORS (comma-separated)
CORS_ORIGINS=http://localhost:3000,http://localhost:8000

# LLM
LLM_PROVIDER=gemini  # gemini or openai
LLM_MODEL=gemini-2.0-flash
LLM_TEMPERATURE=0.7

# Vector Store
VECTOR_STORE_TYPE=chroma
CHROMA_PERSIST_DIRECTORY=./chroma_db

# RAG
DEFAULT_CHUNK_SIZE=1000
DEFAULT_CHUNK_OVERLAP=200
DEFAULT_K=4

# Embeddings
EMBEDDING_TYPE=huggingface
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2

# Logging
LOG_LEVEL=INFO
LOG_FORMAT=json  # json or text
```

---

## Recent Improvements

### Version 1.0.0 (2025-10-05)

#### ✅ Security Enhancements
- Configurable CORS (no longer allows all origins)
- Centralized configuration with pydantic-settings
- Environment-based settings management

#### ✅ Testing Infrastructure
- Complete pytest setup with async support
- 8 comprehensive test files
- Unit and integration test markers
- Coverage reporting

#### ✅ Code Quality Tools
- Black code formatter
- Ruff linter
- MyPy type checker
- isort import sorter
- Pre-commit hooks

#### ✅ Logging System
- Structured logging (JSON/text formats)
- File and console output
- Configurable log levels
- Request tracking

#### ✅ Developer Experience
- Makefile with common commands
- pyproject.toml for project metadata
- Comprehensive documentation
- Pre-commit hooks

#### ✅ FastAPI Improvements
- Fixed deprecated `@app.on_event` → modern `lifespan`
- Better startup/shutdown handling
- Improved error handling

#### ✅ Database Architecture (NEW)
- **Dual database system** - ChromaDB for vectors, SQLite for app data
- **AppDatabase class** - Context, prompt, and session management
- **ChromaDBHelper utility** - Safe access to ChromaDB's SQLite
- **Performance optimized** - Indexed queries, efficient storage
- **Complete examples** - Ready-to-use code samples
- **Database location**: `./sqlite/data.sqlite3`

#### ✅ New Features
- Session and context tracking
- Prompt/response logging with statistics
- Query history and analytics
- Database backup utilities
- SQLite performance analysis documentation

### Impact Summary

- **Maintainability**: ⬆️ Significantly improved
- **Code Quality**: ⬆️ Professional standards enforced
- **Security**: ⬆️ Production-ready configuration
- **Testing**: ⬆️ Comprehensive test coverage
- **Developer Onboarding**: ⬆️ Clear documentation
- **Data Management**: ⬆️ Dual database architecture for optimal performance
- **Analytics**: ⬆️ Built-in tracking and statistics

---

## Troubleshooting

### Common Issues

1. **Import errors**
   - Ensure virtual environment is activated
   - Reinstall dependencies: `pip install -r requirements.txt`

2. **API key errors**
   - Check `.env` file exists and contains valid keys
   - Verify environment variables are loaded

3. **ChromaDB errors**
   - Delete `./chroma_db/` directory and restart
   - Check disk space and permissions

4. **Port already in use**
   - Change PORT in `.env` file
   - Kill process using port 8000: `lsof -ti:8000 | xargs kill -9`

### Getting Help

- Check the documentation files
- Visit interactive docs at `http://localhost:8000/docs`
- Open an issue on GitHub

---

## Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for:

- Development setup
- Code style guidelines
- Testing requirements
- Pull request process
- Commit message format

### Quick Contribution Guide

```bash
# Fork and clone the repository
git clone <your-fork-url>
cd rag_vectordb_project

# Install development dependencies
pip install -e ".[dev]"
pre-commit install

# Create a feature branch
git checkout -b feature/your-feature

# Make changes and test
make format
make lint
make test

# Commit and push
git commit -m "feat: your feature description"
git push origin feature/your-feature
```

---

## Roadmap

### High Priority
- [ ] Add CI/CD pipeline (GitHub Actions)
- [ ] Implement rate limiting
- [ ] Add caching layer (Redis)
- [ ] Docker containerization

### Medium Priority
- [ ] API versioning
- [ ] Pagination support
- [ ] Prometheus metrics
- [ ] Health check details

### Low Priority
- [ ] GraphQL support
- [ ] Webhooks
- [ ] Batch operations
- [ ] Admin dashboard

---

## License

MIT License - see LICENSE file for details

---

## Acknowledgments

Built with:
- [FastAPI](https://fastapi.tiangolo.com/) - Modern web framework
- [LangChain](https://langchain.com/) - LLM application framework
- [ChromaDB](https://www.trychroma.com/) - Vector database
- [Google Gemini](https://ai.google.dev/) - LLM provider

---

## Contact

For questions, issues, or contributions:
- GitHub Issues: <repository-url>/issues
- Documentation: See docs in this repository

---

**Happy coding! 🚀**
