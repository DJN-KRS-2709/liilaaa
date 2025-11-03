"""Database connection and session management."""

from contextlib import contextmanager
from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

from src.config import config
from src.storage.models import Base


class Database:
    """Database manager."""

    def __init__(self, database_url: str = None):
        """Initialize database connection.

        Args:
            database_url: Database connection string. If None, uses config.
        """
        self.database_url = database_url or config.DATABASE_URL

        # SQLite-specific settings
        connect_args = {}
        poolclass = None

        if self.database_url.startswith("sqlite"):
            connect_args = {"check_same_thread": False}
            poolclass = StaticPool

        self.engine = create_engine(
            self.database_url,
            connect_args=connect_args,
            poolclass=poolclass,
            echo=False  # Set to True for SQL query logging
        )

        self.SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=self.engine
        )

    def create_tables(self):
        """Create all database tables."""
        Base.metadata.create_all(bind=self.engine)
        print("✅ Database tables created successfully")

    def drop_tables(self):
        """Drop all database tables."""
        Base.metadata.drop_all(bind=self.engine)
        print("⚠️  All database tables dropped")

    @contextmanager
    def get_session(self) -> Generator[Session, None, None]:
        """Get a database session (context manager).

        Yields:
            SQLAlchemy session

        Example:
            with db.get_session() as session:
                tasks = session.query(Task).all()
        """
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def get_session_direct(self) -> Session:
        """Get a database session (direct).

        Returns:
            SQLAlchemy session (must be closed manually)

        Example:
            session = db.get_session_direct()
            try:
                tasks = session.query(Task).all()
                session.commit()
            finally:
                session.close()
        """
        return self.SessionLocal()


# Global database instance
db = Database()


def init_database():
    """Initialize the database and create tables."""
    db.create_tables()


def get_session() -> Session:
    """Get a database session.

    Returns:
        SQLAlchemy session

    Note:
        This is a convenience function. Prefer using db.get_session()
        context manager for automatic cleanup.
    """
    return db.get_session_direct()



