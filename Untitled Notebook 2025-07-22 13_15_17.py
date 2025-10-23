# Databricks notebook source
# Import required modules
import json
import sys
import os
import pandas as pd
import numpy as np
from datetime import datetime
from typing import List, Dict, Any
import io
import contextlib
import time
# Add the current directory to Python path
sys.path.append('.')

print("Setting up Python Agent Test Environment")
print("="*60)


# COMMAND ----------

# Test Python Agent Configuration Classes
print("Testing Python Agent Configuration Classes...")

from python_config import (
    PythonAgentConfig, DeploymentProfile, DatabricksConfig, 
    LLMConfig, PythonExecutionConfig, CircuitBreakerConfig,
    create_config_for_agent, get_default_config
)

# Test default configuration
default_config = get_default_config(DeploymentProfile.DEVELOPMENT)

print(f"Default Configuration Created:")
print(f"   • Profile: {default_config.profile.value}")
print(f"   • Catalog: {default_config.databricks.catalog}")
print(f"   • Database: {default_config.databricks.database}")
print(f"   • LLM Endpoint: {default_config.databricks.llm_endpoint}")
print(f"   • Temperature: {default_config.llm.temperature}")
print(f"   • Max Execution Time: {default_config.python_execution.max_execution_time}s")
print(f"   • Max Memory: {default_config.python_execution.max_memory_mb}MB")
print(f"   • Allowed Packages: {len(default_config.python_execution.allowed_packages)} packages")

# Test configuration validation
assert default_config.profile == DeploymentProfile.DEVELOPMENT
assert 0.0 <= default_config.llm.temperature <= 2.0
assert default_config.python_execution.max_execution_time > 0
print("Configuration validation passed!")


# COMMAND ----------

# Test Custom Configuration Creation
print("\nTesting Custom Configuration Creation...")

# Create configuration for specific use case
finance_config = create_config_for_agent(
    catalog="finance_catalog",
    database="portfolio_db",
    table_id_list=["stock_prices", "portfolio_holdings", "risk_metrics"],
    context_table_id_list=["market_data"],
    vector_index_list=["financial_docs"],
    profile=DeploymentProfile.DEVELOPMENT
)

print(f"Finance Configuration Created:")
print(f"   • Tables: {finance_config.table_id_list}")
print(f"   • Context Tables: {finance_config.context_table_id_list}")
print(f"   • Vector Indices: {finance_config.vector_index_list}")
print(f"   • Catalog: {finance_config.databricks.catalog}")
print(f"   • Database: {finance_config.databricks.database}")

# Test package management
print(f"   • Initial Packages: {len(finance_config.python_execution.allowed_packages)}")
finance_config.add_allowed_package("yfinance")
finance_config.add_allowed_package("quantlib")
print(f"   • After Adding: {len(finance_config.python_execution.allowed_packages)}")

# Test package validation
assert finance_config.is_package_allowed("pandas")
assert finance_config.is_package_allowed("yfinance")
assert not finance_config.is_package_allowed("subprocess")
print("Package management validation passed!")


# COMMAND ----------

# Test Code Security Validation
print("Testing Code Security Validation...")

# Create a simple validator for testing
class SimpleCodeValidator:
    def __init__(self, allowed_packages, forbidden_operations):
        self.allowed_packages = allowed_packages
        self.forbidden_operations = forbidden_operations
    
    def validate_code(self, code: str):
        issues = []
        
        # Check for forbidden operations
        for op in self.forbidden_operations:
            if op in code:
                issues.append(f"Forbidden operation: {op}")
        
        # Check imports
        lines = code.split('\n')
        for line in lines:
            line = line.strip()
            if line.startswith('import ') or line.startswith('from '):
                # Extract package name
                parts = line.split()
                if len(parts) >= 2:
                    if line.startswith('import '):
                        package = parts[1].split('.')[0]
                    else:  # from X import Y
                        package = parts[1].split('.')[0]
                    
                    if package not in self.allowed_packages:
                        issues.append(f"Unauthorized import: {package}")
        
        return len(issues) == 0, issues

# Create validator with test configuration
validator = SimpleCodeValidator(
    allowed_packages={'pandas', 'numpy', 'json', 'datetime', 'math'},
    forbidden_operations=['exec', 'eval', 'open', '__import__', 'subprocess']
)

