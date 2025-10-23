"""
Python Agent Tools Module

This module implements tools for Python code execution in Databricks environments,
following the same patterns as SQL tools but adapted for Python code generation
and execution for financial analysis.
"""

import ast
import io
import json
import logging
import os
import re
import sys
import time
import traceback
from abc import ABC, abstractmethod
from contextlib import redirect_stdout, redirect_stderr
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional, Tuple, Set

import pandas as pd
from langchain_core.tools import Tool
from pyspark.sql import SparkSession, DataFrame as SparkDataFrame



from SQL.counter_store import increment_llm_counter
from SQL.response_formatter import format_response
from .python_prompts import PythonPromptBuilder, SpecializedPythonPrompts

# Set up logging
logger = logging.getLogger(__name__)


@dataclass
class PythonToolConfig:
    """Configuration for Python tool functionality"""
    # Execution configuration
    max_execution_time: int = 300
    max_memory_mb: int = 2048
    max_retries: int = 3
    timeout: int = 60
    
    # Security configuration
    allowed_packages: Set[str] = None
    forbidden_operations: List[str] = None
    
    # Result configuration
    max_result_rows: int = 10000
    
    # Error handling
    enable_fallback: bool = True
    circuit_breaker_threshold: int = 3
    
    def __post_init__(self):
        if self.allowed_packages is None:
            self.allowed_packages = {
                "pandas", "numpy", "pyspark", "databricks",
                "sklearn", "scipy", "statsmodels", "mlflow",
                "datetime", "math", "statistics", "json", "re"
            }
        
        if self.forbidden_operations is None:
            self.forbidden_operations = [
                "exec", "eval", "__import__", "compile", "open",
                "file", "input", "subprocess", "os.system"
            ]


class BasePythonTool(ABC):
    """Base class for all Python execution tools"""
    
    def __init__(
        self,
        config: PythonToolConfig,
        circuit_breaker=None,
        correlation_id: str = ""
    ):
        self.config = config
        self.circuit_breaker = circuit_breaker
        self.correlation_id = correlation_id
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
    
    @abstractmethod
    def execute(self, state: Dict[str, Any], **kwargs) -> Dict[str, Any]:
        """Execute the tool logic"""
        pass
    
    @abstractmethod
    def get_tool_definition(self) -> Tool:
        """Get the LangChain tool definition"""
        pass
    
    def _safe_execute(self, func: Callable, *args, **kwargs) -> Any:
        """Execute a function with circuit breaker protection"""
        if self.circuit_breaker:
            try:
                return self.circuit_breaker.call(func, *args, **kwargs)
            except Exception as e:
                self.logger.error(
                    f"Circuit breaker triggered: {str(e)}",
                    extra={'correlation_id': self.correlation_id}
                )
                raise
        else:
            return func(*args, **kwargs)


class CodeSecurityValidator:
    """Validates Python code for security issues"""
    
    def __init__(self, config: PythonToolConfig):
        self.config = config
        self.logger = logging.getLogger(f"{__name__}.CodeSecurityValidator")
    
    def validate_code(self, code: str) -> Tuple[bool, List[str]]:
        """
        Validate Python code for security issues
        
        Returns:
            Tuple of (is_valid, list_of_issues)
        """
        issues = []
        
        # Check for forbidden operations in code text
        for forbidden in self.config.forbidden_operations:
            if forbidden in code:
                issues.append(f"Forbidden operation '{forbidden}' found in code")
        
        # Parse AST to check imports and operations
        try:
            tree = ast.parse(code)
            
            # Check imports
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        if not self._is_package_allowed(alias.name):
                            issues.append(f"Import of '{alias.name}' is not allowed")
                
                elif isinstance(node, ast.ImportFrom):
                    module = node.module or ""
                    if not self._is_package_allowed(module):
                        issues.append(f"Import from '{module}' is not allowed")
                
                # Check for dangerous function calls
                elif isinstance(node, ast.Call):
                    if isinstance(node.func, ast.Name):
                        if node.func.id in self.config.forbidden_operations:
                            issues.append(f"Call to forbidden function '{node.func.id}'")
        
        except SyntaxError as e:
            issues.append(f"Syntax error in code: {str(e)}")
        except Exception as e:
            issues.append(f"Error parsing code: {str(e)}")
        
        return len(issues) == 0, issues
    
    def _is_package_allowed(self, package_name: str) -> bool:
        """Check if a package is allowed for import"""
        # Check exact match
        if package_name in self.config.allowed_packages:
            return True
        
        # Check if it's a submodule of an allowed package
        for allowed in self.config.allowed_packages:
            if package_name.startswith(f"{allowed}."):
                return True
        
        return False


