"""
Chart building and visualization utilities
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from typing import Dict, Any, List, Optional, Union, Tuple
from enum import Enum
from loguru import logger
import json

from ..config import settings


class ChartType(Enum):
    """Supported chart types"""
    LINE = "line"
    BAR = "bar"
    HISTOGRAM = "histogram"
    SCATTER = "scatter"
    BOX = "box"
    VIOLIN = "violin"
    HEATMAP = "heatmap"
    PIE = "pie"
    DONUT = "donut"
    AREA = "area"
    STACKED_BAR = "stacked_bar"
    CORRELATION = "correlation"
    DISTRIBUTION = "distribution"
    TIMESERIES = "timeseries"


class ChartBuilder:
    """Main chart building class"""
    
    def __init__(self, style: str = "seaborn", figsize: Tuple[int, int] = (12, 8)):
        self.style = style
        self.figsize = figsize
        self._setup_style()
    
    def _setup_style(self):
        """Setup plotting style"""
        if self.style == "seaborn":
            sns.set_style("whitegrid")
            sns.set_palette("husl")
        elif self.style == "matplotlib":
            plt.style.use('default')
        elif self.style == "plotly":
            # Plotly doesn't need style setup
            pass
    
    def create_chart(self, df: pd.DataFrame, chart_type: ChartType, 
                    x: Optional[str] = None, y: Optional[str] = None,
                    **kwargs) -> Union[plt.Figure, go.Figure]:
        """Create a chart based on type"""
        logger.info(f"Creating {chart_type.value} chart")
        
        if chart_type == ChartType.LINE:
            return self._create_line_chart(df, x, y, **kwargs)
        elif chart_type == ChartType.BAR:
            return self._create_bar_chart(df, x, y, **kwargs)
        elif chart_type == ChartType.HISTOGRAM:
            return self._create_histogram(df, x, **kwargs)
        elif chart_type == ChartType.SCATTER:
            return self._create_scatter_chart(df, x, y, **kwargs)
        elif chart_type == ChartType.BOX:
            return self._create_box_chart(df, x, y, **kwargs)
        elif chart_type == ChartType.VIOLIN:
            return self._create_violin_chart(df, x, y, **kwargs)
        elif chart_type == ChartType.HEATMAP:
            return self._create_heatmap(df, **kwargs)
        elif chart_type == ChartType.PIE:
            return self._create_pie_chart(df, x, y, **kwargs)
        elif chart_type == ChartType.DONUT:
            return self._create_donut_chart(df, x, y, **kwargs)
        elif chart_type == ChartType.AREA:
            return self._create_area_chart(df, x, y, **kwargs)
        elif chart_type == ChartType.STACKED_BAR:
            return self._create_stacked_bar_chart(df, x, y, **kwargs)
        elif chart_type == ChartType.CORRELATION:
            return self._create_correlation_heatmap(df, **kwargs)
        elif chart_type == ChartType.DISTRIBUTION:
            return self._create_distribution_chart(df, x, **kwargs)
        elif chart_type == ChartType.TIMESERIES:
            return self._create_timeseries_chart(df, x, y, **kwargs)
        else:
            raise ValueError(f"Unsupported chart type: {chart_type}")
    
    def _create_line_chart(self, df: pd.DataFrame, x: str, y: str, **kwargs) -> Union[plt.Figure, go.Figure]:
        """Create line chart"""
        title = kwargs.get('title', f'{y} over {x}')
        
        if self.style == "plotly":
            fig = px.line(df, x=x, y=y, title=title, **kwargs)
            return fig
        else:
            fig, ax = plt.subplots(figsize=self.figsize)
            ax.plot(df[x], df[y], **kwargs)
            ax.set_title(title)
            ax.set_xlabel(x)
            ax.set_ylabel(y)
            plt.tight_layout()
            return fig
    
    def _create_bar_chart(self, df: pd.DataFrame, x: str, y: str, **kwargs) -> Union[plt.Figure, go.Figure]:
        """Create bar chart"""
        title = kwargs.get('title', f'{y} by {x}')
        
        if self.style == "plotly":
            fig = px.bar(df, x=x, y=y, title=title, **kwargs)
            return fig
        else:
            fig, ax = plt.subplots(figsize=self.figsize)
            ax.bar(df[x], df[y], **kwargs)
            ax.set_title(title)
            ax.set_xlabel(x)
            ax.set_ylabel(y)
            plt.xticks(rotation=45)
            plt.tight_layout()
            return fig
    
    def _create_histogram(self, df: pd.DataFrame, x: str, **kwargs) -> Union[plt.Figure, go.Figure]:
        """Create histogram"""
        title = kwargs.get('title', f'Distribution of {x}')
        
        if self.style == "plotly":
            fig = px.histogram(df, x=x, title=title, **kwargs)
            return fig
        else:
            fig, ax = plt.subplots(figsize=self.figsize)
            ax.hist(df[x].dropna(), bins=kwargs.get('bins', 30), **kwargs)
            ax.set_title(title)
            ax.set_xlabel(x)
            ax.set_ylabel('Frequency')
            plt.tight_layout()
            return fig
    
    def _create_scatter_chart(self, df: pd.DataFrame, x: str, y: str, **kwargs) -> Union[plt.Figure, go.Figure]:
        """Create scatter plot"""
        title = kwargs.get('title', f'{y} vs {x}')
        
        if self.style == "plotly":
            fig = px.scatter(df, x=x, y=y, title=title, **kwargs)
            return fig
        else:
            fig, ax = plt.subplots(figsize=self.figsize)
            ax.scatter(df[x], df[y], **kwargs)
            ax.set_title(title)
            ax.set_xlabel(x)
            ax.set_ylabel(y)
            plt.tight_layout()
            return fig
    
    def _create_box_chart(self, df: pd.DataFrame, x: str, y: str, **kwargs) -> Union[plt.Figure, go.Figure]:
        """Create box plot"""
        title = kwargs.get('title', f'Box plot of {y} by {x}')
        
        if self.style == "plotly":
            fig = px.box(df, x=x, y=y, title=title, **kwargs)
            return fig
        else:
            fig, ax = plt.subplots(figsize=self.figsize)
            if x and y:
                sns.boxplot(data=df, x=x, y=y, ax=ax, **kwargs)
            else:
                sns.boxplot(data=df, ax=ax, **kwargs)
            ax.set_title(title)
            plt.tight_layout()
            return fig
    
    def _create_violin_chart(self, df: pd.DataFrame, x: str, y: str, **kwargs) -> Union[plt.Figure, go.Figure]:
        """Create violin plot"""
        title = kwargs.get('title', f'Violin plot of {y} by {x}')
        
        if self.style == "plotly":
            fig = px.violin(df, x=x, y=y, title=title, **kwargs)
            return fig
        else:
            fig, ax = plt.subplots(figsize=self.figsize)
            sns.violinplot(data=df, x=x, y=y, ax=ax, **kwargs)
            ax.set_title(title)
            plt.tight_layout()
            return fig
    
    def _create_heatmap(self, df: pd.DataFrame, **kwargs) -> Union[plt.Figure, go.Figure]:
        """Create heatmap"""
        title = kwargs.get('title', 'Heatmap')
        
        if self.style == "plotly":
            fig = px.imshow(df, title=title, **kwargs)
            return fig
        else:
            fig, ax = plt.subplots(figsize=self.figsize)
            sns.heatmap(df, annot=kwargs.get('annot', True), ax=ax, **kwargs)
            ax.set_title(title)
            plt.tight_layout()
            return fig
    
    def _create_pie_chart(self, df: pd.DataFrame, x: str, y: str, **kwargs) -> Union[plt.Figure, go.Figure]:
        """Create pie chart"""
        title = kwargs.get('title', f'Distribution of {x}')
        
        if self.style == "plotly":
            fig = px.pie(df, names=x, values=y, title=title, **kwargs)
            return fig
        else:
            fig, ax = plt.subplots(figsize=self.figsize)
            ax.pie(df[y], labels=df[x], autopct='%1.1f%%', **kwargs)
            ax.set_title(title)
            plt.tight_layout()
            return fig
    
    def _create_donut_chart(self, df: pd.DataFrame, x: str, y: str, **kwargs) -> Union[plt.Figure, go.Figure]:
        """Create donut chart"""
        title = kwargs.get('title', f'Distribution of {x}')
        
        if self.style == "plotly":
            fig = px.pie(df, names=x, values=y, title=title, hole=0.3, **kwargs)
            return fig
        else:
            fig, ax = plt.subplots(figsize=self.figsize)
            wedges, texts, autotexts = ax.pie(df[y], labels=df[x], autopct='%1.1f%%', **kwargs)
            # Create donut by adding a white circle in the center
            centre_circle = plt.Circle((0, 0), 0.3, fc='white')
            ax.add_artist(centre_circle)
            ax.set_title(title)
            plt.tight_layout()
            return fig
    
    def _create_area_chart(self, df: pd.DataFrame, x: str, y: str, **kwargs) -> Union[plt.Figure, go.Figure]:
        """Create area chart"""
        title = kwargs.get('title', f'{y} over {x}')
        
        if self.style == "plotly":
            fig = px.area(df, x=x, y=y, title=title, **kwargs)
            return fig
        else:
            fig, ax = plt.subplots(figsize=self.figsize)
            ax.fill_between(df[x], df[y], alpha=0.7, **kwargs)
            ax.set_title(title)
            ax.set_xlabel(x)
            ax.set_ylabel(y)
            plt.tight_layout()
            return fig
    
    def _create_stacked_bar_chart(self, df: pd.DataFrame, x: str, y: str, **kwargs) -> Union[plt.Figure, go.Figure]:
        """Create stacked bar chart"""
        title = kwargs.get('title', f'Stacked {y} by {x}')
        
        if self.style == "plotly":
            fig = px.bar(df, x=x, y=y, title=title, **kwargs)
            return fig
        else:
            fig, ax = plt.subplots(figsize=self.figsize)
            df_pivot = df.pivot_table(index=x, values=y, aggfunc='sum')
            df_pivot.plot(kind='bar', stacked=True, ax=ax, **kwargs)
            ax.set_title(title)
            ax.set_xlabel(x)
            ax.set_ylabel(y)
            plt.xticks(rotation=45)
            plt.tight_layout()
            return fig
    
    def _create_correlation_heatmap(self, df: pd.DataFrame, **kwargs) -> Union[plt.Figure, go.Figure]:
        """Create correlation heatmap"""
        title = kwargs.get('title', 'Correlation Matrix')
        
        # Calculate correlation matrix
        numeric_df = df.select_dtypes(include=[np.number])
        corr_matrix = numeric_df.corr()
        
        if self.style == "plotly":
            fig = px.imshow(corr_matrix, title=title, **kwargs)
            return fig
        else:
            fig, ax = plt.subplots(figsize=self.figsize)
            sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', center=0, ax=ax, **kwargs)
            ax.set_title(title)
            plt.tight_layout()
            return fig
    
    def _create_distribution_chart(self, df: pd.DataFrame, x: str, **kwargs) -> Union[plt.Figure, go.Figure]:
        """Create distribution chart"""
        title = kwargs.get('title', f'Distribution of {x}')
        
        if self.style == "plotly":
            fig = px.histogram(df, x=x, title=title, **kwargs)
            return fig
        else:
            fig, ax = plt.subplots(figsize=self.figsize)
            sns.histplot(data=df, x=x, kde=True, ax=ax, **kwargs)
            ax.set_title(title)
            plt.tight_layout()
            return fig
    
    def _create_timeseries_chart(self, df: pd.DataFrame, x: str, y: str, **kwargs) -> Union[plt.Figure, go.Figure]:
        """Create time series chart"""
        title = kwargs.get('title', f'{y} over time')
        
        if self.style == "plotly":
            fig = px.line(df, x=x, y=y, title=title, **kwargs)
            return fig
        else:
            fig, ax = plt.subplots(figsize=self.figsize)
            ax.plot(df[x], df[y], **kwargs)
            ax.set_title(title)
            ax.set_xlabel(x)
            ax.set_ylabel(y)
            plt.xticks(rotation=45)
            plt.tight_layout()
            return fig
    
    def create_subplot(self, df: pd.DataFrame, charts: List[Dict[str, Any]], 
                      rows: int, cols: int, **kwargs) -> Union[plt.Figure, go.Figure]:
        """Create subplot with multiple charts"""
        title = kwargs.get('title', 'Multiple Charts')
        
        if self.style == "plotly":
            fig = make_subplots(
                rows=rows, cols=cols,
                subplot_titles=[chart.get('title', '') for chart in charts],
                **kwargs
            )
            
            for i, chart_config in enumerate(charts):
                row = (i // cols) + 1
                col = (i % cols) + 1
                
                chart_type = ChartType(chart_config['type'])
                x = chart_config.get('x')
                y = chart_config.get('y')
                
                if chart_type == ChartType.LINE:
                    trace = go.Scatter(x=df[x], y=df[y], mode='lines', name=chart_config.get('name', ''))
                elif chart_type == ChartType.BAR:
                    trace = go.Bar(x=df[x], y=df[y], name=chart_config.get('name', ''))
                elif chart_type == ChartType.SCATTER:
                    trace = go.Scatter(x=df[x], y=df[y], mode='markers', name=chart_config.get('name', ''))
                else:
                    continue
                
                fig.add_trace(trace, row=row, col=col)
            
            fig.update_layout(title=title)
            return fig
        else:
            fig, axes = plt.subplots(rows, cols, figsize=(cols * 6, rows * 4))
            if rows == 1 and cols == 1:
                axes = [axes]
            elif rows == 1 or cols == 1:
                axes = axes.flatten()
            else:
                axes = axes.flatten()
            
            for i, chart_config in enumerate(charts):
                if i >= len(axes):
                    break
                
                ax = axes[i]
                chart_type = ChartType(chart_config['type'])
                x = chart_config.get('x')
                y = chart_config.get('y')
                
                if chart_type == ChartType.LINE:
                    ax.plot(df[x], df[y])
                elif chart_type == ChartType.BAR:
                    ax.bar(df[x], df[y])
                elif chart_type == ChartType.SCATTER:
                    ax.scatter(df[x], df[y])
                elif chart_type == ChartType.HISTOGRAM:
                    ax.hist(df[x].dropna(), bins=30)
                
                ax.set_title(chart_config.get('title', ''))
                ax.set_xlabel(x)
                ax.set_ylabel(y)
            
            # Hide unused subplots
            for i in range(len(charts), len(axes)):
                axes[i].set_visible(False)
            
            plt.suptitle(title)
            plt.tight_layout()
            return fig
    
    def save_chart(self, fig: Union[plt.Figure, go.Figure], filepath: str, 
                   format: str = 'png', dpi: int = 300, **kwargs):
        """Save chart to file"""
        logger.info(f"Saving chart to {filepath}")
        
        if isinstance(fig, go.Figure):
            # Plotly figure
            fig.write_image(filepath, format=format, **kwargs)
        else:
            # Matplotlib figure
            fig.savefig(filepath, format=format, dpi=dpi, bbox_inches='tight', **kwargs)
        
        logger.info(f"Chart saved successfully to {filepath}")
