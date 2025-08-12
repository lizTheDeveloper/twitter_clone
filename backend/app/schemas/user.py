"""
User schemas for request/response validation.

This module contains Pydantic models for user-related operations
including profile management and user data serialization.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field, field_validator


class UserBase(BaseModel):
    """Base user schema with common fields."""
    
    email: EmailStr = Field(..., description="User's email address")
    username: str = Field(..., min_length=3, max_length=50, description="Unique username")
    display_name: Optional[str] = Field(None, max_length=100, description="Display name")
    bio: Optional[str] = Field(None, max_length=500, description="User bio")
    location: Optional[str] = Field(None, max_length=100, description="User location")
    website: Optional[str] = Field(None, max_length=255, description="User website")
    avatar_url: Optional[str] = Field(None, max_length=500, description="Avatar image URL")
    banner_url: Optional[str] = Field(None, max_length=500, description="Banner image URL")
    is_private: bool = Field(default=False, description="Whether profile is private")
    is_verified: bool = Field(default=False, description="Whether account is verified")


class UserCreate(UserBase):
    """Schema for user creation."""
    
    password: str = Field(..., min_length=8, description="User's password")
    
    @field_validator("username")
    @classmethod
    def validate_username(cls, value: str) -> str:
        """Validate username format."""
        if not value.isalnum() and not all(c in "._" for c in value if not c.isalnum()):
            raise ValueError("Username can only contain letters, numbers, dots, and underscores")
        return value.lower()
    
    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        """Validate password strength."""
        if len(value) < 8:
            raise ValueError("Password must be at least 8 characters long")
        if not any(c.isupper() for c in value):
            raise ValueError("Password must contain at least one uppercase letter")
        if not any(c.islower() for c in value):
            raise ValueError("Password must contain at least one lowercase letter")
        if not any(c.isdigit() for c in value):
            raise ValueError("Password must contain at least one digit")
        return value
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "user@example.com",
                "username": "johndoe",
                "password": "SecurePass123",
                "display_name": "John Doe",
                "bio": "Software developer and coffee enthusiast",
                "location": "San Francisco, CA",
                "website": "https://johndoe.com",
                "is_private": False
            }
        }


class UserUpdate(BaseModel):
    """Schema for user profile updates."""
    
    display_name: Optional[str] = Field(None, max_length=50, description="Display name")
    bio: Optional[str] = Field(None, max_length=500, description="User bio")
    location: Optional[str] = Field(None, max_length=100, description="User location")
    website: Optional[str] = Field(None, max_length=200, description="User website")
    avatar_url: Optional[str] = Field(None, max_length=500, description="Avatar image URL")
    banner_url: Optional[str] = Field(None, max_length=500, description="Banner image URL")
    is_private: Optional[bool] = Field(None, description="Whether profile is private")
    
    class Config:
        json_schema_extra = {
            "example": {
                "display_name": "John Doe",
                "bio": "Software developer and coffee enthusiast",
                "location": "San Francisco, CA",
                "website": "https://johndoe.com",
                "is_private": False
            }
        }


class UserResponse(UserBase):
    """Schema for user response data."""
    
    id: int = Field(..., description="User ID")
    is_active: bool = Field(..., description="Whether account is active")
    created_at: datetime = Field(..., description="Account creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    last_login_at: Optional[datetime] = Field(None, description="Last login timestamp")
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": 1,
                "email": "user@example.com",
                "username": "johndoe",
                "display_name": "John Doe",
                "bio": "Software developer and coffee enthusiast",
                "location": "San Francisco, CA",
                "website": "https://johndoe.com",
                "avatar_url": "https://example.com/avatar.jpg",
                "banner_url": "https://example.com/banner.jpg",
                "is_private": False,
                "is_verified": False,
                "is_active": True,
                "created_at": "2024-01-01T00:00:00Z",
                "updated_at": "2024-01-01T00:00:00Z",
                "last_login_at": "2024-01-01T12:00:00Z"
            }
        }


class UserProfile(UserResponse):
    """Schema for detailed user profile with statistics."""
    
    follower_count: int = Field(default=0, description="Number of followers")
    following_count: int = Field(default=0, description="Number of users following")
    post_count: int = Field(default=0, description="Number of posts")
    is_following: Optional[bool] = Field(None, description="Whether current user is following this user")
    is_followed_by: Optional[bool] = Field(None, description="Whether this user is following current user")
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": 1,
                "email": "user@example.com",
                "username": "johndoe",
                "display_name": "John Doe",
                "bio": "Software developer and coffee enthusiast",
                "location": "San Francisco, CA",
                "website": "https://johndoe.com",
                "avatar_url": "https://example.com/avatar.jpg",
                "banner_url": "https://example.com/banner.jpg",
                "is_private": False,
                "is_verified": False,
                "is_active": True,
                "created_at": "2024-01-01T00:00:00Z",
                "updated_at": "2024-01-01T00:00:00Z",
                "last_login_at": "2024-01-01T12:00:00Z",
                "follower_count": 150,
                "following_count": 75,
                "post_count": 42,
                "is_following": True,
                "is_followed_by": False
            }
        }


class UserStats(BaseModel):
    """Schema for user statistics."""
    
    user_id: int = Field(..., description="User ID")
    follower_count: int = Field(default=0, description="Number of followers")
    following_count: int = Field(default=0, description="Number of users following")
    post_count: int = Field(default=0, description="Number of posts")
    like_count: int = Field(default=0, description="Total likes received")
    repost_count: int = Field(default=0, description="Total reposts received")
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "user_id": 1,
                "follower_count": 150,
                "following_count": 75,
                "post_count": 42,
                "like_count": 1250,
                "repost_count": 89
            }
        }
