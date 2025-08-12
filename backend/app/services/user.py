"""
User service for profile management and user operations.

This module provides user-related business logic including profile updates,
user statistics, and user data management.
"""

from typing import Optional

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.logging import get_logger
from app.models.user import User
from app.schemas.user import UserUpdate

logger = get_logger(__name__)


class UserService:
    """Service for user operations."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_user_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID."""
        try:
            result = await self.db.execute(select(User).where(User.id == user_id))
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error("Error fetching user by ID", error=str(e), user_id=user_id)
            return None
    
    async def get_user_by_username(self, username: str) -> Optional[User]:
        """Get user by username."""
        try:
            result = await self.db.execute(select(User).where(User.username == username))
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error("Error fetching user by username", error=str(e), username=username)
            return None
    
    async def update_user_profile(self, user_id: int, profile_data: UserUpdate) -> Optional[User]:
        """Update user profile."""
        try:
            # Get user
            user = await self.get_user_by_id(user_id)
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found"
                )
            
            # Update fields if provided
            update_data = profile_data.model_dump(exclude_unset=True)
            
            for field, value in update_data.items():
                if hasattr(user, field):
                    setattr(user, field, value)
            
            await self.db.commit()
            await self.db.refresh(user)
            
            logger.info("User profile updated", user_id=user_id)
            return user
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error("Error updating user profile", error=str(e), user_id=user_id)
            await self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update user profile"
            )
    
    async def deactivate_user(self, user_id: int) -> bool:
        """Deactivate user account."""
        try:
            user = await self.get_user_by_id(user_id)
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found"
                )
            
            user.is_active = False
            await self.db.commit()
            
            logger.info("User account deactivated", user_id=user_id)
            return True
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error("Error deactivating user", error=str(e), user_id=user_id)
            await self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to deactivate user account"
            )
    
    async def search_users(self, query: str, limit: int = 10) -> list[User]:
        """Search users by username or display name."""
        try:
            # Search by username or display name containing the query
            result = await self.db.execute(
                select(User)
                .where(
                    (User.username.ilike(f"%{query}%")) |
                    (User.display_name.ilike(f"%{query}%"))
                )
                .where(User.is_active == True)
                .limit(limit)
            )
            
            users = result.scalars().all()
            logger.info("User search completed", query=query, results_count=len(users))
            return users
            
        except Exception as e:
            logger.error("Error searching users", error=str(e), query=query)
            return []
