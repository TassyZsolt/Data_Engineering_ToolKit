"""
Command Line Interface for the Data Engineering Toolkit
"""

import click
import sys
import os
from pathlib import Path
from loguru import logger

# Add src to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.pipeline import DataExtractor, DataTransformer, DataLoader, ETLPipeline
from src.validation import DataQualityChecker, DataProfiler
from src.visualization import ChartBuilder, ChartType, ReportGenerator, ReportType
from src.database import DatabaseManager
from examples.sample_data import save_sample_data


@click.group()
@click.option('--verbose', '-v', is_flag=True, help='Enable verbose logging')
@click.option('--log-file', help='Log file path')
def cli(verbose, log_file):
    """Data Engineering Toolkit CLI"""
    # Configure logging
    if verbose:
        logger.remove()
        logger.add(sys.stderr, level="DEBUG")
    
    if log_file:
        logger.add(log_file, rotation="1 day", retention="7 days")


@cli.command()
@click.option('--output-dir', default='data/raw', help='Output directory for sample data')
def generate_sample_data(output_dir):
    """Generate sample data for testing and examples"""
    click.echo("Generating sample data...")
    
    # Create output directory
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    # Generate sample data
    save_sample_data()
    
    click.echo(f"Sample data generated in {output_dir}/")
    click.echo("Files created:")
    click.echo("- sales_data.csv")
    click.echo("- customer_data.csv")
    click.echo("- product_data.csv")
    click.echo("- employee_data.csv")
    click.echo("- timeseries_data.csv")


@cli.command()
@click.argument('input_file')
@click.option('--output-file', help='Output file path')
@click.option('--clean', is_flag=True, help='Clean the data')
@click.option('--validate', is_flag=True, help='Validate data quality')
def process_data(input_file, output_file, clean, validate):
    """Process data file with cleaning and validation"""
    click.echo(f"Processing {input_file}...")
    
    # Extract data
    extractor = DataExtractor()
    df = extractor.from_file(input_file)
    click.echo(f"Loaded {len(df)} rows, {len(df.columns)} columns")
    
    # Clean data
    if clean:
        transformer = DataTransformer()
        df = transformer.clean(df)
        click.echo("Data cleaned")
    
    # Validate data
    if validate:
        quality_checker = DataQualityChecker()
        report = quality_checker.check_data(df, "processed_data")
        click.echo(f"Data quality: {report.overall_status}")
    
    # Save output
    if output_file:
        loader = DataLoader()
        loader.to_file(df, output_file)
        click.echo(f"Data saved to {output_file}")
    else:
        click.echo("No output file specified")


@cli.command()
@click.argument('input_file')
@click.option('--output-dir', default='output', help='Output directory for charts')
@click.option('--chart-type', type=click.Choice(['bar', 'line', 'scatter', 'histogram', 'pie']), 
              default='bar', help='Chart type')
@click.option('--x-column', help='X-axis column')
@click.option('--y-column', help='Y-axis column')
def create_chart(input_file, output_dir, chart_type, x_column, y_column):
    """Create a chart from data file"""
    click.echo(f"Creating {chart_type} chart from {input_file}...")
    
    # Load data
    extractor = DataExtractor()
    df = extractor.from_file(input_file)
    
    # Create chart
    chart_builder = ChartBuilder()
    chart_type_enum = ChartType(chart_type)
    
    chart = chart_builder.create_chart(
        df, chart_type_enum, x_column, y_column,
        title=f"{chart_type.title()} Chart"
    )
    
    # Save chart
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    output_file = f"{output_dir}/{chart_type}_chart.png"
    chart_builder.save_chart(chart, output_file)
    
    click.echo(f"Chart saved to {output_file}")


@cli.command()
@click.argument('input_file')
@click.option('--output-dir', default='output', help='Output directory for reports')
@click.option('--report-type', type=click.Choice(['quality', 'profile', 'summary']), 
              default='quality', help='Report type')
