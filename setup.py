"""
Setup script for the Data Engineering Toolkit
"""

from setuptools import setup, find_packages
import os

# Read the README file
with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

# Read requirements
with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="data-engineering-toolkit",
    version="1.0.0",
    author="Data Engineer",
    author_email="engineer@example.com",
    description="A comprehensive Python toolkit for data engineering, manipulation, and analysis",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/data-engineering-toolkit",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Scientific/Engineering :: Information Analysis",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Database",
        "Topic :: Office/Business",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=7.4.3",
            "pytest-cov>=4.1.0",
            "black>=23.12.1",
            "flake8>=6.1.0",
            "mypy>=1.8.0",
        ],
        "docs": [
            "sphinx>=7.2.6",
            "sphinx-rtd-theme>=1.3.0",
        ],
        "dashboard": [
            "dash>=2.16.1",
            "plotly>=5.17.0",
        ],
        "database": [
            "psycopg2-binary>=2.9.9",
            "pymysql>=1.1.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "det=src.cli:main",
        ],
    },
    include_package_data=True,
    package_data={
        "": ["*.yml", "*.yaml", "*.json", "*.txt", "*.md"],
    },
    keywords=[
        "data-engineering",
        "etl",
        "data-pipeline",
        "data-quality",
        "data-validation",
        "data-visualization",
        "pandas",
        "sql",
        "database",
        "analytics",
    ],
    project_urls={
        "Bug Reports": "https://github.com/yourusername/data-engineering-toolkit/issues",
        "Source": "https://github.com/yourusername/data-engineering-toolkit",
        "Documentation": "https://data-engineering-toolkit.readthedocs.io/",
    },
)
