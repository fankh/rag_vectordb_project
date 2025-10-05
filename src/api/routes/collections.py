"""Collection management routes"""

from fastapi import APIRouter, HTTPException, Depends
from ..models import CollectionCreate, CollectionResponse, CollectionList
from ..services import RAGService
from ..dependencies import get_rag_service

router = APIRouter(prefix="/collections", tags=["Collections"])


@router.post("", response_model=CollectionResponse, status_code=201)
async def create_collection(
    collection: CollectionCreate,
    rag_service: RAGService = Depends(get_rag_service)
):
    """
    Create a new collection

    - **name**: Collection name (must be unique)
    - **embedding_type**: Type of embeddings ('huggingface' or 'openai')
    """
    try:
        rag_service.create_collection(collection.name, collection.embedding_type)
        return CollectionResponse(
            name=collection.name,
            message="Collection created successfully"
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create collection: {str(e)}")


@router.get("", response_model=CollectionList)
async def list_collections(rag_service: RAGService = Depends(get_rag_service)):
    """List all available collections"""
    collections = rag_service.list_collections()
    return CollectionList(collections=collections, count=len(collections))


@router.delete("/{collection_name}", response_model=CollectionResponse)
async def delete_collection(
    collection_name: str,
    rag_service: RAGService = Depends(get_rag_service)
):
    """Delete a collection"""
    try:
        rag_service.delete_collection(collection_name)
        return CollectionResponse(
            name=collection_name,
            message="Collection deleted successfully"
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete collection: {str(e)}")
