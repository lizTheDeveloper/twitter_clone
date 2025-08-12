"""
Test script for database models.

This script tests that the database models can be imported and work correctly.
"""

import sys
import os

# Add the backend directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.logging import get_logger
from app.models import User, Post, Follow

logger = get_logger(__name__)


def test_models() -> None:
    """Test that models can be imported and have expected attributes."""
    try:
        # Test User model
        logger.info("Testing User model...")
        assert hasattr(User, '__tablename__')
        assert User.__tablename__ == 'users'
        assert hasattr(User, 'id')
        assert hasattr(User, 'email')
        assert hasattr(User, 'username')
        assert hasattr(User, 'hashed_password')
        logger.info("✓ User model is valid")
        
        # Test Post model
        logger.info("Testing Post model...")
        assert hasattr(Post, '__tablename__')
        assert Post.__tablename__ == 'posts'
        assert hasattr(Post, 'id')
        assert hasattr(Post, 'content')
        assert hasattr(Post, 'author_id')
        logger.info("✓ Post model is valid")
        
        # Test Follow model
        logger.info("Testing Follow model...")
        assert hasattr(Follow, '__tablename__')
        assert Follow.__tablename__ == 'follows'
        assert hasattr(Follow, 'id')
        assert hasattr(Follow, 'follower_id')
        assert hasattr(Follow, 'followed_id')
        logger.info("✓ Follow model is valid")
        
        # Test model relationships
        logger.info("Testing model relationships...")
        assert hasattr(User, 'posts')
        assert hasattr(User, 'followers')
        assert hasattr(User, 'following')
        assert hasattr(Post, 'author')
        assert hasattr(Follow, 'follower')
        assert hasattr(Follow, 'followed')
        logger.info("✓ Model relationships are valid")
        
        logger.info("All model tests passed!")
        
    except Exception as error:
        logger.error(f"Model test failed: {error}")
        sys.exit(1)


def main() -> None:
    """Main entry point."""
    test_models()


if __name__ == "__main__":
    main()
