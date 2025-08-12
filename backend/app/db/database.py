"""
Database connection and session management.

This module provides database connection setup using SQLAlchemy
with PostgreSQL and connection pooling.
"""

from typing import AsyncGenerator, Generator

from sqlalchemy import create_engine, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)

# Create declarative base for models
Base = declarative_base()

# Database URL for async operations
async_database_url = str(settings.database_url).replace("postgresql://", "postgresql+asyncpg://")

# Create async engine
async_engine = create_async_engine(
    async_database_url,
    pool_size=settings.database_pool_size,
    max_overflow=settings.database_max_overflow,
    echo=settings.database_echo,
    pool_pre_ping=True,
    pool_recycle=3600,
)

# Create sync engine for migrations and CLI operations
sync_engine = create_engine(
    str(settings.database_url),
    pool_size=settings.database_pool_size,
    max_overflow=settings.database_max_overflow,
    echo=settings.database_echo,
    pool_pre_ping=True,
    pool_recycle=3600,
)

# Create session factories
AsyncSessionLocal = async_sessionmaker(
    async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

SyncSessionLocal = sessionmaker(
    sync_engine,
    class_=Session,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


async def get_async_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Get async database session.
    
    Yields:
        AsyncSession: Database session
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception as error:
            logger.error("Database session error", error=str(error))
            await session.rollback()
            raise
        finally:
            await session.close()


def get_sync_db() -> Generator[Session, None, None]:
    """
    Get sync database session.
    
    Yields:
        Session: Database session
    """
    with SyncSessionLocal() as session:
        try:
            yield session
        except Exception as error:
            logger.error("Database session error", error=str(error))
            session.rollback()
            raise
        finally:
            session.close()


async def check_database_connection() -> bool:
    """
    Check if database connection is working.
    
    Returns:
        bool: True if connection is successful, False otherwise
    """
    try:
        async with AsyncSessionLocal() as session:
            result = await session.execute(text("SELECT 1"))
            result.scalar()
            logger.info("Database connection successful")
            return True
    except Exception as error:
        logger.error("Database connection failed", error=str(error))
        return False


async def create_tables() -> None:
    """Create all database tables."""
    try:
        async with async_engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)
        logger.info("Database tables created successfully")
    except Exception as error:
        logger.error("Failed to create database tables", error=str(error))
        raise


def create_tables_sync() -> None:
    """Create all database tables synchronously."""
    try:
        Base.metadata.create_all(bind=sync_engine)
        logger.info("Database tables created successfully")
    except Exception as error:
        logger.error("Failed to create database tables", error=str(error))
        raise


async def drop_tables() -> None:
    """Drop all database tables."""
    try:
        async with async_engine.begin() as connection:
            await connection.run_sync(Base.metadata.drop_all)
        logger.info("Database tables dropped successfully")
    except Exception as error:
        logger.error("Failed to drop database tables", error=str(error))
        raise


def drop_tables_sync() -> None:
    """Drop all database tables synchronously."""
    try:
        Base.metadata.drop_all(bind=sync_engine)
        logger.info("Database tables dropped successfully")
    except Exception as error:
        logger.error("Failed to drop database tables", error=str(error))
        raise
