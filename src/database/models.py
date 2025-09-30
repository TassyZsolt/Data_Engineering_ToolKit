"""
Database models and schema definitions
"""

from sqlalchemy import Column, Integer, String, DateTime, Float, Boolean, Text, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
from sqlalchemy import create_engine
from datetime import datetime
from typing import Optional, List

from .connection import DatabaseManager

Base = declarative_base()


class BaseModel:
    """Base model with common functionality"""
    
    def to_dict(self) -> dict:
        """Convert model instance to dictionary"""
        return {
            column.name: getattr(self, column.name)
            for column in self.__table__.columns
        }
    
    @classmethod
    def from_dict(cls, data: dict):
        """Create model instance from dictionary"""
        return cls(**data)
    
    def __repr__(self):
        return f"<{self.__class__.__name__}({self.to_dict()})>"


class DataSource(Base, BaseModel):
    """Model for data sources"""
    __tablename__ = 'data_sources'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, unique=True)
    source_type = Column(String(50), nullable=False)  # file, database, api
    connection_string = Column(Text)
    config = Column(Text)  # JSON configuration
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    pipelines = relationship("Pipeline", back_populates="data_source")


class Pipeline(Base, BaseModel):
    """Model for ETL pipelines"""
    __tablename__ = 'pipelines'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, unique=True)
    description = Column(Text)
    data_source_id = Column(Integer, ForeignKey('data_sources.id'))
    config = Column(Text)  # JSON pipeline configuration
    status = Column(String(20), default='inactive')  # active, inactive, running, failed
    last_run = Column(DateTime)
    next_run = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    data_source = relationship("DataSource", back_populates="pipelines")
    runs = relationship("PipelineRun", back_populates="pipeline")


class PipelineRun(Base, BaseModel):
    """Model for pipeline execution runs"""
    __tablename__ = 'pipeline_runs'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    pipeline_id = Column(Integer, ForeignKey('pipelines.id'))
    status = Column(String(20), nullable=False)  # running, completed, failed
    start_time = Column(DateTime, default=datetime.utcnow)
    end_time = Column(DateTime)
    duration_seconds = Column(Float)
    records_processed = Column(Integer, default=0)
    error_message = Column(Text)
    config_snapshot = Column(Text)  # JSON snapshot of pipeline config
    
    # Relationships
    pipeline = relationship("Pipeline", back_populates="runs")
    steps = relationship("PipelineStep", back_populates="run")


class PipelineStep(Base, BaseModel):
    """Model for individual pipeline steps"""
    __tablename__ = 'pipeline_steps'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    run_id = Column(Integer, ForeignKey('pipeline_runs.id'))
    step_name = Column(String(100), nullable=False)
    step_type = Column(String(50), nullable=False)  # extract, transform, load
    status = Column(String(20), nullable=False)  # pending, running, completed, failed
    start_time = Column(DateTime)
    end_time = Column(DateTime)
    duration_seconds = Column(Float)
    records_processed = Column(Integer, default=0)
    error_message = Column(Text)
    config = Column(Text)  # JSON step configuration
    
    # Relationships
    run = relationship("PipelineRun", back_populates="steps")


class DataQualityCheck(Base, BaseModel):
    """Model for data quality checks"""
    __tablename__ = 'data_quality_checks'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, unique=True)
    table_name = Column(String(100), nullable=False)
    check_type = Column(String(50), nullable=False)  # null_check, duplicate_check, range_check, etc.
    check_config = Column(Text)  # JSON configuration for the check
    threshold = Column(Float)  # Threshold for pass/fail
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    results = relationship("DataQualityResult", back_populates="check")


class DataQualityResult(Base, BaseModel):
    """Model for data quality check results"""
    __tablename__ = 'data_quality_results'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    check_id = Column(Integer, ForeignKey('data_quality_checks.id'))
    run_date = Column(DateTime, default=datetime.utcnow)
    status = Column(String(20), nullable=False)  # passed, failed, warning
    actual_value = Column(Float)
    expected_value = Column(Float)
    details = Column(Text)  # JSON with additional details
    records_checked = Column(Integer)
    
    # Relationships
    check = relationship("DataQualityCheck", back_populates="results")


class DataCatalog(Base, BaseModel):
    """Model for data catalog/metadata"""
    __tablename__ = 'data_catalog'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    table_name = Column(String(100), nullable=False, unique=True)
    schema_name = Column(String(100), default='public')
    description = Column(Text)
    owner = Column(String(100))
    tags = Column(Text)  # JSON array of tags
    column_metadata = Column(Text)  # JSON with column descriptions
    data_lineage = Column(Text)  # JSON with data lineage information
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_refresh = Column(DateTime)


def create_tables(connection_name: str = 'default'):
    """Create all tables in the database"""
    db_manager = DatabaseManager()
    engine = db_manager.get_engine(connection_name)
    
    # Create all tables
    Base.metadata.create_all(engine)
    print(f"Created all tables in {connection_name} database")


def get_session(connection_name: str = 'default'):
    """Get database session for ORM operations"""
    db_manager = DatabaseManager()
    engine = db_manager.get_engine(connection_name)
    Session = sessionmaker(bind=engine)
    return Session()


# Example usage functions
def create_sample_data():
    """Create sample data for demonstration"""
    session = get_session()
    
    try:
        # Create sample data source
        data_source = DataSource(
            name="sample_csv_source",
            source_type="file",
            connection_string="/path/to/sample.csv",
            config='{"delimiter": ",", "encoding": "utf-8"}'
        )
        session.add(data_source)
        
        # Create sample pipeline
        pipeline = Pipeline(
            name="sample_etl_pipeline",
            description="Sample ETL pipeline for demonstration",
            data_source_id=1,
            config='{"steps": [{"type": "extract"}, {"type": "transform"}, {"type": "load"}]}',
            status="active"
        )
        session.add(pipeline)
        
        # Create sample data quality check
        quality_check = DataQualityCheck(
            name="null_check_sample_table",
            table_name="sample_table",
            check_type="null_check",
            check_config='{"column": "id", "threshold": 0.0}',
            threshold=0.0
        )
        session.add(quality_check)
        
        session.commit()
        print("Sample data created successfully")
        
    except Exception as e:
        session.rollback()
        print(f"Error creating sample data: {e}")
    finally:
        session.close()
