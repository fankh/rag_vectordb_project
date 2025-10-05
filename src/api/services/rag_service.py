"""RAG service for managing RAG instances and collections"""

from typing import Dict, List, Optional

from ...rag_pipeline import SimpleRAG
from ..persistence import CollectionMetadataStore
from ...database.app_database import AppDatabase
from ...logging_config import get_logger

logger = get_logger(__name__)


class RAGService:
    """Service for managing RAG instances and operations"""

    def __init__(self, metadata_store: CollectionMetadataStore, db: Optional[AppDatabase] = None):
        self.metadata_store = metadata_store
        self.db = db
        self.rag_instances: Dict[str, SimpleRAG] = {}

    def restore_collections(self) -> int:
        """Restore collections from disk on startup"""
        metadata = self.metadata_store.load()
        count = 0

        for collection_name, info in metadata.items():
            try:
                rag = SimpleRAG(
                    store_type="chroma",
                    collection_name=collection_name,
                    embedding_type=info.get("embedding_type", "huggingface"),
                    llm_model="gemini-2.0-flash",
                    llm_provider="gemini",
                    db=self.db,
                    enable_logging=True
                )
                self.rag_instances[collection_name] = rag
                count += 1
                logger.info(f"Restored collection: {collection_name}")
            except Exception as e:
                logger.warning(f"Failed to restore collection '{collection_name}': {e}")

        return count

    def create_collection(self, name: str, embedding_type: str = "huggingface") -> SimpleRAG:
        """Create a new collection"""
        if name in self.rag_instances:
            logger.warning(f"Attempted to create existing collection: {name}")
            raise ValueError(f"Collection '{name}' already exists")

        logger.info(f"Creating new collection: {name} with embedding_type: {embedding_type}")
        rag = SimpleRAG(
            store_type="chroma",
            collection_name=name,
            embedding_type=embedding_type,
            llm_model="gemini-2.0-flash",
            llm_provider="gemini",
            db=self.db,
            enable_logging=True
        )
        self.rag_instances[name] = rag
        self.metadata_store.add_collection(name, embedding_type)
        logger.info(f"Successfully created collection: {name}")
        return rag

    def get_or_create_collection(self, name: str, embedding_type: str = "huggingface") -> SimpleRAG:
        """Get existing collection or create new one"""
        if name in self.rag_instances:
            return self.rag_instances[name]
        return self.create_collection(name, embedding_type)

    def delete_collection(self, name: str) -> None:
        """Delete a collection"""
        if name not in self.rag_instances:
            logger.warning(f"Attempted to delete non-existent collection: {name}")
            raise ValueError(f"Collection '{name}' not found")

        logger.info(f"Deleting collection: {name}")
        del self.rag_instances[name]
        self.metadata_store.remove_collection(name)
        logger.info(f"Successfully deleted collection: {name}")

    def list_collections(self) -> List[str]:
        """List all collection names"""
        return list(self.rag_instances.keys())

    def get_collection(self, name: str) -> SimpleRAG:
        """Get a collection by name"""
        if name not in self.rag_instances:
            raise ValueError(f"Collection '{name}' not found")
        return self.rag_instances[name]