class CodeExecutor:
    """Safely executes Python code in a controlled environment"""
    
    def __init__(self, spark: SparkSession, config: PythonToolConfig):
        self.spark = spark
        self.config = config
        self.logger = logging.getLogger(f"{__name__}.CodeExecutor")
    
    def execute_code(
        self,
        code: str,
        context: Dict[str, Any] = None
    ) -> Tuple[Any, Dict[str, Any]]:
        """
        Execute Python code and return results with metadata
        
        Returns:
            Tuple of (result, metadata)
        """
        start_time = time.time()
        stdout_capture = io.StringIO()
        stderr_capture = io.StringIO()
        
        # Prepare execution context
        exec_context = {
            'spark': self.spark,
            'pd': pd,
            '__name__': '__main__',
        }
        
        if context:
            exec_context.update(context)
        
        result = None
        error = None
        
        try:
            # Redirect stdout/stderr
            with redirect_stdout(stdout_capture), redirect_stderr(stderr_capture):
                # Execute the code
                exec(code, exec_context)
                
                # Try to get result from common variable names
                for var_name in ['result', 'df', 'output', 'data']:
                    if var_name in exec_context:
                        result = exec_context[var_name]
                        break
        
        except Exception as e:
            error = {
                'type': type(e).__name__,
                'message': str(e),
                'traceback': traceback.format_exc()
            }
            self.logger.error(
                f"Code execution error: {str(e)}",
                extra={'error_type': type(e).__name__}
            )
        
        execution_time = time.time() - start_time
        
        # Prepare metadata
        metadata = {
            'execution_time': execution_time,
            'stdout': stdout_capture.getvalue(),
            'stderr': stderr_capture.getvalue(),
            'error': error,
            'variables_created': [k for k in exec_context.keys() 
                                if k not in ['spark', 'pd', '__name__']]
        }
        
        return result, metadata
    
    def format_result(self, result: Any, max_rows: int = None) -> str:
        """Format execution result for display"""
        max_rows = max_rows or self.config.max_result_rows
        
        if result is None:
            return "No result returned"
        
        elif isinstance(result, pd.DataFrame):
            rows_info = f"DataFrame with {len(result)} rows and {len(result.columns)} columns"
            if len(result) > max_rows:
                display_df = result.head(max_rows)
                rows_info += f" (showing first {max_rows} rows)"
            else:
                display_df = result
            
            return f"{rows_info}\n\n{display_df.to_string()}"
        
        elif isinstance(result, SparkDataFrame):
            # Convert Spark DataFrame to Pandas for display
            count = result.count()
            rows_info = f"Spark DataFrame with {count} rows"
            
            if count > max_rows:
                display_df = result.limit(max_rows).toPandas()
                rows_info += f" (showing first {max_rows} rows)"
            else:
                display_df = result.toPandas()
            
            return f"{rows_info}\n\n{display_df.to_string()}"
        
        elif isinstance(result, (dict, list)):
            return json.dumps(result, indent=2, default=str)
        
        else:
            return str(result) 


