"""Query service for RAG operations"""

from typing import Dict, Optional

from ...rag_pipeline import SimpleRAG
from ...database.app_database import AppDatabase


class QueryService:
    """Service for RAG query operations"""

    def __init__(self, db: Optional[AppDatabase] = None):
        self.db = db

    def query(
        self,
        rag: SimpleRAG,
        question: str,
        k: int = 4,
        return_sources: bool = False,
        session_id: Optional[str] = None
    ) -> Dict:
        """
        Query the RAG system
        Returns dict with answer and optionally sources
        """
        # Set session_id on rag instance if provided
        if session_id and rag.rag.db:
            # Ensure session exists
            existing_session = rag.rag.db.get_session(session_id)
            if not existing_session:
                rag.rag.db.create_session(session_id=session_id)
            rag.rag.session_id = session_id

        if return_sources:
            result = rag.ask_detailed(question, k=k)
            return {
                "answer": result["answer"],
                "sources": [
                    {
                        "content": doc.page_content,
                        "metadata": doc.metadata
                    }
                    for doc in result["source_documents"]
                ],
                "duration_ms": result.get("duration_ms")
            }
        else:
            answer = rag.ask(question, k=k)
            return {"answer": answer, "sources": None}
