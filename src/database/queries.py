"""
SQL query builder and executor utilities
"""

import pandas as pd
from typing import Dict, Any, Optional, List, Union
from sqlalchemy import text, select, insert, update, delete, func, and_, or_
from sqlalchemy.sql import Select, Insert, Update, Delete
from loguru import logger
from datetime import datetime, date
import json

from .connection import DatabaseManager


class QueryBuilder:
    """SQL query builder with fluent interface"""
    
    def __init__(self, table_name: str):
        self.table_name = table_name
        self._select_columns = []
        self._where_conditions = []
        self._join_conditions = []
        self._group_by_columns = []
        self._having_conditions = []
        self._order_by_columns = []
        self._limit_value = None
        self._offset_value = None
    
    def select(self, *columns: str) -> 'QueryBuilder':
        """Add columns to SELECT clause"""
        self._select_columns.extend(columns)
        return self
    
    def where(self, condition: str, *args) -> 'QueryBuilder':
        """Add WHERE condition"""
        if args:
            condition = condition.format(*args)
        self._where_conditions.append(condition)
        return self
    
    def where_in(self, column: str, values: List[Any]) -> 'QueryBuilder':
        """Add WHERE IN condition"""
        placeholders = ','.join([f"'{v}'" if isinstance(v, str) else str(v) for v in values])
        self._where_conditions.append(f"{column} IN ({placeholders})")
        return self
    
    def where_between(self, column: str, start: Any, end: Any) -> 'QueryBuilder':
        """Add WHERE BETWEEN condition"""
        start_val = f"'{start}'" if isinstance(start, str) else str(start)
        end_val = f"'{end}'" if isinstance(end, str) else str(end)
        self._where_conditions.append(f"{column} BETWEEN {start_val} AND {end_val}")
        return self
    
    def join(self, table: str, condition: str) -> 'QueryBuilder':
        """Add JOIN condition"""
        self._join_conditions.append(f"JOIN {table} ON {condition}")
        return self
    
    def left_join(self, table: str, condition: str) -> 'QueryBuilder':
        """Add LEFT JOIN condition"""
        self._join_conditions.append(f"LEFT JOIN {table} ON {condition}")
        return self
    
    def group_by(self, *columns: str) -> 'QueryBuilder':
        """Add GROUP BY columns"""
        self._group_by_columns.extend(columns)
        return self
    
    def having(self, condition: str) -> 'QueryBuilder':
        """Add HAVING condition"""
        self._having_conditions.append(condition)
        return self
    
    def order_by(self, column: str, direction: str = 'ASC') -> 'QueryBuilder':
        """Add ORDER BY clause"""
        self._order_by_columns.append(f"{column} {direction.upper()}")
        return self
    
    def limit(self, count: int) -> 'QueryBuilder':
        """Add LIMIT clause"""
        self._limit_value = count
        return self
    
    def offset(self, count: int) -> 'QueryBuilder':
        """Add OFFSET clause"""
        self._offset_value = count
        return self
    
    def build(self) -> str:
        """Build the final SQL query"""
        # SELECT clause
        if self._select_columns:
            select_clause = f"SELECT {', '.join(self._select_columns)}"
        else:
            select_clause = "SELECT *"
        
        # FROM clause
        from_clause = f"FROM {self.table_name}"
        
        # JOIN clauses
        join_clause = " ".join(self._join_conditions) if self._join_conditions else ""
        
        # WHERE clause
        where_clause = ""
        if self._where_conditions:
            where_clause = f"WHERE {' AND '.join(self._where_conditions)}"
        
        # GROUP BY clause
        group_by_clause = ""
        if self._group_by_columns:
            group_by_clause = f"GROUP BY {', '.join(self._group_by_columns)}"
        
        # HAVING clause
        having_clause = ""
        if self._having_conditions:
            having_clause = f"HAVING {' AND '.join(self._having_conditions)}"
        
        # ORDER BY clause
        order_by_clause = ""
        if self._order_by_columns:
            order_by_clause = f"ORDER BY {', '.join(self._order_by_columns)}"
        
        # LIMIT clause
        limit_clause = ""
        if self._limit_value is not None:
            limit_clause = f"LIMIT {self._limit_value}"
        
        # OFFSET clause
        offset_clause = ""
        if self._offset_value is not None:
            offset_clause = f"OFFSET {self._offset_value}"
        
        # Combine all clauses
        query_parts = [
            select_clause,
            from_clause,
            join_clause,
            where_clause,
            group_by_clause,
            having_clause,
            order_by_clause,
            limit_clause,
            offset_clause
        ]
        
        return " ".join(filter(None, query_parts))


