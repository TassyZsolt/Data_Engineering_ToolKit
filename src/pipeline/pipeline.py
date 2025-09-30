"""
ETL Pipeline orchestration module
"""

import pandas as pd
from typing import Dict, Any, Optional, List, Callable
from loguru import logger
from datetime import datetime
import time
from abc import ABC, abstractmethod

from .extract import DataExtractor
from .transform import DataTransformer
from .load import DataLoader
from ..config import settings


class PipelineStep(ABC):
    """Abstract base class for pipeline steps"""
    
    def __init__(self, name: str, description: str = ""):
        self.name = name
        self.description = description
        self.start_time = None
        self.end_time = None
        self.duration = None
        self.status = "pending"  # pending, running, completed, failed
        self.error = None
    
    @abstractmethod
    def execute(self, data: Any, context: Dict[str, Any]) -> Any:
        """Execute the pipeline step"""
        pass
    
    def run(self, data: Any, context: Dict[str, Any]) -> Any:
        """Run the step with timing and error handling"""
        self.status = "running"
        self.start_time = datetime.now()
        
        try:
            logger.info(f"Starting step: {self.name}")
            result = self.execute(data, context)
            self.status = "completed"
            logger.info(f"Completed step: {self.name}")
            return result
        except Exception as e:
            self.status = "failed"
            self.error = str(e)
            logger.error(f"Failed step: {self.name} - {str(e)}")
            raise
        finally:
            self.end_time = datetime.now()
            if self.start_time:
                self.duration = (self.end_time - self.start_time).total_seconds()


class ExtractStep(PipelineStep):
    """Extraction step in the pipeline"""
    
    def __init__(self, name: str, extractor: DataExtractor, 
                 source_config: Dict[str, Any], description: str = ""):
        super().__init__(name, description)
        self.extractor = extractor
        self.source_config = source_config
    
    def execute(self, data: Any, context: Dict[str, Any]) -> pd.DataFrame:
        """Execute extraction"""
        source_type = self.source_config.get('type')
        
        if source_type == 'file':
            return self.extractor.from_file(
                self.source_config['path'], 
                **self.source_config.get('kwargs', {})
            )
        elif source_type == 'database':
            return self.extractor.from_database(
                self.source_config['query'],
                self.source_config.get('connection', 'default'),
                **self.source_config.get('kwargs', {})
            )
        elif source_type == 'api':
            return self.extractor.from_api(
                self.source_config['endpoint'],
                **self.source_config.get('kwargs', {})
            )
        else:
            raise ValueError(f"Unsupported source type: {source_type}")


class TransformStep(PipelineStep):
    """Transformation step in the pipeline"""
    
    def __init__(self, name: str, transformer: DataTransformer,
                 transform_config: Dict[str, Any], description: str = ""):
        super().__init__(name, description)
        self.transformer = transformer
        self.transform_config = transform_config
    
    def execute(self, data: pd.DataFrame, context: Dict[str, Any]) -> pd.DataFrame:
        """Execute transformation"""
        transform_type = self.transform_config.get('type')
        
        if transform_type == 'clean':
            return self.transformer.clean(data, **self.transform_config.get('params', {}))
        elif transform_type == 'validate':
            return self.transformer.validate(data, **self.transform_config.get('params', {}))
        elif transform_type == 'aggregate':
            return self.transformer.aggregate(data, **self.transform_config.get('params', {}))
        elif transform_type == 'enrich':
            return self.transformer.enrich(data, **self.transform_config.get('params', {}))
        elif transform_type == 'pipeline':
            return self.transformer.transform_pipeline(data, self.transform_config.get('steps', []))
        elif transform_type == 'custom':
            custom_func = self.transform_config.get('function')
            if custom_func:
                return custom_func(data, **self.transform_config.get('params', {}))
        else:
            raise ValueError(f"Unsupported transform type: {transform_type}")
        
        return data


class LoadStep(PipelineStep):
    """Loading step in the pipeline"""
    
    def __init__(self, name: str, loader: DataLoader,
                 destination_config: Dict[str, Any], description: str = ""):
        super().__init__(name, description)
        self.loader = loader
        self.destination_config = destination_config
    
    def execute(self, data: pd.DataFrame, context: Dict[str, Any]) -> bool:
        """Execute loading"""
        dest_type = self.destination_config.get('type')
        
        if dest_type == 'file':
            return self.loader.to_file(
                data,
                self.destination_config['path'],
                **self.destination_config.get('kwargs', {})
            )
        elif dest_type == 'database':
            return self.loader.to_database(
                data,
                self.destination_config['table'],
                self.destination_config.get('connection', 'default'),
                **self.destination_config.get('kwargs', {})
            )
        elif dest_type == 'api':
            return self.loader.to_api(
                data,
                self.destination_config['endpoint'],
                **self.destination_config.get('kwargs', {})
            )
        else:
            raise ValueError(f"Unsupported destination type: {dest_type}")


