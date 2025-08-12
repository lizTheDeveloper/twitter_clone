"""
Pydantic schemas for request/response validation.

This package contains all the Pydantic models used for API request/response
validation, data serialization, and documentation.
"""

from .auth import (
    UserLogin,
    UserRegister,
    TokenResponse,
    TokenData,
    PasswordReset,
    PasswordResetConfirm,
)
from .user import (
    UserBase,
    UserCreate,
    UserUpdate,
    UserResponse,
    UserProfile,
    UserStats,
)

__all__ = [
    # Auth schemas
    "UserLogin",
    "UserRegister", 
    "TokenResponse",
    "TokenData",
    "PasswordReset",
    "PasswordResetConfirm",
    # User schemas
    "UserBase",
    "UserCreate",
    "UserUpdate",
    "UserResponse",
    "UserProfile",
    "UserStats",
]
