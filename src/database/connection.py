"""
Database connection management and utilities
"""

import pandas as pd
from typing import Dict, Any, Optional, List, ContextManager
from contextlib import contextmanager
from sqlalchemy import create_engine, text, MetaData, Table, Column, Integer, String, DateTime, Float
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.pool import QueuePool
from loguru import logger
import threading
from datetime import datetime

from ..config import settings

Base = declarative_base()


class ConnectionPool:
    """Database connection pool manager"""
    
    def __init__(self, database_url: str, pool_size: int = 5, max_overflow: int = 10):
        self.database_url = database_url
        self.pool_size = pool_size
        self.max_overflow = max_overflow
        self._engines: Dict[str, Any] = {}
        self._sessions: Dict[str, Any] = {}
        self._lock = threading.Lock()
    
    def get_engine(self, connection_name: str = 'default') -> Any:
        """Get or create database engine"""
        with self._lock:
            if connection_name not in self._engines:
                logger.info(f"Creating engine for connection: {connection_name}")
                self._engines[connection_name] = create_engine(
                    self.database_url,
                    poolclass=QueuePool,
                    pool_size=self.pool_size,
                    max_overflow=self.max_overflow,
                    pool_pre_ping=True,
                    pool_recycle=3600,  # Recycle connections every hour
                    echo=False
                )
            return self._engines[connection_name]
    
    def get_session(self, connection_name: str = 'default') -> Any:
        """Get or create database session"""
        with self._lock:
            if connection_name not in self._sessions:
                engine = self.get_engine(connection_name)
                Session = sessionmaker(bind=engine)
                self._sessions[connection_name] = Session
            return self._sessions[connection_name]()
    
    @contextmanager
    def get_connection(self, connection_name: str = 'default') -> ContextManager[Any]:
        """Get database connection with context manager"""
        session = self.get_session(connection_name)
        try:
            yield session.connection()
        finally:
            session.close()
    
    def close_all(self):
        """Close all connections and engines"""
        with self._lock:
            for session_factory in self._sessions.values():
                session_factory.close_all()
            
            for engine in self._engines.values():
                engine.dispose()
            
            self._engines.clear()
            self._sessions.clear()


class DatabaseManager:
    """Main database manager class"""
    
    def __init__(self):
        self.pools: Dict[str, ConnectionPool] = {}
        self._initialize_connections()
    
    def _initialize_connections(self):
        """Initialize database connections based on configuration"""
        # PostgreSQL connection
        if settings.database.postgres_host:
            self.pools['postgres'] = ConnectionPool(
                settings.database.postgres_url,
                pool_size=5,
                max_overflow=10
            )
            logger.info("PostgreSQL connection pool initialized")
        
        # MySQL connection
        if settings.database.mysql_host:
            self.pools['mysql'] = ConnectionPool(
                settings.database.mysql_url,
                pool_size=5,
                max_overflow=10
            )
            logger.info("MySQL connection pool initialized")
        
        # SQLite connection
        self.pools['sqlite'] = ConnectionPool(
            settings.database.sqlite_url,
            pool_size=1,  # SQLite doesn't support multiple connections well
            max_overflow=0
        )
        logger.info("SQLite connection pool initialized")
        
        # Default connection (SQLite)
        self.pools['default'] = self.pools['sqlite']
    
    def get_connection(self, connection_name: str = 'default') -> ContextManager[Any]:
        """Get database connection"""
        if connection_name not in self.pools:
            raise ValueError(f"Connection '{connection_name}' not found")
        
        return self.pools[connection_name].get_connection(connection_name)
    
    def get_engine(self, connection_name: str = 'default') -> Any:
        """Get database engine"""
        if connection_name not in self.pools:
            raise ValueError(f"Connection '{connection_name}' not found")
        
        return self.pools[connection_name].get_engine(connection_name)
    
    def execute_query(self, query: str, connection_name: str = 'default', 
                     params: Optional[Dict] = None) -> pd.DataFrame:
        """Execute SQL query and return DataFrame"""
        logger.info(f"Executing query on {connection_name}")
        
        with self.get_connection(connection_name) as conn:
            return pd.read_sql(query, conn, params=params)
    
    def execute_non_query(self, query: str, connection_name: str = 'default',
                         params: Optional[Dict] = None) -> int:
        """Execute non-query SQL (INSERT, UPDATE, DELETE) and return affected rows"""
        logger.info(f"Executing non-query on {connection_name}")
        
        with self.get_connection(connection_name) as conn:
            result = conn.execute(text(query), params or {})
            conn.commit()
            return result.rowcount
    
    def test_connection(self, connection_name: str = 'default') -> bool:
        """Test database connection"""
        try:
            with self.get_connection(connection_name) as conn:
                conn.execute(text("SELECT 1"))
            logger.info(f"Connection test successful: {connection_name}")
            return True
        except Exception as e:
            logger.error(f"Connection test failed: {connection_name} - {str(e)}")
            return False
    
    def get_table_info(self, table_name: str, connection_name: str = 'default') -> pd.DataFrame:
        """Get table schema information"""
        query = """
        SELECT 
            column_name,
            data_type,
            is_nullable,
            column_default
        FROM information_schema.columns 
        WHERE table_name = :table_name
        ORDER BY ordinal_position
        """
        
        try:
            return self.execute_query(query, connection_name, {'table_name': table_name})
        except Exception as e:
            logger.error(f"Failed to get table info for {table_name}: {str(e)}")
            return pd.DataFrame()
    
    def list_tables(self, connection_name: str = 'default') -> List[str]:
        """List all tables in the database"""
        query = """
        SELECT table_name 
        FROM information_schema.tables 
        WHERE table_schema = 'public'
        """
        
        try:
            df = self.execute_query(query, connection_name)
            return df['table_name'].tolist()
        except Exception as e:
            logger.error(f"Failed to list tables: {str(e)}")
            return []
    
    def create_table_from_dataframe(self, df: pd.DataFrame, table_name: str,
                                   connection_name: str = 'default',
                                   if_exists: str = 'replace') -> bool:
        """Create table from DataFrame schema"""
        try:
            with self.get_connection(connection_name) as conn:
                df.head(0).to_sql(
                    name=table_name,
                    con=conn,
                    if_exists=if_exists,
                    index=False
                )
            logger.info(f"Created table {table_name} from DataFrame schema")
            return True
        except Exception as e:
            logger.error(f"Failed to create table {table_name}: {str(e)}")
            return False
    
    def close_all_connections(self):
        """Close all database connections"""
        for pool in self.pools.values():
            pool.close_all()
        logger.info("All database connections closed")


# Global database manager instance
db_manager = DatabaseManager()
