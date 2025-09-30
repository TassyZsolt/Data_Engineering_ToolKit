"""
Report generation and automation utilities
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional, Union
from datetime import datetime, timedelta
from enum import Enum
from loguru import logger
import json
from pathlib import Path

from .charts import ChartBuilder, ChartType
from ..validation import DataProfiler, DataQualityChecker
from ..config import settings


class ReportType(Enum):
    """Supported report types"""
    DATA_QUALITY = "data_quality"
    DATA_PROFILE = "data_profile"
    SUMMARY_STATISTICS = "summary_statistics"
    CUSTOM = "custom"


class ReportGenerator:
    """Main report generation class"""
    
    def __init__(self, output_dir: Optional[str] = None):
        self.output_dir = Path(output_dir) if output_dir else settings.data.output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.chart_builder = ChartBuilder()
        self.profiler = DataProfiler()
        self.quality_checker = DataQualityChecker()
    
    def generate_report(self, df: pd.DataFrame, report_type: ReportType,
                       title: str = "Data Report", **kwargs) -> Dict[str, Any]:
        """Generate a comprehensive report"""
        logger.info(f"Generating {report_type.value} report for {len(df)} rows")
        
        if report_type == ReportType.DATA_QUALITY:
            return self._generate_quality_report(df, title, **kwargs)
        elif report_type == ReportType.DATA_PROFILE:
            return self._generate_profile_report(df, title, **kwargs)
        elif report_type == ReportType.SUMMARY_STATISTICS:
            return self._generate_summary_report(df, title, **kwargs)
        elif report_type == ReportType.CUSTOM:
            return self._generate_custom_report(df, title, **kwargs)
        else:
            raise ValueError(f"Unsupported report type: {report_type}")
    
    def _generate_quality_report(self, df: pd.DataFrame, title: str, **kwargs) -> Dict[str, Any]:
        """Generate data quality report"""
        # Run quality checks
        quality_report = self.quality_checker.check_data(df, title)
        
        # Generate charts
        charts = []
        
        # Null values chart
        null_counts = df.isnull().sum()
        if null_counts.sum() > 0:
            null_df = pd.DataFrame({
                'column': null_counts.index,
                'null_count': null_counts.values
            })
            null_chart = self.chart_builder.create_chart(
                null_df, ChartType.BAR, 'column', 'null_count',
                title='Null Values by Column'
            )
            charts.append({
                'type': 'null_values',
                'chart': null_chart,
                'title': 'Null Values by Column'
            })
        
        # Duplicate analysis
        duplicate_count = df.duplicated().sum()
        if duplicate_count > 0:
            duplicate_df = pd.DataFrame({
                'type': ['Unique', 'Duplicates'],
                'count': [len(df) - duplicate_count, duplicate_count]
            })
            duplicate_chart = self.chart_builder.create_chart(
                duplicate_df, ChartType.PIE, 'type', 'count',
                title='Data Uniqueness'
            )
            charts.append({
                'type': 'duplicates',
                'chart': duplicate_chart,
                'title': 'Data Uniqueness'
            })
        
        # Data type distribution
        dtype_counts = df.dtypes.value_counts()
        dtype_df = pd.DataFrame({
            'data_type': dtype_counts.index.astype(str),
            'count': dtype_counts.values
        })
        dtype_chart = self.chart_builder.create_chart(
            dtype_df, ChartType.BAR, 'data_type', 'count',
            title='Data Types Distribution'
        )
        charts.append({
            'type': 'data_types',
            'chart': dtype_chart,
            'title': 'Data Types Distribution'
        })
        
        return {
            'report_type': 'data_quality',
            'title': title,
            'generated_at': datetime.now().isoformat(),
            'summary': quality_report.get_summary(),
            'quality_results': quality_report.to_dict(),
            'charts': charts,
            'recommendations': self._generate_quality_recommendations(quality_report)
        }
    
    def _generate_profile_report(self, df: pd.DataFrame, title: str, **kwargs) -> Dict[str, Any]:
        """Generate data profiling report"""
        # Generate profile
        profile_report = self.profiler.profile(df, title)
        
        # Generate charts
        charts = []
        
        # Memory usage by column
        memory_usage = df.memory_usage(deep=True)
        memory_df = pd.DataFrame({
            'column': memory_usage.index,
            'memory_mb': memory_usage.values / 1024 / 1024
        })
        memory_chart = self.chart_builder.create_chart(
            memory_df, ChartType.BAR, 'column', 'memory_mb',
            title='Memory Usage by Column (MB)'
        )
        charts.append({
            'type': 'memory_usage',
            'chart': memory_chart,
            'title': 'Memory Usage by Column'
        })
        
        # Numeric columns distribution
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            # Create subplot for numeric distributions
            numeric_charts = []
            for col in numeric_cols[:4]:  # Limit to 4 columns
                numeric_charts.append({
                    'type': 'histogram',
                    'x': col,
                    'title': f'Distribution of {col}'
                })
            
            if numeric_charts:
                numeric_subplot = self.chart_builder.create_subplot(
                    df, numeric_charts, 2, 2, title='Numeric Columns Distribution'
                )
                charts.append({
                    'type': 'numeric_distributions',
                    'chart': numeric_subplot,
                    'title': 'Numeric Columns Distribution'
                })
        
        # Categorical columns
        categorical_cols = df.select_dtypes(include=['object']).columns
        if len(categorical_cols) > 0:
            # Top values for first categorical column
            first_cat_col = categorical_cols[0]
            top_values = df[first_cat_col].value_counts().head(10)
            top_values_df = pd.DataFrame({
                'value': top_values.index,
                'count': top_values.values
            })
            categorical_chart = self.chart_builder.create_chart(
                top_values_df, ChartType.BAR, 'value', 'count',
                title=f'Top 10 Values in {first_cat_col}'
            )
            charts.append({
                'type': 'categorical_values',
                'chart': categorical_chart,
                'title': f'Top Values in {first_cat_col}'
            })
        
        return {
            'report_type': 'data_profile',
            'title': title,
            'generated_at': datetime.now().isoformat(),
            'summary': profile_report.get_summary(),
            'profile_data': profile_report.to_dict(),
            'charts': charts,
            'anomalies': self.profiler.detect_anomalies(profile_report)
        }
    
    def _generate_summary_report(self, df: pd.DataFrame, title: str, **kwargs) -> Dict[str, Any]:
        """Generate summary statistics report"""
        # Basic statistics
        summary_stats = {
            'total_rows': len(df),
            'total_columns': len(df.columns),
            'memory_usage_mb': df.memory_usage(deep=True).sum() / 1024 / 1024,
            'null_percentage': (df.isnull().sum().sum() / (len(df) * len(df.columns))) * 100,
            'duplicate_percentage': (df.duplicated().sum() / len(df)) * 100
        }
        
        # Column statistics
        column_stats = []
        for col in df.columns:
            col_stats = {
                'column_name': col,
                'data_type': str(df[col].dtype),
                'null_count': df[col].isnull().sum(),
                'null_percentage': (df[col].isnull().sum() / len(df)) * 100,
                'unique_count': df[col].nunique(),
                'unique_percentage': (df[col].nunique() / len(df)) * 100
            }
            
            # Numeric statistics
            if pd.api.types.is_numeric_dtype(df[col]):
                col_stats.update({
                    'min_value': float(df[col].min()),
                    'max_value': float(df[col].max()),
                    'mean_value': float(df[col].mean()),
                    'median_value': float(df[col].median()),
                    'std_value': float(df[col].std())
                })
            
            # String statistics
            elif pd.api.types.is_string_dtype(df[col]) or df[col].dtype == 'object':
                col_stats.update({
                    'min_length': int(df[col].astype(str).str.len().min()),
                    'max_length': int(df[col].astype(str).str.len().max()),
                    'avg_length': float(df[col].astype(str).str.len().mean())
                })
            
            column_stats.append(col_stats)
        
        # Generate charts
        charts = []
        
        # Data completeness heatmap
        completeness_df = pd.DataFrame({
            'column': df.columns,
            'completeness': [1 - (df[col].isnull().sum() / len(df)) for col in df.columns]
        })
        completeness_chart = self.chart_builder.create_chart(
            completeness_df, ChartType.BAR, 'column', 'completeness',
            title='Data Completeness by Column'
        )
        charts.append({
            'type': 'completeness',
            'chart': completeness_chart,
            'title': 'Data Completeness'
        })
        
        # Data types pie chart
        dtype_counts = df.dtypes.value_counts()
        dtype_df = pd.DataFrame({
            'type': dtype_counts.index.astype(str),
            'count': dtype_counts.values
        })
        dtype_chart = self.chart_builder.create_chart(
            dtype_df, ChartType.PIE, 'type', 'count',
            title='Data Types Distribution'
        )
        charts.append({
            'type': 'data_types',
            'chart': dtype_chart,
            'title': 'Data Types Distribution'
        })
        
        return {
            'report_type': 'summary_statistics',
            'title': title,
            'generated_at': datetime.now().isoformat(),
            'summary_statistics': summary_stats,
            'column_statistics': column_stats,
            'charts': charts
        }
    
    def _generate_custom_report(self, df: pd.DataFrame, title: str, **kwargs) -> Dict[str, Any]:
        """Generate custom report based on parameters"""
        custom_config = kwargs.get('config', {})
        charts_config = custom_config.get('charts', [])
        
        # Generate custom charts
        charts = []
        for chart_config in charts_config:
            chart_type = ChartType(chart_config['type'])
            x = chart_config.get('x')
            y = chart_config.get('y')
            chart_title = chart_config.get('title', f'{y} vs {x}')
            
            chart = self.chart_builder.create_chart(
                df, chart_type, x, y, title=chart_title
            )
            charts.append({
                'type': chart_config.get('name', chart_type.value),
                'chart': chart,
                'title': chart_title
            })
        
        return {
            'report_type': 'custom',
            'title': title,
            'generated_at': datetime.now().isoformat(),
            'custom_config': custom_config,
            'charts': charts
        }
    
    def _generate_quality_recommendations(self, quality_report) -> List[str]:
        """Generate recommendations based on quality report"""
        recommendations = []
        
        for result in quality_report.results:
            if result.status == "failed":
                if "null" in result.rule_name.lower():
                    recommendations.append("Consider data imputation strategies for missing values")
                elif "duplicate" in result.rule_name.lower():
                    recommendations.append("Review and remove duplicate records if appropriate")
                elif "type" in result.rule_name.lower():
                    recommendations.append("Check data types and perform type conversion if needed")
                elif "range" in result.rule_name.lower():
                    recommendations.append("Investigate out-of-range values and determine if they are valid")
        
        if not recommendations:
            recommendations.append("Data quality looks good! No major issues detected.")
        
        return recommendations
    
    def save_report(self, report: Dict[str, Any], filename: Optional[str] = None) -> str:
        """Save report to file"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"report_{report['report_type']}_{timestamp}.json"
        
        filepath = self.output_dir / filename
        
        # Save report data
        with open(filepath, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        # Save charts
        charts_dir = self.output_dir / "charts"
        charts_dir.mkdir(exist_ok=True)
        
        for i, chart_info in enumerate(report.get('charts', [])):
            chart_filename = f"{filename.replace('.json', '')}_chart_{i}.png"
            chart_filepath = charts_dir / chart_filename
            self.chart_builder.save_chart(chart_info['chart'], str(chart_filepath))
        
        logger.info(f"Report saved to {filepath}")
        return str(filepath)
    
    def generate_html_report(self, report: Dict[str, Any], filename: Optional[str] = None) -> str:
        """Generate HTML report"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"report_{report['report_type']}_{timestamp}.html"
        
        filepath = self.output_dir / filename
        
        # Generate HTML content
        html_content = self._generate_html_content(report)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        logger.info(f"HTML report saved to {filepath}")
        return str(filepath)
    
    def _generate_html_content(self, report: Dict[str, Any]) -> str:
        """Generate HTML content for report"""
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>{report['title']}</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; }}
                .header {{ background-color: #f0f0f0; padding: 20px; border-radius: 5px; }}
                .section {{ margin: 20px 0; }}
                .chart {{ margin: 20px 0; text-align: center; }}
                table {{ border-collapse: collapse; width: 100%; }}
                th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                th {{ background-color: #f2f2f2; }}
                .recommendation {{ background-color: #e7f3ff; padding: 10px; margin: 10px 0; border-left: 4px solid #2196F3; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>{report['title']}</h1>
                <p>Generated on: {report['generated_at']}</p>
                <p>Report Type: {report['report_type']}</p>
            </div>
        """
        
        # Add summary section
        if 'summary' in report:
            html += f"""
            <div class="section">
                <h2>Summary</h2>
                <table>
            """
            for key, value in report['summary'].items():
                html += f"<tr><td>{key}</td><td>{value}</td></tr>"
            html += "</table></div>"
        
        # Add recommendations
        if 'recommendations' in report:
            html += "<div class='section'><h2>Recommendations</h2>"
            for rec in report['recommendations']:
                html += f"<div class='recommendation'>{rec}</div>"
            html += "</div>"
        
        # Add charts
        if 'charts' in report:
            html += "<div class='section'><h2>Charts</h2>"
            for i, chart_info in enumerate(report['charts']):
                html += f"""
                <div class="chart">
                    <h3>{chart_info['title']}</h3>
                    <img src="charts/{filename.replace('.html', '')}_chart_{i}.png" alt="{chart_info['title']}" style="max-width: 100%;">
                </div>
                """
            html += "</div>"
        
        html += "</body></html>"
        return html
