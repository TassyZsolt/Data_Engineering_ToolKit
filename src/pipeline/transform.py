"""
Data transformation module for cleaning and processing data
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, List, Callable, Union
from loguru import logger
from datetime import datetime, timedelta
import re
from abc import ABC, abstractmethod

from ..config import settings


class BaseTransformer(ABC):
    """Abstract base class for data transformers"""
    
    @abstractmethod
    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """Transform DataFrame and return result"""
        pass


class DataCleaner(BaseTransformer):
    """Clean and standardize data"""
    
    def __init__(self, 
                 handle_missing: str = 'drop',  # 'drop', 'fill', 'interpolate'
                 fill_value: Any = None,
                 remove_duplicates: bool = True,
                 standardize_columns: bool = True):
        self.handle_missing = handle_missing
        self.fill_value = fill_value
        self.remove_duplicates = remove_duplicates
        self.standardize_columns = standardize_columns
    
    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean the DataFrame"""
        logger.info(f"Cleaning data: {len(df)} rows, {len(df.columns)} columns")
        
        # Make a copy to avoid modifying original
        cleaned_df = df.copy()
        
        # Standardize column names
        if self.standardize_columns:
            cleaned_df = self._standardize_columns(cleaned_df)
        
        # Handle missing values
        cleaned_df = self._handle_missing_values(cleaned_df)
        
        # Remove duplicates
        if self.remove_duplicates:
            initial_rows = len(cleaned_df)
            cleaned_df = cleaned_df.drop_duplicates()
            removed_rows = initial_rows - len(cleaned_df)
            if removed_rows > 0:
                logger.info(f"Removed {removed_rows} duplicate rows")
        
        logger.info(f"Data cleaning completed: {len(cleaned_df)} rows remaining")
        return cleaned_df
    
    def _standardize_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Standardize column names"""
        # Convert to lowercase, replace spaces with underscores, remove special chars
        new_columns = []
        for col in df.columns:
            new_col = str(col).lower()
            new_col = re.sub(r'[^a-z0-9_]', '_', new_col)
            new_col = re.sub(r'_+', '_', new_col)  # Replace multiple underscores with single
            new_col = new_col.strip('_')  # Remove leading/trailing underscores
            new_columns.append(new_col)
        
        df.columns = new_columns
        return df
    
    def _handle_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """Handle missing values based on strategy"""
        if self.handle_missing == 'drop':
            df = df.dropna()
        elif self.handle_missing == 'fill':
            if self.fill_value is not None:
                df = df.fillna(self.fill_value)
            else:
                # Fill with appropriate defaults based on data type
                for col in df.columns:
                    if df[col].dtype in ['int64', 'float64']:
                        df[col] = df[col].fillna(df[col].median())
                    elif df[col].dtype == 'object':
                        df[col] = df[col].fillna(df[col].mode().iloc[0] if not df[col].mode().empty else 'Unknown')
        elif self.handle_missing == 'interpolate':
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            df[numeric_cols] = df[numeric_cols].interpolate()
        
        return df


class DataValidator(BaseTransformer):
    """Validate data quality and constraints"""
    
    def __init__(self, 
                 null_threshold: float = 0.1,
                 duplicate_threshold: float = 0.05,
                 custom_validators: Optional[Dict[str, Callable]] = None):
        self.null_threshold = null_threshold
        self.duplicate_threshold = duplicate_threshold
        self.custom_validators = custom_validators or {}
    
    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """Validate data quality"""
        logger.info("Validating data quality")
        
        validation_results = {
            'null_check': self._check_null_values(df),
            'duplicate_check': self._check_duplicates(df),
            'custom_checks': self._run_custom_validators(df)
        }
        
        # Log validation results
        for check_name, result in validation_results.items():
            if result['passed']:
                logger.info(f"✓ {check_name}: {result['message']}")
            else:
                logger.warning(f"✗ {check_name}: {result['message']}")
        
        return df
    
    def _check_null_values(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Check for excessive null values"""
        null_ratio = df.isnull().sum() / len(df)
        high_null_cols = null_ratio[null_ratio > self.null_threshold]
        
        if len(high_null_cols) > 0:
            return {
                'passed': False,
                'message': f"Columns with >{self.null_threshold*100}% nulls: {list(high_null_cols.index)}"
            }
        else:
            return {
                'passed': True,
                'message': f"All columns have <{self.null_threshold*100}% null values"
            }
    
    def _check_duplicates(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Check for excessive duplicates"""
        duplicate_ratio = df.duplicated().sum() / len(df)
        
        if duplicate_ratio > self.duplicate_threshold:
            return {
                'passed': False,
                'message': f"Duplicate ratio ({duplicate_ratio:.2%}) exceeds threshold ({self.duplicate_threshold:.2%})"
            }
        else:
            return {
                'passed': True,
                'message': f"Duplicate ratio ({duplicate_ratio:.2%}) is within acceptable range"
            }
    
    def _run_custom_validators(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Run custom validation functions"""
        results = {}
        for validator_name, validator_func in self.custom_validators.items():
            try:
                result = validator_func(df)
                results[validator_name] = {
                    'passed': result,
                    'message': f"Custom validation {'passed' if result else 'failed'}"
                }
            except Exception as e:
                results[validator_name] = {
                    'passed': False,
                    'message': f"Custom validation error: {str(e)}"
                }
        
        return results


class DataAggregator(BaseTransformer):
    """Aggregate and summarize data"""
    
    def __init__(self, 
                 groupby_columns: List[str],
                 aggregations: Dict[str, Union[str, List[str]]],
                 reset_index: bool = True):
        self.groupby_columns = groupby_columns
        self.aggregations = aggregations
        self.reset_index = reset_index
    
    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """Aggregate data by specified columns"""
        logger.info(f"Aggregating data by: {self.groupby_columns}")
        
        aggregated_df = df.groupby(self.groupby_columns).agg(self.aggregations)
        
        if self.reset_index:
            aggregated_df = aggregated_df.reset_index()
        
        # Flatten column names if multi-level
        if isinstance(aggregated_df.columns, pd.MultiIndex):
            aggregated_df.columns = ['_'.join(col).strip() for col in aggregated_df.columns.values]
        
        logger.info(f"Aggregation completed: {len(aggregated_df)} groups")
        return aggregated_df


class DataEnricher(BaseTransformer):
    """Enrich data with additional information"""
    
    def __init__(self, enrichment_rules: Dict[str, Callable]):
        self.enrichment_rules = enrichment_rules
    
    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """Apply enrichment rules to DataFrame"""
        logger.info(f"Enriching data with {len(self.enrichment_rules)} rules")
        
        enriched_df = df.copy()
        
        for column_name, enrichment_func in self.enrichment_rules.items():
            try:
                enriched_df[column_name] = enrichment_func(enriched_df)
                logger.info(f"Added enrichment column: {column_name}")
            except Exception as e:
                logger.error(f"Failed to enrich column {column_name}: {str(e)}")
        
        return enriched_df


class DataTransformer:
    """Main data transformer class that combines all transformation methods"""
    
    def __init__(self):
        self.cleaner = DataCleaner()
        self.validator = DataValidator()
        self.aggregator = None
        self.enricher = None
    
    def clean(self, df: pd.DataFrame, **kwargs) -> pd.DataFrame:
        """Clean and standardize data"""
        cleaner = DataCleaner(**kwargs)
        return cleaner.transform(df)
    
    def validate(self, df: pd.DataFrame, **kwargs) -> pd.DataFrame:
        """Validate data quality"""
        validator = DataValidator(**kwargs)
        return validator.transform(df)
    
    def aggregate(self, df: pd.DataFrame, groupby_columns: List[str], 
                  aggregations: Dict[str, Union[str, List[str]]], **kwargs) -> pd.DataFrame:
        """Aggregate data"""
        aggregator = DataAggregator(groupby_columns, aggregations, **kwargs)
        return aggregator.transform(df)
    
    def enrich(self, df: pd.DataFrame, enrichment_rules: Dict[str, Callable]) -> pd.DataFrame:
        """Enrich data with additional information"""
        enricher = DataEnricher(enrichment_rules)
        return enricher.transform(df)
    
    def transform_pipeline(self, df: pd.DataFrame, 
                          steps: List[Dict[str, Any]]) -> pd.DataFrame:
        """Apply a series of transformations"""
        logger.info(f"Starting transformation pipeline with {len(steps)} steps")
        
        current_df = df.copy()
        
        for i, step in enumerate(steps):
            step_name = step.get('name', f'step_{i+1}')
            step_type = step.get('type')
            step_params = step.get('params', {})
            
            logger.info(f"Executing step {i+1}: {step_name} ({step_type})")
            
            if step_type == 'clean':
                current_df = self.clean(current_df, **step_params)
            elif step_type == 'validate':
                current_df = self.validate(current_df, **step_params)
            elif step_type == 'aggregate':
                current_df = self.aggregate(current_df, **step_params)
            elif step_type == 'enrich':
                current_df = self.enrich(current_df, **step_params)
            elif step_type == 'custom':
                custom_func = step.get('function')
                if custom_func:
                    current_df = custom_func(current_df, **step_params)
            else:
                logger.warning(f"Unknown transformation type: {step_type}")
        
        logger.info("Transformation pipeline completed")
        return current_df
