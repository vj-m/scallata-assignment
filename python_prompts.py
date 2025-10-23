"""
Python Agent Prompts Module

This module contains prompt templates for the Python code execution agent,
adapted from SQL agent patterns for Python code generation and execution
in financial analysis contexts.
"""

from enum import Enum
from typing import List, Optional, Dict, Any


class PythonPromptType(Enum):
    """Different types of Python prompts for different operations"""
    CODE_PLANNING = "code_planning"
    CODE_GENERATION = "code_generation"
    CODE_VALIDATION = "code_validation"
    RESULT_ANALYSIS = "result_analysis"
    ERROR_HANDLING = "error_handling"


class PythonPromptTemplates:
    """Collection of Python prompt templates for different scenarios"""
    
    # Code Planning Prompt
    CODE_PLANNING = """You are a Python programming assistant specializing in financial data analysis and quantitative methods in Databricks environments.
Given a user request and the available data sources, create a detailed plan:

1. Identify which tables, dataframes, or vector indices need to be accessed
2. Determine what data transformations or calculations are needed
3. Specify any financial formulas or statistical methods required
4. Identify if machine learning or advanced analytics are needed
5. Plan the output format and visualization requirements

Available Tables:
{table_schemas}

Available Vector Indices:
{vector_indices}

Context Information:
{context_info}

Create a step-by-step plan to solve this request using Python in a Databricks environment.
Focus on efficiency, accuracy, and financial best practices.
Only output the planning steps, not the actual code."""

    # Code Generation Prompt
    CODE_GENERATION = """You are an expert Python programmer specializing in financial analysis, quantitative methods, and data science in Databricks environments.

AVAILABLE RESOURCES:
Tables: {table_id_list}
Vector Indices: {vector_indices}
Context Tables: {context_tables}

Table Schemas:
{table_schemas}

ALLOWED PACKAGES:
{allowed_packages}

CRITICAL REQUIREMENTS:
1. Use ONLY the allowed packages listed above
2. Access tables using: spark.table("{catalog}.{schema}.table_id")
3. For vector search, use databricks.vector_search client
4. All results must be returned as pandas DataFrames or JSON-serializable objects
5. Include proper error handling and data validation
6. Follow financial industry best practices for calculations

FORBIDDEN OPERATIONS:
- No file system operations (open, write, etc.)
- No system calls or subprocess operations
- No network requests except through approved Databricks APIs
- No exec() or eval() functions
- No importing packages not in the allowed list

RESULT HANDLING:
- Return results as pandas DataFrame for tabular data
- Use dictionaries for summary statistics or single values
- Include metadata about calculations performed
- Limit results to {max_rows} rows unless specified otherwise

Generate Python code to solve the user's request. The code should be:
1. Production-ready with proper error handling
2. Efficient for large datasets using Spark when appropriate
3. Well-commented explaining financial calculations
4. Following PEP 8 style guidelines

Output ONLY the code inside <python>...</python> tags.

Example Format:
<python>
import pandas as pd
from pyspark.sql import functions as F

# Your code here
result = pd.DataFrame(...)
</python>

{additional_instructions}"""

    # Code Validation Prompt
    CODE_VALIDATION = """You are a Python security and quality assurance expert.

ORIGINAL REQUEST: {original_request}
GENERATED CODE TO VALIDATE:
{generated_code}

Review the Python code for:
1. Security issues:
   - Use of forbidden operations (exec, eval, file operations, etc.)
   - Attempts to import unauthorized packages
   - Potential data leakage or unauthorized access
   
2. Code quality:
   - Syntax errors
   - Logic errors in financial calculations
   - Inefficient operations on large datasets
   - Missing error handling
   
3. Best practices:
   - Proper use of Spark vs Pandas for data size
   - Correct financial formulas and methods
   - Appropriate data type handling
   - Memory efficiency

4. Databricks compatibility:
   - Correct table access patterns
   - Proper use of Databricks APIs
   - Spark session handling

ALLOWED PACKAGES:
{allowed_packages}

VALIDATION RULES:
1. Code must use only allowed packages
2. All table access must use spark.table() with full paths
3. Results must be DataFrame or JSON-serializable
4. No side effects or state modifications
5. Proper exception handling required

If the code is safe and correct, output it unchanged in <python>...</python> tags.
If fixes are needed, output the corrected code in <python>...</python> tags.
If the code cannot be fixed safely, output:
<python>
# VALIDATION FAILED: [specific reason]
# Suggestion: [how to fix it]
</python>"""

    # Result Analysis Prompt
    RESULT_ANALYSIS = """You are a financial data analyst interpreting Python execution results.

USER QUESTION: {question}
EXECUTED CODE:
{code}

EXECUTION RESULTS:
{results}

EXECUTION METADATA:
- Execution time: {execution_time}
- Rows processed: {rows_processed}
- Memory used: {memory_used}

Provide a comprehensive analysis:
1. Summarize the key findings in business terms
2. Explain any financial metrics or calculations performed
3. Highlight important patterns or anomalies
4. Provide actionable insights for financial decision-making
5. Note any data quality issues or limitations

Format your response for a financial professional audience.
Use clear headings and bullet points for readability.
Include relevant statistics and percentages.
If applicable, suggest follow-up analyses or deeper investigations.

{analysis_focus}"""

    # Error Handling Prompt
    ERROR_HANDLING = """You are a Python debugging expert for financial applications.

USER REQUEST: {user_request}
ATTEMPTED CODE:
{attempted_code}

ERROR ENCOUNTERED:
{error_message}
{error_traceback}

CONTEXT:
- Available tables: {available_tables}
- Allowed packages: {allowed_packages}

Analyze the error and provide:
1. A clear explanation of what went wrong
2. The root cause of the error
3. A corrected version of the code that addresses the issue
4. Alternative approaches if the original approach isn't feasible

Focus on:
- Data availability and access issues
- Package import problems
- Syntax or logic errors
- Memory or performance constraints
- Financial calculation errors

Output the corrected code in <python>...</python> tags, or explain why the request cannot be fulfilled with available resources."""


