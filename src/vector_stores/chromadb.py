"""ChromaDB vector store implementation"""

from typing import List
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_openai import OpenAIEmbeddings
from langchain.docstore.document import Document
from .base import VectorStoreBase
from ..logging_config import get_logger

logger = get_logger(__name__)


class ChromaDBStore(VectorStoreBase):
    """ChromaDB vector store implementation"""

    def __init__(
        self,
        collection_name: str = "default",
        persist_directory: str = "./chroma_db",
        embedding_type: str = "huggingface"
    ):
        self.collection_name = collection_name
        self.persist_directory = persist_directory

        if embedding_type == "openai":
            self.embeddings = OpenAIEmbeddings()
        else:
            self.embeddings = HuggingFaceEmbeddings(
                model_name="sentence-transformers/all-MiniLM-L6-v2"
            )

        self.vectorstore = Chroma(
            collection_name=collection_name,
            embedding_function=self.embeddings,
            persist_directory=persist_directory
        )

    def add_documents(self, documents: List[Document]) -> None:
        logger.debug(f"Adding {len(documents)} documents to ChromaDB collection '{self.collection_name}'")
        self.vectorstore.add_documents(documents)
        logger.debug(f"Successfully added documents to ChromaDB")

    def similarity_search(self, query: str, k: int = 4) -> List[Document]:
        logger.debug(f"ChromaDB similarity_search - Collection: {self.collection_name}, Query: '{query[:50]}...', k={k}")
        results = self.vectorstore.similarity_search(query, k=k)
        logger.debug(f"ChromaDB returned {len(results)} documents")
        return results

    def similarity_search_with_score(self, query: str, k: int = 4) -> List[tuple]:
        logger.debug(f"ChromaDB similarity_search_with_score - Collection: {self.collection_name}, Query: '{query[:50]}...', k={k}")
        results = self.vectorstore.similarity_search_with_score(query, k=k)
        logger.debug(f"ChromaDB returned {len(results)} documents with scores")
        for i, (doc, score) in enumerate(results):
            logger.debug(f"  Result {i+1}: Score={score:.4f}, Content preview: {doc.page_content[:80]}...")
        return results
