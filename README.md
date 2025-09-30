# Data Engineering Toolkit

A comprehensive Python toolkit for data engineering, manipulation, and analysis with built-in support for ETL pipelines, data quality checks, SQL operations, and visualization.

## 🚀 Features

### Core Components

- **ETL Pipeline Framework**: Complete Extract, Transform, Load pipeline orchestration
- **Data Quality & Validation**: Comprehensive data quality checks and validation framework
- **Database Operations**: Multi-database support with connection pooling and query builders
- **Data Visualization**: Interactive charts, reports, and dashboards
- **Configuration Management**: Flexible configuration system with environment support

### Key Capabilities

- **Data Extraction**: Support for files (CSV, Excel, JSON, Parquet), databases (PostgreSQL, MySQL, SQLite), and APIs
- **Data Transformation**: Cleaning, validation, aggregation, enrichment, and custom transformations
- **Data Loading**: Multiple output formats and destinations
- **Quality Assurance**: Automated data quality checks, profiling, and anomaly detection
- **Visualization**: Static and interactive charts, comprehensive reports, and dashboards
- **SQL Operations**: Query builders, connection management, and ORM models

## 📦 Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd data-engineering-toolkit
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables (optional):
```bash
cp .env.example .env
# Edit .env with your configuration
```

## 🏗️ Project Structure

```
data-engineering-toolkit/
├── src/
│   ├── config/                 # Configuration management
│   ├── pipeline/               # ETL pipeline components
│   ├── database/               # Database utilities and models
│   ├── validation/             # Data quality and validation
│   └── visualization/          # Charts, reports, and dashboards
├── examples/                   # Example scripts and sample data
├── data/                       # Data directories
│   ├── raw/                    # Raw data files
│   └── processed/              # Processed data files
├── output/                     # Generated outputs
├── logs/                       # Log files
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## 🚀 Quick Start

### 1. Generate Sample Data

```python
from examples.sample_data import save_sample_data

# Generate sample datasets
save_sample_data()
```

### 2. Basic ETL Pipeline

```python
from src.pipeline import DataExtractor, DataTransformer, DataLoader

# Extract data
extractor = DataExtractor()
df = extractor.from_file('data/raw/sales_data.csv')

# Transform data
transformer = DataTransformer()
cleaned_df = transformer.clean(df)
aggregated_df = transformer.aggregate(
    cleaned_df, 
    groupby_columns=['region', 'product_category'],
    aggregations={'total_amount': 'sum', 'quantity': 'sum'}
)

# Load data
loader = DataLoader()
loader.to_file(aggregated_df, 'data/processed/sales_aggregated.csv')
```

### 3. Data Quality Checks

```python
from src.validation import DataQualityChecker

# Run quality checks
quality_checker = DataQualityChecker()
report = quality_checker.check_data(df, "sales_data")

print(f"Data quality status: {report.overall_status}")
```

### 4. Database Operations

```python
from src.database import DatabaseManager, SQLExecutor

# Initialize database
db_manager = DatabaseManager()
sql_executor = SQLExecutor(db_manager)

# Query data
results = sql_executor.select('sales_data', limit=100)

# Insert data
sql_executor.insert('new_table', [{'column': 'value'}])
```

### 5. Data Visualization

```python
from src.visualization import ChartBuilder, ChartType

# Create charts
chart_builder = ChartBuilder()
chart = chart_builder.create_chart(
    df, ChartType.BAR, 'region', 'total_amount',
    title='Sales by Region'
)

# Save chart
chart_builder.save_chart(chart, 'output/sales_by_region.png')
```

## 📊 Examples

### Complete ETL Pipeline

```python
from src.pipeline import ETLPipeline

# Create pipeline
pipeline = ETLPipeline("Sales ETL", "Process sales data")

# Add steps
pipeline.add_extract_step(
    "extract_sales",
    {'type': 'file', 'path': 'data/raw/sales_data.csv'}
)

pipeline.add_transform_step(
    "clean_data",
    {'type': 'clean', 'params': {'handle_missing': 'fill'}}
)

pipeline.add_load_step(
    "load_processed",
    {'type': 'file', 'path': 'data/processed/sales_clean.csv'}
)

# Run pipeline
results = pipeline.run()
```

### Data Quality Framework

```python
from src.validation import DataQualityChecker, DataProfiler

# Quality checks
quality_checker = DataQualityChecker()
quality_report = quality_checker.check_data(df, "sales_data")

# Data profiling
profiler = DataProfiler()
profile_report = profiler.profile(df, "sales_data")

# Detect anomalies
anomalies = profiler.detect_anomalies(profile_report)
```

### Interactive Dashboard

```python
from src.visualization import DashboardBuilder, ChartType

