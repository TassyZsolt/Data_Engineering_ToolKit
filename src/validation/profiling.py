"""
Data profiling and statistical analysis utilities
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional, Union
from dataclasses import dataclass, field
from datetime import datetime
import json
from loguru import logger

from .quality_checks import QualityResult


@dataclass
class ColumnProfile:
    """Profile information for a single column"""
    column_name: str
    data_type: str
    total_count: int
    non_null_count: int
    null_count: int
    null_percentage: float
    unique_count: int
    unique_percentage: float
    duplicate_count: int
    duplicate_percentage: float
    
    # Numeric statistics
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    mean_value: Optional[float] = None
    median_value: Optional[float] = None
    std_value: Optional[float] = None
    quartiles: Optional[Dict[str, float]] = None
    
    # String statistics
    min_length: Optional[int] = None
    max_length: Optional[int] = None
    avg_length: Optional[float] = None
    most_common_values: Optional[List[Dict[str, Any]]] = None
    
    # Date statistics
    min_date: Optional[datetime] = None
    max_date: Optional[datetime] = None
    date_range_days: Optional[int] = None
    
    # Additional metadata
    memory_usage: int = 0
    sample_values: List[Any] = field(default_factory=list)


@dataclass
class ProfileReport:
    """Comprehensive data profiling report"""
    table_name: str
    total_rows: int
    total_columns: int
    total_memory_usage: int
    column_profiles: List[ColumnProfile] = field(default_factory=list)
    generated_at: datetime = field(default_factory=datetime.now)
    
    def get_summary(self) -> Dict[str, Any]:
        """Get summary of profiling report"""
        return {
            "table_name": self.table_name,
            "total_rows": self.total_rows,
            "total_columns": self.total_columns,
            "total_memory_usage": self.total_memory_usage,
            "columns_with_nulls": sum(1 for col in self.column_profiles if col.null_count > 0),
            "columns_with_duplicates": sum(1 for col in self.column_profiles if col.duplicate_count > 0),
            "numeric_columns": sum(1 for col in self.column_profiles if pd.api.types.is_numeric_dtype(col.data_type)),
            "string_columns": sum(1 for col in self.column_profiles if pd.api.types.is_string_dtype(col.data_type)),
            "datetime_columns": sum(1 for col in self.column_profiles if pd.api.types.is_datetime64_any_dtype(col.data_type)),
            "generated_at": self.generated_at.isoformat()
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert report to dictionary"""
        return {
            "summary": self.get_summary(),
            "column_profiles": [
                {
                    "column_name": col.column_name,
                    "data_type": col.data_type,
                    "total_count": col.total_count,
                    "non_null_count": col.non_null_count,
                    "null_count": col.null_count,
                    "null_percentage": col.null_percentage,
                    "unique_count": col.unique_count,
                    "unique_percentage": col.unique_percentage,
                    "duplicate_count": col.duplicate_count,
                    "duplicate_percentage": col.duplicate_percentage,
                    "min_value": col.min_value,
                    "max_value": col.max_value,
                    "mean_value": col.mean_value,
                    "median_value": col.median_value,
                    "std_value": col.std_value,
                    "quartiles": col.quartiles,
                    "min_length": col.min_length,
                    "max_length": col.max_length,
                    "avg_length": col.avg_length,
                    "most_common_values": col.most_common_values,
                    "min_date": col.min_date.isoformat() if col.min_date else None,
                    "max_date": col.max_date.isoformat() if col.max_date else None,
                    "date_range_days": col.date_range_days,
                    "memory_usage": col.memory_usage,
                    "sample_values": col.sample_values
                }
                for col in self.column_profiles
            ]
        }


