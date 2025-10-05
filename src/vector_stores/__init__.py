"""Vector stores module - provides implementations for different vector databases"""

from .base import VectorStoreBase
from .chromadb import ChromaDBStore
from .qdrant import QdrantStore

# Import Pinecone only if available (optional dependency)
try:
    from .pinecone import PineconeStore
    _has_pinecone = True
except Exception:
    _has_pinecone = False
    PineconeStore = None

from .factory import get_vector_store

__all__ = [
    "VectorStoreBase",
    "ChromaDBStore",
    "QdrantStore",
    "PineconeStore",
    "get_vector_store"
]