class SQLExecutor:
    """SQL query executor with common operations"""
    
    def __init__(self, db_manager: Optional[DatabaseManager] = None):
        self.db_manager = db_manager or DatabaseManager()
    
    def select(self, table_name: str, columns: Optional[List[str]] = None,
               where_conditions: Optional[Dict[str, Any]] = None,
               order_by: Optional[str] = None, limit: Optional[int] = None,
               connection_name: str = 'default') -> pd.DataFrame:
        """Execute SELECT query"""
        query_builder = QueryBuilder(table_name)
        
        if columns:
            query_builder.select(*columns)
        
        if where_conditions:
            for column, value in where_conditions.items():
                if isinstance(value, list):
                    query_builder.where_in(column, value)
                elif isinstance(value, tuple) and len(value) == 2:
                    query_builder.where_between(column, value[0], value[1])
                else:
                    if isinstance(value, str):
                        query_builder.where(f"{column} = '{value}'")
                    else:
                        query_builder.where(f"{column} = {value}")
        
        if order_by:
            direction = 'DESC' if order_by.startswith('-') else 'ASC'
            column = order_by.lstrip('-')
            query_builder.order_by(column, direction)
        
        if limit:
            query_builder.limit(limit)
        
        query = query_builder.build()
        logger.info(f"Executing SELECT query: {query}")
        
        return self.db_manager.execute_query(query, connection_name)
    
    def insert(self, table_name: str, data: Union[Dict[str, Any], List[Dict[str, Any]]],
               connection_name: str = 'default') -> int:
        """Execute INSERT query"""
        if isinstance(data, dict):
            data = [data]
        
        if not data:
            return 0
        
        # Build INSERT query
        columns = list(data[0].keys())
        placeholders = ', '.join([f":{col}" for col in columns])
        query = f"INSERT INTO {table_name} ({', '.join(columns)}) VALUES ({placeholders})"
        
        logger.info(f"Executing INSERT query for {len(data)} records")
        
        with self.db_manager.get_connection(connection_name) as conn:
            result = conn.execute(text(query), data)
            conn.commit()
            return result.rowcount
    
    def update(self, table_name: str, data: Dict[str, Any],
               where_conditions: Dict[str, Any],
               connection_name: str = 'default') -> int:
        """Execute UPDATE query"""
        # Build SET clause
        set_clause = ', '.join([f"{col} = :{col}" for col in data.keys()])
        
        # Build WHERE clause
        where_clause = ' AND '.join([f"{col} = :where_{col}" for col in where_conditions.keys()])
        
        query = f"UPDATE {table_name} SET {set_clause} WHERE {where_clause}"
        
        # Combine data and where conditions
        params = data.copy()
        for col, val in where_conditions.items():
            params[f"where_{col}"] = val
        
        logger.info(f"Executing UPDATE query: {query}")
        
        with self.db_manager.get_connection(connection_name) as conn:
            result = conn.execute(text(query), params)
            conn.commit()
            return result.rowcount
    
    def delete(self, table_name: str, where_conditions: Dict[str, Any],
               connection_name: str = 'default') -> int:
        """Execute DELETE query"""
        # Build WHERE clause
        where_clause = ' AND '.join([f"{col} = :{col}" for col in where_conditions.keys()])
        
        query = f"DELETE FROM {table_name} WHERE {where_clause}"
        
        logger.info(f"Executing DELETE query: {query}")
        
        with self.db_manager.get_connection(connection_name) as conn:
            result = conn.execute(text(query), where_conditions)
            conn.commit()
            return result.rowcount
    
    def execute_raw(self, query: str, params: Optional[Dict[str, Any]] = None,
                   connection_name: str = 'default') -> pd.DataFrame:
        """Execute raw SQL query"""
        logger.info(f"Executing raw query: {query}")
        return self.db_manager.execute_query(query, connection_name, params)
    
    def get_count(self, table_name: str, where_conditions: Optional[Dict[str, Any]] = None,
                  connection_name: str = 'default') -> int:
        """Get count of records in table"""
        query_builder = QueryBuilder(table_name)
        query_builder.select("COUNT(*) as count")
        
        if where_conditions:
            for column, value in where_conditions.items():
                if isinstance(value, str):
                    query_builder.where(f"{column} = '{value}'")
                else:
                    query_builder.where(f"{column} = {value}")
        
        query = query_builder.build()
        result = self.db_manager.execute_query(query, connection_name)
        return result['count'].iloc[0]
    
    def get_distinct_values(self, table_name: str, column: str,
                           connection_name: str = 'default') -> List[Any]:
        """Get distinct values from a column"""
        query = f"SELECT DISTINCT {column} FROM {table_name} ORDER BY {column}"
        result = self.db_manager.execute_query(query, connection_name)
        return result[column].tolist()
    
    def get_table_stats(self, table_name: str, connection_name: str = 'default') -> Dict[str, Any]:
        """Get basic statistics for a table"""
        stats = {}
        
        # Get row count
        stats['row_count'] = self.get_count(table_name, connection_name=connection_name)
        
        # Get column info
        column_info = self.db_manager.get_table_info(table_name, connection_name)
        stats['column_count'] = len(column_info)
        stats['columns'] = column_info['column_name'].tolist()
        
        # Get data types
        stats['data_types'] = dict(zip(column_info['column_name'], column_info['data_type']))
        
        return stats
