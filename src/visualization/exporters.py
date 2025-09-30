"""
Export utilities for charts and reports
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional, Union
from pathlib import Path
from datetime import datetime
import json
import base64
from io import BytesIO
import matplotlib.pyplot as plt
import plotly.graph_objects as go
from loguru import logger

from ..config import settings


class ExportManager:
    """Main export management class"""
    
    def __init__(self, output_dir: Optional[str] = None):
        self.output_dir = Path(output_dir) if output_dir else settings.data.output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def export_chart(self, chart: Union[plt.Figure, go.Figure], 
                    filename: str, format: str = 'png', **kwargs) -> str:
        """Export a single chart to file"""
        filepath = self.output_dir / f"{filename}.{format}"
        
        logger.info(f"Exporting chart to {filepath}")
        
        if isinstance(chart, go.Figure):
            # Plotly figure
            chart.write_image(str(filepath), format=format, **kwargs)
        else:
            # Matplotlib figure
            chart.savefig(filepath, format=format, bbox_inches='tight', **kwargs)
        
        logger.info(f"Chart exported successfully to {filepath}")
        return str(filepath)
    
    def export_multiple_charts(self, charts: List[Dict[str, Any]], 
                              base_filename: str, format: str = 'png') -> List[str]:
        """Export multiple charts to files"""
        exported_files = []
        
        for i, chart_info in enumerate(charts):
            chart = chart_info['chart']
            title = chart_info.get('title', f'Chart {i+1}')
            
            # Clean filename
            clean_title = "".join(c for c in title if c.isalnum() or c in (' ', '-', '_')).rstrip()
            clean_title = clean_title.replace(' ', '_')
            
            filename = f"{base_filename}_{i+1}_{clean_title}"
            filepath = self.export_chart(chart, filename, format)
            exported_files.append(filepath)
        
        logger.info(f"Exported {len(charts)} charts")
        return exported_files
    
    def export_dataframe(self, df: pd.DataFrame, filename: str, 
                        format: str = 'csv', **kwargs) -> str:
        """Export DataFrame to file"""
        filepath = self.output_dir / f"{filename}.{format}"
        
        logger.info(f"Exporting DataFrame to {filepath}")
        
        if format == 'csv':
            df.to_csv(filepath, index=False, **kwargs)
        elif format == 'excel':
            df.to_excel(filepath, index=False, **kwargs)
        elif format == 'json':
            df.to_json(filepath, orient='records', **kwargs)
        elif format == 'parquet':
            df.to_parquet(filepath, **kwargs)
        elif format == 'pickle':
            df.to_pickle(filepath, **kwargs)
        else:
            raise ValueError(f"Unsupported format: {format}")
        
        logger.info(f"DataFrame exported successfully to {filepath}")
        return str(filepath)
    
    def export_report(self, report: Dict[str, Any], filename: str, 
                     format: str = 'json') -> str:
        """Export report to file"""
        filepath = self.output_dir / f"{filename}.{format}"
        
        logger.info(f"Exporting report to {filepath}")
        
        if format == 'json':
            with open(filepath, 'w') as f:
                json.dump(report, f, indent=2, default=str)
        elif format == 'html':
            html_content = self._generate_html_report(report)
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(html_content)
        elif format == 'pdf':
            # This would require additional libraries like weasyprint or reportlab
            raise NotImplementedError("PDF export not implemented yet")
        else:
            raise ValueError(f"Unsupported format: {format}")
        
        logger.info(f"Report exported successfully to {filepath}")
        return str(filepath)
    
    def export_dashboard_screenshot(self, dashboard_url: str, filename: str) -> str:
        """Export dashboard as screenshot (requires selenium)"""
        try:
            from selenium import webdriver
            from selenium.webdriver.chrome.options import Options
        except ImportError:
            raise ImportError("Selenium is required for dashboard screenshots. Install with: pip install selenium")
        
        filepath = self.output_dir / f"{filename}.png"
        
        logger.info(f"Taking screenshot of dashboard: {dashboard_url}")
        
        # Setup Chrome options
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--window-size=1920,1080")
        
        # Create driver and take screenshot
        driver = webdriver.Chrome(options=chrome_options)
        try:
            driver.get(dashboard_url)
            driver.save_screenshot(str(filepath))
        finally:
            driver.quit()
        
        logger.info(f"Dashboard screenshot saved to {filepath}")
        return str(filepath)
    
    def create_zip_export(self, files: List[str], zip_filename: str) -> str:
        """Create a zip file containing multiple exported files"""
        import zipfile
        
        zip_path = self.output_dir / f"{zip_filename}.zip"
        
        logger.info(f"Creating zip file: {zip_path}")
        
        with zipfile.ZipFile(zip_path, 'w') as zipf:
            for file_path in files:
                if Path(file_path).exists():
                    zipf.write(file_path, Path(file_path).name)
        
        logger.info(f"Zip file created: {zip_path}")
        return str(zip_path)
    
    def export_to_base64(self, chart: Union[plt.Figure, go.Figure], 
                        format: str = 'png') -> str:
        """Export chart to base64 string"""
        buffer = BytesIO()
        
        if isinstance(chart, go.Figure):
            # Plotly figure
            chart.write_image(buffer, format=format)
        else:
            # Matplotlib figure
            chart.savefig(buffer, format=format, bbox_inches='tight')
        
        buffer.seek(0)
        image_base64 = base64.b64encode(buffer.getvalue()).decode()
        buffer.close()
        
        return f"data:image/{format};base64,{image_base64}"
    
    def _generate_html_report(self, report: Dict[str, Any]) -> str:
        """Generate HTML content for report"""
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>{report.get('title', 'Data Report')}</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; line-height: 1.6; }}
                .header {{ background-color: #f8f9fa; padding: 20px; border-radius: 5px; margin-bottom: 30px; }}
                .section {{ margin: 30px 0; }}
                .chart {{ margin: 20px 0; text-align: center; }}
                table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
                th, td {{ border: 1px solid #ddd; padding: 12px; text-align: left; }}
                th {{ background-color: #f2f2f2; font-weight: bold; }}
                .metric {{ display: inline-block; margin: 10px; padding: 15px; background-color: #e9ecef; border-radius: 5px; text-align: center; }}
                .metric-value {{ font-size: 24px; font-weight: bold; color: #007bff; }}
                .metric-label {{ font-size: 14px; color: #6c757d; }}
                .recommendation {{ background-color: #d1ecf1; padding: 15px; margin: 10px 0; border-left: 4px solid #17a2b8; border-radius: 3px; }}
                .warning {{ background-color: #fff3cd; padding: 15px; margin: 10px 0; border-left: 4px solid #ffc107; border-radius: 3px; }}
                .error {{ background-color: #f8d7da; padding: 15px; margin: 10px 0; border-left: 4px solid #dc3545; border-radius: 3px; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>{report.get('title', 'Data Report')}</h1>
                <p><strong>Generated:</strong> {report.get('generated_at', 'Unknown')}</p>
                <p><strong>Report Type:</strong> {report.get('report_type', 'Unknown')}</p>
            </div>
        """
        
        # Add summary section
        if 'summary' in report:
            html += "<div class='section'><h2>Summary</h2>"
            if isinstance(report['summary'], dict):
                html += "<table><tr><th>Metric</th><th>Value</th></tr>"
                for key, value in report['summary'].items():
                    html += f"<tr><td>{key.replace('_', ' ').title()}</td><td>{value}</td></tr>"
                html += "</table>"
            html += "</div>"
        
        # Add metrics section
        if 'summary_statistics' in report:
            html += "<div class='section'><h2>Key Metrics</h2>"
            metrics = report['summary_statistics']
            for key, value in metrics.items():
                html += f"""
                <div class="metric">
                    <div class="metric-value">{value}</div>
                    <div class="metric-label">{key.replace('_', ' ').title()}</div>
                </div>
                """
            html += "</div>"
        
        # Add recommendations
        if 'recommendations' in report:
            html += "<div class='section'><h2>Recommendations</h2>"
            for rec in report['recommendations']:
                html += f"<div class='recommendation'>{rec}</div>"
            html += "</div>"
        
        # Add quality results
        if 'quality_results' in report:
            html += "<div class='section'><h2>Data Quality Results</h2>"
            quality_data = report['quality_results']
            if 'results' in quality_data:
                html += "<table><tr><th>Check</th><th>Status</th><th>Message</th><th>Affected Rows</th></tr>"
                for result in quality_data['results']:
                    status_class = result.get('status', '').lower()
                    html += f"""
                    <tr>
                        <td>{result.get('rule_name', 'Unknown')}</td>
                        <td><span class="{status_class}">{result.get('status', 'Unknown')}</span></td>
                        <td>{result.get('message', '')}</td>
                        <td>{result.get('affected_rows', 0)}</td>
                    </tr>
                    """
                html += "</table>"
            html += "</div>"
        
        # Add charts section
        if 'charts' in report:
            html += "<div class='section'><h2>Visualizations</h2>"
            for i, chart_info in enumerate(report['charts']):
                html += f"""
                <div class="chart">
                    <h3>{chart_info.get('title', f'Chart {i+1}')}</h3>
                    <p><em>Chart visualization would be displayed here</em></p>
                </div>
                """
            html += "</div>"
        
        html += """
            <div class="section">
                <p><em>Report generated by Data Engineering Toolkit</em></p>
            </div>
        </body>
        </html>
        """
        
        return html
    
    def get_export_summary(self, exported_files: List[str]) -> Dict[str, Any]:
        """Get summary of exported files"""
        total_size = sum(Path(f).stat().st_size for f in exported_files if Path(f).exists())
        
        return {
            'total_files': len(exported_files),
            'total_size_mb': round(total_size / (1024 * 1024), 2),
            'files': [
                {
                    'filename': Path(f).name,
                    'size_mb': round(Path(f).stat().st_size / (1024 * 1024), 2),
                    'format': Path(f).suffix[1:] if Path(f).suffix else 'unknown'
                }
                for f in exported_files if Path(f).exists()
            ],
            'exported_at': datetime.now().isoformat()
        }
