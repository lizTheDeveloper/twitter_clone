#!/usr/bin/env python3
"""
Test script for authentication system.

This script tests the user registration and login functionality
to ensure the authentication system is working correctly.
"""

import asyncio
import sys
from pathlib import Path

# Add the app directory to the Python path
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.logging import get_logger
from app.db.database import get_db
from app.schemas.auth import UserRegister, UserLogin
from app.services.auth import AuthService

logger = get_logger(__name__)


async def test_user_registration():
    """Test user registration functionality."""
    logger.info("Testing user registration...")
    
    async for db in get_db():
        try:
            auth_service = AuthService(db)
            
            # Test data
            test_user = UserRegister(
                email="test@example.com",
                username="testuser",
                password="TestPass123",
                display_name="Test User"
            )
            
            # Register user
            user = await auth_service.register_user(test_user)
            
            logger.info("✅ User registration successful", 
                       user_id=user.id, 
                       email=user.email, 
                       username=user.username)
            
            return user
            
        except Exception as e:
            logger.error("❌ User registration failed", error=str(e))
            raise
        finally:
            await db.close()


async def test_user_login():
    """Test user login functionality."""
    logger.info("Testing user login...")
    
    async for db in get_db():
        try:
            auth_service = AuthService(db)
            
            # Test login
            user = await auth_service.authenticate_user("test@example.com", "TestPass123")
            
            if user:
                logger.info("✅ User login successful", 
                           user_id=user.id, 
                           email=user.email)
                
                # Test token creation
                token_data = {
                    "sub": str(user.id),
                    "username": user.username,
                    "email": user.email
                }
                
                access_token = auth_service.create_access_token(token_data)
                refresh_token = auth_service.create_refresh_token(token_data)
                
                logger.info("✅ Token creation successful")
                logger.info(f"Access token: {access_token[:50]}...")
                logger.info(f"Refresh token: {refresh_token[:50]}...")
                
                # Test token verification
                token_data = auth_service.verify_token(access_token)
                if token_data:
                    logger.info("✅ Token verification successful", 
                               user_id=token_data.user_id,
                               username=token_data.username)
                else:
                    logger.error("❌ Token verification failed")
                
                return user
            else:
                logger.error("❌ User login failed")
                return None
                
        except Exception as e:
            logger.error("❌ User login test failed", error=str(e))
            raise
        finally:
            await db.close()


async def test_invalid_login():
    """Test invalid login attempts."""
    logger.info("Testing invalid login attempts...")
    
    async for db in get_db():
        try:
            auth_service = AuthService(db)
            
            # Test wrong password
            user = await auth_service.authenticate_user("test@example.com", "WrongPassword")
            if not user:
                logger.info("✅ Invalid password correctly rejected")
            else:
                logger.error("❌ Invalid password incorrectly accepted")
            
            # Test non-existent user
            user = await auth_service.authenticate_user("nonexistent@example.com", "TestPass123")
            if not user:
                logger.info("✅ Non-existent user correctly rejected")
            else:
                logger.error("❌ Non-existent user incorrectly accepted")
                
        except Exception as e:
            logger.error("❌ Invalid login test failed", error=str(e))
            raise
        finally:
            await db.close()


async def test_duplicate_registration():
    """Test duplicate user registration."""
    logger.info("Testing duplicate user registration...")
    
    async for db in get_db():
        try:
            auth_service = AuthService(db)
            
            # Try to register the same user again
            duplicate_user = UserRegister(
                email="test@example.com",
                username="testuser",
                password="TestPass123",
                display_name="Duplicate User"
            )
            
            try:
                await auth_service.register_user(duplicate_user)
                logger.error("❌ Duplicate registration incorrectly accepted")
            except Exception as e:
                if "already registered" in str(e) or "already taken" in str(e):
                    logger.info("✅ Duplicate registration correctly rejected")
                else:
                    logger.error("❌ Unexpected error during duplicate registration", error=str(e))
                    
        except Exception as e:
            logger.error("❌ Duplicate registration test failed", error=str(e))
            raise
        finally:
            await db.close()


async def main():
    """Run all authentication tests."""
    logger.info("Starting authentication system tests...")
    
    try:
        # Test user registration
        user = await test_user_registration()
        
        # Test user login
        await test_user_login()
        
        # Test invalid login attempts
        await test_invalid_login()
        
        # Test duplicate registration
        await test_duplicate_registration()
        
        logger.info("🎉 All authentication tests completed successfully!")
        
    except Exception as e:
        logger.error("❌ Authentication tests failed", error=str(e))
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
