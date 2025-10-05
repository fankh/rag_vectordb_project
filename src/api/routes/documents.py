"""Document management routes"""

import json
from typing import List, Optional
from fastapi import APIRouter, HTTPException, UploadFile, File, Form, Depends

from ..models import DocumentAddResponse
from ..services import RAGService, DocumentService
from ..dependencies import get_rag_service, get_document_service

router = APIRouter(prefix="/documents", tags=["Documents"])


@router.post("", response_model=DocumentAddResponse)
async def add_documents(
    collection: str = Form(...),
    texts: Optional[str] = Form(default=None),
    files: Optional[List[UploadFile]] = File(default=None),
    urls: Optional[str] = Form(default=None),
    metadatas: Optional[str] = Form(default=None),
    chunk_size: int = Form(default=1000),
    chunk_overlap: int = Form(default=200),
    rag_service: RAGService = Depends(get_rag_service),
    doc_service: DocumentService = Depends(get_document_service)
):
    """
    Add documents to a collection with automatic chunking

    Unified endpoint supporting text, files, AND URLs!

    **Text input:**
    - **texts**: JSON array of text documents (e.g., '[\"text1\", \"text2\"]')

    **File input:**
    - **files**: One or more files (PDF, TXT, DOCX, MD)

    **URL input:**
    - **urls**: JSON array of URLs to fetch (e.g., '[\"https://example.com\"]')

    **Common parameters:**
    - **collection**: Collection name
    - **metadatas**: Optional JSON array of metadata objects (for texts)
    - **chunk_size**: Size of each chunk (default: 1000)
    - **chunk_overlap**: Overlap between chunks (default: 200)

    **You can provide texts, files, urls, or any combination!**
    """
    # Validate input
    if not texts and not files and not urls:
        raise HTTPException(
            status_code=400,
            detail="Must provide at least one of: 'texts', 'files', or 'urls' parameter"
        )

    # Get or create collection
    rag = rag_service.get_or_create_collection(collection, "huggingface")

    # Update chunk size in the RAG pipeline
    rag.rag.chunk_size = chunk_size
    rag.rag.chunk_overlap = chunk_overlap
    rag.rag.text_splitter.chunk_size = chunk_size
    rag.rag.text_splitter.chunk_overlap = chunk_overlap

    documents_added = 0
    estimated_chunks = 0
    messages = []

    try:
        # Handle text documents
        if texts:
            try:
                text_list = json.loads(texts)
                if not isinstance(text_list, list):
                    raise ValueError("texts must be a JSON array")

                metadata_list = None
                if metadatas:
                    metadata_list = json.loads(metadatas)
                    if not isinstance(metadata_list, list):
                        raise ValueError("metadatas must be a JSON array")

                docs_added, chunks, message = doc_service.add_texts(
                    rag, text_list, metadata_list, chunk_size
                )
                documents_added += docs_added
                estimated_chunks += chunks
                messages.append(message)

            except json.JSONDecodeError as e:
                raise HTTPException(status_code=400, detail=f"Invalid JSON in texts or metadatas: {str(e)}")

        # Handle file uploads
        if files:
            for file in files:
                content = await file.read()
                try:
                    docs_added, chunks, message = doc_service.add_file(
                        rag, content, file.filename, chunk_size
                    )
                    documents_added += docs_added
                    estimated_chunks += chunks
                    messages.append(message)
                except ValueError as e:
                    raise HTTPException(status_code=400, detail=str(e))

        # Handle URLs
        if urls:
            try:
                url_list = json.loads(urls)
                if not isinstance(url_list, list):
                    raise ValueError("urls must be a JSON array")

                for url in url_list:
                    try:
                        docs_added, chunks, message = doc_service.add_url(
                            rag, url, chunk_size
                        )
                        documents_added += docs_added
                        estimated_chunks += chunks
                        messages.append(message)
                    except Exception as e:
                        messages.append(f"Error processing '{url}': {str(e)}")

            except json.JSONDecodeError as e:
                raise HTTPException(status_code=400, detail=f"Invalid JSON in urls: {str(e)}")

        message = "; ".join(messages) if messages else "Documents added successfully"

        return DocumentAddResponse(
            collection=collection,
            documents_added=documents_added,
            chunks_created=estimated_chunks,
            message=message
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to add documents: {str(e)}")
