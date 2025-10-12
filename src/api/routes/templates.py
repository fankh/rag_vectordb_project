"""Template management routes"""

from fastapi import APIRouter, HTTPException, Depends

from ..models import (
    TemplateCreateRequest,
    TemplateResponse,
    TemplateListResponse,
    TemplateStatusRequest
)
from ..services import TemplateService
from ..dependencies import get_template_service

router = APIRouter(prefix="/templates", tags=["Templates"])


@router.post("", response_model=TemplateResponse, status_code=201)
async def create_or_update_template(
    request: TemplateCreateRequest,
    template_service: TemplateService = Depends(get_template_service)
):
    """
    Create or update a prompt template for a collection

    This allows managers to define default prompts that will be automatically
    wrapped around user queries for a specific collection.

    - **collection**: Collection name
    - **template_text**: The template text (e.g., "You are a Python expert at CompanyX...")
    - **created_by**: Optional user/manager identifier
    """
    try:
        template = template_service.create_or_update_template(
            collection=request.collection,
            template_text=request.template_text,
            created_by=request.created_by
        )
        return TemplateResponse(**template)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create/update template: {str(e)}"
        )


@router.get("", response_model=TemplateListResponse)
async def list_templates(
    template_service: TemplateService = Depends(get_template_service)
):
    """
    List all prompt templates

    Returns all templates across all collections
    """
    try:
        templates = template_service.list_templates()
        return TemplateListResponse(
            templates=[TemplateResponse(**t) for t in templates],
            count=len(templates)
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list templates: {str(e)}"
        )


@router.get("/{collection}", response_model=TemplateResponse)
async def get_template(
    collection: str,
    template_service: TemplateService = Depends(get_template_service)
):
    """
    Get the active prompt template for a specific collection

    - **collection**: Collection name
    """
    template = template_service.get_template(collection)
    if not template:
        raise HTTPException(
            status_code=404,
            detail=f"No template found for collection '{collection}'"
        )
    return TemplateResponse(**template)


@router.delete("/{collection}", status_code=200)
async def delete_template(
    collection: str,
    template_service: TemplateService = Depends(get_template_service)
):
    """
    Delete the prompt template for a collection

    - **collection**: Collection name
    """
    deleted = template_service.delete_template(collection)
    if not deleted:
        raise HTTPException(
            status_code=404,
            detail=f"No template found for collection '{collection}'"
        )
    return {"message": f"Template for collection '{collection}' deleted successfully"}


@router.patch("/{collection}/status", response_model=TemplateResponse)
async def toggle_template_status(
    collection: str,
    request: TemplateStatusRequest,
    template_service: TemplateService = Depends(get_template_service)
):
    """
    Enable or disable a prompt template

    This allows temporarily disabling a template without deleting it

    - **collection**: Collection name
    - **is_active**: True to enable, False to disable
    """
    success = template_service.toggle_template_status(collection, request.is_active)
    if not success:
        raise HTTPException(
            status_code=404,
            detail=f"No template found for collection '{collection}'"
        )

    # Fetch and return updated template
    template = template_service.get_template(collection)
    if not template:
        raise HTTPException(
            status_code=500,
            detail="Template was updated but could not be retrieved"
        )
    return TemplateResponse(**template)