class DataProfiler:
    """Main data profiling class"""
    
    def __init__(self, sample_size: int = 1000, top_values_count: int = 10):
        self.sample_size = sample_size
        self.top_values_count = top_values_count
    
    def profile(self, df: pd.DataFrame, table_name: str = "unknown") -> ProfileReport:
        """Generate comprehensive data profile"""
        logger.info(f"Profiling data: {len(df)} rows, {len(df.columns)} columns")
        
        report = ProfileReport(
            table_name=table_name,
            total_rows=len(df),
            total_columns=len(df.columns),
            total_memory_usage=df.memory_usage(deep=True).sum()
        )
        
        # Profile each column
        for column in df.columns:
            column_profile = self._profile_column(df[column], column)
            report.column_profiles.append(column_profile)
        
        logger.info(f"Data profiling completed for {table_name}")
        return report
    
    def _profile_column(self, series: pd.Series, column_name: str) -> ColumnProfile:
        """Profile a single column"""
        logger.debug(f"Profiling column: {column_name}")
        
        # Basic statistics
        total_count = len(series)
        non_null_count = series.count()
        null_count = total_count - non_null_count
        null_percentage = (null_count / total_count) * 100 if total_count > 0 else 0
        
        # Unique statistics
        unique_count = series.nunique()
        unique_percentage = (unique_count / total_count) * 100 if total_count > 0 else 0
        duplicate_count = total_count - unique_count
        duplicate_percentage = (duplicate_count / total_count) * 100 if total_count > 0 else 0
        
        # Memory usage
        memory_usage = series.memory_usage(deep=True)
        
        # Sample values
        sample_values = series.dropna().head(5).tolist()
        
        # Initialize column profile
        profile = ColumnProfile(
            column_name=column_name,
            data_type=str(series.dtype),
            total_count=total_count,
            non_null_count=non_null_count,
            null_count=null_count,
            null_percentage=null_percentage,
            unique_count=unique_count,
            unique_percentage=unique_percentage,
            duplicate_count=duplicate_count,
            duplicate_percentage=duplicate_percentage,
            memory_usage=memory_usage,
            sample_values=sample_values
        )
        
        # Numeric statistics
        if pd.api.types.is_numeric_dtype(series):
            numeric_series = series.dropna()
            if len(numeric_series) > 0:
                profile.min_value = float(numeric_series.min())
                profile.max_value = float(numeric_series.max())
                profile.mean_value = float(numeric_series.mean())
                profile.median_value = float(numeric_series.median())
                profile.std_value = float(numeric_series.std())
                
                # Quartiles
                quartiles = numeric_series.quantile([0.25, 0.5, 0.75])
                profile.quartiles = {
                    'q1': float(quartiles[0.25]),
                    'q2': float(quartiles[0.5]),
                    'q3': float(quartiles[0.75])
                }
        
        # String statistics
        elif pd.api.types.is_string_dtype(series) or series.dtype == 'object':
            string_series = series.dropna().astype(str)
            if len(string_series) > 0:
                lengths = string_series.str.len()
                profile.min_length = int(lengths.min())
                profile.max_length = int(lengths.max())
                profile.avg_length = float(lengths.mean())
                
                # Most common values
                value_counts = string_series.value_counts().head(self.top_values_count)
                profile.most_common_values = [
                    {'value': str(val), 'count': int(count), 'percentage': float((count / len(string_series)) * 100)}
                    for val, count in value_counts.items()
                ]
        
        # Datetime statistics
        elif pd.api.types.is_datetime64_any_dtype(series):
            datetime_series = series.dropna()
            if len(datetime_series) > 0:
                profile.min_date = datetime_series.min()
                profile.max_date = datetime_series.max()
                profile.date_range_days = (profile.max_date - profile.min_date).days
        
        return profile
    
    def compare_profiles(self, profile1: ProfileReport, profile2: ProfileReport) -> Dict[str, Any]:
        """Compare two data profiles"""
        comparison = {
            "table1": profile1.table_name,
            "table2": profile2.table_name,
            "row_count_diff": profile2.total_rows - profile1.total_rows,
            "column_count_diff": profile2.total_columns - profile1.total_columns,
            "memory_usage_diff": profile2.total_memory_usage - profile1.total_memory_usage,
            "column_comparisons": []
        }
        
        # Compare columns
        columns1 = {col.column_name: col for col in profile1.column_profiles}
        columns2 = {col.column_name: col for col in profile2.column_profiles}
        
        all_columns = set(columns1.keys()) | set(columns2.keys())
        
        for column_name in all_columns:
            col1 = columns1.get(column_name)
            col2 = columns2.get(column_name)
            
            if col1 and col2:
                # Both columns exist
                comparison["column_comparisons"].append({
                    "column_name": column_name,
                    "status": "both_exist",
                    "data_type_match": col1.data_type == col2.data_type,
                    "row_count_diff": col2.total_count - col1.total_count,
                    "null_count_diff": col2.null_count - col1.null_count,
                    "unique_count_diff": col2.unique_count - col1.unique_count
                })
            elif col1:
                # Column only in first profile
                comparison["column_comparisons"].append({
                    "column_name": column_name,
                    "status": "only_in_table1"
                })
            else:
                # Column only in second profile
                comparison["column_comparisons"].append({
                    "column_name": column_name,
                    "status": "only_in_table2"
                })
        
        return comparison
    
    def detect_anomalies(self, profile: ProfileReport) -> List[Dict[str, Any]]:
        """Detect potential data anomalies from profile"""
        anomalies = []
        
        for col_profile in profile.column_profiles:
            # High null percentage
            if col_profile.null_percentage > 50:
                anomalies.append({
                    "type": "high_null_percentage",
                    "column": col_profile.column_name,
                    "value": col_profile.null_percentage,
                    "threshold": 50,
                    "severity": "warning"
                })
            
            # Low uniqueness
            if col_profile.unique_percentage < 5:
                anomalies.append({
                    "type": "low_uniqueness",
                    "column": col_profile.column_name,
                    "value": col_profile.unique_percentage,
                    "threshold": 5,
                    "severity": "warning"
                })
            
            # High duplicate percentage
            if col_profile.duplicate_percentage > 80:
                anomalies.append({
                    "type": "high_duplicate_percentage",
                    "column": col_profile.column_name,
                    "value": col_profile.duplicate_percentage,
                    "threshold": 80,
                    "severity": "warning"
                })
            
            # Numeric outliers (using IQR method)
            if col_profile.quartiles and col_profile.min_value is not None and col_profile.max_value is not None:
                q1 = col_profile.quartiles['q1']
                q3 = col_profile.quartiles['q3']
                iqr = q3 - q1
                lower_bound = q1 - 1.5 * iqr
                upper_bound = q3 + 1.5 * iqr
                
                if col_profile.min_value < lower_bound or col_profile.max_value > upper_bound:
                    anomalies.append({
                        "type": "numeric_outliers",
                        "column": col_profile.column_name,
                        "min_value": col_profile.min_value,
                        "max_value": col_profile.max_value,
                        "lower_bound": lower_bound,
                        "upper_bound": upper_bound,
                        "severity": "info"
                    })
        
        return anomalies
