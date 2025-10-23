"""
Python Code Execution Agent

This module implements a LangGraph-based agent for Python code execution
in Databricks environments, specialized for financial analysis, data science,
and quantitative methods.
"""

import logging
import os
import time
import uuid
from datetime import datetime
from typing import Any, Dict, Generator, List, Optional

import mlflow
from databricks_langchain import ChatDatabricks
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
#from langgraph.graph import CompiledGraph
from pyspark.sql import SparkSession

#from SQL.counter_store import increment_llm_counter
#from ..SQL.db_utils import ChatHistoryManager, DatabricksConnector
#from ..SQL.llm_utils import LLMProvider, LLMConfig, create_llm_provider
#from ..SQL.mlflow_logger import MLflowLogger
#from ..SQL.response_formatter import format_response

from .python_config import (
    PythonAgentConfig, DeploymentProfile, 
    create_config_for_agent, get_default_config
)
from .python_prompts import PythonPromptBuilder
from .python_tools import (
    create_python_workflow_graph, PythonToolConfig,
    PythonToolFactory
)

# Import shared types from scalata_agent SDK
try:
    from scalata_agent import ChatAgent, ChatAgentMessage, ChatAgentResponse, ChatAgentChunk, ChatContext
except ImportError:
    # Fallback definitions if SDK not available
    from dataclasses import dataclass
    from typing import Protocol
    
    @dataclass
    class ChatAgentMessage:
        role: str
        content: str
    
    @dataclass
    class ChatAgentResponse:
        content: str
        metadata: Optional[Dict[str, Any]] = None
    
    @dataclass
    class ChatAgentChunk:
        content: str
        metadata: Optional[Dict[str, Any]] = None
    
    @dataclass
    class ChatContext:
        session_id: Optional[str] = None
        user_id: Optional[str] = None
        metadata: Optional[Dict[str, Any]] = None
    
    class ChatAgent(Protocol):
        def predict(self, messages: List[ChatAgentMessage], context: Optional[ChatContext] = None) -> ChatAgentResponse:
            ...
        
        def predict_stream(self, messages: List[ChatAgentMessage], context: Optional[ChatContext] = None) -> Generator[ChatAgentChunk, None, 
        None]:
            ...

# Set up logging
logger = logging.getLogger(__name__)


class CircuitBreakerError(Exception):
    """Exception raised when circuit breaker is open"""
    pass


class CircuitBreaker:
    """Circuit breaker pattern implementation"""
    
    def __init__(self, failure_threshold: int = 5, timeout: int = 60):
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.failure_count = 0
        self.last_failure_time = None
        self.state = "CLOSED"  # CLOSED, OPEN, HALF_OPEN
    
    def call(self, func, *args, **kwargs):
        if self.state == "OPEN":
            if time.time() - self.last_failure_time > self.timeout:
                self.state = "HALF_OPEN"
            else:
                raise CircuitBreakerError("Circuit breaker is OPEN")
        
        try:
            result = func(*args, **kwargs)
            self._on_success()
            return result
        except Exception as e:
            self._on_failure()
            raise e
    
    def _on_success(self):
        self.failure_count = 0
        self.state = "CLOSED"
    
    def _on_failure(self):
        self.failure_count += 1
        self.last_failure_time = time.time()
        if self.failure_count >= self.failure_threshold:
            self.state = "OPEN"


