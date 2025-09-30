"""
Sample data generation for demonstration purposes
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
from pathlib import Path
import json

# Create examples directory
Path("examples").mkdir(exist_ok=True)
Path("data").mkdir(exist_ok=True)
Path("data/raw").mkdir(exist_ok=True)
Path("data/processed").mkdir(exist_ok=True)


def generate_sales_data(n_records: int = 1000) -> pd.DataFrame:
    """Generate sample sales data"""
    np.random.seed(42)
    
    # Generate dates
    start_date = datetime(2023, 1, 1)
    dates = [start_date + timedelta(days=random.randint(0, 365)) for _ in range(n_records)]
    
    # Generate product categories
    categories = ['Electronics', 'Clothing', 'Books', 'Home & Garden', 'Sports', 'Toys']
    
    # Generate regions
    regions = ['North', 'South', 'East', 'West', 'Central']
    
    # Generate sales data
    data = {
        'order_id': [f'ORD-{i:06d}' for i in range(1, n_records + 1)],
        'date': dates,
        'customer_id': [f'CUST-{random.randint(1000, 9999)}' for _ in range(n_records)],
        'product_category': [random.choice(categories) for _ in range(n_records)],
        'product_name': [f'Product-{random.randint(1, 100)}' for _ in range(n_records)],
        'quantity': np.random.poisson(3, n_records),
        'unit_price': np.random.uniform(10, 500, n_records),
        'total_amount': 0,  # Will be calculated
        'region': [random.choice(regions) for _ in range(n_records)],
        'sales_rep': [f'Rep-{random.randint(1, 20)}' for _ in range(n_records)],
        'discount_percent': np.random.uniform(0, 20, n_records),
        'shipping_cost': np.random.uniform(5, 25, n_records)
    }
    
    df = pd.DataFrame(data)
    
    # Calculate total amount
    df['total_amount'] = (df['quantity'] * df['unit_price'] * (1 - df['discount_percent'] / 100)) + df['shipping_cost']
    
    # Add some missing values for demonstration
    missing_indices = random.sample(range(n_records), int(n_records * 0.05))
    df.loc[missing_indices, 'discount_percent'] = np.nan
    
    # Add some duplicates for demonstration
    duplicate_indices = random.sample(range(n_records), int(n_records * 0.02))
    df = pd.concat([df, df.iloc[duplicate_indices]], ignore_index=True)
    
    return df


def generate_customer_data(n_customers: int = 500) -> pd.DataFrame:
    """Generate sample customer data"""
    np.random.seed(42)
    
    # Generate customer data
    data = {
        'customer_id': [f'CUST-{i:04d}' for i in range(1000, 1000 + n_customers)],
        'first_name': [f'Customer{i}' for i in range(1, n_customers + 1)],
        'last_name': [f'LastName{i}' for i in range(1, n_customers + 1)],
        'email': [f'customer{i}@example.com' for i in range(1, n_customers + 1)],
        'phone': [f'+1-555-{random.randint(100, 999)}-{random.randint(1000, 9999)}' for _ in range(n_customers)],
        'age': np.random.normal(35, 12, n_customers).astype(int),
        'gender': [random.choice(['M', 'F', 'Other']) for _ in range(n_customers)],
        'city': [random.choice(['New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix', 'Philadelphia', 'San Antonio', 'San Diego', 'Dallas', 'San Jose']) for _ in range(n_customers)],
        'state': [random.choice(['NY', 'CA', 'IL', 'TX', 'AZ', 'PA', 'TX', 'CA', 'TX', 'CA']) for _ in range(n_customers)],
        'zip_code': [f'{random.randint(10000, 99999)}' for _ in range(n_customers)],
        'registration_date': [datetime(2023, 1, 1) + timedelta(days=random.randint(0, 365)) for _ in range(n_customers)],
        'customer_segment': [random.choice(['Premium', 'Standard', 'Basic']) for _ in range(n_customers)],
        'total_orders': np.random.poisson(5, n_customers),
        'total_spent': np.random.exponential(500, n_customers)
    }
    
    df = pd.DataFrame(data)
    
    # Ensure age is reasonable
    df['age'] = df['age'].clip(18, 80)
    
    # Add some missing values
    missing_indices = random.sample(range(n_customers), int(n_customers * 0.03))
    df.loc[missing_indices, 'phone'] = np.nan
    
    return df


def generate_product_data(n_products: int = 200) -> pd.DataFrame:
    """Generate sample product data"""
    np.random.seed(42)
    
    categories = ['Electronics', 'Clothing', 'Books', 'Home & Garden', 'Sports', 'Toys']
    brands = ['BrandA', 'BrandB', 'BrandC', 'BrandD', 'BrandE']
    
    data = {
        'product_id': [f'PROD-{i:04d}' for i in range(1, n_products + 1)],
        'product_name': [f'Product {i}' for i in range(1, n_products + 1)],
        'category': [random.choice(categories) for _ in range(n_products)],
        'brand': [random.choice(brands) for _ in range(n_products)],
        'price': np.random.uniform(10, 1000, n_products),
        'cost': 0,  # Will be calculated
        'weight': np.random.uniform(0.1, 50, n_products),
        'dimensions': [f"{random.randint(1, 100)}x{random.randint(1, 100)}x{random.randint(1, 100)}" for _ in range(n_products)],
        'color': [random.choice(['Red', 'Blue', 'Green', 'Black', 'White', 'Yellow', 'Purple', 'Orange']) for _ in range(n_products)],
        'size': [random.choice(['XS', 'S', 'M', 'L', 'XL', 'XXL', 'One Size']) for _ in range(n_products)],
        'stock_quantity': np.random.poisson(100, n_products),
        'reorder_level': np.random.poisson(20, n_products),
        'supplier': [f'Supplier-{random.randint(1, 10)}' for _ in range(n_products)],
        'created_date': [datetime(2023, 1, 1) + timedelta(days=random.randint(0, 365)) for _ in range(n_products)],
        'is_active': [random.choice([True, False]) for _ in range(n_products)]
    }
    
    df = pd.DataFrame(data)
    
    # Calculate cost (typically 60-80% of price)
    df['cost'] = df['price'] * np.random.uniform(0.6, 0.8, n_products)
    
    # Add some missing values
    missing_indices = random.sample(range(n_products), int(n_products * 0.02))
    df.loc[missing_indices, 'supplier'] = np.nan
    
    return df


def generate_employee_data(n_employees: int = 100) -> pd.DataFrame:
    """Generate sample employee data"""
    np.random.seed(42)
    
    departments = ['Sales', 'Marketing', 'Engineering', 'HR', 'Finance', 'Operations']
    positions = ['Manager', 'Senior', 'Junior', 'Intern', 'Director', 'VP']
    
    data = {
        'employee_id': [f'EMP-{i:04d}' for i in range(1, n_employees + 1)],
        'first_name': [f'Employee{i}' for i in range(1, n_employees + 1)],
        'last_name': [f'LastName{i}' for i in range(1, n_employees + 1)],
        'email': [f'emp{i}@company.com' for i in range(1, n_employees + 1)],
        'department': [random.choice(departments) for _ in range(n_employees)],
        'position': [random.choice(positions) for _ in range(n_employees)],
        'salary': np.random.normal(75000, 25000, n_employees),
        'hire_date': [datetime(2020, 1, 1) + timedelta(days=random.randint(0, 1460)) for _ in range(n_employees)],
        'manager_id': [f'EMP-{random.randint(1, 20):04d}' if random.random() > 0.2 else None for _ in range(n_employees)],
        'office_location': [random.choice(['New York', 'San Francisco', 'Chicago', 'Remote']) for _ in range(n_employees)],
        'years_experience': np.random.exponential(5, n_employees),
        'performance_rating': np.random.uniform(1, 5, n_employees),
        'is_active': [random.choice([True, False]) for _ in range(n_employees)]
    }
    
    df = pd.DataFrame(data)
    
    # Ensure salary is reasonable
    df['salary'] = df['salary'].clip(30000, 200000)
    df['years_experience'] = df['years_experience'].clip(0, 30)
    df['performance_rating'] = df['performance_rating'].round(1)
    
    return df


def generate_time_series_data(n_days: int = 365) -> pd.DataFrame:
    """Generate sample time series data"""
    np.random.seed(42)
    
    start_date = datetime(2023, 1, 1)
    dates = [start_date + timedelta(days=i) for i in range(n_days)]
    
    # Generate time series with trend and seasonality
    trend = np.linspace(100, 150, n_days)
    seasonal = 10 * np.sin(2 * np.pi * np.arange(n_days) / 365.25)
    noise = np.random.normal(0, 5, n_days)
    
    data = {
        'date': dates,
        'value': trend + seasonal + noise,
        'volume': np.random.poisson(1000, n_days),
        'price': np.random.uniform(50, 200, n_days),
        'revenue': 0,  # Will be calculated
        'category': [random.choice(['A', 'B', 'C']) for _ in range(n_days)]
    }
    
    df = pd.DataFrame(data)
    df['revenue'] = df['volume'] * df['price']
    
    return df


def save_sample_data():
    """Generate and save all sample data"""
    print("Generating sample data...")
    
    # Generate data
    sales_df = generate_sales_data(1000)
    customer_df = generate_customer_data(500)
    product_df = generate_product_data(200)
    employee_df = generate_employee_data(100)
    timeseries_df = generate_time_series_data(365)
    
    # Save to CSV files
    sales_df.to_csv('data/raw/sales_data.csv', index=False)
    customer_df.to_csv('data/raw/customer_data.csv', index=False)
    product_df.to_csv('data/raw/product_data.csv', index=False)
    employee_df.to_csv('data/raw/employee_data.csv', index=False)
    timeseries_df.to_csv('data/raw/timeseries_data.csv', index=False)
    
    # Save to JSON for API examples
    sales_df.to_json('data/raw/sales_data.json', orient='records', date_format='iso')
    
    # Create data dictionary
    data_dictionary = {
        'sales_data': {
            'description': 'Sales transactions with customer and product information',
            'columns': {
                'order_id': 'Unique order identifier',
                'date': 'Order date',
                'customer_id': 'Customer identifier',
                'product_category': 'Product category',
                'product_name': 'Product name',
                'quantity': 'Quantity ordered',
                'unit_price': 'Price per unit',
                'total_amount': 'Total order amount',
                'region': 'Sales region',
                'sales_rep': 'Sales representative',
                'discount_percent': 'Discount percentage applied',
                'shipping_cost': 'Shipping cost'
            }
        },
        'customer_data': {
            'description': 'Customer demographic and behavioral data',
            'columns': {
                'customer_id': 'Unique customer identifier',
                'first_name': 'Customer first name',
                'last_name': 'Customer last name',
                'email': 'Customer email address',
                'phone': 'Customer phone number',
                'age': 'Customer age',
                'gender': 'Customer gender',
                'city': 'Customer city',
                'state': 'Customer state',
                'zip_code': 'Customer zip code',
                'registration_date': 'Customer registration date',
                'customer_segment': 'Customer segment classification',
                'total_orders': 'Total number of orders',
                'total_spent': 'Total amount spent'
            }
        },
        'product_data': {
            'description': 'Product catalog information',
            'columns': {
                'product_id': 'Unique product identifier',
                'product_name': 'Product name',
                'category': 'Product category',
                'brand': 'Product brand',
                'price': 'Product price',
                'cost': 'Product cost',
                'weight': 'Product weight',
                'dimensions': 'Product dimensions',
                'color': 'Product color',
                'size': 'Product size',
                'stock_quantity': 'Current stock quantity',
                'reorder_level': 'Reorder threshold',
                'supplier': 'Product supplier',
                'created_date': 'Product creation date',
                'is_active': 'Product active status'
            }
        },
        'employee_data': {
            'description': 'Employee information and performance data',
            'columns': {
                'employee_id': 'Unique employee identifier',
                'first_name': 'Employee first name',
                'last_name': 'Employee last name',
                'email': 'Employee email',
                'department': 'Employee department',
                'position': 'Employee position',
                'salary': 'Employee salary',
                'hire_date': 'Employee hire date',
                'manager_id': 'Manager employee ID',
                'office_location': 'Office location',
                'years_experience': 'Years of experience',
                'performance_rating': 'Performance rating (1-5)',
                'is_active': 'Employee active status'
            }
        },
        'timeseries_data': {
            'description': 'Time series data with trend and seasonality',
            'columns': {
                'date': 'Date',
                'value': 'Time series value',
                'volume': 'Volume metric',
                'price': 'Price metric',
                'revenue': 'Revenue (volume * price)',
                'category': 'Category classification'
            }
        }
    }
    
    # Save data dictionary
    with open('data/raw/data_dictionary.json', 'w') as f:
        json.dump(data_dictionary, f, indent=2)
    
    print("Sample data generated successfully!")
    print("Files created:")
    print("- data/raw/sales_data.csv")
    print("- data/raw/customer_data.csv")
    print("- data/raw/product_data.csv")
    print("- data/raw/employee_data.csv")
    print("- data/raw/timeseries_data.csv")
    print("- data/raw/sales_data.json")
    print("- data/raw/data_dictionary.json")


if __name__ == "__main__":
    save_sample_data()