class ETLPipeline:
    """Main ETL Pipeline class"""
    
    def __init__(self, name: str, description: str = ""):
        self.name = name
        self.description = description
        self.steps: List[PipelineStep] = []
        self.context: Dict[str, Any] = {}
        self.start_time = None
        self.end_time = None
        self.duration = None
        self.status = "pending"
        
        # Initialize components
        self.extractor = DataExtractor()
        self.transformer = DataTransformer()
        self.loader = DataLoader()
    
    def add_extract_step(self, name: str, source_config: Dict[str, Any], 
                        description: str = "") -> 'ETLPipeline':
        """Add extraction step to pipeline"""
        step = ExtractStep(name, self.extractor, source_config, description)
        self.steps.append(step)
        return self
    
    def add_transform_step(self, name: str, transform_config: Dict[str, Any],
                          description: str = "") -> 'ETLPipeline':
        """Add transformation step to pipeline"""
        step = TransformStep(name, self.transformer, transform_config, description)
        self.steps.append(step)
        return self
    
    def add_load_step(self, name: str, destination_config: Dict[str, Any],
                     description: str = "") -> 'ETLPipeline':
        """Add loading step to pipeline"""
        step = LoadStep(name, self.loader, destination_config, description)
        self.steps.append(step)
        return self
    
    def add_custom_step(self, name: str, custom_func: Callable,
                       description: str = "") -> 'ETLPipeline':
        """Add custom step to pipeline"""
        class CustomStep(PipelineStep):
            def __init__(self, name, func, description=""):
                super().__init__(name, description)
                self.func = func
            
            def execute(self, data, context):
                return self.func(data, context)
        
        step = CustomStep(name, custom_func, description)
        self.steps.append(step)
        return self
    
    def set_context(self, context: Dict[str, Any]) -> 'ETLPipeline':
        """Set pipeline context variables"""
        self.context.update(context)
        return self
    
    def run(self, initial_data: Any = None) -> Dict[str, Any]:
        """Run the entire pipeline"""
        logger.info(f"Starting pipeline: {self.name}")
        self.status = "running"
        self.start_time = datetime.now()
        
        results = {
            'pipeline_name': self.name,
            'start_time': self.start_time,
            'steps': [],
            'final_data': initial_data,
            'success': False
        }
        
        try:
            current_data = initial_data
            
            for i, step in enumerate(self.steps):
                logger.info(f"Executing step {i+1}/{len(self.steps)}: {step.name}")
                
                # Execute step
                current_data = step.run(current_data, self.context)
                
                # Record step results
                step_result = {
                    'name': step.name,
                    'description': step.description,
                    'status': step.status,
                    'duration': step.duration,
                    'error': step.error,
                    'start_time': step.start_time,
                    'end_time': step.end_time
                }
                results['steps'].append(step_result)
                
                # Stop pipeline if step failed
                if step.status == "failed":
                    logger.error(f"Pipeline stopped due to failed step: {step.name}")
                    break
            
            # Check if all steps completed successfully
            failed_steps = [s for s in self.steps if s.status == "failed"]
            if not failed_steps:
                self.status = "completed"
                results['success'] = True
                logger.info(f"Pipeline completed successfully: {self.name}")
            else:
                self.status = "failed"
                logger.error(f"Pipeline failed with {len(failed_steps)} failed steps")
        
        except Exception as e:
            self.status = "failed"
            logger.error(f"Pipeline failed with exception: {str(e)}")
            results['error'] = str(e)
        
        finally:
            self.end_time = datetime.now()
            if self.start_time:
                self.duration = (self.end_time - self.start_time).total_seconds()
            
            results['end_time'] = self.end_time
            results['duration'] = self.duration
            results['status'] = self.status
            results['final_data'] = current_data
        
        return results
    
    def get_pipeline_summary(self) -> Dict[str, Any]:
        """Get summary of pipeline configuration and status"""
        return {
            'name': self.name,
            'description': self.description,
            'total_steps': len(self.steps),
            'status': self.status,
            'duration': self.duration,
            'steps': [
                {
                    'name': step.name,
                    'description': step.description,
                    'status': step.status,
                    'duration': step.duration
                }
                for step in self.steps
            ]
        }
    
    def validate_pipeline(self) -> List[str]:
        """Validate pipeline configuration"""
        errors = []
        
        if not self.steps:
            errors.append("Pipeline has no steps")
        
        # Check for at least one extract step
        extract_steps = [s for s in self.steps if isinstance(s, ExtractStep)]
        if not extract_steps:
            errors.append("Pipeline must have at least one extract step")
        
        # Check step dependencies
        for i, step in enumerate(self.steps):
            if i > 0 and isinstance(step, ExtractStep):
                errors.append(f"Extract step '{step.name}' should be at the beginning of pipeline")
        
        return errors
