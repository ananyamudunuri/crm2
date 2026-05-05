"""
Database configuration with SQLAlchemy connection pooling
"""

from sqlalchemy import create_engine, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool
from contextlib import contextmanager
import logging
import os
from typing import Generator

logger = logging.getLogger(__name__)

class DatabaseManager:
    """Manages database connections using SQLAlchemy's built-in connection pooling"""
    
    def __init__(self):
        self.engine = None
        self.SessionLocal = None
        self.Base = declarative_base()
        self._initialized = False
    
    def initialize(self, database_url: str, pool_size: int = 5, max_overflow: int = 10):
        """Initialize database connection pool"""
        try:
            self.engine = create_engine(
                database_url,
                poolclass=QueuePool,
                pool_size=pool_size,
                max_overflow=max_overflow,
                pool_timeout=30,
                pool_recycle=3600,
                pool_pre_ping=True,
                echo_pool=os.getenv('SQL_ECHO_POOL', 'False').lower() == 'true'
            )
            
            self.SessionLocal = sessionmaker(
                autocommit=False,
                autoflush=False,
                bind=self.engine
            )
            
            self._initialized = True
            
            logger.info(f"Database connection pool initialized:")
            logger.info(f"  - Pool size: {pool_size}")
            logger.info(f"  - Max overflow: {max_overflow}")
            
            # Test connection
            with self.engine.connect() as conn:
                result = conn.execute(text("SELECT version()")).scalar()
                logger.info(f"Connected to PostgreSQL: {result.split(',')[0]}")
                
        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")
            raise
    
    @contextmanager
    def get_session(self) -> Generator[Session, None, None]:
        """Context manager for database session"""
        if not self._initialized:
            raise RuntimeError("Database not initialized. Call initialize() first.")
        
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            logger.error(f"Database error: {e}")
            raise
        finally:
            session.close()
    
    def get_session_direct(self) -> Session:
        """Get a session directly (caller must close it)"""
        if not self._initialized:
            raise RuntimeError("Database not initialized. Call initialize() first.")
        return self.SessionLocal()
    
    def create_tables(self):
        """Create all tables defined in models"""
        if not self._initialized:
            raise RuntimeError("Database not initialized. Call initialize() first.")
        
        logger.info("Creating database tables...")
        self.Base.metadata.create_all(bind=self.engine)
        logger.info("Database tables created successfully")
    
    def drop_tables(self):
        """Drop all tables (use with caution)"""
        if not self._initialized:
            raise RuntimeError("Database not initialized. Call initialize() first.")
        
        logger.warning("Dropping all database tables...")
        self.Base.metadata.drop_all(bind=self.engine)
        logger.info("Database tables dropped")
    
    def get_pool_status(self) -> dict:
        """Get current connection pool status"""
        if not self._initialized or not self.engine:
            return {"status": "not_initialized"}
        
        pool = self.engine.pool
        # Use correct QueuePool attributes
        pool_size = pool.size()
        overflow = pool.overflow()
        checked_in = pool.checkedin()
        checked_out = pool.checkedout()
        
        return {
            "status": "active",
            "pool_size": pool_size,
            "checked_in_connections": checked_in,
            "overflow_connections": overflow,
            "total_connections": pool_size + overflow,
            "checked_out_connections": checked_out
        }
    
    def dispose_pool(self):
        """Dispose of connection pool"""
        if self.engine:
            logger.info("Disposing database connection pool...")
            self.engine.dispose()
            logger.info("Connection pool disposed")

# Create global database manager instance
db_manager = DatabaseManager()

def init_db():
    """Initialize database with default settings"""
    from app.config import settings
    db_manager.initialize(
        database_url=settings.DATABASE_URL,
        pool_size=settings.DATABASE_POOL_SIZE,
        max_overflow=settings.DATABASE_MAX_OVERFLOW
    )
    db_manager.create_tables()

def get_db():
    """Dependency for FastAPI endpoints"""
    with db_manager.get_session() as session:
        yield session

Base = db_manager.Base
