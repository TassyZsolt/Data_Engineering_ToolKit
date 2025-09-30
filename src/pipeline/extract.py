"""
Data extraction module for various data sources
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, List, Union
from pathlib import Path
from sqlalchemy import create_engine, text
from loguru import logger
import requests
import json
from abc import ABC, abstractmethod

from ..config import settings
from ..database.connection import DatabaseManager


class BaseExtractor(ABC):
    """Abstract base class for data extractors"""
    
    @abstractmethod
    def extract(self, **kwargs) -> pd.DataFrame:
        """Extract data and return as DataFrame"""
        pass


class FileExtractor(BaseExtractor):
    """Extract data from various file formats"""
    
    def __init__(self):
        self.supported_formats = {
            'csv': self._extract_csv,
            'excel': self._extract_excel,
            'json': self._extract_json,
            'parquet': self._extract_parquet,
            'pickle': self._extract_pickle
        }
    
    def extract(self, file_path: Union[str, Path], **kwargs) -> pd.DataFrame:
        """Extract data from file based on extension"""
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        file_extension = file_path.suffix.lower().lstrip('.')
        
        if file_extension not in self.supported_formats:
            raise ValueError(f"Unsupported file format: {file_extension}")
        
        logger.info(f"Extracting data from {file_path}")
        return self.supported_formats[file_extension](file_path, **kwargs)
    
    def _extract_csv(self, file_path: Path, **kwargs) -> pd.DataFrame:
        """Extract data from CSV file"""
        default_kwargs = {
            'encoding': 'utf-8',
            'low_memory': False
        }
        default_kwargs.update(kwargs)
        return pd.read_csv(file_path, **default_kwargs)
    
    def _extract_excel(self, file_path: Path, **kwargs) -> pd.DataFrame:
        """Extract data from Excel file"""
        default_kwargs = {
            'sheet_name': 0,
            'engine': 'openpyxl'
        }
        default_kwargs.update(kwargs)
        return pd.read_excel(file_path, **default_kwargs)
    
    def _extract_json(self, file_path: Path, **kwargs) -> pd.DataFrame:
        """Extract data from JSON file"""
        default_kwargs = {
            'orient': 'records'
        }
        default_kwargs.update(kwargs)
        return pd.read_json(file_path, **default_kwargs)
    
    def _extract_parquet(self, file_path: Path, **kwargs) -> pd.DataFrame:
        """Extract data from Parquet file"""
        return pd.read_parquet(file_path, **kwargs)
    
    def _extract_pickle(self, file_path: Path, **kwargs) -> pd.DataFrame:
        """Extract data from Pickle file"""
        return pd.read_pickle(file_path, **kwargs)


class DatabaseExtractor(BaseExtractor):
    """Extract data from databases"""
    
    def __init__(self, db_manager: Optional[DatabaseManager] = None):
        self.db_manager = db_manager or DatabaseManager()
    
    def extract(self, query: str, connection_name: str = 'default', **kwargs) -> pd.DataFrame:
        """Extract data using SQL query"""
        logger.info(f"Executing query on {connection_name} database")
        
        with self.db_manager.get_connection(connection_name) as conn:
            return pd.read_sql(query, conn, **kwargs)
    
    def extract_table(self, table_name: str, connection_name: str = 'default', 
                     limit: Optional[int] = None, **kwargs) -> pd.DataFrame:
        """Extract entire table or with limit"""
        query = f"SELECT * FROM {table_name}"
        if limit:
            query += f" LIMIT {limit}"
        
        return self.extract(query, connection_name, **kwargs)
    
    def extract_chunked(self, query: str, connection_name: str = 'default', 
                       chunk_size: int = 10000, **kwargs) -> List[pd.DataFrame]:
        """Extract data in chunks for large datasets"""
        logger.info(f"Extracting data in chunks of {chunk_size}")
        
        chunks = []
        with self.db_manager.get_connection(connection_name) as conn:
            for chunk in pd.read_sql(query, conn, chunksize=chunk_size, **kwargs):
                chunks.append(chunk)
        
        return chunks


class APIExtractor(BaseExtractor):
    """Extract data from REST APIs"""
    
    def __init__(self, base_url: Optional[str] = None, headers: Optional[Dict] = None):
        self.base_url = base_url
        self.headers = headers or {'Content-Type': 'application/json'}
    
    def extract(self, endpoint: str, method: str = 'GET', 
                params: Optional[Dict] = None, data: Optional[Dict] = None,
                **kwargs) -> pd.DataFrame:
        """Extract data from API endpoint"""
        url = f"{self.base_url}/{endpoint}" if self.base_url else endpoint
        
        logger.info(f"Making {method} request to {url}")
        
        response = requests.request(
            method=method,
            url=url,
            headers=self.headers,
            params=params,
            json=data,
            **kwargs
        )
        
        response.raise_for_status()
        
        # Try to parse as JSON and convert to DataFrame
        try:
            json_data = response.json()
            if isinstance(json_data, list):
                return pd.DataFrame(json_data)
            elif isinstance(json_data, dict):
                return pd.DataFrame([json_data])
            else:
                raise ValueError("API response is not in expected format")
        except json.JSONDecodeError:
            raise ValueError("API response is not valid JSON")


class DataExtractor:
    """Main data extractor class that combines all extraction methods"""
    
    def __init__(self):
        self.file_extractor = FileExtractor()
        self.db_extractor = DatabaseExtractor()
        self.api_extractor = APIExtractor()
    
    def from_file(self, file_path: Union[str, Path], **kwargs) -> pd.DataFrame:
        """Extract data from file"""
        return self.file_extractor.extract(file_path, **kwargs)
    
    def from_database(self, query: str, connection_name: str = 'default', **kwargs) -> pd.DataFrame:
        """Extract data from database"""
        return self.db_extractor.extract(query, connection_name, **kwargs)
    
    def from_api(self, endpoint: str, **kwargs) -> pd.DataFrame:
        """Extract data from API"""
        return self.api_extractor.extract(endpoint, **kwargs)
    
    def from_multiple_sources(self, sources: List[Dict[str, Any]]) -> List[pd.DataFrame]:
        """Extract data from multiple sources"""
        dataframes = []
        
        for source in sources:
            source_type = source.get('type')
            
            if source_type == 'file':
                df = self.from_file(source['path'], **source.get('kwargs', {}))
            elif source_type == 'database':
                df = self.from_database(source['query'], source.get('connection', 'default'), **source.get('kwargs', {}))
            elif source_type == 'api':
                df = self.from_api(source['endpoint'], **source.get('kwargs', {}))
            else:
                raise ValueError(f"Unsupported source type: {source_type}")
            
            dataframes.append(df)
            logger.info(f"Extracted {len(df)} rows from {source_type} source")
        
        return dataframes
