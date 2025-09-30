"""
Data validation utilities and schema validation
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional, Union, Callable
from datetime import datetime, date
import re
from loguru import logger
import json

from .quality_checks import QualityResult, QualityReport


class SchemaValidator:
    """Validate DataFrame against schema definition"""
    
    def __init__(self, schema: Dict[str, Any]):
        self.schema = schema
        self.required_columns = schema.get('required_columns', [])
        self.column_types = schema.get('column_types', {})
        self.column_constraints = schema.get('constraints', {})
    
    def validate(self, df: pd.DataFrame) -> List[QualityResult]:
        """Validate DataFrame against schema"""
        results = []
        
        # Check required columns
        missing_columns = [col for col in self.required_columns if col not in df.columns]
        if missing_columns:
            results.append(QualityResult(
                rule_name="schema_validation",
                status="failed",
                message=f"Missing required columns: {missing_columns}",
                affected_rows=len(missing_columns)
            ))
        
        # Check column types
        for column, expected_type in self.column_types.items():
            if column in df.columns:
                actual_type = str(df[column].dtype)
                if not self._is_type_compatible(actual_type, expected_type):
                    results.append(QualityResult(
                        rule_name="schema_validation",
                        status="failed",
                        message=f"Column '{column}' has incompatible type: expected {expected_type}, got {actual_type}",
                        affected_rows=len(df)
                    ))
        
        # Check constraints
        for column, constraints in self.column_constraints.items():
            if column in df.columns:
                column_results = self._validate_column_constraints(df[column], column, constraints)
                results.extend(column_results)
        
        return results
    
    def _is_type_compatible(self, actual_type: str, expected_type: str) -> bool:
        """Check if actual type is compatible with expected type"""
        type_mapping = {
            'int': ['int64', 'int32', 'int16', 'int8'],
            'float': ['float64', 'float32'],
            'string': ['object', 'string'],
            'datetime': ['datetime64[ns]'],
            'bool': ['bool']
        }
        
        if expected_type in type_mapping:
            return actual_type in type_mapping[expected_type]
        
        return actual_type == expected_type
    
    def _validate_column_constraints(self, series: pd.Series, column_name: str, 
                                   constraints: Dict[str, Any]) -> List[QualityResult]:
        """Validate column constraints"""
        results = []
        
        # Not null constraint
        if constraints.get('not_null', False):
            null_count = series.isnull().sum()
            if null_count > 0:
                results.append(QualityResult(
                    rule_name="schema_validation",
                    status="failed",
                    message=f"Column '{column_name}' has {null_count} null values but not_null=True",
                    affected_rows=null_count
                ))
        
        # Unique constraint
        if constraints.get('unique', False):
            duplicate_count = series.duplicated().sum()
            if duplicate_count > 0:
                results.append(QualityResult(
                    rule_name="schema_validation",
                    status="failed",
                    message=f"Column '{column_name}' has {duplicate_count} duplicate values but unique=True",
                    affected_rows=duplicate_count
                ))
        
        # Min/Max constraints
        if pd.api.types.is_numeric_dtype(series):
            min_val = constraints.get('min_value')
            max_val = constraints.get('max_value')
            
            if min_val is not None:
                violations = (series < min_val).sum()
                if violations > 0:
                    results.append(QualityResult(
                        rule_name="schema_validation",
                        status="failed",
                        message=f"Column '{column_name}' has {violations} values below minimum {min_val}",
                        affected_rows=violations
                    ))
            
            if max_val is not None:
                violations = (series > max_val).sum()
                if violations > 0:
                    results.append(QualityResult(
                        rule_name="schema_validation",
                        status="failed",
                        message=f"Column '{column_name}' has {violations} values above maximum {max_val}",
                        affected_rows=violations
                    ))
        
        # String length constraints
        if pd.api.types.is_string_dtype(series):
            min_length = constraints.get('min_length')
            max_length = constraints.get('max_length')
            
            if min_length is not None:
                violations = (series.str.len() < min_length).sum()
                if violations > 0:
                    results.append(QualityResult(
                        rule_name="schema_validation",
                        status="failed",
                        message=f"Column '{column_name}' has {violations} values shorter than {min_length}",
                        affected_rows=violations
                    ))
            
            if max_length is not None:
                violations = (series.str.len() > max_length).sum()
                if violations > 0:
                    results.append(QualityResult(
                        rule_name="schema_validation",
                        status="failed",
                        message=f"Column '{column_name}' has {violations} values longer than {max_length}",
                        affected_rows=violations
                    ))
        
        # Pattern constraint
        pattern = constraints.get('pattern')
        if pattern:
            violations = (~series.str.match(pattern, na=False)).sum()
            if violations > 0:
                results.append(QualityResult(
                    rule_name="schema_validation",
                    status="failed",
                    message=f"Column '{column_name}' has {violations} values that don't match pattern {pattern}",
                    affected_rows=violations
                ))
        
        return results


class BusinessRuleValidator:
    """Validate business rules and logic"""
    
    def __init__(self):
        self.rules: List[Dict[str, Any]] = []
    
    def add_rule(self, name: str, description: str, 
                validation_function: Callable[[pd.DataFrame], bool],
                error_message: str = ""):
        """Add a business rule"""
        self.rules.append({
            'name': name,
            'description': description,
            'function': validation_function,
            'error_message': error_message
        })
    
    def validate(self, df: pd.DataFrame) -> List[QualityResult]:
        """Validate all business rules"""
        results = []
        
        for rule in self.rules:
            try:
                is_valid = rule['function'](df)
                status = "passed" if is_valid else "failed"
                message = rule['description'] if is_valid else (rule['error_message'] or rule['description'])
                
                results.append(QualityResult(
                    rule_name=rule['name'],
                    status=status,
                    message=message,
                    affected_rows=0 if is_valid else len(df)
                ))
            except Exception as e:
                results.append(QualityResult(
                    rule_name=rule['name'],
                    status="failed",
                    message=f"Error validating rule: {str(e)}",
                    affected_rows=len(df)
                ))
        
        return results


class DataValidator:
    """Main data validation class that combines all validation methods"""
    
    def __init__(self):
        self.schema_validator = None
        self.business_validator = BusinessRuleValidator()
    
    def set_schema(self, schema: Dict[str, Any]):
        """Set schema for validation"""
        self.schema_validator = SchemaValidator(schema)
    
    def add_business_rule(self, name: str, description: str,
                         validation_function: Callable[[pd.DataFrame], bool],
                         error_message: str = ""):
        """Add a business rule"""
        self.business_validator.add_rule(name, description, validation_function, error_message)
    
    def validate(self, df: pd.DataFrame, table_name: str = "unknown") -> QualityReport:
        """Run all validations on DataFrame"""
        logger.info(f"Validating data: {len(df)} rows, {len(df.columns)} columns")
        
        report = QualityReport(
            table_name=table_name,
            total_rows=len(df),
            total_columns=len(df.columns)
        )
        
        # Schema validation
        if self.schema_validator:
            schema_results = self.schema_validator.validate(df)
            for result in schema_results:
                report.add_result(result)
        
        # Business rule validation
        business_results = self.business_validator.validate(df)
        for result in business_results:
            report.add_result(result)
        
        logger.info(f"Validation completed for {table_name}: {report.overall_status}")
        return report
    
    def validate_column(self, series: pd.Series, column_name: str,
                       expected_type: Optional[str] = None,
                       constraints: Optional[Dict[str, Any]] = None) -> List[QualityResult]:
        """Validate a single column"""
        results = []
        
        # Type validation
        if expected_type:
            actual_type = str(series.dtype)
            if not self._is_type_compatible(actual_type, expected_type):
                results.append(QualityResult(
                    rule_name="column_validation",
                    status="failed",
                    message=f"Column '{column_name}' has incompatible type: expected {expected_type}, got {actual_type}",
                    affected_rows=len(series)
                ))
        
        # Constraint validation
        if constraints:
            constraint_results = self._validate_constraints(series, column_name, constraints)
            results.extend(constraint_results)
        
        return results
    
    def _is_type_compatible(self, actual_type: str, expected_type: str) -> bool:
        """Check if actual type is compatible with expected type"""
        type_mapping = {
            'int': ['int64', 'int32', 'int16', 'int8'],
            'float': ['float64', 'float32'],
            'string': ['object', 'string'],
            'datetime': ['datetime64[ns]'],
            'bool': ['bool']
        }
        
        if expected_type in type_mapping:
            return actual_type in type_mapping[expected_type]
        
        return actual_type == expected_type
    
    def _validate_constraints(self, series: pd.Series, column_name: str,
                            constraints: Dict[str, Any]) -> List[QualityResult]:
        """Validate column constraints"""
        results = []
        
        # Not null constraint
        if constraints.get('not_null', False):
            null_count = series.isnull().sum()
            if null_count > 0:
                results.append(QualityResult(
                    rule_name="constraint_validation",
                    status="failed",
                    message=f"Column '{column_name}' has {null_count} null values",
                    affected_rows=null_count
                ))
        
        # Unique constraint
        if constraints.get('unique', False):
            duplicate_count = series.duplicated().sum()
            if duplicate_count > 0:
                results.append(QualityResult(
                    rule_name="constraint_validation",
                    status="failed",
                    message=f"Column '{column_name}' has {duplicate_count} duplicate values",
                    affected_rows=duplicate_count
                ))
        
        # Range constraints for numeric data
        if pd.api.types.is_numeric_dtype(series):
            min_val = constraints.get('min_value')
            max_val = constraints.get('max_value')
            
            if min_val is not None:
                violations = (series < min_val).sum()
                if violations > 0:
                    results.append(QualityResult(
                        rule_name="constraint_validation",
                        status="failed",
                        message=f"Column '{column_name}' has {violations} values below minimum {min_val}",
                        affected_rows=violations
                    ))
            
            if max_val is not None:
                violations = (series > max_val).sum()
                if violations > 0:
                    results.append(QualityResult(
                        rule_name="constraint_validation",
                        status="failed",
                        message=f"Column '{column_name}' has {violations} values above maximum {max_val}",
                        affected_rows=violations
                    ))
        
        return results
