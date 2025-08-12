"""
User API routes.

This module contains FastAPI route handlers for user operations
including profile management and user data retrieval.
"""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.db.database import get_async_db as get_db
from app.models.user import User
from app.schemas.user import UserResponse, UserUpdate, UserProfile
from app.services.user import UserService
from app.utils.auth import get_current_active_user

logger = get_logger(__name__)

# Create router
users_router = APIRouter()


@users_router.get("/me", response_model=UserResponse)
async def get_current_user_profile(
    current_user: User = Depends(get_current_active_user)
) -> UserResponse:
    """
    Get current user's profile.
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        Current user's profile data
    """
    logger.info("Current user profile requested", user_id=current_user.id)
    return UserResponse.model_validate(current_user)


@users_router.put("/me", response_model=UserResponse)
async def update_current_user_profile(
    profile_data: UserUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> UserResponse:
    """
    Update current user's profile.
    
    Args:
        profile_data: Profile update data
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Updated user profile data
        
    Raises:
        HTTPException: If update fails
    """
    try:
        user_service = UserService(db)
        updated_user = await user_service.update_user_profile(current_user.id, profile_data)
        
        if not updated_user:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update profile"
            )
        
        logger.info("User profile updated", user_id=current_user.id)
        return UserResponse.model_validate(updated_user)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Profile update error", error=str(e), user_id=current_user.id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@users_router.get("/{username}", response_model=UserProfile)
async def get_user_profile(
    username: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> UserProfile:
    """
    Get user profile by username.
    
    Args:
        username: Username to look up
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        User profile data with follow relationship info
        
    Raises:
        HTTPException: If user not found
    """
    try:
        user_service = UserService(db)
        user = await user_service.get_user_by_username(username)
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Check if current user is following this user
        is_following = any(follow.followed_id == user.id for follow in current_user.following)
        is_followed_by = any(follow.follower_id == user.id for follow in current_user.followers)
        
        # Create profile response with follow data
        profile_data = UserProfile.model_validate(user)
        profile_data.is_following = is_following
        profile_data.is_followed_by = is_followed_by
        
        logger.info("User profile requested", 
                   requester_id=current_user.id, 
                   target_username=username)
        
        return profile_data
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Profile retrieval error", error=str(e), username=username)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@users_router.get("/search", response_model=List[UserResponse])
async def search_users(
    query: str,
    limit: int = 10,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> List[UserResponse]:
    """
    Search users by username or display name.
    
    Args:
        query: Search query string
        limit: Maximum number of results
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        List of matching users
    """
    try:
        user_service = UserService(db)
        users = await user_service.search_users(query, limit)
        
        logger.info("User search performed", 
                   requester_id=current_user.id, 
                   query=query, 
                   results_count=len(users))
        
        return [UserResponse.model_validate(user) for user in users]
        
    except Exception as e:
        logger.error("User search error", error=str(e), query=query)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@users_router.delete("/me")
async def deactivate_current_user(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> dict:
    """
    Deactivate current user's account.
    
    Args:
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Success message
        
    Raises:
        HTTPException: If deactivation fails
    """
    try:
        user_service = UserService(db)
        success = await user_service.deactivate_user(current_user.id)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to deactivate account"
            )
        
        logger.info("User account deactivated", user_id=current_user.id)
        return {"message": "Account deactivated successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Account deactivation error", error=str(e), user_id=current_user.id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )
