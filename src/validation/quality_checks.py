"""
Data quality checking and validation framework
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional, Callable, Union
from dataclasses import dataclass, field
from datetime import datetime
from loguru import logger
import json

from ..config import settings


@dataclass
class QualityRule:
    """Data quality rule definition"""
    name: str
    description: str
    check_function: Callable
    severity: str = "error"  # error, warning, info
    threshold: Optional[float] = None
    parameters: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        if self.severity not in ["error", "warning", "info"]:
            raise ValueError("Severity must be 'error', 'warning', or 'info'")


@dataclass
class QualityResult:
    """Result of a quality check"""
    rule_name: str
    status: str  # passed, failed, warning
    message: str
    actual_value: Optional[float] = None
    expected_value: Optional[float] = None
    affected_rows: int = 0
    details: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class QualityReport:
    """Comprehensive quality report"""
    table_name: str
    total_rows: int
    total_columns: int
    results: List[QualityResult] = field(default_factory=list)
    overall_status: str = "unknown"
    generated_at: datetime = field(default_factory=datetime.now)
    
    def add_result(self, result: QualityResult):
        """Add a quality result to the report"""
        self.results.append(result)
        self._update_overall_status()
    
    def _update_overall_status(self):
        """Update overall status based on results"""
        if not self.results:
            self.overall_status = "unknown"
            return
        
        failed_count = sum(1 for r in self.results if r.status == "failed")
        warning_count = sum(1 for r in self.results if r.status == "warning")
        
        if failed_count > 0:
            self.overall_status = "failed"
        elif warning_count > 0:
            self.overall_status = "warning"
        else:
            self.overall_status = "passed"
    
    def get_summary(self) -> Dict[str, Any]:
        """Get summary of quality report"""
        return {
            "table_name": self.table_name,
            "total_rows": self.total_rows,
            "total_columns": self.total_columns,
            "overall_status": self.overall_status,
            "total_checks": len(self.results),
            "passed_checks": sum(1 for r in self.results if r.status == "passed"),
            "failed_checks": sum(1 for r in self.results if r.status == "failed"),
            "warning_checks": sum(1 for r in self.results if r.status == "warning"),
            "generated_at": self.generated_at.isoformat()
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert report to dictionary"""
        return {
            "summary": self.get_summary(),
            "results": [
                {
                    "rule_name": r.rule_name,
                    "status": r.status,
                    "message": r.message,
                    "actual_value": r.actual_value,
                    "expected_value": r.expected_value,
                    "affected_rows": r.affected_rows,
                    "details": r.details,
                    "timestamp": r.timestamp.isoformat()
                }
                for r in self.results
            ]
        }