# Create dashboard
dashboard = DashboardBuilder("Sales Dashboard")

# Add components
dashboard.add_filter('dropdown', 'region', 'Select Region')
dashboard.add_metric('total_sales', f"${df['total_amount'].sum():,.2f}", 'Total Sales')
dashboard.add_chart(ChartType.BAR, 'region', 'total_amount', 'Sales by Region')

# Run dashboard
dashboard.run(df, port=8050)
```

## 🔧 Configuration

The toolkit uses a flexible configuration system. Create a `.env` file or set environment variables:

```bash
# Database Configuration
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=my_database
POSTGRES_USER=my_user
POSTGRES_PASSWORD=my_password

# Data Processing
CHUNK_SIZE=10000
MAX_WORKERS=4
NULL_THRESHOLD=0.1

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/data_engineering.log
```

## 📈 Supported Data Sources

### Input Sources
- **Files**: CSV, Excel, JSON, Parquet, Pickle
- **Databases**: PostgreSQL, MySQL, SQLite
- **APIs**: REST APIs with JSON responses

### Output Destinations
- **Files**: CSV, Excel, JSON, Parquet, Pickle
- **Databases**: All supported input databases
- **APIs**: REST API endpoints

## 🎨 Visualization Features

### Chart Types
- Line, Bar, Histogram, Scatter
- Box, Violin, Heatmap
- Pie, Donut, Area
- Correlation matrices
- Time series plots

### Report Types
- Data Quality Reports
- Data Profile Reports
- Summary Statistics
- Custom Reports

### Export Formats
- PNG, JPG, SVG (charts)
- HTML, PDF (reports)
- CSV, Excel, JSON (data)

## 🧪 Testing

Run the example scripts to test the toolkit:

```bash
# Generate sample data
python examples/sample_data.py

# Run basic ETL example
python examples/basic_etl_example.py

# Run database example
python examples/database_example.py

# Run visualization example
python examples/visualization_example.py
```

## 📚 API Documentation

### Pipeline Module

#### DataExtractor
- `from_file(file_path, **kwargs)`: Extract from file
- `from_database(query, connection_name, **kwargs)`: Extract from database
- `from_api(endpoint, **kwargs)`: Extract from API

#### DataTransformer
- `clean(df, **kwargs)`: Clean and standardize data
- `validate(df, **kwargs)`: Validate data quality
- `aggregate(df, groupby_columns, aggregations)`: Aggregate data
- `enrich(df, enrichment_rules)`: Enrich with additional data

#### DataLoader
- `to_file(df, file_path, **kwargs)`: Save to file
- `to_database(df, table_name, connection_name)`: Save to database
- `to_api(df, endpoint, **kwargs)`: Send to API

### Validation Module

#### DataQualityChecker
- `check_data(df, table_name, rules)`: Run quality checks
- `add_rule(rule)`: Add custom quality rule
- `create_custom_rule(name, description, check_function)`: Create custom rule

#### DataProfiler
- `profile(df, table_name)`: Generate data profile
- `detect_anomalies(profile)`: Detect data anomalies
- `compare_profiles(profile1, profile2)`: Compare profiles

### Database Module

#### DatabaseManager
- `get_connection(connection_name)`: Get database connection
- `execute_query(query, connection_name)`: Execute SQL query
- `test_connection(connection_name)`: Test connection

#### SQLExecutor
- `select(table_name, **kwargs)`: SELECT query
- `insert(table_name, data)`: INSERT data
- `update(table_name, data, where_conditions)`: UPDATE data
- `delete(table_name, where_conditions)`: DELETE data

### Visualization Module

#### ChartBuilder
- `create_chart(df, chart_type, x, y, **kwargs)`: Create chart
- `create_subplot(df, charts, rows, cols)`: Create subplot
- `save_chart(fig, filepath, format)`: Save chart

#### ReportGenerator
- `generate_report(df, report_type, title)`: Generate report
- `save_report(report, filename)`: Save report
- `generate_html_report(report, filename)`: Generate HTML report

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For questions, issues, or contributions:

1. Check the examples in the `examples/` directory
2. Review the API documentation above
3. Open an issue on GitHub
4. Check the logs in the `logs/` directory for debugging

## 🔄 Version History

- **v1.0.0**: Initial release with core ETL, validation, database, and visualization features

## 🎯 Roadmap

- [ ] Real-time data streaming support
- [ ] Machine learning integration
- [ ] Cloud storage connectors (S3, GCS, Azure)
- [ ] Advanced scheduling and orchestration
- [ ] Data lineage tracking
- [ ] Performance monitoring and metrics
- [ ] Web UI for pipeline management
- [ ] Additional visualization types
- [ ] Data catalog integration
- [ ] Advanced security features