class CodePlanningTool(BasePythonTool):
    """Tool for planning Python code execution"""
    
    def __init__(
        self,
        llm_provider,
        db_connector,
        mlflow_logger,
        config: PythonToolConfig,
        circuit_breaker=None,
        correlation_id: str = ""
    ):
        super().__init__(config, circuit_breaker, correlation_id)
        self.llm_provider = llm_provider
        self.db_connector = db_connector
        self.mlflow_logger = mlflow_logger
    
    def execute(self, state: Dict[str, Any], **kwargs) -> Dict[str, Any]:
        """Plan the Python code execution approach"""
        try:
            def _plan():
                # Get the user's question from messages
                messages = state.get("messages", [])
                if not messages:
                    return {"error": "No messages found in state"}
                
                user_question = messages[-1].content
                
                # Get table schemas if available
                table_id_list = state.get("table_id_list", [])
                table_schemas = {}
                
                if table_id_list and self.db_connector:
                    table_schemas = self.db_connector.get_tables_schema(table_id_list)
                    schema_description = self.db_connector.format_schema_description(table_schemas)
                else:
                    schema_description = "No table schemas available"
                
                # Get vector indices if available
                vector_indices = state.get("vector_index_list", [])
                
                # Build planning prompt
                prompt = PythonPromptBuilder.build_code_planning_prompt(
                    table_schemas=schema_description,
                    vector_indices=vector_indices,
                    context_info=state.get("context_info", "")
                )
                
                # Generate plan using LLM
                increment_llm_counter(
                    session_id=self.correlation_id,
                    agent_type="python_planning"
                )
                
                plan = self.llm_provider.generate_plan(user_question, prompt)
                
                # Log the plan
                if self.mlflow_logger:
                    self.mlflow_logger.log_plan(plan)
                
                self.logger.info(
                    "Generated Python execution plan",
                    extra={
                        'correlation_id': self.correlation_id,
                        'plan_length': len(plan)
                    }
                )
                
                return {"plan": plan}
            
            result = self._safe_execute(_plan)
            state.update(result)
            return state
            
        except Exception as e:
            error_msg = f"Error in code planning: {str(e)}"
            self.logger.error(error_msg, extra={'correlation_id': self.correlation_id})
            state["error"] = error_msg
            return state
    
    def get_tool_definition(self) -> Tool:
        """Get the tool definition for LangChain"""
        return Tool(
            name="plan_python_code",
            func=lambda state: self.execute(state),
            description="Plan the approach for Python code execution based on user requirements"
        )


class CodeGenerationTool(BasePythonTool):
    """Tool for generating Python code"""
    
    def __init__(
        self,
        llm_provider,
        db_connector,
        mlflow_logger,
        config: PythonToolConfig,
        circuit_breaker=None,
        correlation_id: str = ""
    ):
        super().__init__(config, circuit_breaker, correlation_id)
        self.llm_provider = llm_provider
        self.db_connector = db_connector
        self.mlflow_logger = mlflow_logger
    
    def execute(self, state: Dict[str, Any], **kwargs) -> Dict[str, Any]:
        """Generate Python code based on the plan"""
        try:
            def _generate():
                # Get the user's question and plan
                messages = state.get("messages", [])
                if not messages:
                    return {"error": "No messages found in state"}
                
                user_question = messages[-1].content
                plan = state.get("plan", "")
                
                # Get configuration
                table_id_list = state.get("table_id_list", [])
                context_table_id_list = state.get("context_table_id_list", [])
                catalog = state.get("catalog", "main")
                schema = state.get("schema", "default")
                
                # Get table schemas
                table_schemas = {}
                if table_id_list and self.db_connector:
                    table_schemas = self.db_connector.get_tables_schema(table_id_list)
                    schema_description = self.db_connector.format_schema_description(table_schemas)
                else:
                    schema_description = "No table schemas available"
                
                # Determine task type for specialized prompts
                task_type = self._determine_task_type(user_question)
                additional_instructions = self._get_specialized_instructions(task_type)
                
                # Build code generation prompt
                prompt = PythonPromptBuilder.build_code_generation_prompt(
                    table_id_list=table_id_list,
                    table_schemas=schema_description,
                    catalog=catalog,
                    schema=schema,
                    allowed_packages=list(self.config.allowed_packages),
                    vector_indices=state.get("vector_index_list", []),
                    context_table_id_list=context_table_id_list,
                    max_rows=self.config.max_result_rows,
                    additional_instructions=additional_instructions
                )
                
                # Generate code using LLM
                increment_llm_counter(
                    session_id=self.correlation_id,
                    agent_type="python_generation"
                )
                
                generated_code = self.llm_provider.generate_code(
                    question=user_question,
                    prompt=prompt,
                    plan=plan
                )
                
                # Extract code from tags
                code = self._extract_code_from_tags(generated_code)
                
                # Log the generated code
                if self.mlflow_logger:
                    self.mlflow_logger.log_code(code, version="initial")
                
                self.logger.info(
                    "Generated Python code",
                    extra={
                        'correlation_id': self.correlation_id,
                        'code_length': len(code),
                        'task_type': task_type
                    }
                )
                
                return {"generated_code": code, "task_type": task_type}
            
            result = self._safe_execute(_generate)
            state.update(result)
            return state
            
        except Exception as e:
            error_msg = f"Error in code generation: {str(e)}"
            self.logger.error(error_msg, extra={'correlation_id': self.correlation_id})
            state["error"] = error_msg
            return state
    
    def _determine_task_type(self, question: str) -> str:
        """Determine the type of task from the question"""
        question_lower = question.lower()
        
        if any(term in question_lower for term in ['model', 'predict', 'train', 'ml', 'machine learning']):
            return "ml_analysis"
        elif any(term in question_lower for term in ['risk', 'var', 'volatility', 'sharpe']):
            return "risk_analysis"
        elif any(term in question_lower for term in ['npv', 'irr', 'cash flow', 'discount']):
            return "financial_modeling"
        elif any(term in question_lower for term in ['vector', 'search', 'similarity']):
            return "vector_search"
        else:
            return "general"
    
    def _get_specialized_instructions(self, task_type: str) -> str:
        """Get specialized instructions based on task type"""
        if task_type == "ml_analysis":
            return SpecializedPythonPrompts.get_ml_analysis_prompt()
        elif task_type == "risk_analysis":
            return SpecializedPythonPrompts.get_risk_analysis_prompt()
        elif task_type == "financial_modeling":
            return SpecializedPythonPrompts.get_financial_modeling_prompt()
        elif task_type == "vector_search":
            return SpecializedPythonPrompts.get_vector_search_prompt()
        else:
            return ""
    
    def _extract_code_from_tags(self, text: str) -> str:
        """Extract code from <python>...</python> tags"""
        pattern = r'<python>(.*?)</python>'
        matches = re.findall(pattern, text, re.DOTALL)
        if matches:
            return matches[0].strip()
        return text.strip()
    
    def get_tool_definition(self) -> Tool:
        """Get the tool definition for LangChain"""
        return Tool(
            name="generate_python_code",
            func=lambda state: self.execute(state),
            description="Generate Python code based on the execution plan"
        )


