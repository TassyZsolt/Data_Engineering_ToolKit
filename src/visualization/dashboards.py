"""
Interactive dashboard creation utilities
"""

import pandas as pd
import numpy as np
import dash
from dash import dcc, html, Input, Output, callback
import plotly.express as px
import plotly.graph_objects as go
from typing import Dict, Any, List, Optional, Union
from loguru import logger
import json

from .charts import ChartBuilder, ChartType


class DashboardBuilder:
    """Main dashboard building class"""
    
    def __init__(self, title: str = "Data Dashboard"):
        self.title = title
        self.app = dash.Dash(__name__)
        self.chart_builder = ChartBuilder(style="plotly")
        self.layout_components = []
        self.callbacks = []
    
    def add_chart(self, chart_type: ChartType, x: Optional[str] = None, y: Optional[str] = None,
                  title: str = "", chart_id: Optional[str] = None, **kwargs):
        """Add a chart to the dashboard"""
        chart_id = chart_id or f"chart_{len(self.layout_components)}"
        
        chart_config = {
            'type': 'chart',
            'chart_type': chart_type,
            'x': x,
            'y': y,
            'title': title,
            'id': chart_id,
            'kwargs': kwargs
        }
        
        self.layout_components.append(chart_config)
        logger.info(f"Added chart: {title} (ID: {chart_id})")
    
    def add_filter(self, filter_type: str, column: str, title: str = "", 
                   filter_id: Optional[str] = None, **kwargs):
        """Add a filter to the dashboard"""
        filter_id = filter_id or f"filter_{len(self.layout_components)}"
        
        filter_config = {
            'type': 'filter',
            'filter_type': filter_type,
            'column': column,
            'title': title,
            'id': filter_id,
            'kwargs': kwargs
        }
        
        self.layout_components.append(filter_config)
        logger.info(f"Added filter: {title} (ID: {filter_id})")
    
    def add_metric(self, metric_name: str, value: Union[str, int, float], 
                   title: str = "", metric_id: Optional[str] = None):
        """Add a metric display to the dashboard"""
        metric_id = metric_id or f"metric_{len(self.layout_components)}"
        
        metric_config = {
            'type': 'metric',
            'metric_name': metric_name,
            'value': value,
            'title': title,
            'id': metric_id
        }
        
        self.layout_components.append(metric_config)
        logger.info(f"Added metric: {title} (ID: {metric_id})")
    
    def add_table(self, title: str = "", table_id: Optional[str] = None, **kwargs):
        """Add a data table to the dashboard"""
        table_id = table_id or f"table_{len(self.layout_components)}"
        
        table_config = {
            'type': 'table',
            'title': title,
            'id': table_id,
            'kwargs': kwargs
        }
        
        self.layout_components.append(table_config)
        logger.info(f"Added table: {title} (ID: {table_id})")
    
    def add_callback(self, inputs: List[str], outputs: List[str], 
                    callback_function: callable):
        """Add a callback to the dashboard"""
        callback_config = {
            'inputs': inputs,
            'outputs': outputs,
            'function': callback_function
        }
        
        self.callbacks.append(callback_config)
        logger.info(f"Added callback: {inputs} -> {outputs}")
    
    def build_layout(self, df: pd.DataFrame, layout: str = "grid") -> html.Div:
        """Build the dashboard layout"""
        logger.info(f"Building dashboard layout with {len(self.layout_components)} components")
        
        if layout == "grid":
            return self._build_grid_layout(df)
        elif layout == "tabs":
            return self._build_tabs_layout(df)
        elif layout == "sidebar":
            return self._build_sidebar_layout(df)
        else:
            raise ValueError(f"Unsupported layout type: {layout}")
    
    def _build_grid_layout(self, df: pd.DataFrame) -> html.Div:
        """Build grid-based layout"""
        components = []
        
        for component in self.layout_components:
            if component['type'] == 'chart':
                chart = self._create_chart_component(df, component)
                components.append(chart)
            elif component['type'] == 'filter':
                filter_component = self._create_filter_component(df, component)
                components.append(filter_component)
            elif component['type'] == 'metric':
                metric_component = self._create_metric_component(component)
                components.append(metric_component)
            elif component['type'] == 'table':
                table_component = self._create_table_component(df, component)
                components.append(table_component)
        
        return html.Div([
            html.H1(self.title, style={'textAlign': 'center', 'marginBottom': '30px'}),
            html.Div(components, style={'display': 'grid', 'gridTemplateColumns': 'repeat(auto-fit, minmax(400px, 1fr))', 'gap': '20px'})
        ])
    
    def _build_tabs_layout(self, df: pd.DataFrame) -> html.Div:
        """Build tabs-based layout"""
        tabs = []
        
        for i, component in enumerate(self.layout_components):
            tab_content = []
            
            if component['type'] == 'chart':
                chart = self._create_chart_component(df, component)
                tab_content.append(chart)
            elif component['type'] == 'table':
                table = self._create_table_component(df, component)
                tab_content.append(table)
            
            tab = dcc.Tab(
                label=component.get('title', f'Tab {i+1}'),
                value=f'tab-{i}',
                children=html.Div(tab_content)
            )
            tabs.append(tab)
        
        return html.Div([
            html.H1(self.title, style={'textAlign': 'center', 'marginBottom': '30px'}),
            dcc.Tabs(id="main-tabs", value='tab-0', children=tabs)
        ])
    
    def _build_sidebar_layout(self, df: pd.DataFrame) -> html.Div:
        """Build sidebar-based layout"""
        sidebar_components = []
        main_components = []
        
        for component in self.layout_components:
            if component['type'] == 'filter':
                filter_component = self._create_filter_component(df, component)
                sidebar_components.append(filter_component)
            elif component['type'] == 'metric':
                metric_component = self._create_metric_component(component)
                sidebar_components.append(metric_component)
            else:
                if component['type'] == 'chart':
                    chart = self._create_chart_component(df, component)
                    main_components.append(chart)
                elif component['type'] == 'table':
                    table = self._create_table_component(df, component)
                    main_components.append(table)
        
        return html.Div([
            html.H1(self.title, style={'textAlign': 'center', 'marginBottom': '30px'}),
            html.Div([
                html.Div(sidebar_components, style={'width': '25%', 'float': 'left', 'padding': '20px'}),
                html.Div(main_components, style={'width': '75%', 'float': 'right', 'padding': '20px'})
            ])
        ])
    
    def _create_chart_component(self, df: pd.DataFrame, component: Dict[str, Any]) -> html.Div:
        """Create a chart component"""
        chart_type = component['chart_type']
        x = component.get('x')
        y = component.get('y')
        title = component.get('title', '')
        chart_id = component['id']
        kwargs = component.get('kwargs', {})
        
        chart = self.chart_builder.create_chart(df, chart_type, x, y, title=title, **kwargs)
        
        return html.Div([
            html.H3(title) if title else html.Div(),
            dcc.Graph(id=chart_id, figure=chart)
        ])
    
    def _create_filter_component(self, df: pd.DataFrame, component: Dict[str, Any]) -> html.Div:
        """Create a filter component"""
        filter_type = component['filter_type']
        column = component['column']
        title = component.get('title', f'Filter by {column}')
        filter_id = component['id']
        kwargs = component.get('kwargs', {})
        
        if filter_type == 'dropdown':
            options = [{'label': str(val), 'value': val} for val in df[column].unique()]
            return html.Div([
                html.Label(title),
                dcc.Dropdown(
                    id=filter_id,
                    options=options,
                    value=options[0]['value'] if options else None,
                    **kwargs
                )
            ])
        elif filter_type == 'slider':
            min_val = df[column].min()
            max_val = df[column].max()
            return html.Div([
                html.Label(title),
                dcc.RangeSlider(
                    id=filter_id,
                    min=min_val,
                    max=max_val,
                    value=[min_val, max_val],
                    marks={i: str(i) for i in range(int(min_val), int(max_val) + 1, max(1, (int(max_val) - int(min_val)) // 10))},
                    **kwargs
                )
            ])
        elif filter_type == 'date_picker':
            return html.Div([
                html.Label(title),
                dcc.DatePickerRange(
                    id=filter_id,
                    start_date=df[column].min(),
                    end_date=df[column].max(),
                    **kwargs
                )
            ])
        else:
            raise ValueError(f"Unsupported filter type: {filter_type}")
    
    def _create_metric_component(self, component: Dict[str, Any]) -> html.Div:
        """Create a metric component"""
        metric_name = component['metric_name']
        value = component['value']
        title = component.get('title', metric_name)
        metric_id = component['id']
        
        return html.Div([
            html.H4(title),
            html.H2(value, id=metric_id, style={'color': '#007bff'})
        ])
    
    def _create_table_component(self, df: pd.DataFrame, component: Dict[str, Any]) -> html.Div:
        """Create a table component"""
        title = component.get('title', 'Data Table')
        table_id = component['id']
        kwargs = component.get('kwargs', {})
        
        return html.Div([
            html.H3(title),
            html.Div(id=table_id, children=[
                html.Table([
                    html.Thead([html.Tr([html.Th(col) for col in df.columns])]),
                    html.Tbody([
                        html.Tr([html.Td(df.iloc[i][col]) for col in df.columns])
                        for i in range(min(10, len(df)))  # Show first 10 rows
                    ])
                ])
            ])
        ])
    
    def register_callbacks(self, df: pd.DataFrame):
        """Register all callbacks with the app"""
        for callback_config in self.callbacks:
            inputs = [Input(input_id, 'value') for input_id in callback_config['inputs']]
            outputs = [Output(output_id, 'children') for output_id in callback_config['outputs']]
            
            @self.app.callback(outputs, inputs)
            def callback_wrapper(*args):
                return callback_config['function'](df, *args)
    
    def run(self, df: pd.DataFrame, layout: str = "grid", host: str = "127.0.0.1", 
            port: int = 8050, debug: bool = True):
        """Run the dashboard"""
        logger.info(f"Starting dashboard on {host}:{port}")
        
        # Build layout
        app_layout = self.build_layout(df, layout)
        self.app.layout = app_layout
        
        # Register callbacks
        self.register_callbacks(df)
        
        # Run the app
        self.app.run_server(host=host, port=port, debug=debug)
    
    def create_sample_dashboard(self, df: pd.DataFrame) -> 'DashboardBuilder':
        """Create a sample dashboard with common components"""
        # Add filters
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        categorical_cols = df.select_dtypes(include=['object']).columns
        
        if len(categorical_cols) > 0:
            self.add_filter('dropdown', categorical_cols[0], f'Filter by {categorical_cols[0]}')
        
        if len(numeric_cols) > 0:
            self.add_filter('slider', numeric_cols[0], f'Range for {numeric_cols[0]}')
        
        # Add metrics
        self.add_metric('total_rows', len(df), 'Total Rows')
        self.add_metric('total_columns', len(df.columns), 'Total Columns')
        self.add_metric('null_percentage', f"{(df.isnull().sum().sum() / (len(df) * len(df.columns))) * 100:.1f}%", 'Null Percentage')
        
        # Add charts
        if len(numeric_cols) >= 2:
            self.add_chart(ChartType.SCATTER, numeric_cols[0], numeric_cols[1], 
                          f'{numeric_cols[1]} vs {numeric_cols[0]}')
        
        if len(categorical_cols) > 0:
            value_counts = df[categorical_cols[0]].value_counts().head(10)
            value_counts_df = pd.DataFrame({
                'category': value_counts.index,
                'count': value_counts.values
            })
            self.add_chart(ChartType.BAR, 'category', 'count', 
                          f'Top 10 {categorical_cols[0]}')
        
        # Add correlation heatmap for numeric columns
        if len(numeric_cols) > 1:
            self.add_chart(ChartType.CORRELATION, title='Correlation Matrix')
        
        # Add data table
        self.add_table('Sample Data')
        
        return self