def generate_report(input_file, output_dir, report_type):
    """Generate a data report"""
    click.echo(f"Generating {report_type} report from {input_file}...")
    
    # Load data
    extractor = DataExtractor()
    df = extractor.from_file(input_file)
    
    # Generate report
    report_generator = ReportGenerator()
    
    if report_type == 'quality':
        report = report_generator.generate_report(df, ReportType.DATA_QUALITY, "Data Quality Report")
    elif report_type == 'profile':
        report = report_generator.generate_report(df, ReportType.DATA_PROFILE, "Data Profile Report")
    elif report_type == 'summary':
        report = report_generator.generate_report(df, ReportType.SUMMARY_STATISTICS, "Summary Report")
    
    # Save report
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    report_generator.save_report(report, f"{report_type}_report")
    report_generator.generate_html_report(report, f"{report_type}_report.html")
    
    click.echo(f"Report saved to {output_dir}/")


@cli.command()
@click.option('--connection', default='sqlite', help='Database connection name')
@click.option('--query', help='SQL query to execute')
@click.option('--output-file', help='Output file for query results')
def query_database(connection, query, output_file):
    """Execute SQL query on database"""
    if not query:
        click.echo("Error: --query option is required")
        return
    
    click.echo(f"Executing query on {connection} database...")
    
    # Execute query
    db_manager = DatabaseManager()
    result = db_manager.execute_query(query, connection)
    
    click.echo(f"Query returned {len(result)} rows")
    
    # Save results
    if output_file:
        loader = DataLoader()
        loader.to_file(result, output_file)
        click.echo(f"Results saved to {output_file}")
    else:
        click.echo("Query results:")
        click.echo(result.head().to_string())


@cli.command()
@click.argument('pipeline_config')
@click.option('--output-dir', default='output', help='Output directory for pipeline results')
def run_pipeline(pipeline_config, output_dir):
    """Run ETL pipeline from configuration file"""
    click.echo(f"Running pipeline from {pipeline_config}...")
    
    # Load pipeline configuration
    import json
    with open(pipeline_config, 'r') as f:
        config = json.load(f)
    
    # Create pipeline
    pipeline = ETLPipeline(config.get('name', 'CLI Pipeline'), config.get('description', ''))
    
    # Add steps from config
    for step in config.get('steps', []):
        step_type = step.get('type')
        step_name = step.get('name')
        step_config = step.get('config', {})
        
        if step_type == 'extract':
            pipeline.add_extract_step(step_name, step_config)
        elif step_type == 'transform':
            pipeline.add_transform_step(step_name, step_config)
        elif step_type == 'load':
            pipeline.add_load_step(step_name, step_config)
    
    # Run pipeline
    results = pipeline.run()
    
    # Save results
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    import json
    with open(f"{output_dir}/pipeline_results.json", 'w') as f:
        json.dump(results, f, indent=2, default=str)
    
    click.echo(f"Pipeline completed: {results['success']}")
    click.echo(f"Results saved to {output_dir}/pipeline_results.json")


@cli.command()
@click.option('--host', default='127.0.0.1', help='Dashboard host')
@click.option('--port', default=8050, help='Dashboard port')
@click.option('--data-file', help='Data file to load in dashboard')
def start_dashboard(host, port, data_file):
    """Start interactive dashboard"""
    click.echo(f"Starting dashboard on {host}:{port}...")
    
    # Load data if specified
    if data_file:
        extractor = DataExtractor()
        df = extractor.from_file(data_file)
    else:
        # Use sample data
        try:
            extractor = DataExtractor()
            df = extractor.from_file('data/raw/sales_data.csv')
        except FileNotFoundError:
            click.echo("Error: No data file found. Please generate sample data first or specify --data-file")
            return
    
    # Create and run dashboard
    from src.visualization import DashboardBuilder, ChartType
    
    dashboard = DashboardBuilder("Data Engineering Dashboard")
    dashboard.create_sample_dashboard(df)
    
    click.echo(f"Dashboard starting at http://{host}:{port}")
    dashboard.run(df, host=host, port=port, debug=False)


@cli.command()
def test_connections():
    """Test database connections"""
    click.echo("Testing database connections...")
    
    db_manager = DatabaseManager()
    
    connections = ['sqlite', 'postgres', 'mysql']
    for conn in connections:
        try:
            success = db_manager.test_connection(conn)
            status = "✓" if success else "✗"
            click.echo(f"{conn}: {status}")
        except Exception as e:
            click.echo(f"{conn}: ✗ ({str(e)})")


def main():
    """Main CLI entry point"""
    cli()


if __name__ == '__main__':
    main()
