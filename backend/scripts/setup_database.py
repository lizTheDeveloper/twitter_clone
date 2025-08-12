"""
Database setup script for the Twitter Clone application.

This script sets up the database by creating tables and running migrations.
"""

import sys
import os

# Add the backend directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.logging import get_logger
from app.db.database import check_database_connection, create_tables_sync
from migrations.migrate import MigrationManager

logger = get_logger(__name__)


def setup_database() -> None:
    """Set up the database with tables and migrations."""
    try:
        # Check database connection
        logger.info("Checking database connection...")
        import asyncio
        if asyncio.run(check_database_connection()):
            logger.info("Database connection successful")
        else:
            logger.error("Database connection failed")
            sys.exit(1)
        
        # Create tables using SQLAlchemy (for development)
        logger.info("Creating database tables...")
        create_tables_sync()
        logger.info("Database tables created successfully")
        
        # Run migrations
        logger.info("Running database migrations...")
        manager = MigrationManager()
        manager.migrate()
        logger.info("Database migrations completed successfully")
        
        # Show migration status
        logger.info("Migration status:")
        manager.status()
        
        logger.info("Database setup completed successfully!")
        
    except Exception as error:
        logger.error(f"Database setup failed: {error}")
        sys.exit(1)


def main() -> None:
    """Main entry point."""
    setup_database()


if __name__ == "__main__":
    main()
