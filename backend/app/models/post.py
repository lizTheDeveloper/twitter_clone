"""
Post model for the Twitter Clone application.

This module defines the Post model for user-generated content.
"""

from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, Column, DateTime, Integer, String, Text, ForeignKey
from sqlalchemy.orm import relationship

from app.db.database import Base


class Post(Base):
    """Post model representing user-generated content."""
    
    __tablename__ = "posts"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # Content fields
    content = Column(Text, nullable=False)
    media_urls = Column(Text, nullable=True)  # JSON array of media URLs
    
    # Author relationship
    author_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # Reply functionality
    parent_post_id = Column(Integer, ForeignKey("posts.id"), nullable=True, index=True)
    
    # Repost functionality
    is_repost = Column(Boolean, default=False, nullable=False)
    original_post_id = Column(Integer, ForeignKey("posts.id"), nullable=True, index=True)
    repost_comment = Column(Text, nullable=True)
    
    # Visibility and status
    is_public = Column(Boolean, default=True, nullable=False)
    is_pinned = Column(Boolean, default=False, nullable=False)
    is_deleted = Column(Boolean, default=False, nullable=False)
    
    # Engagement metrics (denormalized for performance)
    like_count = Column(Integer, default=0, nullable=False)
    reply_count = Column(Integer, default=0, nullable=False)
    repost_count = Column(Integer, default=0, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    author = relationship("User", back_populates="posts")
    parent_post = relationship("Post", remote_side=[id], foreign_keys=[parent_post_id], backref="replies")
    original_post = relationship("Post", remote_side=[id], foreign_keys=[original_post_id], backref="reposts")
    
    def __repr__(self) -> str:
        """String representation of the Post model."""
        return f"<Post(id={self.id}, author_id={self.author_id}, content='{self.content[:50]}...')>"
    
    @property
    def is_reply(self) -> bool:
        """Check if this post is a reply to another post."""
        return self.parent_post_id is not None
    
    @property
    def has_media(self) -> bool:
        """Check if this post has media attachments."""
        return self.media_urls is not None and self.media_urls.strip() != ""
    
    def increment_like_count(self) -> None:
        """Increment the like count."""
        self.like_count += 1
    
    def decrement_like_count(self) -> None:
        """Decrement the like count."""
        if self.like_count > 0:
            self.like_count -= 1
    
    def increment_reply_count(self) -> None:
        """Increment the reply count."""
        self.reply_count += 1
    
    def decrement_reply_count(self) -> None:
        """Decrement the reply count."""
        if self.reply_count > 0:
            self.reply_count -= 1
    
    def increment_repost_count(self) -> None:
        """Increment the repost count."""
        self.repost_count += 1
    
    def decrement_repost_count(self) -> None:
        """Decrement the repost count."""
        if self.repost_count > 0:
            self.repost_count -= 1