class CodeValidationTool(BasePythonTool):
    """Tool for validating Python code"""
    
    def __init__(
        self,
        llm_provider,
        mlflow_logger,
        config: PythonToolConfig,
        circuit_breaker=None,
        correlation_id: str = ""
    ):
        super().__init__(config, circuit_breaker, correlation_id)
        self.llm_provider = llm_provider
        self.mlflow_logger = mlflow_logger
        self.security_validator = CodeSecurityValidator(config)
    
    def execute(self, state: Dict[str, Any], **kwargs) -> Dict[str, Any]:
        """Validate the generated Python code"""
        try:
            def _validate():
                # Get the generated code
                generated_code = state.get("generated_code", "")
                if not generated_code:
                    return {"error": "No generated code found to validate"}
                
                # Get the original request
                messages = state.get("messages", [])
                original_request = messages[-1].content if messages else ""
                
                # First, perform security validation
                is_secure, security_issues = self.security_validator.validate_code(generated_code)
                
                if not is_secure:
                    self.logger.warning(
                        "Security issues found in code",
                        extra={
                            'correlation_id': self.correlation_id,
                            'issues': security_issues
                        }
                    )
                    
                    # Try to fix security issues using LLM
                    validation_prompt = PythonPromptBuilder.build_code_validation_prompt(
                        original_request=original_request,
                        generated_code=generated_code,
                        allowed_packages=list(self.config.allowed_packages)
                    )
                    
                    increment_llm_counter(
                        session_id=self.correlation_id,
                        agent_type="python_validation"
                    )
                    
                    validated_code = self.llm_provider.validate_code(
                        original_request=original_request,
                        generated_code=generated_code,
                        prompt=validation_prompt
                    )
                    
                    # Extract validated code
                    validated_code = self._extract_code_from_tags(validated_code)
                    
                    # Re-check security
                    is_secure, security_issues = self.security_validator.validate_code(validated_code)
                    
                    if not is_secure:
                        return {
                            "validation_passed": False,
                            "validation_issues": security_issues,
                            "validated_code": None
                        }
                else:
                    validated_code = generated_code
                
                # Log the validation result
                if self.mlflow_logger:
                    self.mlflow_logger.log_code_validation(
                        validation_passed=is_secure,
                        issues=security_issues if not is_secure else None
                    )
                
                self.logger.info(
                    "Code validation completed",
                    extra={
                        'correlation_id': self.correlation_id,
                        'validation_passed': is_secure,
                        'code_modified': validated_code != generated_code
                    }
                )
                
                return {
                    "validation_passed": True,
                    "validated_code": validated_code,
                    "validation_issues": []
                }
            
            result = self._safe_execute(_validate)
            state.update(result)
            return state
            
        except Exception as e:
            error_msg = f"Error in code validation: {str(e)}"
            self.logger.error(error_msg, extra={'correlation_id': self.correlation_id})
            state["error"] = error_msg
            state["validation_passed"] = False
            return state
    
    def _extract_code_from_tags(self, text: str) -> str:
        """Extract code from <python>...</python> tags"""
        pattern = r'<python>(.*?)</python>'
        matches = re.findall(pattern, text, re.DOTALL)
        if matches:
            return matches[0].strip()
        return text.strip()
    
    def get_tool_definition(self) -> Tool:
        """Get the tool definition for LangChain"""
        return Tool(
            name="validate_python_code",
            func=lambda state: self.execute(state),
            description="Validate Python code for security and correctness"
        ) 


