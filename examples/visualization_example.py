"""
Data Visualization Example
Demonstrates how to use the visualization and reporting modules
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
import numpy as np
from datetime import datetime
from loguru import logger

# Import our visualization modules
from src.visualization import ChartBuilder, ChartType, ReportGenerator, ReportType, DashboardBuilder
from src.visualization.exporters import ExportManager
from src.pipeline import DataExtractor
from src.validation import DataQualityChecker, DataProfiler
from src.config import settings

# Configure logging
logger.add("logs/visualization_example.log", rotation="1 day", retention="7 days")


def main():
    """Main visualization example"""
    logger.info("Starting data visualization example")
    
    # Load sample data
    extractor = DataExtractor()
    sales_df = extractor.from_file('data/raw/sales_data.csv')
    customer_df = extractor.from_file('data/raw/customer_data.csv')
    
    logger.info(f"Loaded sales data: {len(sales_df)} rows")
    logger.info(f"Loaded customer data: {len(customer_df)} rows")
    
    # Initialize chart builder
    chart_builder = ChartBuilder(style="plotly")
    
    # Example 1: Basic Charts
    logger.info("Example 1: Creating basic charts")
    
    # Sales by region
    region_sales = sales_df.groupby('region')['total_amount'].sum().reset_index()
    region_chart = chart_builder.create_chart(
        region_sales, ChartType.BAR, 'region', 'total_amount',
        title='Total Sales by Region'
    )
    chart_builder.save_chart(region_chart, 'output/sales_by_region.png')
    logger.info("Created sales by region chart")
    
    # Sales distribution by category
    category_sales = sales_df.groupby('product_category')['total_amount'].sum().reset_index()
    category_chart = chart_builder.create_chart(
        category_sales, ChartType.PIE, 'product_category', 'total_amount',
        title='Sales Distribution by Category'
    )
    chart_builder.save_chart(category_chart, 'output/sales_by_category.png')
    logger.info("Created sales by category chart")
    
    # Price distribution histogram
    price_chart = chart_builder.create_chart(
        sales_df, ChartType.HISTOGRAM, 'unit_price',
        title='Unit Price Distribution'
    )
    chart_builder.save_chart(price_chart, 'output/price_distribution.png')
    logger.info("Created price distribution chart")
    
    # Example 2: Advanced Charts
    logger.info("Example 2: Creating advanced charts")
    
    # Scatter plot: Price vs Quantity
    scatter_chart = chart_builder.create_chart(
        sales_df, ChartType.SCATTER, 'unit_price', 'quantity',
        title='Price vs Quantity Relationship'
    )
    chart_builder.save_chart(scatter_chart, 'output/price_vs_quantity.png')
    logger.info("Created price vs quantity scatter plot")
    
    # Box plot: Sales by region
    box_chart = chart_builder.create_chart(
        sales_df, ChartType.BOX, 'region', 'total_amount',
        title='Sales Distribution by Region'
    )
    chart_builder.save_chart(box_chart, 'output/sales_boxplot.png')
    logger.info("Created sales box plot")
    
    # Correlation heatmap
    numeric_cols = sales_df.select_dtypes(include=[np.number]).columns
    correlation_chart = chart_builder.create_chart(
        sales_df[numeric_cols], ChartType.CORRELATION,
        title='Correlation Matrix'
    )
    chart_builder.save_chart(correlation_chart, 'output/correlation_matrix.png')
    logger.info("Created correlation matrix")
    
    # Example 3: Time Series Analysis
    logger.info("Example 3: Time series analysis")
    
    # Convert date column
    sales_df['date'] = pd.to_datetime(sales_df['date'])
    
    # Daily sales trend
    daily_sales = sales_df.groupby('date')['total_amount'].sum().reset_index()
    timeseries_chart = chart_builder.create_chart(
        daily_sales, ChartType.LINE, 'date', 'total_amount',
        title='Daily Sales Trend'
    )
    chart_builder.save_chart(timeseries_chart, 'output/daily_sales_trend.png')
    logger.info("Created daily sales trend chart")
    
    # Monthly sales by region
    sales_df['year_month'] = sales_df['date'].dt.to_period('M')
    monthly_region_sales = sales_df.groupby(['year_month', 'region'])['total_amount'].sum().reset_index()
    monthly_region_sales['year_month'] = monthly_region_sales['year_month'].astype(str)
    
    # Create subplot for multiple regions
    regions = monthly_region_sales['region'].unique()
    subplot_charts = []
    for region in regions[:4]:  # Limit to 4 regions
        region_data = monthly_region_sales[monthly_region_sales['region'] == region]
        subplot_charts.append({
            'type': 'line',
            'x': 'year_month',
            'y': 'total_amount',
            'title': f'Sales in {region}'
        })
    
    subplot_chart = chart_builder.create_subplot(
        monthly_region_sales, subplot_charts, 2, 2,
        title='Monthly Sales by Region'
    )
    chart_builder.save_chart(subplot_chart, 'output/monthly_sales_by_region.png')
    logger.info("Created monthly sales by region subplot")
    
    # Example 4: Data Quality Visualizations
    logger.info("Example 4: Data quality visualizations")
    
    # Null values heatmap
    null_data = sales_df.isnull().sum().reset_index()
    null_data.columns = ['column', 'null_count']
    null_chart = chart_builder.create_chart(
        null_data, ChartType.BAR, 'column', 'null_count',
        title='Null Values by Column'
    )
    chart_builder.save_chart(null_chart, 'output/null_values.png')
    logger.info("Created null values chart")
    
    # Data completeness
    completeness_data = pd.DataFrame({
        'column': sales_df.columns,
        'completeness': [1 - (sales_df[col].isnull().sum() / len(sales_df)) for col in sales_df.columns]
    })
    completeness_chart = chart_builder.create_chart(
        completeness_data, ChartType.BAR, 'column', 'completeness',
        title='Data Completeness by Column'
    )
    chart_builder.save_chart(completeness_chart, 'output/data_completeness.png')
    logger.info("Created data completeness chart")
    
    # Example 5: Customer Analysis
    logger.info("Example 5: Customer analysis")
    
    # Customer segment distribution
    segment_dist = customer_df['customer_segment'].value_counts().reset_index()
    segment_dist.columns = ['segment', 'count']
    segment_chart = chart_builder.create_chart(
        segment_dist, ChartType.DONUT, 'segment', 'count',
        title='Customer Segment Distribution'
    )
    chart_builder.save_chart(segment_chart, 'output/customer_segments.png')
    logger.info("Created customer segment chart")
    
    # Age distribution
    age_chart = chart_builder.create_chart(
        customer_df, ChartType.HISTOGRAM, 'age',
        title='Customer Age Distribution'
    )
    chart_builder.save_chart(age_chart, 'output/customer_age_distribution.png')
    logger.info("Created customer age distribution chart")
    
    # City distribution
    city_dist = customer_df['city'].value_counts().head(10).reset_index()
    city_dist.columns = ['city', 'count']
    city_chart = chart_builder.create_chart(
        city_dist, ChartType.BAR, 'city', 'count',
        title='Top 10 Cities by Customer Count'
    )
    chart_builder.save_chart(city_chart, 'output/top_cities.png')
    logger.info("Created top cities chart")
    
    logger.info("Basic visualization example completed!")


def advanced_visualization_example():
    """Advanced visualization example with reports and dashboards"""
    logger.info("Starting advanced visualization example")
    
    # Load data
    extractor = DataExtractor()
    sales_df = extractor.from_file('data/raw/sales_data.csv')
    customer_df = extractor.from_file('data/raw/customer_data.csv')
    
    # Example 1: Generate comprehensive reports
    logger.info("Example 1: Generating comprehensive reports")
    
    report_generator = ReportGenerator()
    
    # Data quality report
    quality_checker = DataQualityChecker()
    quality_report = quality_checker.check_data(sales_df, "sales_data")
    
    quality_report_data = report_generator.generate_report(
        sales_df, ReportType.DATA_QUALITY, "Sales Data Quality Report"
    )
    report_generator.save_report(quality_report_data, 'sales_quality_report')
    report_generator.generate_html_report(quality_report_data, 'sales_quality_report.html')
    logger.info("Generated data quality report")
    
    # Data profile report
    profiler = DataProfiler()
    profile_report = profiler.profile(sales_df, "sales_data")
    
    profile_report_data = report_generator.generate_report(
        sales_df, ReportType.DATA_PROFILE, "Sales Data Profile Report"
    )
    report_generator.save_report(profile_report_data, 'sales_profile_report')
    report_generator.generate_html_report(profile_report_data, 'sales_profile_report.html')
    logger.info("Generated data profile report")
    
    # Summary statistics report
    summary_report = report_generator.generate_report(
        sales_df, ReportType.SUMMARY_STATISTICS, "Sales Data Summary Report"
    )
    report_generator.save_report(summary_report, 'sales_summary_report')
    report_generator.generate_html_report(summary_report, 'sales_summary_report.html')
    logger.info("Generated summary statistics report")
    
    # Example 2: Create interactive dashboard
    logger.info("Example 2: Creating interactive dashboard")
    
    dashboard = DashboardBuilder("Sales Analytics Dashboard")
    
    # Add filters
    dashboard.add_filter('dropdown', 'region', 'Filter by Region')
    dashboard.add_filter('dropdown', 'product_category', 'Filter by Category')
    
    # Add metrics
    dashboard.add_metric('total_sales', f"${sales_df['total_amount'].sum():,.2f}", 'Total Sales')
    dashboard.add_metric('total_orders', len(sales_df), 'Total Orders')
    dashboard.add_metric('avg_order_value', f"${sales_df['total_amount'].mean():.2f}", 'Average Order Value')
    dashboard.add_metric('unique_customers', sales_df['customer_id'].nunique(), 'Unique Customers')
    
    # Add charts
    chart_builder = ChartBuilder(style="plotly")
    
    # Sales by region
    region_sales = sales_df.groupby('region')['total_amount'].sum().reset_index()
    region_chart = chart_builder.create_chart(
        region_sales, ChartType.BAR, 'region', 'total_amount',
        title='Sales by Region'
    )
    dashboard.add_chart(ChartType.BAR, 'region', 'total_amount', 'Sales by Region')
    
    # Sales by category
    category_sales = sales_df.groupby('product_category')['total_amount'].sum().reset_index()
    dashboard.add_chart(ChartType.PIE, 'product_category', 'total_amount', 'Sales by Category')
    
    # Time series
    sales_df['date'] = pd.to_datetime(sales_df['date'])
    daily_sales = sales_df.groupby('date')['total_amount'].sum().reset_index()
    dashboard.add_chart(ChartType.LINE, 'date', 'total_amount', 'Daily Sales Trend')
    
    # Add data table
    dashboard.add_table('Sales Data Sample')
    
    # Create sample dashboard
    sample_dashboard = dashboard.create_sample_dashboard(sales_df)
    
    logger.info("Interactive dashboard created")
    
    # Example 3: Export management
    logger.info("Example 3: Export management")
    
    export_manager = ExportManager()
    
    # Export charts
    charts_to_export = [
        {'chart': region_chart, 'title': 'Sales by Region'},
        {'chart': category_chart, 'title': 'Sales by Category'}
    ]
    
    exported_files = export_manager.export_multiple_charts(
        charts_to_export, 'sales_analysis', 'png'
    )
    logger.info(f"Exported {len(exported_files)} charts")
    
    # Export data
    export_manager.export_dataframe(sales_df, 'sales_data_export', 'csv')
    export_manager.export_dataframe(sales_df, 'sales_data_export', 'excel')
    export_manager.export_dataframe(sales_df, 'sales_data_export', 'json')
    logger.info("Exported sales data in multiple formats")
    
    # Export reports
    export_manager.export_report(quality_report_data, 'quality_report', 'json')
    export_manager.export_report(quality_report_data, 'quality_report', 'html')
    logger.info("Exported quality report")
    
    # Create zip export
    all_files = exported_files + [
        'output/sales_data_export.csv',
        'output/sales_data_export.xlsx',
        'output/sales_data_export.json',
        'output/quality_report.json',
        'output/quality_report.html'
    ]
    
    zip_file = export_manager.create_zip_export(all_files, 'sales_analysis_export')
    logger.info(f"Created zip export: {zip_file}")
    
    # Get export summary
    export_summary = export_manager.get_export_summary(all_files)
    logger.info(f"Export summary: {export_summary}")
    
    # Example 4: Custom visualizations
    logger.info("Example 4: Custom visualizations")
    
    # Create custom report with specific charts
    custom_config = {
        'charts': [
            {
                'type': 'bar',
                'x': 'region',
                'y': 'total_amount',
                'title': 'Regional Sales Performance',
                'name': 'regional_sales'
            },
            {
                'type': 'scatter',
                'x': 'unit_price',
                'y': 'quantity',
                'title': 'Price vs Quantity Analysis',
                'name': 'price_quantity'
            },
            {
                'type': 'histogram',
                'x': 'total_amount',
                'title': 'Order Value Distribution',
                'name': 'order_distribution'
            }
        ]
    }
    
    custom_report = report_generator.generate_report(
        sales_df, ReportType.CUSTOM, "Custom Sales Analysis Report",
        config=custom_config
    )
    report_generator.save_report(custom_report, 'custom_sales_report')
    report_generator.generate_html_report(custom_report, 'custom_sales_report.html')
    logger.info("Generated custom report")
    
    logger.info("Advanced visualization example completed!")


def dashboard_example():
    """Interactive dashboard example"""
    logger.info("Starting interactive dashboard example")
    
    # Load data
    extractor = DataExtractor()
    sales_df = extractor.from_file('data/raw/sales_data.csv')
    
    # Create dashboard
    dashboard = DashboardBuilder("Sales Performance Dashboard")
    
    # Add components
    dashboard.add_filter('dropdown', 'region', 'Select Region')
    dashboard.add_filter('dropdown', 'product_category', 'Select Category')
    dashboard.add_metric('total_sales', f"${sales_df['total_amount'].sum():,.2f}", 'Total Sales')
    dashboard.add_metric('total_orders', len(sales_df), 'Total Orders')
    dashboard.add_chart(ChartType.BAR, 'region', 'total_amount', 'Sales by Region')
    dashboard.add_chart(ChartType.PIE, 'product_category', 'total_amount', 'Sales by Category')
    dashboard.add_table('Sales Data')
    
    # Note: To actually run the dashboard, uncomment the following line:
    # dashboard.run(sales_df, layout="grid", port=8050)
    
    logger.info("Dashboard created (not started - uncomment dashboard.run() to start)")


if __name__ == "__main__":
    # Create necessary directories
    os.makedirs("logs", exist_ok=True)
    os.makedirs("output", exist_ok=True)
    
    # Run basic example
    main()
    
    # Run advanced example
    advanced_visualization_example()
    
    # Run dashboard example
    dashboard_example()
