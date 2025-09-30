"""
Configuration management for the data engineering project
"""

import os
from pathlib import Path
from typing import Dict, Any, Optional
from pydantic import BaseSettings, Field
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class DatabaseConfig(BaseSettings):
    """Database configuration settings"""
    
    # PostgreSQL
    postgres_host: str = Field(default="localhost", env="POSTGRES_HOST")
    postgres_port: int = Field(default=5432, env="POSTGRES_PORT")
    postgres_db: str = Field(default="data_engineering", env="POSTGRES_DB")
    postgres_user: str = Field(default="postgres", env="POSTGRES_USER")
    postgres_password: str = Field(default="password", env="POSTGRES_PASSWORD")
    
    # MySQL
    mysql_host: str = Field(default="localhost", env="MYSQL_HOST")
    mysql_port: int = Field(default=3306, env="MYSQL_PORT")
    mysql_db: str = Field(default="data_engineering", env="MYSQL_DB")
    mysql_user: str = Field(default="root", env="MYSQL_USER")
    mysql_password: str = Field(default="password", env="MYSQL_PASSWORD")
    
    # SQLite
    sqlite_path: str = Field(default="data/warehouse.db", env="SQLITE_PATH")
    
    @property
    def postgres_url(self) -> str:
        return f"postgresql://{self.postgres_user}:{self.postgres_password}@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
    
    @property
    def mysql_url(self) -> str:
        return f"mysql+pymysql://{self.mysql_user}:{self.mysql_password}@{self.mysql_host}:{self.mysql_port}/{self.mysql_db}"
    
    @property
    def sqlite_url(self) -> str:
        return f"sqlite:///{self.sqlite_path}"

class DataConfig(BaseSettings):
    """Data processing configuration"""
    
    # File paths
    data_dir: Path = Field(default=Path("data"), env="DATA_DIR")
    raw_data_dir: Path = Field(default=Path("data/raw"), env="RAW_DATA_DIR")
    processed_data_dir: Path = Field(default=Path("data/processed"), env="PROCESSED_DATA_DIR")
    output_dir: Path = Field(default=Path("output"), env="OUTPUT_DIR")
    
    # Processing settings
    chunk_size: int = Field(default=10000, env="CHUNK_SIZE")
    max_workers: int = Field(default=4, env="MAX_WORKERS")
    
    # Data quality thresholds
    null_threshold: float = Field(default=0.1, env="NULL_THRESHOLD")
    duplicate_threshold: float = Field(default=0.05, env="DUPLICATE_THRESHOLD")

class LoggingConfig(BaseSettings):
    """Logging configuration"""
    
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    log_file: str = Field(default="logs/data_engineering.log", env="LOG_FILE")
    log_format: str = Field(default="{time:YYYY-MM-DD HH:mm:ss} | {level} | {name}:{function}:{line} | {message}", env="LOG_FORMAT")

class Settings:
    """Main settings class that combines all configurations"""
    
    def __init__(self):
        self.database = DatabaseConfig()
        self.data = DataConfig()
        self.logging = LoggingConfig()
        
        # Create directories if they don't exist
        self._create_directories()
    
    def _create_directories(self):
        """Create necessary directories"""
        directories = [
            self.data.data_dir,
            self.data.raw_data_dir,
            self.data.processed_data_dir,
            self.data.output_dir,
            Path(self.logging.log_file).parent
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)

# Global settings instance
settings = Settings()
