"""
API routes for the Twitter Clone application.

This package contains all the FastAPI route handlers organized by feature.
"""

from .v1 import api_router

__all__ = ["api_router"]
