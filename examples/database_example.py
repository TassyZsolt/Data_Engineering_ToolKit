"""
Database Operations Example
Demonstrates how to use the database utilities for SQL operations
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
from datetime import datetime
from loguru import logger

# Import our database modules
from src.database import DatabaseManager, QueryBuilder, SQLExecutor
from src.database.models import create_tables, create_sample_data
from src.pipeline import DataExtractor, DataLoader
from src.config import settings

# Configure logging
logger.add("logs/database_example.log", rotation="1 day", retention="7 days")


def main():
    """Main database operations example"""
    logger.info("Starting database operations example")
    
    # Initialize database manager
    db_manager = DatabaseManager()
    
    # Test connections
    logger.info("Testing database connections...")
    sqlite_ok = db_manager.test_connection('sqlite')
    logger.info(f"SQLite connection: {'✓' if sqlite_ok else '✗'}")
    
    # Create tables
    logger.info("Creating database tables...")
    create_tables('sqlite')
    logger.info("Database tables created")
    
    # Create sample data
    logger.info("Creating sample data...")
    create_sample_data()
    logger.info("Sample data created")
    
    # Initialize SQL executor
    sql_executor = SQLExecutor(db_manager)
    
    # Example 1: Basic CRUD operations
    logger.info("Example 1: Basic CRUD operations")
    
    # Insert sample data
    sample_data = [
        {
            'name': 'test_file_source',
            'source_type': 'file',
            'connection_string': '/path/to/test.csv',
            'config': '{"delimiter": ","}'
        },
        {
            'name': 'test_api_source',
            'source_type': 'api',
            'connection_string': 'https://api.example.com',
            'config': '{"headers": {"Authorization": "Bearer token"}}'
        }
    ]
    
    rows_inserted = sql_executor.insert('data_sources', sample_data, 'sqlite')
    logger.info(f"Inserted {rows_inserted} data sources")
    
    # Query data
    data_sources = sql_executor.select('data_sources', connection_name='sqlite')
    logger.info(f"Retrieved {len(data_sources)} data sources")
    logger.info(f"Data sources: {data_sources['name'].tolist()}")
    
    # Update data
    rows_updated = sql_executor.update(
        'data_sources',
        {'is_active': False},
        {'name': 'test_file_source'},
        'sqlite'
    )
    logger.info(f"Updated {rows_updated} data sources")
    
    # Example 2: Query Builder
    logger.info("Example 2: Using Query Builder")
    
    # Build complex query
    query_builder = QueryBuilder('data_sources')
    query = (query_builder
             .select('name', 'source_type', 'is_active')
             .where('is_active = True')
             .order_by('name', 'ASC')
             .build())
    
    logger.info(f"Built query: {query}")
    
    # Execute query
    result = db_manager.execute_query(query, 'sqlite')
    logger.info(f"Query result: {len(result)} rows")
    
    # Example 3: Advanced queries
    logger.info("Example 3: Advanced queries")
    
    # Get table statistics
    table_stats = sql_executor.get_table_stats('data_sources', 'sqlite')
    logger.info(f"Table stats: {table_stats}")
    
    # Get distinct values
    distinct_types = sql_executor.get_distinct_values('data_sources', 'source_type', 'sqlite')
    logger.info(f"Distinct source types: {distinct_types}")
    
    # Get count with conditions
    active_count = sql_executor.get_count(
        'data_sources',
        {'is_active': True},
        'sqlite'
    )
    logger.info(f"Active data sources count: {active_count}")
    
    # Example 4: Working with CSV data
    logger.info("Example 4: Working with CSV data")
    
    # Load sales data into database
    extractor = DataExtractor()
    sales_df = extractor.from_file('data/raw/sales_data.csv')
    
    # Create table from DataFrame
    db_manager.create_table_from_dataframe(sales_df, 'sales_data', 'sqlite')
    
    # Load data into table
    loader = DataLoader()
    success = loader.to_database(sales_df, 'sales_data', 'sqlite', if_exists='replace')
    logger.info(f"Sales data loaded to database: {'✓' if success else '✗'}")
    
    # Query sales data
    sales_query = """
    SELECT 
        region,
        product_category,
        COUNT(*) as order_count,
        SUM(total_amount) as total_sales,
        AVG(total_amount) as avg_order_value
    FROM sales_data 
    GROUP BY region, product_category
    ORDER BY total_sales DESC
    LIMIT 10
    """
    
    sales_summary = db_manager.execute_query(sales_query, 'sqlite')
    logger.info(f"Sales summary: {len(sales_summary)} rows")
    logger.info(f"Top regions by sales: {sales_summary.head()}")
    
    # Example 5: Data validation queries
    logger.info("Example 5: Data validation queries")
    
    # Check for null values
    null_check_query = """
    SELECT 
        column_name,
        COUNT(*) as total_rows,
        SUM(CASE WHEN column_value IS NULL THEN 1 ELSE 0 END) as null_count
    FROM (
        SELECT 'order_id' as column_name, order_id as column_value FROM sales_data
        UNION ALL
        SELECT 'customer_id' as column_name, customer_id as column_value FROM sales_data
        UNION ALL
        SELECT 'total_amount' as column_name, total_amount as column_value FROM sales_data
    ) t
    GROUP BY column_name
    """
    
    # Note: The above query is simplified. In practice, you'd use pandas or a more sophisticated approach
    null_counts = sales_df.isnull().sum()
    logger.info(f"Null value counts: {null_counts.to_dict()}")
    
    # Check for duplicates
    duplicate_count = sales_df.duplicated().sum()
    logger.info(f"Duplicate rows: {duplicate_count}")
    
    # Example 6: Performance analysis
    logger.info("Example 6: Performance analysis")
    
    # Time a complex query
    start_time = datetime.now()
    
    performance_query = """
    SELECT 
        region,
        product_category,
        DATE(date) as order_date,
        COUNT(*) as daily_orders,
        SUM(total_amount) as daily_sales
    FROM sales_data
    GROUP BY region, product_category, DATE(date)
    HAVING daily_orders > 5
    ORDER BY daily_sales DESC
    """
    
    performance_result = db_manager.execute_query(performance_query, 'sqlite')
    end_time = datetime.now()
    
    query_duration = (end_time - start_time).total_seconds()
    logger.info(f"Performance query executed in {query_duration:.3f} seconds")
    logger.info(f"Performance result: {len(performance_result)} rows")
    
    # Example 7: Data export
    logger.info("Example 7: Data export")
    
    # Export query results to CSV
    sales_summary.to_csv('data/processed/sales_summary.csv', index=False)
    logger.info("Sales summary exported to CSV")
    
    # Export to JSON
    sales_summary.to_json('data/processed/sales_summary.json', orient='records', date_format='iso')
    logger.info("Sales summary exported to JSON")
    
    # Example 8: Database maintenance
    logger.info("Example 8: Database maintenance")
    
    # List all tables
    tables = db_manager.list_tables('sqlite')
    logger.info(f"Database tables: {tables}")
    
    # Get table information
    for table in tables:
        table_info = db_manager.get_table_info(table, 'sqlite')
        logger.info(f"Table '{table}' info: {len(table_info)} columns")
    
    logger.info("Database operations example completed successfully!")


def advanced_database_example():
    """Advanced database operations example"""
    logger.info("Starting advanced database operations example")
    
    db_manager = DatabaseManager()
    sql_executor = SQLExecutor(db_manager)
    
    # Example 1: Complex joins and aggregations
    logger.info("Example 1: Complex joins and aggregations")
    
    # Load multiple datasets
    extractor = DataExtractor()
    sales_df = extractor.from_file('data/raw/sales_data.csv')
    customer_df = extractor.from_file('data/raw/customer_data.csv')
    
    # Load into database
    loader = DataLoader()
    loader.to_database(sales_df, 'sales_data', 'sqlite', if_exists='replace')
    loader.to_database(customer_df, 'customer_data', 'sqlite', if_exists='replace')
    
    # Complex join query
    complex_query = """
    SELECT 
        s.region,
        s.product_category,
        c.customer_segment,
        COUNT(*) as order_count,
        SUM(s.total_amount) as total_sales,
        AVG(s.total_amount) as avg_order_value,
        COUNT(DISTINCT s.customer_id) as unique_customers
    FROM sales_data s
    LEFT JOIN customer_data c ON s.customer_id = c.customer_id
    GROUP BY s.region, s.product_category, c.customer_segment
    HAVING order_count > 10
    ORDER BY total_sales DESC
    """
    
    complex_result = db_manager.execute_query(complex_query, 'sqlite')
    logger.info(f"Complex query result: {len(complex_result)} rows")
    
    # Example 2: Window functions
    logger.info("Example 2: Window functions")
    
    window_query = """
    SELECT 
        customer_id,
        date,
        total_amount,
        SUM(total_amount) OVER (PARTITION BY customer_id ORDER BY date) as running_total,
        ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY total_amount DESC) as order_rank,
        AVG(total_amount) OVER (PARTITION BY customer_id) as customer_avg_order
    FROM sales_data
    ORDER BY customer_id, date
    LIMIT 20
    """
    
    window_result = db_manager.execute_query(window_query, 'sqlite')
    logger.info(f"Window function result: {len(window_result)} rows")
    
    # Example 3: Data quality checks with SQL
    logger.info("Example 3: Data quality checks with SQL")
    
    quality_checks = [
        {
            'name': 'null_check',
            'query': 'SELECT COUNT(*) as null_count FROM sales_data WHERE order_id IS NULL',
            'expected': 0
        },
        {
            'name': 'negative_amounts',
            'query': 'SELECT COUNT(*) as negative_count FROM sales_data WHERE total_amount < 0',
            'expected': 0
        },
        {
            'name': 'future_dates',
            'query': "SELECT COUNT(*) as future_count FROM sales_data WHERE date > '2024-01-01'",
            'expected': 0
        }
    ]
    
    for check in quality_checks:
        result = db_manager.execute_query(check['query'], 'sqlite')
        actual = result.iloc[0, 0]
        status = "✓" if actual == check['expected'] else "✗"
        logger.info(f"Quality check '{check['name']}': {status} (expected: {check['expected']}, actual: {actual})")
    
    # Example 4: Data transformation with SQL
    logger.info("Example 4: Data transformation with SQL")
    
    transformation_query = """
    CREATE TABLE sales_transformed AS
    SELECT 
        order_id,
        date,
        customer_id,
        product_category,
        region,
        total_amount,
        CASE 
            WHEN total_amount < 50 THEN 'Low'
            WHEN total_amount < 200 THEN 'Medium'
            ELSE 'High'
        END as order_size_category,
        CASE 
            WHEN strftime('%w', date) IN ('0', '6') THEN 'Weekend'
            ELSE 'Weekday'
        END as day_type,
        strftime('%Y-%m', date) as year_month
    FROM sales_data
    """
    
    # Execute transformation
    db_manager.execute_non_query(transformation_query, 'sqlite')
    logger.info("Data transformation completed")
    
    # Query transformed data
    transformed_result = sql_executor.select('sales_transformed', limit=10, connection_name='sqlite')
    logger.info(f"Transformed data sample: {len(transformed_result)} rows")
    
    logger.info("Advanced database operations example completed!")


if __name__ == "__main__":
    # Create necessary directories
    os.makedirs("logs", exist_ok=True)
    os.makedirs("data/processed", exist_ok=True)
    
    # Run basic example
    main()
    
    # Run advanced example
    advanced_database_example()
