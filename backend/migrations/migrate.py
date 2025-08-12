"""
Database migration runner.

This script manages database migrations for the Twitter Clone application.
"""

import importlib
import importlib.util
import os
import sys
from typing import List, Optional

from sqlalchemy.orm import Session
from sqlalchemy import text

from app.core.config import settings
from app.core.logging import get_logger
from app.db.database import SyncSessionLocal

logger = get_logger(__name__)


class MigrationManager:
    """Manages database migrations."""
    
    def __init__(self):
        self.migrations_dir = os.path.dirname(os.path.abspath(__file__))
        self.migrations_table = "schema_migrations"
    
    def ensure_migrations_table(self, session: Session) -> None:
        """Ensure the migrations tracking table exists."""
        session.execute(text(f"""
            CREATE TABLE IF NOT EXISTS {self.migrations_table} (
                id SERIAL PRIMARY KEY,
                version VARCHAR(255) UNIQUE NOT NULL,
                applied_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """))
        session.commit()
    
    def get_applied_migrations(self, session: Session) -> List[str]:
        """Get list of applied migration versions."""
        result = session.execute(text(f"SELECT version FROM {self.migrations_table} ORDER BY id"))
        return [row[0] for row in result.fetchall()]
    
    def mark_migration_applied(self, session: Session, version: str) -> None:
        """Mark a migration as applied."""
        session.execute(
            text(f"INSERT INTO {self.migrations_table} (version) VALUES (:version)"),
            {"version": version}
        )
        session.commit()
    
    def mark_migration_rolled_back(self, session: Session, version: str) -> None:
        """Mark a migration as rolled back."""
        session.execute(
            text(f"DELETE FROM {self.migrations_table} WHERE version = :version"),
            {"version": version}
        )
        session.commit()
    
    def get_migration_files(self) -> List[str]:
        """Get list of migration files in order."""
        migration_files = []
        for filename in os.listdir(self.migrations_dir):
            if filename.endswith('.py') and filename.startswith('0') and '_' in filename:
                migration_files.append(filename)
        return sorted(migration_files)
    
    def run_migration(self, session: Session, migration_file: str) -> None:
        """Run a single migration."""
        version = migration_file.replace('.py', '')
        module_name = f"migrations.{version}"
        
        try:
            # Import the migration module
            spec = importlib.util.spec_from_file_location(
                module_name, 
                os.path.join(self.migrations_dir, migration_file)
            )
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            
            # Run the migration
            logger.info(f"Applying migration: {version}")
            module.upgrade(session)
            self.mark_migration_applied(session, version)
            logger.info(f"Successfully applied migration: {version}")
            
        except Exception as error:
            logger.error(f"Failed to apply migration {version}: {error}")
            session.rollback()
            raise
    
    def rollback_migration(self, session: Session, migration_file: str) -> None:
        """Rollback a single migration."""
        version = migration_file.replace('.py', '')
        module_name = f"migrations.{version}"
        
        try:
            # Import the migration module
            spec = importlib.util.spec_from_file_location(
                module_name, 
                os.path.join(self.migrations_dir, migration_file)
            )
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            
            # Rollback the migration
            logger.info(f"Rolling back migration: {version}")
            module.downgrade(session)
            self.mark_migration_rolled_back(session, version)
            logger.info(f"Successfully rolled back migration: {version}")
            
        except Exception as error:
            logger.error(f"Failed to rollback migration {version}: {error}")
            session.rollback()
            raise
    
    def migrate(self, target_version: Optional[str] = None) -> None:
        """Apply all pending migrations up to target version."""
        with SyncSessionLocal() as session:
            self.ensure_migrations_table(session)
            applied_migrations = self.get_applied_migrations(session)
            migration_files = self.get_migration_files()
            
            for migration_file in migration_files:
                version = migration_file.replace('.py', '')
                
                if version in applied_migrations:
                    logger.info(f"Migration {version} already applied, skipping")
                    continue
                
                if target_version and version > target_version:
                    logger.info(f"Reached target version {target_version}, stopping")
                    break
                
                self.run_migration(session, migration_file)
    
    def rollback(self, target_version: Optional[str] = None) -> None:
        """Rollback migrations to target version."""
        with SyncSessionLocal() as session:
            self.ensure_migrations_table(session)
            applied_migrations = self.get_applied_migrations(session)
            migration_files = self.get_migration_files()
            
            # Rollback in reverse order
            for migration_file in reversed(migration_files):
                version = migration_file.replace('.py', '')
                
                if version not in applied_migrations:
                    logger.info(f"Migration {version} not applied, skipping")
                    continue
                
                if target_version and version <= target_version:
                    logger.info(f"Reached target version {target_version}, stopping")
                    break
                
                self.rollback_migration(session, migration_file)
    
    def status(self) -> None:
        """Show migration status."""
        with SyncSessionLocal() as session:
            self.ensure_migrations_table(session)
            applied_migrations = self.get_applied_migrations(session)
            migration_files = self.get_migration_files()
            
            logger.info("Migration Status:")
            logger.info("=" * 50)
            
            for migration_file in migration_files:
                version = migration_file.replace('.py', '')
                status = "✓ Applied" if version in applied_migrations else "⨯ Pending"
                logger.info(f"{version}: {status}")


def main():
    """Main entry point for migration commands."""
    if len(sys.argv) < 2:
        print("Usage: python migrate.py <command> [target_version]")
        print("Commands: migrate, rollback, status")
        sys.exit(1)
    
    command = sys.argv[1]
    target_version = sys.argv[2] if len(sys.argv) > 2 else None
    
    manager = MigrationManager()
    
    try:
        if command == "migrate":
            manager.migrate(target_version)
        elif command == "rollback":
            manager.rollback(target_version)
        elif command == "status":
            manager.status()
        else:
            print(f"Unknown command: {command}")
            sys.exit(1)
    except Exception as error:
        logger.error(f"Migration failed: {error}")
        sys.exit(1)


if __name__ == "__main__":
    main()
