"""
Follow model for the Twitter Clone application.

This module defines the Follow model for user relationships.
"""

from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship

from app.db.database import Base


class Follow(Base):
    """Follow model representing follow relationships between users."""
    
    __tablename__ = "follows"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # Relationship fields
    follower_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    followed_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # Timestamp
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    follower = relationship("User", foreign_keys=[follower_id], back_populates="following")
    followed = relationship("User", foreign_keys=[followed_id], back_populates="followers")
    
    # Unique constraint to prevent duplicate follows
    __table_args__ = (
        UniqueConstraint('follower_id', 'followed_id', name='unique_follow_relationship'),
    )
    
    def __repr__(self) -> str:
        """String representation of the Follow model."""
        return f"<Follow(follower_id={self.follower_id}, followed_id={self.followed_id})>"
