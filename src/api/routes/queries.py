"""Query routes"""

from fastapi import APIRouter, HTTPException, Depends

from ..models import QueryRequest, QueryResponse, SourceDocument
from ..services import RAGService, QueryService
from ..dependencies import get_rag_service, get_query_service

router = APIRouter(prefix="/query", tags=["Queries"])


@router.post("", response_model=QueryResponse)
async def query_rag(
    query_request: QueryRequest,
    rag_service: RAGService = Depends(get_rag_service),
    query_service: QueryService = Depends(get_query_service)
):
    """
    Query the RAG system with a question

    - **collection**: Collection name to query
    - **question**: Question to ask
    - **k**: Number of relevant chunks to retrieve (default: 4)
    - **return_sources**: Whether to return source documents (default: false)
    """
    try:
        rag = rag_service.get_collection(query_request.collection)
    except ValueError as e:
        raise HTTPException(
            status_code=404,
            detail=f"Collection '{query_request.collection}' not found. Create it first or add documents."
        )

    try:
        result = query_service.query(
            rag,
            query_request.question,
            k=query_request.k,
            return_sources=query_request.return_sources,
            session_id=query_request.session_id
        )

        sources = None
        if result["sources"]:
            sources = [
                SourceDocument(
                    content=doc["content"],
                    metadata=doc["metadata"]
                )
                for doc in result["sources"]
            ]

        return QueryResponse(
            question=query_request.question,
            answer=result["answer"],
            collection=query_request.collection,
            sources=sources
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Query failed: {str(e)}")
