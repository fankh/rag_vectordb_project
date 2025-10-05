"""Abstract base class for vector stores"""

from abc import ABC, abstractmethod
from typing import List
from langchain.docstore.document import Document


class VectorStoreBase(ABC):
    """Abstract base class for vector stores"""

    @abstractmethod
    def add_documents(self, documents: List[Document]) -> None:
        """Add documents to the vector store"""
        pass

    @abstractmethod
    def similarity_search(self, query: str, k: int = 4) -> List[Document]:
        """Search for similar documents"""
        pass

    @abstractmethod
    def similarity_search_with_score(self, query: str, k: int = 4) -> List[tuple]:
        """Search for similar documents with relevance scores"""
        pass
