"""
Demo script for Python Agent

This script demonstrates how to use the Python code execution agent
for various financial analysis tasks.
"""

import os
from typing import List

# Set up environment variables for demo
os.environ['DATABRICKS_HOST'] = os.getenv('DATABRICKS_HOST', 'demo.databricks.com')
os.environ['DATABRICKS_TOKEN'] = os.getenv('DATABRICKS_TOKEN', 'demo-token')

from python_agent import create_python_agent, create_development_python_agent
from python_config import DeploymentProfile

# Import types
try:
    from scalata_agent import ChatAgentMessage
except ImportError:
    from dataclasses import dataclass
    
    @dataclass
    class ChatAgentMessage:
        role: str
        content: str


def demo_basic_calculation():
    """Demo basic Python calculation"""
    print("\n=== Demo: Basic Calculation ===")
    
    # Create agent
    agent = create_development_python_agent(
        catalog="demo_catalog",
        database="demo_db",
        table_id_list=[]  # No tables needed for basic calculation
    )
    
    # Create message
    messages = [
        ChatAgentMessage(
            role="user",
            content="Calculate the compound annual growth rate (CAGR) for an investment that grew from $10,000 to $25,000 over 5 years"
        )
    ]
    
    # Get response
    response = agent.predict(messages)
    print(f"Response: {response.content}")
    print(f"Execution success: {response.metadata.get('execution_success')}")


def demo_financial_analysis():
    """Demo financial analysis with data"""
    print("\n=== Demo: Financial Analysis ===")
    
    # Create agent with table access
    agent = create_python_agent(
        catalog="finance",
        database="trading",
        table_id_list=["stock_prices", "portfolio_holdings"],
        profile=DeploymentProfile.DEVELOPMENT
    )
    
    # Create message for portfolio analysis
    messages = [
        ChatAgentMessage(
            role="user",
            content="""
            Using the stock_prices and portfolio_holdings tables:
            1. Calculate the current portfolio value
            2. Compute daily returns for each holding
            3. Calculate portfolio volatility (standard deviation of returns)
            4. Compute the Sharpe ratio assuming a risk-free rate of 2%
            Show the results in a summary table.
            """
        )
    ]
    
    # Get response
    response = agent.predict(messages)
    print(f"Response: {response.content}")


def demo_machine_learning():
    """Demo machine learning task"""
    print("\n=== Demo: Machine Learning ===")
    
    # Create agent
    agent = create_python_agent(
        catalog="ml_workspace",
        database="models",
        table_id_list=["credit_data"],
        profile=DeploymentProfile.DEVELOPMENT
    )
    
    # Create message for ML task
    messages = [
        ChatAgentMessage(
            role="user",
            content="""
            Using the credit_data table:
            1. Load the data and perform basic EDA
            2. Split into train/test sets (80/20)
            3. Build a logistic regression model to predict default
            4. Evaluate the model using accuracy, precision, recall, and F1-score
            5. Create a confusion matrix
            Save the model using MLflow for future use.
            """
        )
    ]
    
    # Get response
    response = agent.predict(messages)
    print(f"Response: {response.content}")


def demo_risk_analysis():
    """Demo risk analysis calculation"""
    print("\n=== Demo: Risk Analysis ===")
    
    # Create agent
    agent = create_python_agent(
        catalog="risk",
        database="analytics",
        table_id_list=["portfolio_returns", "market_data"],
        profile=DeploymentProfile.DEVELOPMENT
    )
    
    # Create message for risk analysis
    messages = [
        ChatAgentMessage(
            role="user",
            content="""
            Perform a comprehensive risk analysis:
            1. Calculate Value at Risk (VaR) at 95% and 99% confidence levels
            2. Compute Conditional Value at Risk (CVaR)
            3. Perform Monte Carlo simulation (1000 scenarios) for next 30 days
            4. Calculate portfolio beta against market index
            5. Generate a risk report with visualizations
            """
        )
    ]
    
    # Get response
    response = agent.predict(messages)
    print(f"Response: {response.content}")


def demo_streaming_response():
    """Demo streaming response capability"""
    print("\n=== Demo: Streaming Response ===")
    
    # Create agent
    agent = create_development_python_agent(
        catalog="demo_catalog",
        database="demo_db",
        table_id_list=["financial_data"]
    )
    
    # Create message
    messages = [
        ChatAgentMessage(
            role="user",
            content="Create a financial dashboard with multiple KPIs and visualizations from the financial_data table"
        )
    ]
    
    # Stream response
    print("Streaming response:")
    for chunk in agent.predict_stream(messages):
        print(f"[{chunk.metadata.get('step', 'unknown')}] {chunk.content}", end='')


def demo_vector_search():
    """Demo vector search integration"""
    print("\n=== Demo: Vector Search ===")
    
    # Create agent with vector index
    agent = create_python_agent(
        catalog="knowledge",
        database="documents",
        table_id_list=["financial_reports"],
        vector_index_list=["financial_docs_index"],
        profile=DeploymentProfile.DEVELOPMENT
    )
    
    # Create message for vector search
    messages = [
        ChatAgentMessage(
            role="user",
            content="""
            Search for documents related to 'ESG investing strategies' in the vector index.
            For the top 5 most relevant documents:
            1. Extract key insights about ESG metrics
            2. Summarize investment strategies mentioned
            3. Create a comparison table of different approaches
            """
        )
    ]
    
    # Get response
    response = agent.predict(messages)
    print(f"Response: {response.content}")


def demo_error_handling():
    """Demo error handling capabilities"""
    print("\n=== Demo: Error Handling ===")
    
    # Create agent
    agent = create_development_python_agent(
        catalog="demo_catalog",
        database="demo_db",
        table_id_list=[]
    )
    
    # Create message that will cause an error
    messages = [
        ChatAgentMessage(
            role="user",
            content="Try to access a non-existent table called 'fake_table' and calculate its statistics"
        )
    ]
    
    # Get response (should handle error gracefully)
    response = agent.predict(messages)
    print(f"Response: {response.content}")
    print(f"Error handled: {'error' in response.metadata}")


def main():
    """Run all demos"""
    print("Python Agent Demo")
    print("=" * 50)
    
    # Check if running in actual Databricks environment
    if os.getenv('DATABRICKS_HOST') == 'demo.databricks.com':
        print("\nNOTE: Running in demo mode without actual Databricks connection.")
        print("Set DATABRICKS_HOST and DATABRICKS_TOKEN environment variables for real execution.\n")
    
    # Run demos
    try:
        demo_basic_calculation()
    except Exception as e:
        print(f"Basic calculation demo failed: {e}")
    
    try:
        demo_financial_analysis()
    except Exception as e:
        print(f"Financial analysis demo failed: {e}")
    
    try:
        demo_machine_learning()
    except Exception as e:
        print(f"Machine learning demo failed: {e}")
    
    try:
        demo_risk_analysis()
    except Exception as e:
        print(f"Risk analysis demo failed: {e}")
    
    try:
        demo_streaming_response()
    except Exception as e:
        print(f"Streaming demo failed: {e}")
    
    try:
        demo_vector_search()
    except Exception as e:
        print(f"Vector search demo failed: {e}")
    
    try:
        demo_error_handling()
    except Exception as e:
        print(f"Error handling demo failed: {e}")
    
    print("\n" + "=" * 50)
    print("Demo completed!")


if __name__ == "__main__":
    main() 