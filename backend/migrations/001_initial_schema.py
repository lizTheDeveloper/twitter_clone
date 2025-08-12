"""
Initial database schema migration.

This migration creates the core tables for the Twitter Clone application:
- users: User accounts and profiles
- posts: User-generated content
- follows: Follow relationships between users
"""

from sqlalchemy import text
from sqlalchemy.orm import Session


def upgrade(session: Session) -> None:
    """Apply the migration."""
    
    # Create users table
    session.execute(text("""
        CREATE TABLE users (
            id SERIAL PRIMARY KEY,
            email VARCHAR(255) UNIQUE NOT NULL,
            username VARCHAR(50) UNIQUE NOT NULL,
            hashed_password VARCHAR(255) NOT NULL,
            display_name VARCHAR(100),
            bio TEXT,
            location VARCHAR(100),
            website VARCHAR(255),
            avatar_url VARCHAR(500),
            banner_url VARCHAR(500),
            is_active BOOLEAN NOT NULL DEFAULT TRUE,
            is_verified BOOLEAN NOT NULL DEFAULT FALSE,
            is_private BOOLEAN NOT NULL DEFAULT FALSE,
            created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            last_login_at TIMESTAMP
        )
    """))
    
    # Create indexes for users table
    session.execute(text("CREATE INDEX idx_users_email ON users(email)"))
    session.execute(text("CREATE INDEX idx_users_username ON users(username)"))
    session.execute(text("CREATE INDEX idx_users_created_at ON users(created_at)"))
    
    # Create posts table
    session.execute(text("""
        CREATE TABLE posts (
            id SERIAL PRIMARY KEY,
            content TEXT NOT NULL,
            media_urls TEXT,
            author_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            parent_post_id INTEGER REFERENCES posts(id) ON DELETE CASCADE,
            is_repost BOOLEAN NOT NULL DEFAULT FALSE,
            original_post_id INTEGER REFERENCES posts(id) ON DELETE CASCADE,
            repost_comment TEXT,
            is_public BOOLEAN NOT NULL DEFAULT TRUE,
            is_pinned BOOLEAN NOT NULL DEFAULT FALSE,
            is_deleted BOOLEAN NOT NULL DEFAULT FALSE,
            like_count INTEGER NOT NULL DEFAULT 0,
            reply_count INTEGER NOT NULL DEFAULT 0,
            repost_count INTEGER NOT NULL DEFAULT 0,
            created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    """))
    
    # Create indexes for posts table
    session.execute(text("CREATE INDEX idx_posts_author_id ON posts(author_id)"))
    session.execute(text("CREATE INDEX idx_posts_parent_post_id ON posts(parent_post_id)"))
    session.execute(text("CREATE INDEX idx_posts_original_post_id ON posts(original_post_id)"))
    session.execute(text("CREATE INDEX idx_posts_created_at ON posts(created_at)"))
    session.execute(text("CREATE INDEX idx_posts_is_public ON posts(is_public)"))
    session.execute(text("CREATE INDEX idx_posts_is_deleted ON posts(is_deleted)"))
    
    # Create follows table
    session.execute(text("""
        CREATE TABLE follows (
            id SERIAL PRIMARY KEY,
            follower_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            followed_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(follower_id, followed_id)
        )
    """))
    
    # Create indexes for follows table
    session.execute(text("CREATE INDEX idx_follows_follower_id ON follows(follower_id)"))
    session.execute(text("CREATE INDEX idx_follows_followed_id ON follows(followed_id)"))
    session.execute(text("CREATE INDEX idx_follows_created_at ON follows(created_at)"))
    
    # Create trigger function to update updated_at timestamp
    session.execute(text("""
        CREATE OR REPLACE FUNCTION update_updated_at_column()
        RETURNS TRIGGER AS $$
        BEGIN
            NEW.updated_at = CURRENT_TIMESTAMP;
            RETURN NEW;
        END;
        $$ language 'plpgsql';
    """))
    
    # Create triggers for updated_at
    session.execute(text("""
        CREATE TRIGGER update_users_updated_at 
        BEFORE UPDATE ON users 
        FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
    """))
    
    session.execute(text("""
        CREATE TRIGGER update_posts_updated_at 
        BEFORE UPDATE ON posts 
        FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
    """))
    
    session.commit()


def downgrade(session: Session) -> None:
    """Rollback the migration."""
    
    # Drop triggers
    session.execute(text("DROP TRIGGER IF EXISTS update_posts_updated_at ON posts"))
    session.execute(text("DROP TRIGGER IF EXISTS update_users_updated_at ON users"))
    
    # Drop trigger function
    session.execute(text("DROP FUNCTION IF EXISTS update_updated_at_column()"))
    
    # Drop tables in reverse order
    session.execute(text("DROP TABLE IF EXISTS follows CASCADE"))
    session.execute(text("DROP TABLE IF EXISTS posts CASCADE"))
    session.execute(text("DROP TABLE IF EXISTS users CASCADE"))
    
    session.commit()
