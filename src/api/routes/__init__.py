"""API routes package"""

from .collections import router as collections_router
from .documents import router as documents_router
from .queries import router as queries_router
from .health import router as health_router

__all__ = [
    "collections_router",
    "documents_router",
    "queries_router",
    "health_router",
]
