"""Tests for RAG pipeline functionality"""

import pytest
from src.rag_pipeline import RAGPipeline
from src.vector_stores import get_vector_store


@pytest.mark.unit
def test_rag_pipeline_initialization():
    """Test RAG pipeline initialization"""
    vector_store = get_vector_store(
        store_type="chroma",
        collection_name="test_init",
        persist_directory="./test_chroma_db"
    )
    rag = RAGPipeline(vector_store=vector_store)
    assert rag.vector_store is not None
    assert rag.llm is not None
    assert rag.text_splitter is not None


@pytest.mark.unit
def test_text_splitter_configuration():
    """Test text splitter configuration"""
    vector_store = get_vector_store(
        store_type="chroma",
        collection_name="test_splitter",
        persist_directory="./test_chroma_db"
    )
    rag = RAGPipeline(
        vector_store=vector_store,
        chunk_size=500,
        chunk_overlap=50
    )
    assert rag.text_splitter.chunk_size == 500
    assert rag.text_splitter.chunk_overlap == 50


@pytest.mark.unit
def test_llm_provider_gemini():
    """Test Gemini LLM provider initialization"""
    vector_store = get_vector_store(
        store_type="chroma",
        collection_name="test_gemini",
        persist_directory="./test_chroma_db"
    )
    rag = RAGPipeline(
        vector_store=vector_store,
        llm_provider="gemini",
        llm_model="gemini-2.0-flash"
    )
    assert rag.llm is not None


@pytest.mark.unit
def test_invalid_llm_provider():
    """Test that invalid LLM provider raises error"""
    vector_store = get_vector_store(
        store_type="chroma",
        collection_name="test_invalid",
        persist_directory="./test_chroma_db"
    )
    with pytest.raises(ValueError, match="Unknown LLM provider"):
        RAGPipeline(
            vector_store=vector_store,
            llm_provider="invalid_provider"
        )