class DataQualityChecker:
    """Main data quality checking class"""
    
    def __init__(self):
        self.rules: Dict[str, QualityRule] = {}
        self._register_default_rules()
    
    def _register_default_rules(self):
        """Register default quality rules"""
        # Null value checks
        self.add_rule(QualityRule(
            name="null_check",
            description="Check for null values in columns",
            check_function=self._check_nulls,
            severity="error"
        ))
        
        # Duplicate checks
        self.add_rule(QualityRule(
            name="duplicate_check",
            description="Check for duplicate rows",
            check_function=self._check_duplicates,
            severity="warning"
        ))
        
        # Data type checks
        self.add_rule(QualityRule(
            name="data_type_check",
            description="Check data types of columns",
            check_function=self._check_data_types,
            severity="error"
        ))
        
        # Range checks
        self.add_rule(QualityRule(
            name="range_check",
            description="Check values are within expected range",
            check_function=self._check_ranges,
            severity="warning"
        ))
        
        # Uniqueness checks
        self.add_rule(QualityRule(
            name="uniqueness_check",
            description="Check for unique values in specified columns",
            check_function=self._check_uniqueness,
            severity="error"
        ))
        
        # Completeness checks
        self.add_rule(QualityRule(
            name="completeness_check",
            description="Check data completeness",
            check_function=self._check_completeness,
            severity="warning"
        ))
    
    def add_rule(self, rule: QualityRule):
        """Add a custom quality rule"""
        self.rules[rule.name] = rule
        logger.info(f"Added quality rule: {rule.name}")
    
    def remove_rule(self, rule_name: str):
        """Remove a quality rule"""
        if rule_name in self.rules:
            del self.rules[rule_name]
            logger.info(f"Removed quality rule: {rule_name}")
    
    def check_data(self, df: pd.DataFrame, table_name: str = "unknown",
                   rules: Optional[List[str]] = None) -> QualityReport:
        """Run quality checks on DataFrame"""
        logger.info(f"Running quality checks on {table_name}: {len(df)} rows, {len(df.columns)} columns")
        
        report = QualityReport(
            table_name=table_name,
            total_rows=len(df),
            total_columns=len(df.columns)
        )
        
        # Use specified rules or all rules
        rules_to_run = rules or list(self.rules.keys())
        
        for rule_name in rules_to_run:
            if rule_name not in self.rules:
                logger.warning(f"Rule not found: {rule_name}")
                continue
            
            rule = self.rules[rule_name]
            
            try:
                result = rule.check_function(df, rule)
                report.add_result(result)
                logger.info(f"Quality check '{rule_name}': {result.status}")
            except Exception as e:
                error_result = QualityResult(
                    rule_name=rule_name,
                    status="failed",
                    message=f"Error executing rule: {str(e)}",
                    timestamp=datetime.now()
                )
                report.add_result(error_result)
                logger.error(f"Error in quality check '{rule_name}': {str(e)}")
        
        logger.info(f"Quality checks completed for {table_name}: {report.overall_status}")
        return report
    
    def _check_nulls(self, df: pd.DataFrame, rule: QualityRule) -> QualityResult:
        """Check for null values"""
        null_counts = df.isnull().sum()
        total_nulls = null_counts.sum()
        null_ratio = total_nulls / (len(df) * len(df.columns))
        
        threshold = rule.parameters.get('threshold', 0.1)
        
        if null_ratio > threshold:
            status = "failed"
            message = f"Null ratio ({null_ratio:.2%}) exceeds threshold ({threshold:.2%})"
        else:
            status = "passed"
            message = f"Null ratio ({null_ratio:.2%}) is within acceptable range"
        
        return QualityResult(
            rule_name=rule.name,
            status=status,
            message=message,
            actual_value=null_ratio,
            expected_value=threshold,
            affected_rows=total_nulls,
            details={"null_counts_by_column": null_counts.to_dict()}
        )
    
    def _check_duplicates(self, df: pd.DataFrame, rule: QualityRule) -> QualityResult:
        """Check for duplicate rows"""
        duplicate_count = df.duplicated().sum()
        duplicate_ratio = duplicate_count / len(df)
        
        threshold = rule.parameters.get('threshold', 0.05)
        
        if duplicate_ratio > threshold:
            status = "warning"
            message = f"Duplicate ratio ({duplicate_ratio:.2%}) exceeds threshold ({threshold:.2%})"
        else:
            status = "passed"
            message = f"Duplicate ratio ({duplicate_ratio:.2%}) is within acceptable range"
        
        return QualityResult(
            rule_name=rule.name,
            status=status,
            message=message,
            actual_value=duplicate_ratio,
            expected_value=threshold,
            affected_rows=duplicate_count
        )
    
    def _check_data_types(self, df: pd.DataFrame, rule: QualityRule) -> QualityResult:
        """Check data types of columns"""
        expected_types = rule.parameters.get('expected_types', {})
        
        type_mismatches = []
        for column, expected_type in expected_types.items():
            if column in df.columns:
                actual_type = str(df[column].dtype)
                if actual_type != expected_type:
                    type_mismatches.append({
                        'column': column,
                        'expected': expected_type,
                        'actual': actual_type
                    })
        
        if type_mismatches:
            status = "failed"
            message = f"Found {len(type_mismatches)} data type mismatches"
        else:
            status = "passed"
            message = "All data types match expected types"
        
        return QualityResult(
            rule_name=rule.name,
            status=status,
            message=message,
            affected_rows=len(type_mismatches),
            details={"type_mismatches": type_mismatches}
        )
    
    def _check_ranges(self, df: pd.DataFrame, rule: QualityRule) -> QualityResult:
        """Check values are within expected ranges"""
        range_checks = rule.parameters.get('ranges', {})
        
        violations = []
        for column, (min_val, max_val) in range_checks.items():
            if column in df.columns and pd.api.types.is_numeric_dtype(df[column]):
                out_of_range = (df[column] < min_val) | (df[column] > max_val)
                violation_count = out_of_range.sum()
                
                if violation_count > 0:
                    violations.append({
                        'column': column,
                        'min_value': min_val,
                        'max_value': max_val,
                        'violation_count': violation_count
                    })
        
        if violations:
            status = "warning"
            message = f"Found {len(violations)} columns with range violations"
        else:
            status = "passed"
            message = "All values are within expected ranges"
        
        return QualityResult(
            rule_name=rule.name,
            status=status,
            message=message,
            affected_rows=sum(v['violation_count'] for v in violations),
            details={"range_violations": violations}
        )
    
    def _check_uniqueness(self, df: pd.DataFrame, rule: QualityRule) -> QualityResult:
        """Check for unique values in specified columns"""
        unique_columns = rule.parameters.get('columns', [])
        
        violations = []
        for column in unique_columns:
            if column in df.columns:
                duplicate_count = df[column].duplicated().sum()
                if duplicate_count > 0:
                    violations.append({
                        'column': column,
                        'duplicate_count': duplicate_count
                    })
        
        if violations:
            status = "failed"
            message = f"Found duplicates in {len(violations)} columns that should be unique"
        else:
            status = "passed"
            message = "All specified columns have unique values"
        
        return QualityResult(
            rule_name=rule.name,
            status=status,
            message=message,
            affected_rows=sum(v['duplicate_count'] for v in violations),
            details={"uniqueness_violations": violations}
        )
    
    def _check_completeness(self, df: pd.DataFrame, rule: QualityRule) -> QualityResult:
        """Check data completeness"""
        required_columns = rule.parameters.get('required_columns', [])
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            status = "failed"
            message = f"Missing required columns: {missing_columns}"
        else:
            status = "passed"
            message = "All required columns are present"
        
        return QualityResult(
            rule_name=rule.name,
            status=status,
            message=message,
            affected_rows=len(missing_columns),
            details={"missing_columns": missing_columns}
        )
    
    def create_custom_rule(self, name: str, description: str, 
                          check_function: Callable, **kwargs) -> QualityRule:
        """Create a custom quality rule"""
        rule = QualityRule(
            name=name,
            description=description,
            check_function=check_function,
            **kwargs
        )
        self.add_rule(rule)
        return rule