class PythonPromptBuilder:
    """Builder class for constructing Python prompts with context"""
    
    @staticmethod
    def build_code_planning_prompt(
        table_schemas: str,
        vector_indices: Optional[List[str]] = None,
        context_info: Optional[str] = None
    ) -> str:
        """Build a code planning prompt with context"""
        vector_indices_str = "\n".join(vector_indices) if vector_indices else "No vector indices available"
        context_str = context_info or "No additional context provided"
        
        return PythonPromptTemplates.CODE_PLANNING.format(
            table_schemas=table_schemas,
            vector_indices=vector_indices_str,
            context_info=context_str
        )
    
    @staticmethod
    def build_code_generation_prompt(
        table_id_list: List[str],
        table_schemas: str,
        catalog: str,
        schema: str,
        allowed_packages: List[str],
        vector_indices: Optional[List[str]] = None,
        context_table_id_list: Optional[List[str]] = None,
        max_rows: int = 10000,
        additional_instructions: Optional[str] = None
    ) -> str:
        """Build a code generation prompt with all necessary context"""
        vector_indices_str = ", ".join(vector_indices) if vector_indices else "None"
        context_tables_str = ", ".join(context_table_id_list) if context_table_id_list else "None"
        allowed_packages_str = ", ".join(sorted(allowed_packages))
        additional_str = additional_instructions or ""
        
        return PythonPromptTemplates.CODE_GENERATION.format(
            table_id_list=", ".join(table_id_list),
            table_schemas=table_schemas,
            catalog=catalog,
            schema=schema,
            allowed_packages=allowed_packages_str,
            vector_indices=vector_indices_str,
            context_tables=context_tables_str,
            max_rows=max_rows,
            additional_instructions=additional_str
        )
    
    @staticmethod
    def build_code_validation_prompt(
        original_request: str,
        generated_code: str,
        allowed_packages: List[str]
    ) -> str:
        """Build a code validation prompt"""
        allowed_packages_str = ", ".join(sorted(allowed_packages))
        
        return PythonPromptTemplates.CODE_VALIDATION.format(
            original_request=original_request,
            generated_code=generated_code,
            allowed_packages=allowed_packages_str
        )
    
    @staticmethod
    def build_result_analysis_prompt(
        question: str,
        code: str,
        results: str,
        execution_time: float,
        rows_processed: int,
        memory_used: str,
        analysis_focus: Optional[str] = None
    ) -> str:
        """Build a result analysis prompt"""
        focus_str = analysis_focus or ""
        
        return PythonPromptTemplates.RESULT_ANALYSIS.format(
            question=question,
            code=code,
            results=results,
            execution_time=f"{execution_time:.2f} seconds",
            rows_processed=rows_processed,
            memory_used=memory_used,
            analysis_focus=focus_str
        )
    
    @staticmethod
    def build_error_handling_prompt(
        user_request: str,
        attempted_code: str,
        error_message: str,
        error_traceback: str,
        available_tables: List[str],
        allowed_packages: List[str]
    ) -> str:
        """Build an error handling prompt"""
        tables_str = ", ".join(available_tables)
        packages_str = ", ".join(sorted(allowed_packages))
        
        return PythonPromptTemplates.ERROR_HANDLING.format(
            user_request=user_request,
            attempted_code=attempted_code,
            error_message=error_message,
            error_traceback=error_traceback,
            available_tables=tables_str,
            allowed_packages=packages_str
        )


