"""Pinecone vector store implementation"""

import os
from typing import List
from langchain_community.vectorstores import Pinecone as LangchainPinecone
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_openai import OpenAIEmbeddings
from langchain.docstore.document import Document
try:
    from pinecone import Pinecone
except ImportError:
    # Fallback for older pinecone-client package
    from pinecone import Pinecone
from .base import VectorStoreBase


class PineconeStore(VectorStoreBase):
    """Pinecone vector store implementation"""

    def __init__(self, index_name: str, embedding_type: str = "huggingface"):
        api_key = os.getenv("PINECONE_API_KEY")

        if embedding_type == "openai":
            self.embeddings = OpenAIEmbeddings()
        else:
            self.embeddings = HuggingFaceEmbeddings(
                model_name="sentence-transformers/all-MiniLM-L6-v2"
            )

        pc = Pinecone(api_key=api_key)
        index = pc.Index(index_name)

        self.vectorstore = LangchainPinecone(
            index=index,
            embedding=self.embeddings,
            text_key="text"
        )

    def add_documents(self, documents: List[Document]) -> None:
        self.vectorstore.add_documents(documents)

    def similarity_search(self, query: str, k: int = 4) -> List[Document]:
        return self.vectorstore.similarity_search(query, k=k)

    def similarity_search_with_score(self, query: str, k: int = 4) -> List[tuple]:
        return self.vectorstore.similarity_search_with_score(query, k=k)