class PythonAgent(ChatAgent):
    """
    Databricks-optimized LangGraph-based Python execution agent for Scalata.ai
    
    This agent specializes in:
    - Python code generation and execution
    - Financial analysis and modeling
    - Machine learning and statistics
    - Data manipulation with Spark/Pandas
    - Vector search operations
    
    Architecture:
    - Uses LangGraph for workflow orchestration
    - Implements security validation for code execution
    - Integrates with Databricks services
    - Supports both interactive and model serving modes
    
    Example:
        >>> config = create_config_for_agent(catalog="finance", database="main")
        >>> agent = PythonAgent(config)
        >>> response = agent.predict([ChatAgentMessage(role="user", content="Calculate VaR for portfolio")])
    
    Args:
        config: PythonAgentConfig containing all agent settings
        
    Raises:
        ValueError: If required configuration is missing
        EnvironmentError: If Databricks connection fails
    """
    
    def __init__(self, config: PythonAgentConfig):
        self.config = config
        self.correlation_id = config.correlation_id or str(uuid.uuid4())[:8]
        
        # Set up logging with correlation ID
        self.logger = logging.getLogger(f"{__name__}.PythonAgent")
        self.logger.info(
            "Initializing Python Agent",
            extra={
                'correlation_id': self.correlation_id,
                'profile': config.profile.value,
                'catalog': config.databricks.catalog,
                'database': config.databricks.database
            }
        )
        
        # Validate environment
        self._validate_environment()
        
        # Initialize components
        self.spark = self._initialize_spark()
        self.db_connector = self._initialize_db_connector()
        self.llm_provider = self._initialize_llm_provider()
        self.mlflow_logger = self._initialize_mlflow_logger()
        self.chat_history = self._initialize_chat_history()
        
        # Initialize circuit breakers
        self.circuit_breakers = {
            'llm': CircuitBreaker(
                failure_threshold=config.circuit_breaker.llm_failure_threshold,
                timeout=config.circuit_breaker.llm_timeout
            ),
            'execution': CircuitBreaker(
                failure_threshold=config.circuit_breaker.execution_failure_threshold,
                timeout=config.circuit_breaker.execution_timeout
            )
        }
        
        # Build the LangGraph workflow
        self.graph = self._build_graph()
        
        self.logger.info(
            "Python Agent initialized successfully",
            extra={'correlation_id': self.correlation_id}
        )
    
    def _validate_environment(self):
        """Validate that required environment variables are set"""
        required_vars = ["DATABRICKS_HOST", "DATABRICKS_TOKEN"]
        
        if self.config.databricks.is_model_serving:
            required_vars.append("SQL_WAREHOUSE_ID")
        
        missing_vars = []
        for var in required_vars:
            if not os.getenv(var):
                # Check alternative names
                if var == "DATABRICKS_HOST" and os.getenv("DATABRICKS_SERVER_HOSTNAME"):
                    continue
                if var == "DATABRICKS_TOKEN" and os.getenv("DATABRICKS_ACCESS_TOKEN"):
                    continue
                missing_vars.append(var)
        
        if missing_vars and self.config.profile == DeploymentProfile.PRODUCTION:
            raise EnvironmentError(
                f"Missing required environment variables: {missing_vars}"
            )
        elif missing_vars:
            self.logger.warning(
                f"Missing environment variables: {missing_vars}. "
                "Some features may not work properly."
            )
    
    def _initialize_spark(self) -> Optional[SparkSession]:
        """Initialize Spark session if not in model serving mode"""
        if self.config.databricks.is_model_serving:
            return None
        
        try:
            spark = SparkSession.builder.appName("PythonAgent").getOrCreate()
            spark.conf.set("spark.sql.execution.arrow.pyspark.enabled", "true")
            return spark
        except Exception as e:
            self.logger.error(f"Failed to initialize Spark: {str(e)}")
            if self.config.profile == DeploymentProfile.PRODUCTION:
                raise
            return None
    
    def _initialize_db_connector(self) -> DatabricksConnector:
        """Initialize database connector"""
        return DatabricksConnector(
            server_hostname=self.config.databricks.server_hostname,
            http_path=self.config.databricks.http_path,
            access_token=self.config.databricks.access_token,
            catalog_name=self.config.databricks.catalog,
            schema_name=self.config.databricks.database
        )
    
    def _initialize_llm_provider(self) -> LLMProvider:
        """Initialize LLM provider"""
        llm_config = LLMConfig(
            endpoint=self.config.databricks.llm_endpoint,
            temperature=self.config.llm.temperature,
            max_tokens=self.config.llm.max_tokens,
            timeout=self.config.llm.timeout,
            max_retries=self.config.llm.max_retries
        )
        
        return create_llm_provider(
            endpoint=llm_config.endpoint,
            temperature=llm_config.temperature,
            max_tokens=llm_config.max_tokens,
            spark_session=self.spark
        )
    
    def _initialize_mlflow_logger(self) -> MLflowLogger:
        """Initialize MLflow logger"""
        try:
            return MLflowLogger(
                catalog_name=self.config.databricks.catalog,
                schema_name=self.config.databricks.database,
                experiment_prefix=self.config.logging.mlflow_experiment_prefix
            )
        except Exception as e:
            self.logger.warning(f"Failed to initialize MLflow logger: {str(e)}")
            return None
    
    def _initialize_chat_history(self) -> Optional[ChatHistoryManager]:
        """Initialize chat history manager if chat_id is provided"""
        if not self.config.chat_id:
            return None
        
        try:
            return ChatHistoryManager(
                connector=self.db_connector,
                chat_id=self.config.chat_id
            )
        except Exception as e:
            self.logger.warning(f"Failed to initialize chat history: {str(e)}")
            return None
    
    def _build_graph(self):
        """Build the LangGraph workflow"""
        # Create tool configuration
        tool_config = PythonToolConfig(
            max_execution_time=self.config.python_execution.max_execution_time,
            max_memory_mb=self.config.python_execution.max_memory_mb,
            allowed_packages=self.config.python_execution.allowed_packages,
            forbidden_operations=self.config.python_execution.forbidden_operations,
            max_result_rows=self.config.python_execution.max_result_rows,
            max_retries=self.config.llm.max_retries
        )
        
        # Create the workflow graph
        graph = create_python_workflow_graph(
            llm_provider=self.llm_provider,
            spark=self.spark,
            db_connector=self.db_connector,
            mlflow_logger=self.mlflow_logger,
            chat_history=self.chat_history,
            config=tool_config,
            circuit_breakers=self.circuit_breakers,
            correlation_id=self.correlation_id
        )
        
        return graph
    
    def predict(
        self,
        messages: List[ChatAgentMessage],
        context: Optional[ChatContext] = None,
        custom_inputs: Optional[dict[str, Any]] = None,
    ) -> ChatAgentResponse:
        """
        Generate Python code and execute it based on user messages [[memory:2883257]]
        
        Args:
            messages: List of chat messages
            context: Optional chat context
            custom_inputs: Optional custom inputs for the graph
            
        Returns:
            ChatAgentResponse with execution results
        """
        start_time = time.time()
        
        # Start MLflow run if logger is available
        if self.mlflow_logger:
            run = self.mlflow_logger.start_run(
                run_name=f"python_agent_{self.correlation_id}",
                task_id=self.config.task_run_id,
                chat_id=self.config.chat_id
            )
        
        try:
            # Log the question
            if messages and self.mlflow_logger:
                self.mlflow_logger.log_question(messages[-1].content)
            
            # Prepare initial state
            initial_state = {
                "messages": messages,
                "table_id_list": self.config.table_id_list,
                "context_table_id_list": self.config.context_table_id_list,
                "table_id_to_name": self.config.table_id_to_name,
                "vector_index_list": self.config.vector_index_list,
                "catalog": self.config.databricks.catalog,
                "schema": self.config.databricks.database,
                "task_run_id": self.config.task_run_id,
                "chat_id": self.config.chat_id,
                "correlation_id": self.correlation_id
            }
            
            # Add custom inputs if provided
            if custom_inputs:
                initial_state.update(custom_inputs)
            
            # Add context if provided
            if context:
                initial_state["context"] = context
            
            # Execute the graph
            self.logger.info(
                "Executing Python workflow",
                extra={
                    'correlation_id': self.correlation_id,
                    'message_count': len(messages)
                }
            )
            
            # Increment LLM counter for tracking [[memory:2883257]]
            increment_llm_counter(
                session_id=self.correlation_id,
                agent_type="python_agent"
            )
            
            final_state = self.graph.invoke(initial_state)
            
            # Extract the final analysis
            final_analysis = final_state.get("final_analysis", "")
            error = final_state.get("error")
            
            if error:
                response_content = f"Error occurred: {error}"
                self.logger.error(
                    "Workflow execution failed",
                    extra={
                        'correlation_id': self.correlation_id,
                        'error': error
                    }
                )
            else:
                response_content = final_analysis
            
            # Prepare metadata
            execution_time = time.time() - start_time
            metadata = {
                "correlation_id": self.correlation_id,
                "execution_time": execution_time,
                "execution_success": final_state.get("execution_success", False),
                "validation_passed": final_state.get("validation_passed", False),
                "task_type": final_state.get("task_type", "general"),
                "result_path": final_state.get("result_path")
            }
            
            # Log metrics
            if self.mlflow_logger:
                self.mlflow_logger.log_metrics({
                    "execution_time": execution_time,
                    "success": 1.0 if not error else 0.0,
                    "validation_passed": 1.0 if final_state.get("validation_passed") else 0.0
                })
            
            self.logger.info(
                "Python workflow completed",
                extra={
                    'correlation_id': self.correlation_id,
                    'execution_time': execution_time,
                    'success': not error
                }
            )
            
            return ChatAgentResponse(
                content=response_content,
                metadata=metadata
            )
            
        except Exception as e:
            error_msg = f"Error in Python agent: {str(e)}"
            self.logger.error(
                error_msg,
                extra={
                    'correlation_id': self.correlation_id,
                    'error_type': type(e).__name__
                }
            )
            
            return ChatAgentResponse(
                content=f"An error occurred while processing your request: {str(e)}",
                metadata={
                    "correlation_id": self.correlation_id,
                    "error": str(e),
                    "error_type": type(e).__name__
                }
            )
        
        finally:
            # End MLflow run
            if self.mlflow_logger:
                self.mlflow_logger.end_run()
    
    def predict_stream(
        self,
        messages: List[ChatAgentMessage],
        context: Optional[ChatContext] = None,
        custom_inputs: Optional[dict[str, Any]] = None,
    ) -> Generator[ChatAgentChunk, None, None]:
        """
        Stream Python code generation and execution results [[memory:2883257]]
        
        Args:
            messages: List of chat messages
            context: Optional chat context
            custom_inputs: Optional custom inputs for the graph
            
        Yields:
            ChatAgentChunk with incremental results
        """
        start_time = time.time()
        
        # Start MLflow run if logger is available
        if self.mlflow_logger:
            run = self.mlflow_logger.start_run(
                run_name=f"python_agent_stream_{self.correlation_id}",
                task_id=self.config.task_run_id,
                chat_id=self.config.chat_id
            )
        
        try:
            # Prepare initial state (same as predict)
            initial_state = {
                "messages": messages,
                "table_id_list": self.config.table_id_list,
                "context_table_id_list": self.config.context_table_id_list,
                "table_id_to_name": self.config.table_id_to_name,
                "vector_index_list": self.config.vector_index_list,
                "catalog": self.config.databricks.catalog,
                "schema": self.config.databricks.database,
                "task_run_id": self.config.task_run_id,
                "chat_id": self.config.chat_id,
                "correlation_id": self.correlation_id
            }
            
            if custom_inputs:
                initial_state.update(custom_inputs)
            
            if context:
                initial_state["context"] = context
            
            # Increment LLM counter [[memory:2883257]]
            increment_llm_counter(
                session_id=self.correlation_id,
                agent_type="python_agent_stream"
            )
            
            # Stream the graph execution
            accumulated_content = []
            
            for event in self.graph.stream(initial_state):
                # Extract content from different nodes
                if "plan" in event:
                    plan = event["plan"].get("plan", "")
                    if plan:
                        chunk_content = f"📋 **Planning Approach:**\n{plan}\n\n"
                        accumulated_content.append(chunk_content)
                        yield ChatAgentChunk(
                            content=chunk_content,
                            metadata={"step": "planning"}
                        )
                
                elif "generate" in event:
                    code = event["generate"].get("generated_code", "")
                    if code:
                        chunk_content = f"💻 **Generated Code:**\n```python\n{code}\n```\n\n"
                        accumulated_content.append(chunk_content)
                        yield ChatAgentChunk(
                            content=chunk_content,
                            metadata={"step": "generation"}
                        )
                
                elif "validate" in event:
                    validation_passed = event["validate"].get("validation_passed", False)
                    issues = event["validate"].get("validation_issues", [])
                    
                    if validation_passed:
                        chunk_content = "✅ **Code Validation:** Passed\n\n"
                    else:
                        chunk_content = f"❌ **Code Validation:** Failed\nIssues: {', '.join(issues)}\n\n"
                    
                    accumulated_content.append(chunk_content)
                    yield ChatAgentChunk(
                        content=chunk_content,
                        metadata={"step": "validation", "passed": validation_passed}
                    )
                
                elif "execute" in event:
                    execution_success = event["execute"].get("execution_success", False)
                    
                    if execution_success:
                        chunk_content = "✅ **Execution:** Completed successfully\n\n"
                    else:
                        chunk_content = "❌ **Execution:** Failed\n\n"
                    
                    accumulated_content.append(chunk_content)
                    yield ChatAgentChunk(
                        content=chunk_content,
                        metadata={"step": "execution", "success": execution_success}
                    )
                
                elif "analyze" in event:
                    analysis = event["analyze"].get("final_analysis", "")
                    if analysis:
                        chunk_content = f"📊 **Analysis:**\n{analysis}"
                        accumulated_content.append(chunk_content)
                        yield ChatAgentChunk(
                            content=chunk_content,
                            metadata={"step": "analysis"}
                        )
            
            # Log final metrics
            execution_time = time.time() - start_time
            if self.mlflow_logger:
                self.mlflow_logger.log_metrics({
                    "stream_execution_time": execution_time,
                    "chunks_generated": len(accumulated_content)
                })
            
        except Exception as e:
            error_msg = f"Error in Python agent stream: {str(e)}"
            self.logger.error(error_msg, extra={'correlation_id': self.correlation_id})
            
            yield ChatAgentChunk(
                content=f"\n\n❌ **Error:** {str(e)}",
                metadata={"error": str(e), "step": "error"}
            )
        
        finally:
            # End MLflow run
            if self.mlflow_logger:
                self.mlflow_logger.end_run()
    
    def _convert_messages_to_dict(self, messages: List[ChatAgentMessage]) -> List[dict]:
        """Convert ChatAgentMessage objects to dictionaries"""
        return [{"role": msg.role, "content": msg.content} for msg in messages]
    
    def get_tools_info(self) -> List[Dict[str, str]]:
        """Get information about available tools"""
        factory = PythonToolFactory()
        return factory.get_tools_info()
    
    def get_configuration(self) -> Dict[str, Any]:
        """Get current agent configuration"""
        return self.config.to_dict()
    
    def update_configuration(self, config_updates: Dict[str, Any]):
        """Update agent configuration (limited updates allowed)"""
        # Only allow certain configuration updates
        if "llm" in config_updates:
            if "temperature" in config_updates["llm"]:
                self.config.llm.temperature = config_updates["llm"]["temperature"]
        
        # Rebuild components if needed
        self.llm_provider = self._initialize_llm_provider()
        self.graph = self._build_graph()


