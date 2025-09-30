"""
Data loading module for saving processed data to various destinations
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, List, Union
from pathlib import Path
from sqlalchemy import create_engine, text
from loguru import logger
import json
from abc import ABC, abstractmethod

from ..config import settings
from ..database.connection import DatabaseManager


class BaseLoader(ABC):
    """Abstract base class for data loaders"""
    
    @abstractmethod
    def load(self, df: pd.DataFrame, **kwargs) -> bool:
        """Load DataFrame to destination"""
        pass


class FileLoader(BaseLoader):
    """Load data to various file formats"""
    
    def __init__(self):
        self.supported_formats = {
            'csv': self._load_csv,
            'excel': self._load_excel,
            'json': self._load_json,
            'parquet': self._load_parquet,
            'pickle': self._load_pickle
        }
    
    def load(self, df: pd.DataFrame, file_path: Union[str, Path], 
             format: Optional[str] = None, **kwargs) -> bool:
        """Load DataFrame to file"""
        file_path = Path(file_path)
        
        # Determine format from file extension if not specified
        if format is None:
            format = file_path.suffix.lower().lstrip('.')
        
        if format not in self.supported_formats:
            raise ValueError(f"Unsupported file format: {format}")
        
        # Create directory if it doesn't exist
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Loading {len(df)} rows to {file_path}")
        
        try:
            self.supported_formats[format](df, file_path, **kwargs)
            logger.info(f"Successfully loaded data to {file_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to load data to {file_path}: {str(e)}")
            return False
    
    def _load_csv(self, df: pd.DataFrame, file_path: Path, **kwargs):
        """Load DataFrame to CSV file"""
        default_kwargs = {
            'index': False,
            'encoding': 'utf-8'
        }
        default_kwargs.update(kwargs)
        df.to_csv(file_path, **default_kwargs)
    
    def _load_excel(self, df: pd.DataFrame, file_path: Path, **kwargs):
        """Load DataFrame to Excel file"""
        default_kwargs = {
            'index': False,
            'sheet_name': 'Sheet1',
            'engine': 'openpyxl'
        }
        default_kwargs.update(kwargs)
        df.to_excel(file_path, **default_kwargs)
    
    def _load_json(self, df: pd.DataFrame, file_path: Path, **kwargs):
        """Load DataFrame to JSON file"""
        default_kwargs = {
            'orient': 'records',
            'indent': 2
        }
        default_kwargs.update(kwargs)
        df.to_json(file_path, **default_kwargs)
    
    def _load_parquet(self, df: pd.DataFrame, file_path: Path, **kwargs):
        """Load DataFrame to Parquet file"""
        df.to_parquet(file_path, **kwargs)
    
    def _load_pickle(self, df: pd.DataFrame, file_path: Path, **kwargs):
        """Load DataFrame to Pickle file"""
        df.to_pickle(file_path, **kwargs)


class DatabaseLoader(BaseLoader):
    """Load data to databases"""
    
    def __init__(self, db_manager: Optional[DatabaseManager] = None):
        self.db_manager = db_manager or DatabaseManager()
    
    def load(self, df: pd.DataFrame, table_name: str, 
             connection_name: str = 'default', 
             if_exists: str = 'replace', **kwargs) -> bool:
        """Load DataFrame to database table"""
        logger.info(f"Loading {len(df)} rows to table '{table_name}' in {connection_name}")
        
        try:
            with self.db_manager.get_connection(connection_name) as conn:
                df.to_sql(
                    name=table_name,
                    con=conn,
                    if_exists=if_exists,
                    index=False,
                    **kwargs
                )
            
            logger.info(f"Successfully loaded data to table '{table_name}'")
            return True
        except Exception as e:
            logger.error(f"Failed to load data to table '{table_name}': {str(e)}")
            return False
    
    def load_chunked(self, df: pd.DataFrame, table_name: str,
                     connection_name: str = 'default',
                     chunk_size: int = 10000, **kwargs) -> bool:
        """Load large DataFrame in chunks"""
        logger.info(f"Loading {len(df)} rows in chunks of {chunk_size}")
        
        try:
            with self.db_manager.get_connection(connection_name) as conn:
                for i in range(0, len(df), chunk_size):
                    chunk = df.iloc[i:i + chunk_size]
                    if_exists = 'replace' if i == 0 else 'append'
                    
                    chunk.to_sql(
                        name=table_name,
                        con=conn,
                        if_exists=if_exists,
                        index=False,
                        **kwargs
                    )
                    
                    logger.info(f"Loaded chunk {i//chunk_size + 1}: rows {i+1}-{min(i+chunk_size, len(df))}")
            
            logger.info("Successfully loaded all chunks")
            return True
        except Exception as e:
            logger.error(f"Failed to load data in chunks: {str(e)}")
            return False


class APILoader(BaseLoader):
    """Load data to REST APIs"""
    
    def __init__(self, base_url: Optional[str] = None, headers: Optional[Dict] = None):
        self.base_url = base_url
        self.headers = headers or {'Content-Type': 'application/json'}
    
    def load(self, df: pd.DataFrame, endpoint: str, 
             method: str = 'POST', batch_size: int = 1000, **kwargs) -> bool:
        """Load DataFrame to API endpoint"""
        logger.info(f"Loading {len(df)} rows to API endpoint: {endpoint}")
        
        url = f"{self.base_url}/{endpoint}" if self.base_url else endpoint
        
        try:
            # Convert DataFrame to records
            records = df.to_dict('records')
            
            # Send data in batches
            for i in range(0, len(records), batch_size):
                batch = records[i:i + batch_size]
                
                response = requests.post(
                    url,
                    headers=self.headers,
                    json=batch,
                    **kwargs
                )
                
                response.raise_for_status()
                logger.info(f"Sent batch {i//batch_size + 1}: {len(batch)} records")
            
            logger.info("Successfully loaded all data to API")
            return True
        except Exception as e:
            logger.error(f"Failed to load data to API: {str(e)}")
            return False


class DataLoader:
    """Main data loader class that combines all loading methods"""
    
    def __init__(self):
        self.file_loader = FileLoader()
        self.db_loader = DatabaseLoader()
        self.api_loader = APILoader()
    
    def to_file(self, df: pd.DataFrame, file_path: Union[str, Path], **kwargs) -> bool:
        """Load DataFrame to file"""
        return self.file_loader.load(df, file_path, **kwargs)
    
    def to_database(self, df: pd.DataFrame, table_name: str, 
                    connection_name: str = 'default', **kwargs) -> bool:
        """Load DataFrame to database"""
        return self.db_loader.load(df, table_name, connection_name, **kwargs)
    
    def to_api(self, df: pd.DataFrame, endpoint: str, **kwargs) -> bool:
        """Load DataFrame to API"""
        return self.api_loader.load(df, endpoint, **kwargs)
    
    def to_multiple_destinations(self, df: pd.DataFrame, 
                                destinations: List[Dict[str, Any]]) -> Dict[str, bool]:
        """Load DataFrame to multiple destinations"""
        results = {}
        
        for dest in destinations:
            dest_type = dest.get('type')
            dest_name = dest.get('name', f"{dest_type}_destination")
            
            try:
                if dest_type == 'file':
                    success = self.to_file(df, dest['path'], **dest.get('kwargs', {}))
                elif dest_type == 'database':
                    success = self.to_database(
                        df, 
                        dest['table'], 
                        dest.get('connection', 'default'),
                        **dest.get('kwargs', {})
                    )
                elif dest_type == 'api':
                    success = self.to_api(df, dest['endpoint'], **dest.get('kwargs', {}))
                else:
                    logger.error(f"Unsupported destination type: {dest_type}")
                    success = False
                
                results[dest_name] = success
                logger.info(f"Destination {dest_name}: {'✓' if success else '✗'}")
                
            except Exception as e:
                logger.error(f"Failed to load to {dest_name}: {str(e)}")
                results[dest_name] = False
        
        return results
    
    def backup_data(self, df: pd.DataFrame, backup_path: Union[str, Path], 
                    format: str = 'parquet') -> bool:
        """Create backup of data with timestamp"""
        timestamp = pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')
        backup_file = Path(backup_path).with_suffix(f'.{format}')
        backup_file = backup_file.parent / f"{backup_file.stem}_{timestamp}{backup_file.suffix}"
        
        logger.info(f"Creating backup: {backup_file}")
        return self.to_file(df, backup_file, format=format)