class CodeExecutionTool(BasePythonTool):
    """Tool for executing Python code"""
    
    def __init__(
        self,
        spark: SparkSession,
        db_connector,
        mlflow_logger,
        config: PythonToolConfig,
        circuit_breaker=None,
        correlation_id: str = ""
    ):
        super().__init__(config, circuit_breaker, correlation_id)
        self.spark = spark
        self.db_connector = db_connector
        self.mlflow_logger = mlflow_logger
        self.code_executor = CodeExecutor(spark, config)
    
    def execute(self, state: Dict[str, Any], **kwargs) -> Dict[str, Any]:
        """Execute the validated Python code"""
        try:
            def _execute():
                # Get the validated code
                validated_code = state.get("validated_code", "")
                if not validated_code:
                    return {"error": "No validated code found to execute"}
                
                # Check if validation passed
                if not state.get("validation_passed", False):
                    return {"error": "Code validation failed, cannot execute"}
                
                # Prepare execution context
                context = {
                    'catalog': state.get("catalog", "main"),
                    'schema': state.get("schema", "default"),
                    'table_id_list': state.get("table_id_list", []),
                    'context_table_id_list': state.get("context_table_id_list", []),
                }
                
                self.logger.info(
                    "Executing Python code",
                    extra={
                        'correlation_id': self.correlation_id,
                        'code_length': len(validated_code)
                    }
                )
                
                # Execute the code
                result, metadata = self.code_executor.execute_code(validated_code, context)
                
                # Format the result
                formatted_result = self.code_executor.format_result(result)
                
                # Save results if configured
                result_path = None
                if result is not None and state.get("task_run_id"):
                    result_path = self._save_results(result, state.get("task_run_id"))
                
                # Log execution results
                if self.mlflow_logger:
                    self.mlflow_logger.log_execution_results(
                        success=metadata.get('error') is None,
                        result_path=result_path,
                        execution_time=metadata.get('execution_time', 0),
                        error_message=metadata.get('error', {}).get('message') if metadata.get('error') else None
                    )
                
                self.logger.info(
                    "Code execution completed",
                    extra={
                        'correlation_id': self.correlation_id,
                        'success': metadata.get('error') is None,
                        'execution_time': metadata.get('execution_time', 0),
                        'result_type': type(result).__name__ if result is not None else 'None'
                    }
                )
                
                return {
                    "execution_result": formatted_result,
                    "execution_metadata": metadata,
                    "result_path": result_path,
                    "execution_success": metadata.get('error') is None
                }
            
            result = self._safe_execute(_execute)
            state.update(result)
            return state
            
        except Exception as e:
            error_msg = f"Error in code execution: {str(e)}"
            self.logger.error(error_msg, extra={'correlation_id': self.correlation_id})
            state["error"] = error_msg
            state["execution_success"] = False
            return state
    
    def _save_results(self, result: Any, task_run_id: str) -> Optional[str]:
        """Save execution results to Databricks volume"""
        try:
            # Convert result to JSON-serializable format
            if isinstance(result, pd.DataFrame):
                save_data = result.to_dict('records')
            elif isinstance(result, SparkDataFrame):
                save_data = result.toPandas().to_dict('records')
            else:
                save_data = result
            
            # Create save path
            save_path = f"/Volumes/{self.db_connector.catalog}/{self.db_connector.schema}/mainchatbot/python_results/{task_run_id}.json"
            
            # Save using Spark
            save_df = self.spark.createDataFrame([{"result": json.dumps(save_data, default=str)}])
            save_df.write.mode("overwrite").json(save_path)
            
            return save_path
            
        except Exception as e:
            self.logger.error(f"Error saving results: {str(e)}")
            return None
    
    def get_tool_definition(self) -> Tool:
        """Get the tool definition for LangChain"""
        return Tool(
            name="execute_python_code",
            func=lambda state: self.execute(state),
            description="Execute validated Python code in a controlled environment"
        )


