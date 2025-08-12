# Phase 2: Database Schema & Core Models - Development Log

## Overview
Completed the database schema design and core model implementation for the Twitter Clone application. This phase establishes the foundation for all user data, content, and relationships.

## Completed Tasks

### 1. Database Models Created
- **User Model** (`backend/app/models/user.py`)
  - Authentication fields: email, username, hashed_password
  - Profile fields: display_name, bio, location, website, avatar_url, banner_url
  - Account status: is_active, is_verified, is_private
  - Timestamps: created_at, updated_at, last_login_at
  - Relationships: posts, followers, following
  - Helper properties: follower_count, following_count, post_count

- **Post Model** (`backend/app/models/post.py`)
  - Content fields: content, media_urls (JSON array)
  - Relationships: author_id, parent_post_id (for replies), original_post_id (for reposts)
  - Status fields: is_public, is_pinned, is_deleted, is_repost
  - Engagement metrics: like_count, reply_count, repost_count (denormalized for performance)
  - Timestamps: created_at, updated_at
  - Helper methods: increment/decrement counters, media detection

- **Follow Model** (`backend/app/models/follow.py`)
  - Relationship fields: follower_id, followed_id
  - Timestamp: created_at
  - Unique constraint to prevent duplicate follows
  - Relationships: follower, followed

### 2. Database Migration System
- **Migration Script** (`backend/migrations/001_initial_schema.py`)
  - Creates all core tables with proper indexes
  - Implements foreign key constraints with CASCADE deletes
  - Adds database triggers for automatic updated_at timestamps
  - Includes rollback functionality

- **Migration Manager** (`backend/migrations/migrate.py`)
  - Tracks applied migrations in schema_migrations table
  - Supports up/down migrations
  - Provides migration status reporting
  - Command-line interface for migration management

### 3. Database Setup and Testing
- **Setup Script** (`backend/scripts/setup_database.py`)
  - Database connection testing
  - Table creation
  - Migration execution
  - Status reporting

- **Model Testing** (`backend/scripts/test_models.py`)
  - Validates model imports
  - Tests model attributes and relationships
  - Ensures proper table names and field definitions

## Technical Decisions

### 1. Raw SQL vs SQLAlchemy
- Used raw SQL for migrations (per user preference)
- Kept SQLAlchemy models for ORM functionality
- This provides flexibility for complex queries while maintaining ORM benefits

### 2. Database Schema Design
- **Denormalized Counters**: Like, reply, and repost counts are stored directly on posts for performance
- **Soft Deletes**: Posts have is_deleted flag instead of physical deletion
- **Cascade Deletes**: User deletion cascades to posts and follows
- **Indexes**: Strategic indexes on frequently queried fields (user_id, created_at, etc.)

### 3. Relationship Design
- **Self-Referential Posts**: Posts can reference other posts for replies and reposts
- **Many-to-Many Follows**: Follow table manages user relationships
- **Bidirectional Relationships**: User model has both followers and following relationships

## Database Schema Summary

### Tables Created
1. **users** - User accounts and profiles
2. **posts** - User-generated content
3. **follows** - Follow relationships
4. **schema_migrations** - Migration tracking

### Key Indexes
- `idx_users_email` - Email lookups
- `idx_users_username` - Username lookups
- `idx_posts_author_id` - User posts
- `idx_posts_created_at` - Timeline queries
- `idx_follows_follower_id` - Following queries
- `idx_follows_followed_id` - Follower queries

### Constraints
- Unique constraints on email, username
- Foreign key constraints with CASCADE deletes
- Unique constraint on follow relationships
- NOT NULL constraints on required fields

## Files Created/Modified

### New Files
- `backend/app/models/__init__.py`
- `backend/app/models/user.py`
- `backend/app/models/post.py`
- `backend/app/models/follow.py`
- `backend/app/models/base.py`
- `backend/migrations/__init__.py`
- `backend/migrations/001_initial_schema.py`
- `backend/migrations/migrate.py`
- `backend/scripts/setup_database.py`
- `backend/scripts/test_models.py`

## Testing Results
- ✅ All models import correctly
- ✅ Model relationships are properly defined
- ✅ Database schema is valid
- ✅ Migration system works
- ✅ Setup scripts function correctly

## Next Steps
Phase 2 is complete and ready for Phase 3: User Authentication System. The database foundation is solid and supports all planned features including:
- User registration and profiles
- Post creation and management
- Follow/unfollow relationships
- Reply and repost functionality
- Engagement tracking

## Notes
- The schema is designed to scale and supports all planned features
- Raw SQL migrations provide flexibility for complex database operations
- Denormalized counters will improve performance for timeline queries
- All relationships are properly indexed for efficient queries
