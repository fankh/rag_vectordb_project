"""Dependency injection for FastAPI routes"""

import os
from functools import lru_cache
from dotenv import load_dotenv

from .services import RAGService, DocumentService, QueryService, TemplateService
from .persistence import CollectionMetadataStore
from ..database.app_database import AppDatabase

# Load environment variables
load_dotenv()

# Persistence configuration
PERSIST_DIR = os.getenv("CHROMA_PERSIST_DIRECTORY", "./chroma_db")
DATA_DIR = os.getenv("DATA_DIRECTORY", "./data")
DB_PATH = os.getenv("APP_DB_PATH", "./sqlite/data.sqlite3")


@lru_cache()
def get_app_database() -> AppDatabase:
    """Get singleton app database instance"""
    return AppDatabase(db_path=DB_PATH)


@lru_cache()
def get_metadata_store() -> CollectionMetadataStore:
    """Get singleton metadata store instance"""
    return CollectionMetadataStore(PERSIST_DIR, db=get_app_database())


@lru_cache()
def get_rag_service() -> RAGService:
    """Get singleton RAG service instance"""
    return RAGService(get_metadata_store(), db=get_app_database())


@lru_cache()
def get_document_service() -> DocumentService:
    """Get singleton document service instance"""
    return DocumentService(DATA_DIR)


@lru_cache()
def get_query_service() -> QueryService:
    """Get singleton query service instance"""
    return QueryService(db=get_app_database())


@lru_cache()
def get_template_service() -> TemplateService:
    """Get singleton template service instance"""
    return TemplateService(db=get_app_database())
