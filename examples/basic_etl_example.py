"""
Basic ETL Pipeline Example
Demonstrates how to use the data engineering toolkit for a simple ETL process
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
from datetime import datetime
from loguru import logger

# Import our data engineering modules
from src.pipeline import DataExtractor, DataTransformer, DataLoader, ETLPipeline
from src.validation import DataQualityChecker, DataProfiler
from src.visualization import ChartBuilder, ChartType, ReportGenerator, ReportType
from src.config import settings

# Configure logging
logger.add("logs/etl_example.log", rotation="1 day", retention="7 days")


def main():
    """Main ETL pipeline example"""
    logger.info("Starting basic ETL pipeline example")
    
    # Step 1: Extract data
    logger.info("Step 1: Extracting data")
    extractor = DataExtractor()
    
    # Extract sales data
    sales_df = extractor.from_file('data/raw/sales_data.csv')
    logger.info(f"Extracted sales data: {len(sales_df)} rows, {len(sales_df.columns)} columns")
    
    # Extract customer data
    customer_df = extractor.from_file('data/raw/customer_data.csv')
    logger.info(f"Extracted customer data: {len(customer_df)} rows, {len(customer_df.columns)} columns")
    
    # Step 2: Transform data
    logger.info("Step 2: Transforming data")
    transformer = DataTransformer()
    
    # Clean sales data
    sales_clean = transformer.clean(sales_df, handle_missing='fill', fill_value=0)
    logger.info(f"Cleaned sales data: {len(sales_clean)} rows")
    
    # Clean customer data
    customer_clean = transformer.clean(customer_df, handle_missing='drop')
    logger.info(f"Cleaned customer data: {len(customer_clean)} rows")
    
    # Enrich sales data with customer information
    sales_enriched = sales_clean.merge(
        customer_clean[['customer_id', 'age', 'gender', 'city', 'customer_segment']], 
        on='customer_id', 
        how='left'
    )
    logger.info(f"Enriched sales data: {len(sales_enriched)} rows")
    
    # Aggregate sales by region and category
    sales_aggregated = transformer.aggregate(
        sales_enriched,
        groupby_columns=['region', 'product_category'],
        aggregations={
            'total_amount': 'sum',
            'quantity': 'sum',
            'order_id': 'count'
        }
    )
    sales_aggregated.rename(columns={'order_id': 'order_count'}, inplace=True)
    logger.info(f"Aggregated sales data: {len(sales_aggregated)} rows")
    
    # Step 3: Data Quality Checks
    logger.info("Step 3: Running data quality checks")
    quality_checker = DataQualityChecker()
    
    # Check sales data quality
    sales_quality_report = quality_checker.check_data(sales_enriched, "sales_enriched")
    logger.info(f"Sales data quality: {sales_quality_report.overall_status}")
    
    # Check aggregated data quality
    aggregated_quality_report = quality_checker.check_data(sales_aggregated, "sales_aggregated")
    logger.info(f"Aggregated data quality: {aggregated_quality_report.overall_status}")
    
    # Step 4: Data Profiling
    logger.info("Step 4: Generating data profiles")
    profiler = DataProfiler()
    
    sales_profile = profiler.profile(sales_enriched, "sales_enriched")
    logger.info(f"Sales data profile generated: {sales_profile.get_summary()}")
    
    # Step 5: Load data
    logger.info("Step 5: Loading processed data")
    loader = DataLoader()
    
    # Save processed data
    loader.to_file(sales_enriched, 'data/processed/sales_enriched.csv')
    loader.to_file(sales_aggregated, 'data/processed/sales_aggregated.csv')
    
    # Save quality reports
    loader.to_file(
        pd.DataFrame(sales_quality_report.to_dict()['results']), 
        'data/processed/sales_quality_report.csv'
    )
    
    logger.info("Data loading completed")
    
    # Step 6: Generate visualizations
    logger.info("Step 6: Generating visualizations")
    chart_builder = ChartBuilder()
    
    # Sales by region
    region_sales = sales_aggregated.groupby('region')['total_amount'].sum().reset_index()
    region_chart = chart_builder.create_chart(
        region_sales, ChartType.BAR, 'region', 'total_amount',
        title='Total Sales by Region'
    )
    chart_builder.save_chart(region_chart, 'output/sales_by_region.png')
    
    # Sales by category
    category_sales = sales_aggregated.groupby('product_category')['total_amount'].sum().reset_index()
    category_chart = chart_builder.create_chart(
        category_sales, ChartType.PIE, 'product_category', 'total_amount',
        title='Sales Distribution by Category'
    )
    chart_builder.save_chart(category_chart, 'output/sales_by_category.png')
    
    # Time series of sales
    sales_enriched['date'] = pd.to_datetime(sales_enriched['date'])
    daily_sales = sales_enriched.groupby('date')['total_amount'].sum().reset_index()
    timeseries_chart = chart_builder.create_chart(
        daily_sales, ChartType.LINE, 'date', 'total_amount',
        title='Daily Sales Trend'
    )
    chart_builder.save_chart(timeseries_chart, 'output/daily_sales_trend.png')
    
    logger.info("Visualizations generated")
    
    # Step 7: Generate comprehensive report
    logger.info("Step 7: Generating comprehensive report")
    report_generator = ReportGenerator()
    
    # Generate data quality report
    quality_report = report_generator.generate_report(
        sales_enriched, ReportType.DATA_QUALITY, "Sales Data Quality Report"
    )
    report_generator.save_report(quality_report, 'sales_quality_report')
    report_generator.generate_html_report(quality_report, 'sales_quality_report.html')
    
    # Generate data profile report
    profile_report = report_generator.generate_report(
        sales_enriched, ReportType.DATA_PROFILE, "Sales Data Profile Report"
    )
    report_generator.save_report(profile_report, 'sales_profile_report')
    report_generator.generate_html_report(profile_report, 'sales_profile_report.html')
    
    logger.info("Reports generated")
    
    # Step 8: Summary
    logger.info("ETL Pipeline completed successfully!")
    logger.info(f"Processed {len(sales_enriched)} sales records")
    logger.info(f"Generated {len(sales_aggregated)} aggregated records")
    logger.info(f"Data quality status: {sales_quality_report.overall_status}")
    logger.info("Output files:")
    logger.info("- data/processed/sales_enriched.csv")
    logger.info("- data/processed/sales_aggregated.csv")
    logger.info("- data/processed/sales_quality_report.csv")
    logger.info("- output/sales_by_region.png")
    logger.info("- output/sales_by_category.png")
    logger.info("- output/daily_sales_trend.png")
    logger.info("- output/sales_quality_report.html")
    logger.info("- output/sales_profile_report.html")


def advanced_etl_pipeline_example():
    """Advanced ETL pipeline using the pipeline orchestration"""
    logger.info("Starting advanced ETL pipeline example")
    
    # Create ETL pipeline
    pipeline = ETLPipeline("Advanced Sales ETL", "Comprehensive sales data processing pipeline")
    
    # Add extraction step
    pipeline.add_extract_step(
        "extract_sales_data",
        {
            'type': 'file',
            'path': 'data/raw/sales_data.csv'
        },
        "Extract sales data from CSV file"
    )
    
    # Add transformation steps
    pipeline.add_transform_step(
        "clean_sales_data",
        {
            'type': 'clean',
            'params': {
                'handle_missing': 'fill',
                'fill_value': 0,
                'remove_duplicates': True
            }
        },
        "Clean and standardize sales data"
    )
    
    pipeline.add_transform_step(
        "aggregate_sales",
        {
            'type': 'aggregate',
            'params': {
                'groupby_columns': ['region', 'product_category'],
                'aggregations': {
                    'total_amount': 'sum',
                    'quantity': 'sum',
                    'order_id': 'count'
                }
            }
        },
        "Aggregate sales by region and category"
    )
    
    # Add loading step
    pipeline.add_load_step(
        "load_processed_data",
        {
            'type': 'file',
            'path': 'data/processed/sales_aggregated_advanced.csv'
        },
        "Load processed data to CSV file"
    )
    
    # Validate pipeline
    validation_errors = pipeline.validate_pipeline()
    if validation_errors:
        logger.error(f"Pipeline validation errors: {validation_errors}")
        return
    
    # Run pipeline
    results = pipeline.run()
    
    # Log results
    logger.info(f"Pipeline execution completed: {results['success']}")
    logger.info(f"Total duration: {results['duration']:.2f} seconds")
    
    for step_result in results['steps']:
        logger.info(f"Step '{step_result['name']}': {step_result['status']} ({step_result['duration']:.2f}s)")
    
    # Get pipeline summary
    summary = pipeline.get_pipeline_summary()
    logger.info(f"Pipeline summary: {summary}")


if __name__ == "__main__":
    # Create necessary directories
    os.makedirs("logs", exist_ok=True)
    os.makedirs("output", exist_ok=True)
    os.makedirs("data/processed", exist_ok=True)
    
    # Run basic example
    main()
    
    # Run advanced example
    advanced_etl_pipeline_example()
