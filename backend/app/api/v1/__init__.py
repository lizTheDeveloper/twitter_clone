"""
API v1 routes for the Twitter Clone application.

This module contains all v1 API route handlers organized by feature.
"""

from fastapi import APIRouter

from .auth import auth_router
from .users import users_router

# Create main API router
api_router = APIRouter()

# Include feature routers
api_router.include_router(auth_router, prefix="/auth", tags=["authentication"])
api_router.include_router(users_router, prefix="/users", tags=["users"])

__all__ = ["api_router"]