# Factory functions for creating Python agents
def create_python_agent(
    catalog: str,
    database: str,
    table_id_list: List[str],
    context_table_id_list: Optional[List[str]] = None,
    table_id_to_name: Optional[Dict[str, str]] = None,
    vector_index_list: Optional[List[str]] = None,
    model_provider: Optional[str] = None,
    llm_endpoint: Optional[str] = None,
    enable_streaming: Optional[bool] = True,
    embedding_endpoint: Optional[str] = None,
    task_run_id: Optional[str] = None,
    chat_id: Optional[str] = None,
    profile: DeploymentProfile = DeploymentProfile.PRODUCTION,
    **kwargs
) -> PythonAgent:
    """
    Create a Python execution agent with specified configuration
    
    Args:
        catalog: Databricks catalog name
        database: Databricks database name
        table_id_list: List of table IDs accessible to the agent
        context_table_id_list: Optional list of context table IDs
        table_id_to_name: Optional mapping of table IDs to friendly names
        vector_index_list: Optional list of vector search indices
        model_provider: LLM provider (default: databricks)
        llm_endpoint: LLM endpoint name
        enable_streaming: Enable streaming responses
        embedding_endpoint: Embedding model endpoint
        task_run_id: Unique task run identifier
        chat_id: Chat session identifier
        profile: Deployment profile
        **kwargs: Additional configuration options
        
    Returns:
        Configured PythonAgent instance
    """
    config = create_config_for_agent(
        catalog=catalog,
        database=database,
        table_id_list=table_id_list,
        context_table_id_list=context_table_id_list,
        table_id_to_name=table_id_to_name,
        vector_index_list=vector_index_list,
        task_run_id=task_run_id,
        chat_id=chat_id,
        enable_streaming=enable_streaming,
        model_provider=model_provider,
        llm_endpoint=llm_endpoint,
        embedding_endpoint=embedding_endpoint,
        profile=profile,
        **kwargs
    )
    
    return PythonAgent(config)


def create_development_python_agent(
    catalog: str,
    database: str,
    table_id_list: List[str],
    **kwargs
) -> PythonAgent:
    """Create a development configuration Python agent"""
    return create_python_agent(
        catalog=catalog,
        database=database,
        table_id_list=table_id_list,
        profile=DeploymentProfile.DEVELOPMENT,
        **kwargs
    )


def create_production_python_agent(
    catalog: str,
    database: str,
    table_id_list: List[str],
    **kwargs
) -> PythonAgent:
    """Create a production configuration Python agent"""
    return create_python_agent(
        catalog=catalog,
        database=database,
        table_id_list=table_id_list,
        profile=DeploymentProfile.PRODUCTION,
        **kwargs
    ) 