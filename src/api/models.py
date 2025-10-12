"""Pydantic models for API request/response validation"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any


class CollectionCreate(BaseModel):
    """Request model for creating a collection"""
    name: str = Field(..., description="Collection name", min_length=1)
    embedding_type: str = Field(default="huggingface", description="Embedding type: 'huggingface' or 'openai'")

    class Config:
        json_schema_extra = {
            "example": {
                "name": "my_documents",
                "embedding_type": "huggingface"
            }
        }


class CollectionResponse(BaseModel):
    """Response model for collection operations"""
    name: str
    message: str

    class Config:
        json_schema_extra = {
            "example": {
                "name": "my_documents",
                "message": "Collection created successfully"
            }
        }


class CollectionList(BaseModel):
    """Response model for listing collections"""
    collections: List[str]
    count: int

    class Config:
        json_schema_extra = {
            "example": {
                "collections": ["my_documents", "research_papers"],
                "count": 2
            }
        }


class DocumentAddText(BaseModel):
    """Request model for adding text documents"""
    collection: str = Field(..., description="Collection name")
    texts: List[str] = Field(..., description="List of text documents to add")
    metadatas: Optional[List[Dict[str, Any]]] = Field(default=None, description="Optional metadata for each document")
    chunk_size: int = Field(default=1000, description="Chunk size for text splitting", ge=100, le=4000)
    chunk_overlap: int = Field(default=200, description="Chunk overlap size", ge=0, le=1000)

    class Config:
        json_schema_extra = {
            "example": {
                "collection": "my_documents",
                "texts": [
                    "Python is a high-level programming language.",
                    "Machine learning is a subset of artificial intelligence."
                ],
                "metadatas": [
                    {"source": "python_docs", "topic": "programming"},
                    {"source": "ml_guide", "topic": "AI"}
                ],
                "chunk_size": 1000,
                "chunk_overlap": 200
            }
        }


class DocumentAddResponse(BaseModel):
    """Response model for document addition"""
    collection: str
    documents_added: int
    chunks_created: int
    message: str

    class Config:
        json_schema_extra = {
            "example": {
                "collection": "my_documents",
                "documents_added": 2,
                "chunks_created": 2,
                "message": "Documents added successfully"
            }
        }


class QueryRequest(BaseModel):
    """Request model for RAG query"""
    collection: str = Field(..., description="Collection name to query")
    question: str = Field(..., description="Question to ask", min_length=1)
    k: int = Field(default=4, description="Number of relevant chunks to retrieve", ge=1, le=20)
    return_sources: bool = Field(default=False, description="Whether to return source documents")
    session_id: Optional[str] = Field(default=None, description="Optional session ID for tracking conversation context")

    class Config:
        json_schema_extra = {
            "example": {
                "collection": "my_documents",
                "question": "What is Python?",
                "k": 4,
                "return_sources": True,
                "session_id": "user123_session_001"
            }
        }


class SourceDocument(BaseModel):
    """Model for source document"""
    content: str
    metadata: Dict[str, Any]

    class Config:
        json_schema_extra = {
            "example": {
                "content": "Python is a high-level programming language.",
                "metadata": {"source": "python_docs", "topic": "programming"}
            }
        }


class QueryResponse(BaseModel):
    """Response model for RAG query"""
    question: str
    answer: str
    collection: str
    sources: Optional[List[SourceDocument]] = None

    class Config:
        json_schema_extra = {
            "example": {
                "question": "What is Python?",
                "answer": "Python is a high-level programming language known for its simplicity and readability.",
                "collection": "my_documents",
                "sources": [
                    {
                        "content": "Python is a high-level programming language.",
                        "metadata": {"source": "python_docs", "topic": "programming"}
                    }
                ]
            }
        }


class HealthResponse(BaseModel):
    """Response model for health check"""
    status: str
    version: str

    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "version": "1.0.0"
            }
        }


class DocumentAddUrl(BaseModel):
    """Request model for adding documents from URL"""
    collection: str = Field(..., description="Collection name")
    url: str = Field(..., description="URL to fetch and convert to PDF")
    chunk_size: int = Field(default=1000, description="Chunk size for text splitting", ge=100, le=4000)
    chunk_overlap: int = Field(default=200, description="Chunk overlap size", ge=0, le=1000)

    class Config:
        json_schema_extra = {
            "example": {
                "collection": "web_docs",
                "url": "https://example.com/article",
                "chunk_size": 1000,
                "chunk_overlap": 200
            }
        }


class TemplateCreateRequest(BaseModel):
    """Request model for creating/updating a prompt template"""
    collection: str = Field(..., description="Collection name", min_length=1)
    template_text: str = Field(..., description="Prompt template text", min_length=1)
    created_by: Optional[str] = Field(default=None, description="User/manager who created the template")

    class Config:
        json_schema_extra = {
            "example": {
                "collection": "python_docs",
                "template_text": "You are a Python expert at CompanyX. Always use type hints and follow PEP8 standards.",
                "created_by": "manager@company.com"
            }
        }


class TemplateResponse(BaseModel):
    """Response model for template operations"""
    id: int
    collection_name: str
    template_text: str
    is_active: bool
    created_by: Optional[str]
    created_at: str
    updated_at: str

    class Config:
        json_schema_extra = {
            "example": {
                "id": 1,
                "collection_name": "python_docs",
                "template_text": "You are a Python expert at CompanyX. Always use type hints and follow PEP8 standards.",
                "is_active": True,
                "created_by": "manager@company.com",
                "created_at": "2025-10-12T10:30:00",
                "updated_at": "2025-10-12T10:30:00"
            }
        }


class TemplateListResponse(BaseModel):
    """Response model for listing templates"""
    templates: List[TemplateResponse]
    count: int

    class Config:
        json_schema_extra = {
            "example": {
                "templates": [
                    {
                        "id": 1,
                        "collection_name": "python_docs",
                        "template_text": "You are a Python expert...",
                        "is_active": True,
                        "created_by": "manager@company.com",
                        "created_at": "2025-10-12T10:30:00",
                        "updated_at": "2025-10-12T10:30:00"
                    }
                ],
                "count": 1
            }
        }


class TemplateStatusRequest(BaseModel):
    """Request model for toggling template status"""
    is_active: bool = Field(..., description="Whether the template should be active")

    class Config:
        json_schema_extra = {
            "example": {
                "is_active": False
            }
        }


class ErrorResponse(BaseModel):
    """Response model for errors"""
    detail: str

    class Config:
        json_schema_extra = {
            "example": {
                "detail": "Collection not found"
            }
        }