# Test valid code
valid_code = """
import pandas as pd
import numpy as np

# Calculate portfolio returns
data = {'stock': ['AAPL', 'GOOGL'], 'return': [0.05, 0.08]}
df = pd.DataFrame(data)
result = df['return'].mean()
"""

is_valid, issues = validator.validate_code(valid_code)
print(f"Valid Code Test:")
print(f"   • Valid: {is_valid}")
print(f"   • Issues: {issues}")

# Test dangerous code
dangerous_code = """
import os
import subprocess

# This is dangerous!
exec("print('hacked')")
os.system("rm -rf /")
"""

is_valid, issues = validator.validate_code(dangerous_code)
print(f"\nDangerous Code Test:")
print(f"   • Valid: {is_valid}")
print(f"   • Issues: {issues}")

assert len(issues) > 0, "Dangerous code should be flagged"
print("Security validation working correctly!")


# COMMAND ----------

# Test Code Execution Engine
print("Testing Code Execution Engine...")

# Create a simple execution environment
class SimpleCodeExecutor:
    def __init__(self, max_execution_time: int = 30):
        self.max_execution_time = max_execution_time
    
    def execute_code(self, code: str):
        """Execute code in a controlled environment"""
        import io
        import contextlib
        import time
        
        # Capture stdout
        output_buffer = io.StringIO()
        execution_start = time.time()
        
        try:
            # Create execution context
            exec_globals = {
                '__builtins__': {
                    'print': print,
                    'len': len,
                    'str': str,
                    'int': int,
                    'float': float,
                    'list': list,
                    'dict': dict,
                    'range': range,
                    'sum': sum,
                    'max': max,
                    'min': min,
                    'round': round
                },
                'pd': pd,
                'np': np,
                'json': json,
                'datetime': datetime
            }
            exec_locals = {}
            
            # Execute with stdout capture
            with contextlib.redirect_stdout(output_buffer):
                exec(code, exec_globals, exec_locals)
            
            # Get execution time
            execution_time = time.time() - execution_start
            
            # Extract result (look for common result variables)
            result = None
            for var_name in ['result', 'output', 'answer', 'df', 'data']:
                if var_name in exec_locals:
                    result = exec_locals[var_name]
                    break
            
            return result, {
                'success': True,
                'execution_time': execution_time,
                'stdout': output_buffer.getvalue(),
                'variables': list(exec_locals.keys())
            }
            
        except Exception as e:
            execution_time = time.time() - execution_start
            return None, {
                'success': False,
                'error': str(e),
                'execution_time': execution_time,
                'stdout': output_buffer.getvalue(),
                'variables': []  # Ensure variables key is always present
            }

# Create executor
executor = SimpleCodeExecutor()

# Test financial calculation
financial_code = """
import pandas as pd
import numpy as np

# Sample portfolio data
portfolio_data = {
    'Asset': ['AAPL', 'GOOGL', 'MSFT', 'TSLA'],
    'Weight': [0.3, 0.25, 0.25, 0.2],
    'Return': [0.12, 0.15, 0.10, 0.08],
    'Risk': [0.20, 0.25, 0.18, 0.35]
}

df = pd.DataFrame(portfolio_data)

# Calculate portfolio metrics
portfolio_return = (df['Weight'] * df['Return']).sum()
portfolio_risk = np.sqrt((df['Weight']**2 * df['Risk']**2).sum())
sharpe_ratio = portfolio_return / portfolio_risk

result = {
    'portfolio_return': round(portfolio_return, 4),
    'portfolio_risk': round(portfolio_risk, 4),
    'sharpe_ratio': round(sharpe_ratio, 4),
    'assets': len(df)
}

print(f"Portfolio Return: {portfolio_return:.2%}")
print(f"Portfolio Risk: {portfolio_risk:.2%}")
print(f"Sharpe Ratio: {sharpe_ratio:.2f}")
"""

result, metadata = executor.execute_code(financial_code)

print(f"Financial Calculation Test:")
print(f"   • Success: {metadata['success']}")
print(f"   • Execution Time: {metadata['execution_time']:.3f}s")
print(f"   • Variables Created: {metadata['variables']}")
print(f"   • Result: {result}")
print(f"   • Output: {metadata['stdout'].strip()}")

assert metadata['success'], "Financial calculation should succeed"
assert result is not None, "Should return a result"
assert 'portfolio_return' in result, "Should calculate portfolio return"
print("Code execution test passed!")
