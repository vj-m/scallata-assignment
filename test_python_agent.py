"""
Test module for Python Agent

This module provides tests for the Python code execution agent.
"""

import os
import unittest
from unittest.mock import Mock, patch, MagicMock

from .python_agent import PythonAgent, create_python_agent
from .python_config import PythonAgentConfig, DeploymentProfile
from .python_tools import CodeSecurityValidator, PythonToolConfig


class TestPythonAgentConfig(unittest.TestCase):
    """Test Python agent configuration"""
    
    def test_default_config(self):
        """Test default configuration creation"""
        config = PythonAgentConfig()
        
        # Check defaults
        self.assertEqual(config.profile, DeploymentProfile.PRODUCTION)
        self.assertEqual(config.python_execution.max_execution_time, 300)
        self.assertEqual(config.python_execution.max_memory_mb, 2048)
        self.assertIn("pandas", config.python_execution.allowed_packages)
        self.assertIn("numpy", config.python_execution.allowed_packages)
    
    def test_development_config(self):
        """Test development configuration"""
        config = PythonAgentConfig(profile=DeploymentProfile.DEVELOPMENT)
        
        self.assertEqual(config.logging.log_level, "DEBUG")
        self.assertTrue(config.verbose)
        self.assertEqual(config.python_execution.max_execution_time, 60)
    
    def test_package_validation(self):
        """Test package allow/deny functionality"""
        config = PythonAgentConfig()
        
        # Test allowed packages
        self.assertTrue(config.is_package_allowed("pandas"))
        self.assertTrue(config.is_package_allowed("pandas.DataFrame"))
        self.assertFalse(config.is_package_allowed("requests"))
        
        # Test adding/removing packages
        config.add_allowed_package("requests")
        self.assertTrue(config.is_package_allowed("requests"))
        
        config.remove_allowed_package("requests")
        self.assertFalse(config.is_package_allowed("requests"))


class TestCodeSecurityValidator(unittest.TestCase):
    """Test code security validation"""
    
    def setUp(self):
        self.config = PythonToolConfig()
        self.validator = CodeSecurityValidator(self.config)
    
    def test_valid_code(self):
        """Test validation of safe code"""
        code = """
import pandas as pd
import numpy as np

df = pd.DataFrame({'a': [1, 2, 3], 'b': [4, 5, 6]})
result = df.mean()
"""
        is_valid, issues = self.validator.validate_code(code)
        self.assertTrue(is_valid)
        self.assertEqual(len(issues), 0)
    
    def test_forbidden_operations(self):
        """Test detection of forbidden operations"""
        code = """
import os
os.system('rm -rf /')
"""
        is_valid, issues = self.validator.validate_code(code)
        self.assertFalse(is_valid)
        self.assertIn("os.system", str(issues))
    
    def test_forbidden_imports(self):
        """Test detection of forbidden imports"""
        code = """
import subprocess
subprocess.run(['ls', '-la'])
"""
        is_valid, issues = self.validator.validate_code(code)
        self.assertFalse(is_valid)
        self.assertIn("subprocess", str(issues))
    
    def test_eval_exec_detection(self):
        """Test detection of eval/exec"""
        code = """
user_input = "print('hello')"
eval(user_input)
"""
        is_valid, issues = self.validator.validate_code(code)
        self.assertFalse(is_valid)
        self.assertIn("eval", str(issues))


class TestPythonAgent(unittest.TestCase):
    """Test Python agent functionality"""
    
    @patch.dict(os.environ, {
        'DATABRICKS_HOST': 'test.databricks.com',
        'DATABRICKS_TOKEN': 'test-token'
    })
    def setUp(self):
        """Set up test fixtures"""
        self.config = PythonAgentConfig(
            profile=DeploymentProfile.DEVELOPMENT,
            table_id_list=["test_table1", "test_table2"]
        )
        
        # Mock dependencies
        with patch('pyspark.sql.SparkSession'):
            with patch.object(PythonAgent, '_initialize_db_connector'):
                with patch.object(PythonAgent, '_initialize_llm_provider'):
                    with patch.object(PythonAgent, '_initialize_mlflow_logger'):
                        with patch.object(PythonAgent, '_build_graph'):
                            self.agent = PythonAgent(self.config)
    
    def test_agent_initialization(self):
        """Test agent initialization"""
        self.assertIsNotNone(self.agent)
        self.assertEqual(self.agent.config.profile, DeploymentProfile.DEVELOPMENT)
        self.assertEqual(len(self.agent.config.table_id_list), 2)
    
    def test_configuration_update(self):
        """Test configuration updates"""
        # Update temperature
        self.agent.update_configuration({
            "llm": {"temperature": 0.5}
        })
        
        self.assertEqual(self.agent.config.llm.temperature, 0.5)
    
    @patch('src.PYTHON.python_agent.ChatAgentMessage')
    def test_predict_method(self, mock_message):
        """Test predict method"""
        # Mock the graph execution
        mock_result = {
            "final_analysis": "Test analysis result",
            "execution_success": True,
            "validation_passed": True,
            "task_type": "general"
        }
        
        self.agent.graph = MagicMock()
        self.agent.graph.invoke = MagicMock(return_value=mock_result)
        
        # Create test message
        mock_message.return_value.role = "user"
        mock_message.return_value.content = "Calculate mean of [1, 2, 3]"
        
        messages = [mock_message.return_value]
        
        # Call predict
        response = self.agent.predict(messages)
        
        # Verify response
        self.assertEqual(response.content, "Test analysis result")
        self.assertTrue(response.metadata["execution_success"])
        self.assertTrue(response.metadata["validation_passed"])
        self.assertEqual(response.metadata["task_type"], "general")


class TestPythonAgentIntegration(unittest.TestCase):
    """Integration tests for Python agent"""
    
    @patch.dict(os.environ, {
        'DATABRICKS_HOST': 'test.databricks.com',
        'DATABRICKS_TOKEN': 'test-token'
    })
    def test_create_python_agent(self):
        """Test agent creation via factory function"""
        with patch('pyspark.sql.SparkSession'):
            with patch('src.PYTHON.python_agent.DatabricksConnector'):
                with patch('src.PYTHON.python_agent.create_llm_provider'):
                    with patch('src.PYTHON.python_agent.MLflowLogger'):
                        with patch('src.PYTHON.python_agent.create_python_workflow_graph'):
                            agent = create_python_agent(
                                catalog="test_catalog",
                                database="test_db",
                                table_id_list=["table1"],
                                profile=DeploymentProfile.DEVELOPMENT
                            )
                            
                            self.assertIsNotNone(agent)
                            self.assertEqual(agent.config.databricks.catalog, "test_catalog")
                            self.assertEqual(agent.config.databricks.database, "test_db")


def run_tests():
    """Run all tests"""
    unittest.main(argv=[''], exit=False)


if __name__ == "__main__":
    run_tests() 