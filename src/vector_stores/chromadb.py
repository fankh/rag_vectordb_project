"""ChromaDB vector store implementation"""

from typing import List
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_openai import OpenAIEmbeddings
from langchain.docstore.document import Document
from .base import VectorStoreBase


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
        self.vectorstore.add_documents(documents)

    def similarity_search(self, query: str, k: int = 4) -> List[Document]:
        return self.vectorstore.similarity_search(query, k=k)

    def similarity_search_with_score(self, query: str, k: int = 4) -> List[tuple]:
        return self.vectorstore.similarity_search_with_score(query, k=k)