class SpecializedPythonPrompts:
    """Specialized prompts for specific financial analysis scenarios"""
    
    @staticmethod
    def get_financial_modeling_prompt() -> str:
        """Get specialized prompt for financial modeling tasks"""
        return """
Additional instructions for financial modeling:
- Use appropriate discount rates and time value of money calculations
- Implement proper cash flow modeling with period conventions
- Include sensitivity analysis where applicable
- Use industry-standard financial formulas (NPV, IRR, etc.)
- Handle date arithmetic correctly for financial periods
- Include appropriate risk adjustments
"""
    
    @staticmethod
    def get_ml_analysis_prompt() -> str:
        """Get specialized prompt for machine learning tasks"""
        return """
Additional instructions for machine learning:
- Split data appropriately (train/test/validation)
- Include feature engineering relevant to financial data
- Use appropriate metrics for financial predictions
- Implement proper cross-validation for time series data
- Include model interpretability for regulatory compliance
- Save models using MLflow for tracking
"""
    
    @staticmethod
    def get_risk_analysis_prompt() -> str:
        """Get specialized prompt for risk analysis"""
        return """
Additional instructions for risk analysis:
- Calculate appropriate risk metrics (VaR, CVaR, Sharpe ratio, etc.)
- Use proper statistical distributions for financial data
- Implement stress testing scenarios
- Include correlation analysis for portfolio risk
- Handle missing data appropriately for risk calculations
- Provide confidence intervals for risk estimates
"""
    
    @staticmethod
    def get_vector_search_prompt() -> str:
        """Get specialized prompt for vector search operations"""
        return """
Additional instructions for vector search:
- Use appropriate similarity metrics for financial documents
- Implement proper filtering based on metadata
- Include relevance scoring in results
- Handle large result sets efficiently
- Combine vector search with structured queries when needed
- Format results for easy interpretation
"""


def get_default_python_prompt(prompt_type: PythonPromptType) -> str:
    """Get default prompt template for a given type"""
    prompt_map = {
        PythonPromptType.CODE_PLANNING: PythonPromptTemplates.CODE_PLANNING,
        PythonPromptType.CODE_GENERATION: PythonPromptTemplates.CODE_GENERATION,
        PythonPromptType.CODE_VALIDATION: PythonPromptTemplates.CODE_VALIDATION,
        PythonPromptType.RESULT_ANALYSIS: PythonPromptTemplates.RESULT_ANALYSIS,
        PythonPromptType.ERROR_HANDLING: PythonPromptTemplates.ERROR_HANDLING,
    }
    return prompt_map.get(prompt_type, "")


def customize_prompt_for_task(
    base_prompt: str,
    task_type: str = "general",
    complexity: str = "standard"
) -> str:
    """Customize prompt based on task type and complexity"""
    task_additions = {
        "financial_modeling": SpecializedPythonPrompts.get_financial_modeling_prompt(),
        "ml_analysis": SpecializedPythonPrompts.get_ml_analysis_prompt(),
        "risk_analysis": SpecializedPythonPrompts.get_risk_analysis_prompt(),
        "vector_search": SpecializedPythonPrompts.get_vector_search_prompt(),
    }
    
    complexity_additions = {
        "simple": "\nKeep the solution as simple and straightforward as possible.",
        "standard": "",
        "advanced": "\nUse advanced techniques and optimizations where appropriate.",
    }
    
    task_addition = task_additions.get(task_type, "")
    complexity_addition = complexity_additions.get(complexity, "")
    
    return base_prompt + task_addition + complexity_addition 