class ResultAnalysisTool(BasePythonTool):
    """Tool for analyzing Python execution results"""
    
    def __init__(
        self,
        llm_provider,
        mlflow_logger,
        config: PythonToolConfig,
        circuit_breaker=None,
        correlation_id: str = ""
    ):
        super().__init__(config, circuit_breaker, correlation_id)
        self.llm_provider = llm_provider
        self.mlflow_logger = mlflow_logger
    
    def execute(self, state: Dict[str, Any], **kwargs) -> Dict[str, Any]:
        """Analyze the execution results"""
        try:
            def _analyze():
                # Get execution results
                execution_result = state.get("execution_result", "")
                execution_metadata = state.get("execution_metadata", {})
                
                if not execution_result and not execution_metadata.get('error'):
                    return {"error": "No execution results found to analyze"}
                
                # Get original question and code
                messages = state.get("messages", [])
                user_question = messages[-1].content if messages else ""
                executed_code = state.get("validated_code", "")
                
                # Prepare analysis based on execution outcome
                if execution_metadata.get('error'):
                    # Handle error case
                    error_info = execution_metadata['error']
                    prompt = PythonPromptBuilder.build_error_handling_prompt(
                        user_request=user_question,
                        attempted_code=executed_code,
                        error_message=error_info.get('message', ''),
                        error_traceback=error_info.get('traceback', ''),
                        available_tables=state.get("table_id_list", []),
                        allowed_packages=list(self.config.allowed_packages)
                    )
                    
                    increment_llm_counter(
                        session_id=self.correlation_id,
                        agent_type="python_error_analysis"
                    )
                    
                    analysis = self.llm_provider.analyze_error(
                        question=user_question,
                        error_info=error_info,
                        prompt=prompt
                    )
                else:
                    # Analyze successful execution
                    task_type = state.get("task_type", "general")
                    analysis_focus = self._get_analysis_focus(task_type)
                    
                    # Calculate execution statistics
                    exec_time = execution_metadata.get('execution_time', 0)
                    stdout = execution_metadata.get('stdout', '')
                    
                    # Estimate rows processed (simplified)
                    rows_processed = self._estimate_rows_processed(execution_result)
                    memory_used = self._estimate_memory_usage(execution_result)
                    
                    prompt = PythonPromptBuilder.build_result_analysis_prompt(
                        question=user_question,
                        code=executed_code,
                        results=execution_result,
                        execution_time=exec_time,
                        rows_processed=rows_processed,
                        memory_used=memory_used,
                        analysis_focus=analysis_focus
                    )
                    
                    increment_llm_counter(
                        session_id=self.correlation_id,
                        agent_type="python_result_analysis"
                    )
                    
                    analysis = self.llm_provider.analyze_results(
                        question=user_question,
                        results=execution_result,
                        prompt=prompt
                    )
                
                # Format the analysis
                formatted_analysis = format_response(analysis)
                
                # Log the analysis
                if self.mlflow_logger:
                    self.mlflow_logger.log_analysis(formatted_analysis)
                
                self.logger.info(
                    "Result analysis completed",
                    extra={
                        'correlation_id': self.correlation_id,
                        'analysis_length': len(formatted_analysis),
                        'was_error': execution_metadata.get('error') is not None
                    }
                )
                
                return {"final_analysis": formatted_analysis}
            
            result = self._safe_execute(_analyze)
            state.update(result)
            return state
            
        except Exception as e:
            error_msg = f"Error in result analysis: {str(e)}"
            self.logger.error(error_msg, extra={'correlation_id': self.correlation_id})
            state["error"] = error_msg
            return state
    
    def _get_analysis_focus(self, task_type: str) -> str:
        """Get analysis focus based on task type"""
        focus_map = {
            "ml_analysis": "Focus on model performance metrics, feature importance, and prediction quality.",
            "risk_analysis": "Emphasize risk metrics interpretation, confidence intervals, and risk factors.",
            "financial_modeling": "Highlight financial metrics, assumptions, and sensitivity to parameters.",
            "vector_search": "Focus on relevance scores, result quality, and search effectiveness.",
            "general": "Provide comprehensive analysis of results and business implications."
        }
        return focus_map.get(task_type, focus_map["general"])
    
    def _estimate_rows_processed(self, result_str: str) -> int:
        """Estimate number of rows processed from result string"""
        # Simple heuristic - look for "X rows" pattern
        import re
        match = re.search(r'(\d+)\s+rows', result_str)
        if match:
            return int(match.group(1))
        
        # Count newlines as approximation
        return result_str.count('\n')
    
    def _estimate_memory_usage(self, result_str: str) -> str:
        """Estimate memory usage from result"""
        # Simple estimation based on string size
        size_bytes = len(result_str.encode('utf-8'))
        if size_bytes < 1024:
            return f"{size_bytes} bytes"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f} KB"
        else:
            return f"{size_bytes / (1024 * 1024):.1f} MB"
    
    def get_tool_definition(self) -> Tool:
        """Get the tool definition for LangChain"""
        return Tool(
            name="analyze_python_results",
            func=lambda state: self.execute(state),
            description="Analyze Python execution results and provide insights"
        )


