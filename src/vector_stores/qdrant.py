"""Qdrant vector store implementation"""

from typing import List
from langchain_community.vectorstores import Qdrant
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_openai import OpenAIEmbeddings
from langchain.docstore.document import Document
from qdrant_client import QdrantClient
from .base import VectorStoreBase


class QdrantStore(VectorStoreBase):
    """Qdrant vector store implementation"""

    def __init__(
        self,
        collection_name: str = "default",
        url: str = "http://localhost:6333",
        embedding_type: str = "huggingface"
    ):
        self.collection_name = collection_name

        if embedding_type == "openai":
            self.embeddings = OpenAIEmbeddings()
        else:
            self.embeddings = HuggingFaceEmbeddings(
                model_name="sentence-transformers/all-MiniLM-L6-v2"
            )

        self.client = QdrantClient(url=url)
        self.vectorstore = Qdrant(
            client=self.client,
            collection_name=collection_name,
            embeddings=self.embeddings
        )

    def add_documents(self, documents: List[Document]) -> None:
        self.vectorstore.add_documents(documents)

    def similarity_search(self, query: str, k: int = 4) -> List[Document]:
        return self.vectorstore.similarity_search(query, k=k)

    def similarity_search_with_score(self, query: str, k: int = 4) -> List[tuple]:
        return self.vectorstore.similarity_search_with_score(query, k=k)
