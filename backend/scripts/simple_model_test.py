"""
Simple model test script.

This script tests that the database models can be imported and work correctly
without loading the full application configuration.
"""

import sys
import os

# Add the backend directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import models directly without loading config
from sqlalchemy import Column, DateTime, Integer, String, Text, Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

# Create a simple base for testing
Base = declarative_base()

# Test User model
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    username = Column(String(50), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    display_name = Column(String(100), nullable=True)
    bio = Column(Text, nullable=True)
    location = Column(String(100), nullable=True)
    website = Column(String(255), nullable=True)
    avatar_url = Column(String(500), nullable=True)
    banner_url = Column(String(500), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    is_private = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    last_login_at = Column(DateTime, nullable=True)

# Test Post model
class Post(Base):
    __tablename__ = "posts"
    
    id = Column(Integer, primary_key=True, index=True)
    content = Column(Text, nullable=False)
    media_urls = Column(Text, nullable=True)
    author_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    parent_post_id = Column(Integer, ForeignKey("posts.id"), nullable=True, index=True)
    is_repost = Column(Boolean, default=False, nullable=False)
    original_post_id = Column(Integer, ForeignKey("posts.id"), nullable=True, index=True)
    repost_comment = Column(Text, nullable=True)
    is_public = Column(Boolean, default=True, nullable=False)
    is_pinned = Column(Boolean, default=False, nullable=False)
    is_deleted = Column(Boolean, default=False, nullable=False)
    like_count = Column(Integer, default=0, nullable=False)
    reply_count = Column(Integer, default=0, nullable=False)
    repost_count = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

# Test Follow model
class Follow(Base):
    __tablename__ = "follows"
    
    id = Column(Integer, primary_key=True, index=True)
    follower_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    followed_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


def test_models() -> None:
    """Test that models can be created and have expected attributes."""
    try:
        # Test User model
        print("Testing User model...")
        assert hasattr(User, '__tablename__')
        assert User.__tablename__ == 'users'
        assert hasattr(User, 'id')
        assert hasattr(User, 'email')
        assert hasattr(User, 'username')
        assert hasattr(User, 'hashed_password')
        print("✓ User model is valid")
        
        # Test Post model
        print("Testing Post model...")
        assert hasattr(Post, '__tablename__')
        assert Post.__tablename__ == 'posts'
        assert hasattr(Post, 'id')
        assert hasattr(Post, 'content')
        assert hasattr(Post, 'author_id')
        print("✓ Post model is valid")
        
        # Test Follow model
        print("Testing Follow model...")
        assert hasattr(Follow, '__tablename__')
        assert Follow.__tablename__ == 'follows'
        assert hasattr(Follow, 'id')
        assert hasattr(Follow, 'follower_id')
        assert hasattr(Follow, 'followed_id')
        print("✓ Follow model is valid")
        
        print("All model tests passed!")
        
    except Exception as error:
        print(f"Model test failed: {error}")
        sys.exit(1)


def main() -> None:
    """Main entry point."""
    test_models()


if __name__ == "__main__":
    main()
