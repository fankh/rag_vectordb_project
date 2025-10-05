"""Tests for vector store implementations"""

import pytest
from src.vector_stores import get_vector_store, ChromaDBStore
from langchain.docstore.document import Document


@pytest.mark.unit
def test_get_vector_store_chroma():
    """Test getting ChromaDB vector store"""
    store = get_vector_store(
        store_type="chroma",
        collection_name="test_chroma",
        persist_directory="./test_chroma_db"
    )
    assert isinstance(store, ChromaDBStore)


@pytest.mark.unit
def test_chromadb_store_initialization():
    """Test ChromaDB store initialization"""
    store = ChromaDBStore(
        collection_name="test_init",
        persist_directory="./test_chroma_db",
        embedding_type="huggingface"
    )
    assert store.collection_name == "test_init"
    assert store.persist_directory == "./test_chroma_db"


@pytest.mark.integration
def test_add_documents_to_chromadb():
    """Test adding documents to ChromaDB"""
    store = ChromaDBStore(
        collection_name="test_add",
        persist_directory="./test_chroma_db"
    )
    docs = [
        Document(page_content="Test document 1", metadata={"source": "test"}),
        Document(page_content="Test document 2", metadata={"source": "test"}),
    ]
    # Should not raise an error
    store.add_documents(docs)


@pytest.mark.integration
def test_similarity_search():
    """Test similarity search functionality"""
    store = ChromaDBStore(
        collection_name="test_search",
        persist_directory="./test_chroma_db"
    )
    docs = [
        Document(page_content="Python is a programming language", metadata={"topic": "programming"}),
        Document(page_content="Machine learning uses algorithms", metadata={"topic": "ai"}),
    ]
    store.add_documents(docs)

    results = store.similarity_search("programming", k=1)
    assert len(results) > 0
    assert isinstance(results[0], Document)


@pytest.mark.integration
def test_similarity_search_with_score():
    """Test similarity search with scores"""
    store = ChromaDBStore(
        collection_name="test_scores",
        persist_directory="./test_chroma_db"
    )
    docs = [
        Document(page_content="Vector databases are specialized", metadata={}),
    ]
    store.add_documents(docs)

    results = store.similarity_search_with_score("databases", k=1)
    assert len(results) > 0
    assert isinstance(results[0], tuple)
    assert len(results[0]) == 2  # (Document, score)