class PythonToolFactory:
    """Factory for creating Python execution tools"""
    
    def __init__(self, config: PythonToolConfig = None):
        self.config = config or PythonToolConfig()
        self._tools = []
    
    def create_code_planning_tool(
        self,
        llm_provider,
        db_connector,
        mlflow_logger,
        circuit_breaker=None,
        correlation_id: str = ""
    ) -> CodePlanningTool:
        """Create a code planning tool"""
        tool = CodePlanningTool(
            llm_provider=llm_provider,
            db_connector=db_connector,
            mlflow_logger=mlflow_logger,
            config=self.config,
            circuit_breaker=circuit_breaker,
            correlation_id=correlation_id
        )
        self._tools.append(tool)
        return tool
    
    def create_code_generation_tool(
        self,
        llm_provider,
        db_connector,
        mlflow_logger,
        circuit_breaker=None,
        correlation_id: str = ""
    ) -> CodeGenerationTool:
        """Create a code generation tool"""
        tool = CodeGenerationTool(
            llm_provider=llm_provider,
            db_connector=db_connector,
            mlflow_logger=mlflow_logger,
            config=self.config,
            circuit_breaker=circuit_breaker,
            correlation_id=correlation_id
        )
        self._tools.append(tool)
        return tool
    
    def create_code_validation_tool(
        self,
        llm_provider,
        mlflow_logger,
        circuit_breaker=None,
        correlation_id: str = ""
    ) -> CodeValidationTool:
        """Create a code validation tool"""
        tool = CodeValidationTool(
            llm_provider=llm_provider,
            mlflow_logger=mlflow_logger,
            config=self.config,
            circuit_breaker=circuit_breaker,
            correlation_id=correlation_id
        )
        self._tools.append(tool)
        return tool
    
    def create_code_execution_tool(
        self,
        spark: SparkSession,
        db_connector,
        mlflow_logger,
        circuit_breaker=None,
        correlation_id: str = ""
    ) -> CodeExecutionTool:
        """Create a code execution tool"""
        tool = CodeExecutionTool(
            spark=spark,
            db_connector=db_connector,
            mlflow_logger=mlflow_logger,
            config=self.config,
            circuit_breaker=circuit_breaker,
            correlation_id=correlation_id
        )
        self._tools.append(tool)
        return tool
    
    def create_result_analysis_tool(
        self,
        llm_provider,
        mlflow_logger,
        circuit_breaker=None,
        correlation_id: str = ""
    ) -> ResultAnalysisTool:
        """Create a result analysis tool"""
        tool = ResultAnalysisTool(
            llm_provider=llm_provider,
            mlflow_logger=mlflow_logger,
            config=self.config,
            circuit_breaker=circuit_breaker,
            correlation_id=correlation_id
        )
        self._tools.append(tool)
        return tool
    
    def get_all_tools(self) -> List[Tool]:
        """Get all created tools"""
        return [tool.get_tool_definition() for tool in self._tools]
    
    def get_tools_info(self) -> List[Dict[str, str]]:
        """Get information about all tools"""
        return [
            {
                "name": tool.get_tool_definition().name,
                "description": tool.get_tool_definition().description
            }
            for tool in self._tools
        ]
    
    def clear_tools(self):
        """Clear all created tools"""
        self._tools.clear()


