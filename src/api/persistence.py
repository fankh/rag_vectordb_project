"""Persistence layer for collection metadata"""

import os
import json
from typing import Dict, Optional
from ..database.app_database import AppDatabase
from ..logging_config import get_logger

logger = get_logger(__name__)


class CollectionMetadataStore:
    """Handles saving and loading collection metadata using SQLite database"""

    def __init__(self, persist_dir: str, db: Optional[AppDatabase] = None):
        self.persist_dir = persist_dir
        self.db = db if db else AppDatabase()

        # Legacy JSON file path for migration
        self.metadata_file = os.path.join(persist_dir, "collections_metadata.json")

        # Migrate from JSON to SQLite on first initialization
        self._migrate_from_json()

    def _migrate_from_json(self) -> None:
        """Migrate existing JSON metadata to SQLite database"""
        if os.path.exists(self.metadata_file):
            try:
                with open(self.metadata_file, 'r') as f:
                    json_metadata = json.load(f)

                # Migrate each collection
                for collection_name, info in json_metadata.items():
                    existing = self.db.get_collection(collection_name)
                    if not existing:
                        self.db.create_collection(
                            name=collection_name,
                            embedding_type=info.get("embedding_type", "huggingface"),
                            metadata=info
                        )
                        logger.info(f"Migrated collection '{collection_name}' from JSON to SQLite")

                # Backup and remove JSON file
                backup_file = self.metadata_file + ".backup"
                os.rename(self.metadata_file, backup_file)
                logger.info(f"Backed up JSON metadata to {backup_file}")

            except Exception as e:
                logger.warning(f"Failed to migrate collections metadata from JSON: {e}")

    def load(self) -> Dict[str, Dict]:
        """Load collection metadata from SQLite database"""
        collections = self.db.list_collections()
        metadata = {}
        for col in collections:
            metadata[col["name"]] = {
                "embedding_type": col["embedding_type"],
                "store_type": col["store_type"],
                "created_at": col["created_at"],
                "metadata": json.loads(col["metadata"]) if col["metadata"] else {}
            }
        return metadata

    def save(self, metadata: Dict[str, Dict]) -> None:
        """Save collection metadata to SQLite database (legacy method for compatibility)"""
        # This method is kept for backward compatibility but does nothing
        # since individual add_collection/remove_collection methods handle persistence
        pass

    def add_collection(self, collection_name: str, embedding_type: str) -> None:
        """Add a new collection to metadata"""
        try:
            self.db.create_collection(
                name=collection_name,
                embedding_type=embedding_type,
                store_type="chroma"
            )
            logger.info(f"Added collection '{collection_name}' to database")
        except Exception as e:
            logger.error(f"Failed to add collection '{collection_name}': {e}")
            raise

    def remove_collection(self, collection_name: str) -> None:
        """Remove a collection from metadata"""
        try:
            deleted = self.db.delete_collection(collection_name)
            if deleted:
                logger.info(f"Removed collection '{collection_name}' from database")
            else:
                logger.warning(f"Collection '{collection_name}' not found in database")
        except Exception as e:
            logger.error(f"Failed to remove collection '{collection_name}': {e}")
            raise
