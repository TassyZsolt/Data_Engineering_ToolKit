"""
Examples module for the data engineering project
"""

from .sample_data import generate_sales_data, generate_customer_data, generate_product_data
from .basic_etl_example import main as run_basic_etl
from .database_example import main as run_database_example
from .visualization_example import main as run_visualization_example

__all__ = [
    "generate_sales_data", "generate_customer_data", "generate_product_data",
    "run_basic_etl", "run_database_example", "run_visualization_example"
]