def create_python_workflow_graph(
    llm_provider,
    spark: SparkSession,
    db_connector,
    mlflow_logger,
    chat_history=None,
    config: PythonToolConfig = None,
    circuit_breakers: Optional[Dict[str, Any]] = None,
    correlation_id: str = ""
):
    """
    Create a LangGraph workflow for Python code execution
    
    This creates a graph that:
    1. Plans the approach
    2. Generates Python code
    3. Validates the code for security
    4. Executes the code
    5. Analyzes the results
    """
    from langgraph.graph import StateGraph, END
    from langgraph.graph.state import CompiledStateGraph
    
    # Create tool factory
    factory = PythonToolFactory(config or PythonToolConfig())
    
    # Get circuit breakers
    cb_llm = circuit_breakers.get('llm') if circuit_breakers else None
    cb_exec = circuit_breakers.get('execution') if circuit_breakers else None
    
    # Create tools
    planning_tool = factory.create_code_planning_tool(
        llm_provider, db_connector, mlflow_logger, cb_llm, correlation_id
    )
    generation_tool = factory.create_code_generation_tool(
        llm_provider, db_connector, mlflow_logger, cb_llm, correlation_id
    )
    validation_tool = factory.create_code_validation_tool(
        llm_provider, mlflow_logger, cb_llm, correlation_id
    )
    execution_tool = factory.create_code_execution_tool(
        spark, db_connector, mlflow_logger, cb_exec, correlation_id
    )
    analysis_tool = factory.create_result_analysis_tool(
        llm_provider, mlflow_logger, cb_llm, correlation_id
    )
    
    # Create workflow
    workflow = StateGraph(dict)
    
    # Add nodes
    workflow.add_node("plan", planning_tool.execute)
    workflow.add_node("generate", generation_tool.execute)
    workflow.add_node("validate", validation_tool.execute)
    workflow.add_node("execute", execution_tool.execute)
    workflow.add_node("analyze", analysis_tool.execute)
    
    # Add chat history logging if available
    if chat_history:
        def log_interaction(state: Dict[str, Any]) -> Dict[str, Any]:
            """Log the interaction to chat history"""
            try:
                # Log user message
                messages = state.get("messages", [])
                if messages:
                    chat_history.log_message(
                        role="user",
                        content=messages[-1].content,
                        metadata={"correlation_id": correlation_id}
                    )
                
                # Log assistant response
                final_analysis = state.get("final_analysis", "")
                if final_analysis:
                    chat_history.log_message(
                        role="assistant",
                        content=final_analysis,
                        metadata={
                            "correlation_id": correlation_id,
                            "execution_success": state.get("execution_success", False)
                        }
                    )
            except Exception as e:
                logger.error(f"Error logging to chat history: {str(e)}")
            
            return state
        
        workflow.add_node("log_history", log_interaction)
    
    # Define edges
    workflow.set_entry_point("plan")
    workflow.add_edge("plan", "generate")
    workflow.add_edge("generate", "validate")
    
    # Conditional edge based on validation
    def should_execute(state: Dict[str, Any]) -> str:
        if state.get("validation_passed", False):
            return "execute"
        else:
            return "analyze"  # Skip execution, go to analysis
    
    workflow.add_conditional_edges("validate", should_execute)
    workflow.add_edge("execute", "analyze")
    
    if chat_history:
        workflow.add_edge("analyze", "log_history")
        workflow.add_edge("log_history", END)
    else:
        workflow.add_edge("analyze", END)
    
    # Compile the graph
    return workflow.compile() 