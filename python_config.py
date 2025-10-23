"""
Python Agent Configuration Module

This module defines configuration classes for the Python code execution agent,
following the same patterns as SQL agent but adapted for Python code execution
in Databricks environments.
"""

import os
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Set
from enum import Enum


class DeploymentProfile(Enum):
    """Different deployment profiles with preset configurations"""
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"


@dataclass
class DatabricksConfig:
    """Configuration for Databricks components"""
    # Core Databricks settings
    catalog: str = "edqmobr64lsnyiso98ouqktb"
    database: str = "main"
    
    # Model endpoints
    model_provider: str = "databricks"
    llm_endpoint: str = "databricks-claude-3-7-sonnet"
    embedding_endpoint: str = "databricks-bge-large-en"
    
    # SQL warehouse settings (for data access)
    server_hostname: str = "adb-1242482482425213.13.azuredatabricks.net"
    http_path: str = "/sql/1.0/warehouses/9788869ace59d38a"
    access_token: str = "dapi162fd6c81ab9b07f562aae0c03b64064-3"
    
    # Vector search settings
    vector_search_endpoint: str = "databricks_vector_search"
    
    # Chat history settings
    chat_history_index_suffix: str = "chat_history"
    
    # Model serving settings
    is_model_serving: bool = False
    
    @property
    def chat_history_index_computed(self) -> str:
        """Compute chat history index name"""
        return f"{self.catalog}.{self.database}.{self.chat_history_index_suffix}"


@dataclass
class LLMConfig:
    """Configuration for LLM behavior"""
    temperature: float = 0.1
    streaming: bool = True
    max_retries: int = 3
    timeout: int = 60  # seconds
    max_tokens: int = 4000


@dataclass
class PythonExecutionConfig:
    """Configuration for Python code execution"""
    # Execution safety
    max_execution_time: int = 300  # 5 minutes max execution time
    max_memory_mb: int = 2048  # 2GB max memory
    
    # Allowed packages for import
    allowed_packages: Set[str] = field(default_factory=lambda: {
        # Data manipulation
        "pandas", "numpy", "pyspark", "databricks",
        
        # Financial libraries
        "quantlib", "yfinance", "pandas_ta", "ta",
        
        # Machine learning
        "sklearn", "scikit-learn", "xgboost", "lightgbm",
        "statsmodels", "scipy", "mlflow",
        
        # Visualization (limited)
        "matplotlib", "seaborn", "plotly",
        
        # Utilities
        "datetime", "math", "statistics", "itertools",
        "functools", "collections", "typing", "json",
        "re", "os", "sys", "time", "warnings",
        
        # Databricks specific
        "delta", "databricks.sdk", "databricks.vector_search",
        "databricks.feature_store", "databricks.ml"
    })
    
    # Forbidden operations
    forbidden_operations: List[str] = field(default_factory=lambda: [
        "exec", "eval", "__import__", "compile", "open",
        "file", "input", "raw_input", "execfile",
        "subprocess", "os.system", "os.popen", "os.spawn",
        "commands", "popen2", "Popen", "call", "check_call",
        "check_output", "run", "getoutput", "getstatusoutput"
    ])
    
    # Result handling
    result_save_path_template: str = "/Volumes/{catalog}/{schema}/mainchatbot/python_results/{task_run_id}.json"
    max_result_rows: int = 10000
    
    # Code validation
    enable_code_validation: bool = True
    enable_static_analysis: bool = True
    
    # Caching
    enable_result_caching: bool = True
    cache_ttl: int = 3600  # 1 hour


@dataclass
class CircuitBreakerConfig:
    """Configuration for circuit breakers"""
    llm_failure_threshold: int = 3
    llm_timeout: int = 30
    execution_failure_threshold: int = 5
    execution_timeout: int = 300
    vector_search_failure_threshold: int = 3
    vector_search_timeout: int = 30


