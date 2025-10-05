"""Factory function to create vector store instances"""

from .base import VectorStoreBase
from .chromadb import ChromaDBStore
from .qdrant import QdrantStore

# Import Pinecone only if available
try:
    from .pinecone import PineconeStore
    _has_pinecone = True
except Exception:
    _has_pinecone = False
    PineconeStore = None


def get_vector_store(store_type: str = "chroma", **kwargs) -> VectorStoreBase:
    """Factory function to get the appropriate vector store

    Args:
        store_type: Type of vector store ("chroma", "qdrant", "pinecone")
        **kwargs: Additional arguments to pass to the vector store constructor

    Returns:
        VectorStoreBase: Instance of the requested vector store

    Raises:
        ValueError: If the store_type is not supported
    """
    stores = {
        "chroma": ChromaDBStore,
        "qdrant": QdrantStore,
    }

    if _has_pinecone:
        stores["pinecone"] = PineconeStore

    if store_type not in stores:
        raise ValueError(f"Unknown store type: {store_type}. Available: {list(stores.keys())}")

    return stores[store_type](**kwargs)