@dataclass
class PerformanceConfig:
    """Configuration for performance settings"""
    max_workers: int = 5
    async_timeout: int = 120
    enable_caching: bool = True
    cache_ttl: int = 300  # 5 minutes
    enable_profiling: bool = False


@dataclass
class LoggingConfig:
    """Configuration for logging"""
    log_level: str = "INFO"
    log_file: str = "python_agent_databricks.log"
    correlation_id_header: str = "X-Correlation-ID"
    enable_metrics: bool = True
    mlflow_experiment_prefix: str = "scalata_python_agent"


@dataclass
class PythonAgentConfig:
    """Main configuration class that combines all configurations"""
    # Core configurations
    databricks: DatabricksConfig = field(default_factory=DatabricksConfig)
    llm: LLMConfig = field(default_factory=LLMConfig)
    python_execution: PythonExecutionConfig = field(default_factory=PythonExecutionConfig)
    circuit_breaker: CircuitBreakerConfig = field(default_factory=CircuitBreakerConfig)
    performance: PerformanceConfig = field(default_factory=PerformanceConfig)
    logging: LoggingConfig = field(default_factory=LoggingConfig)
    
    # Data sources
    table_id_list: List[str] = field(default_factory=list)
    context_table_id_list: List[str] = field(default_factory=list)
    table_id_to_name: Optional[Dict[str, str]] = None
    
    # Vector search configuration
    vector_index_list: List[str] = field(default_factory=list)
    
    # Task configuration
    task_run_id: Optional[str] = None
    chat_id: Optional[str] = None
    
    # Deployment profile
    profile: DeploymentProfile = DeploymentProfile.PRODUCTION
    
    # Debug settings
    verbose: bool = False
    
    # Correlation ID for tracking
    correlation_id: str = field(default_factory=lambda: "")
    
    def __post_init__(self):
        """Post-initialization validation and setup"""
        self._load_from_environment()
        self._validate_configuration()
        self._apply_profile_settings()
        
    def _load_from_environment(self):
        """Load configuration from environment variables"""
        # Databricks settings
        if os.getenv("DATABRICKS_CATALOG"):
            self.databricks.catalog = os.getenv("DATABRICKS_CATALOG")
        if os.getenv("DATABRICKS_DATABASE"):
            self.databricks.database = os.getenv("DATABRICKS_DATABASE")
        
        # Handle both DATABRICKS_HOST and DATABRICKS_SERVER_HOSTNAME
        if os.getenv("DATABRICKS_HOST"):
            self.databricks.server_hostname = os.getenv("DATABRICKS_HOST")
        elif os.getenv("DATABRICKS_SERVER_HOSTNAME"):
            self.databricks.server_hostname = os.getenv("DATABRICKS_SERVER_HOSTNAME")
            
        if os.getenv("DATABRICKS_HTTP_PATH"):
            self.databricks.http_path = os.getenv("DATABRICKS_HTTP_PATH")
            
        # Handle both DATABRICKS_TOKEN and DATABRICKS_ACCESS_TOKEN
        if os.getenv("DATABRICKS_TOKEN"):
            self.databricks.access_token = os.getenv("DATABRICKS_TOKEN")
        elif os.getenv("DATABRICKS_ACCESS_TOKEN"):
            self.databricks.access_token = os.getenv("DATABRICKS_ACCESS_TOKEN")
        
        # Model endpoints
        if os.getenv("DATABRICKS_LLM_ENDPOINT"):
            self.databricks.llm_endpoint = os.getenv("DATABRICKS_LLM_ENDPOINT")
        if os.getenv("DATABRICKS_EMBEDDING_ENDPOINT"):
            self.databricks.embedding_endpoint = os.getenv("DATABRICKS_EMBEDDING_ENDPOINT")
        
        # LLM settings
        if os.getenv("LLM_TEMPERATURE"):
            self.llm.temperature = float(os.getenv("LLM_TEMPERATURE"))
        if os.getenv("LLM_STREAMING"):
            self.llm.streaming = os.getenv("LLM_STREAMING").lower() == "true"
        
        # Python execution settings
        if os.getenv("PYTHON_MAX_EXECUTION_TIME"):
            self.python_execution.max_execution_time = int(os.getenv("PYTHON_MAX_EXECUTION_TIME"))
        if os.getenv("PYTHON_MAX_MEMORY_MB"):
            self.python_execution.max_memory_mb = int(os.getenv("PYTHON_MAX_MEMORY_MB"))
        
        # Performance settings
        if os.getenv("MAX_WORKERS"):
            self.performance.max_workers = int(os.getenv("MAX_WORKERS"))
        
        # Logging settings
        if os.getenv("LOG_LEVEL"):
            self.logging.log_level = os.getenv("LOG_LEVEL")
        
        # Deployment profile
        if os.getenv("DEPLOYMENT_PROFILE"):
            try:
                self.profile = DeploymentProfile(os.getenv("DEPLOYMENT_PROFILE"))
            except ValueError:
                pass  # Keep default if invalid profile
        
        # Debug mode
        if os.getenv("DEBUG_MODE"):
            self.verbose = os.getenv("DEBUG_MODE").lower() == "true"
    
    def _validate_configuration(self):
        """Validate configuration settings"""
        # Validate environment variables for both production and development
        required_env_vars = ["DATABRICKS_HOST", "DATABRICKS_TOKEN"]
        missing_vars = []
        
        # Check for either DATABRICKS_HOST or DATABRICKS_SERVER_HOSTNAME
        if not (os.getenv("DATABRICKS_HOST") or os.getenv("DATABRICKS_SERVER_HOSTNAME")):
            missing_vars.append("DATABRICKS_HOST (or DATABRICKS_SERVER_HOSTNAME)")
            
        # Check for either DATABRICKS_TOKEN or DATABRICKS_ACCESS_TOKEN 
        if not (os.getenv("DATABRICKS_TOKEN") or os.getenv("DATABRICKS_ACCESS_TOKEN")):
            missing_vars.append("DATABRICKS_TOKEN (or DATABRICKS_ACCESS_TOKEN)")
        
        # For production, require strict validation
        if self.profile == DeploymentProfile.PRODUCTION and missing_vars:
            raise ValueError(f"Missing required environment variables: {missing_vars}")
            
        # For development, provide helpful warnings but allow execution
        elif self.profile == DeploymentProfile.DEVELOPMENT and missing_vars:
            print(f"Warning: Missing environment variables for database connection: {missing_vars}")
            print("Database operations may fail without proper credentials.")
        
        # Validate temperature range
        if not 0.0 <= self.llm.temperature <= 2.0:
            raise ValueError(f"LLM temperature must be between 0.0 and 2.0, got {self.llm.temperature}")
        
        # Validate positive integers
        positive_int_fields = [
            (self.python_execution.max_execution_time, "max_execution_time"),
            (self.performance.max_workers, "max_workers"),
        ]
        
        for value, field_name in positive_int_fields:
            if value <= 0:
                raise ValueError(f"{field_name} must be positive, got {value}")
    
    def _apply_profile_settings(self):
        """Apply profile-specific settings"""
        if self.profile == DeploymentProfile.DEVELOPMENT:
            self.logging.log_level = "DEBUG"
            self.verbose = True
            self.performance.enable_caching = False
            self.llm.timeout = 30
            self.python_execution.max_execution_time = 60
            self.performance.enable_profiling = True
            
        elif self.profile == DeploymentProfile.STAGING:
            self.logging.log_level = "INFO"
            self.verbose = False
            self.performance.enable_caching = True
            self.llm.timeout = 45
            self.python_execution.max_execution_time = 180
            
        elif self.profile == DeploymentProfile.PRODUCTION:
            self.logging.log_level = "WARNING"
            self.verbose = False
            self.performance.enable_caching = True
            self.llm.timeout = 60
            self.performance.max_workers = 10
            self.python_execution.max_execution_time = 300
    
    @property
    def result_save_path(self) -> str:
        """Get the computed result save path"""
        return self.python_execution.result_save_path_template.format(
            catalog=self.databricks.catalog,
            schema=self.databricks.database,
            task_run_id=self.task_run_id or "default_task"
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary"""
        return {
            "databricks": {
                "catalog": self.databricks.catalog,
                "database": self.databricks.database,
                "model_provider": self.databricks.model_provider,
                "llm_endpoint": self.databricks.llm_endpoint,
                "embedding_endpoint": self.databricks.embedding_endpoint,
                "server_hostname": self.databricks.server_hostname,
                "http_path": self.databricks.http_path,
                "vector_search_endpoint": self.databricks.vector_search_endpoint,
                "is_model_serving": self.databricks.is_model_serving,
            },
            "llm": {
                "temperature": self.llm.temperature,
                "streaming": self.llm.streaming,
                "max_retries": self.llm.max_retries,
                "max_tokens": self.llm.max_tokens,
            },
            "python_execution": {
                "max_execution_time": self.python_execution.max_execution_time,
                "max_memory_mb": self.python_execution.max_memory_mb,
                "allowed_packages": list(self.python_execution.allowed_packages),
                "enable_code_validation": self.python_execution.enable_code_validation,
                "enable_static_analysis": self.python_execution.enable_static_analysis,
                "max_result_rows": self.python_execution.max_result_rows,
            },
            "data_sources": {
                "table_id_list": self.table_id_list,
                "context_table_id_list": self.context_table_id_list,
                "table_id_to_name": self.table_id_to_name,
                "vector_index_list": self.vector_index_list,
                "task_run_id": self.task_run_id,
                "chat_id": self.chat_id,
            },
            "profile": self.profile.value,
            "verbose": self.verbose,
            "correlation_id": self.correlation_id,
        }
    
    @classmethod
    def from_dict(cls, config_dict: Dict[str, Any]) -> 'PythonAgentConfig':
        """Create configuration from dictionary"""
        config = cls()
        
        # Update databricks config
        if "databricks" in config_dict:
            db_config = config_dict["databricks"]
            for key, value in db_config.items():
                if hasattr(config.databricks, key):
                    setattr(config.databricks, key, value)
        
        # Update other configs similarly
        config_mappings = {
            "llm": config.llm,
            "python_execution": config.python_execution,
            "circuit_breaker": config.circuit_breaker,
            "performance": config.performance,
            "logging": config.logging,
        }
        
        for section_name, section_config in config_mappings.items():
            if section_name in config_dict:
                section_dict = config_dict[section_name]
                for key, value in section_dict.items():
                    if hasattr(section_config, key):
                        setattr(section_config, key, value)
        
        # Update data sources
        if "data_sources" in config_dict:
            ds_config = config_dict["data_sources"]
            config.table_id_list = ds_config.get("table_id_list", [])
            config.context_table_id_list = ds_config.get("context_table_id_list", [])
            config.table_id_to_name = ds_config.get("table_id_to_name")
            config.vector_index_list = ds_config.get("vector_index_list", [])
            config.task_run_id = ds_config.get("task_run_id")
            config.chat_id = ds_config.get("chat_id")
        
        # Update profile and verbose
        if "profile" in config_dict:
            try:
                config.profile = DeploymentProfile(config_dict["profile"])
            except ValueError:
                pass
        
        config.verbose = config_dict.get("verbose", False)
        config.correlation_id = config_dict.get("correlation_id", "")
        
        return config
    
    def add_allowed_package(self, package_name: str):
        """Add a package to the allowed packages list"""
        self.python_execution.allowed_packages.add(package_name)
    
    def remove_allowed_package(self, package_name: str):
        """Remove a package from the allowed packages list"""
        self.python_execution.allowed_packages.discard(package_name)
    
    def is_package_allowed(self, package_name: str) -> bool:
        """Check if a package is allowed for import"""
        # Check exact match first
        if package_name in self.python_execution.allowed_packages:
            return True
        
        # Check if it's a submodule of an allowed package
        for allowed in self.python_execution.allowed_packages:
            if package_name.startswith(f"{allowed}."):
                return True
        
        return False


# Helper functions for creating configurations
def get_default_config(profile: DeploymentProfile = DeploymentProfile.PRODUCTION) -> PythonAgentConfig:
    """Get default configuration for a given profile"""
    config = PythonAgentConfig(profile=profile)
    return config


def create_config_for_agent(
    catalog: Optional[str] = None,
    database: Optional[str] = None,
    table_id_list: Optional[List[str]] = None,
    context_table_id_list: Optional[List[str]] = None,
    table_id_to_name: Optional[Dict[str, str]] = None,
    vector_index_list: Optional[List[str]] = None,
    task_run_id: Optional[str] = None,
    chat_id: Optional[str] = None,
    enable_streaming: bool = True,
    model_provider: Optional[str] = None,
    llm_endpoint: Optional[str] = None,
    embedding_endpoint: Optional[str] = None,
    profile: DeploymentProfile = DeploymentProfile.PRODUCTION,
    **kwargs
) -> PythonAgentConfig:
    """
    Create a Python agent configuration with specified parameters
    
    Args:
        catalog: Databricks catalog name
        database: Databricks database/schema name
        table_id_list: List of table IDs the agent can access
        context_table_id_list: List of context table IDs
        table_id_to_name: Mapping of table IDs to friendly names
        vector_index_list: List of vector search indices
        task_run_id: Unique task run identifier
        chat_id: Chat session identifier
        enable_streaming: Whether to enable streaming responses
        model_provider: LLM model provider
        llm_endpoint: LLM endpoint name
        embedding_endpoint: Embedding model endpoint
        profile: Deployment profile
        **kwargs: Additional configuration parameters
        
    Returns:
        Configured PythonAgentConfig instance
    """
    config = PythonAgentConfig(profile=profile)
    
    # Update catalog and database
    if catalog:
        config.databricks.catalog = catalog
    if database:
        config.databricks.database = database
    
    # Update model settings
    if model_provider:
        config.databricks.model_provider = model_provider
    if llm_endpoint:
        config.databricks.llm_endpoint = llm_endpoint
    if embedding_endpoint:
        config.databricks.embedding_endpoint = embedding_endpoint
    
    # Update data sources
    if table_id_list:
        config.table_id_list = table_id_list
    if context_table_id_list:
        config.context_table_id_list = context_table_id_list
    if table_id_to_name:
        config.table_id_to_name = table_id_to_name
    if vector_index_list:
        config.vector_index_list = vector_index_list
    
    # Update task settings
    if task_run_id:
        config.task_run_id = task_run_id
    if chat_id:
        config.chat_id = chat_id
    
    # Update streaming
    config.llm.streaming = enable_streaming
    
    # Apply any additional kwargs
    for key, value in kwargs.items():
        if hasattr(config, key):
            setattr(config, key, value)
    
    return config


def create_development_python_agent_config(
    catalog: str,
    database: str,
    **kwargs
) -> PythonAgentConfig:
    """Create a development configuration for Python agent"""
    return create_config_for_agent(
        catalog=catalog,
        database=database,
        profile=DeploymentProfile.DEVELOPMENT,
        **kwargs
    )


def create_production_python_agent_config(
    catalog: str,
    database: str,
    **kwargs
) -> PythonAgentConfig:
    """Create a production configuration for Python agent"""
    return create_config_for_agent(
        catalog=catalog,
        database=database,
        profile=DeploymentProfile.PRODUCTION,
        **kwargs
    ) 