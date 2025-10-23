"""
Excel Analysis Agent

A human-in-the-loop system for Excel document analysis, manipulation, and chat-based interaction.
Integrates with the existing Python agent framework for comprehensive Excel data processing.
"""

import logging
import os
import time
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional, Generator
from dataclasses import dataclass

from excel_parser import ExcelDocument, ExcelAnalyzer, ExcelChatInterface
# from .python_agent import PythonAgent, create_python_agent
# from .python_config import PythonAgentConfig, DeploymentProfile

logger = logging.getLogger(__name__)


@dataclass
class ExcelAgentMessage:
    """Message structure for Excel agent communication"""
    role: str  # "user" or "assistant"
    content: str
    metadata: Optional[Dict[str, Any]] = None


@dataclass
class ExcelAgentResponse:
    """Response structure for Excel agent"""
    content: str
    python_code: Optional[str] = None
    excel_analysis: Optional[Dict[str, Any]] = None
    metadata: Optional[Dict[str, Any]] = None


@dataclass
class ExcelAgentChunk:
    """Streaming response chunk for Excel agent"""
    content: str
    step: str  # "parsing", "analysis", "code_generation", "execution"
    metadata: Optional[Dict[str, Any]] = None


class ExcelAnalysisAgent:
    """
    Human-in-the-loop Excel analysis agent with chat interface
    
    This agent provides:
    - Excel document parsing and analysis
    - Natural language query processing
    - Data manipulation and calculations
    - Column identification and type detection
    - Prediction and estimation capabilities
    - Excel file modification and output
    - Python code generation for all operations
    """
    
    def __init__(self, excel_file_path: str, python_agent: Optional[Any] = None):
        self.excel_file_path = excel_file_path
        self.correlation_id = str(uuid.uuid4())[:8]
        self.logger = logging.getLogger(f"{__name__}.ExcelAnalysisAgent")
        
        # Initialize Excel document
        try:
            self.excel_doc = ExcelDocument(excel_file_path)
            self.chat_interface = ExcelChatInterface(self.excel_doc)
            self.logger.info(f"Successfully loaded Excel document: {excel_file_path}")
        except Exception as e:
            self.logger.error(f"Failed to load Excel document: {str(e)}")
            raise
        
        # Initialize Python agent for advanced analysis
        self.python_agent = python_agent
        if self.python_agent is None:
            self._initialize_python_agent()
        
        # Session state
        self.session_history = []
        self.current_analysis = {}
        
        self.logger.info(
            "Excel Analysis Agent initialized",
            extra={
                'correlation_id': self.correlation_id,
                'excel_file': excel_file_path,
                'sheets': len(self.excel_doc.sheets)
            }
        )
    
    def _initialize_python_agent(self):
        """Initialize the Python agent for advanced analysis"""
        try:
            # Create a basic Python agent configuration
            # In a real implementation, you'd use the proper configuration
            self.python_agent = None  # Placeholder for now
            self.logger.info("Python agent initialization skipped (placeholder)")
        except Exception as e:
            self.logger.warning(f"Failed to initialize Python agent: {str(e)}")
            self.python_agent = None
    
    def chat(self, message: str, stream: bool = False) -> ExcelAgentResponse:
        """
        Process a chat message and return analysis results
        
        Args:
            message: User's question or command
            stream: Whether to return streaming response
            
        Returns:
            ExcelAgentResponse with analysis results and Python code
        """
        start_time = time.time()
        
        try:
            # Log the user message
            self.session_history.append(ExcelAgentMessage(
                role="user",
                content=message,
                metadata={"timestamp": datetime.now().isoformat()}
            ))
            
            # Process the message through the chat interface
            chat_response = self.chat_interface.process_message(message)
            
            # Generate comprehensive response
            response_content = self._format_response(chat_response)
            python_code = chat_response.get("python_code", "")
            
            # Update current analysis
            self.current_analysis = chat_response.get("result", {})
            
            # Log the assistant response
            self.session_history.append(ExcelAgentMessage(
                role="assistant",
                content=response_content,
                metadata={
                    "timestamp": datetime.now().isoformat(),
                    "analysis_type": chat_response.get("type", "unknown"),
                    "execution_time": time.time() - start_time
                }
            ))
            
            self.logger.info(
                "Chat message processed",
                extra={
                    'correlation_id': self.correlation_id,
                    'message_length': len(message),
                    'response_type': chat_response.get("type", "unknown"),
                    'execution_time': time.time() - start_time
                }
            )
            
            return ExcelAgentResponse(
                content=response_content,
                python_code=python_code,
                excel_analysis=chat_response.get("result"),
                metadata={
                    "correlation_id": self.correlation_id,
                    "execution_time": time.time() - start_time,
                    "analysis_type": chat_response.get("type", "unknown"),
                    "session_length": len(self.session_history)
                }
            )
            
        except Exception as e:
            error_msg = f"Error processing chat message: {str(e)}"
            self.logger.error(error_msg, extra={'correlation_id': self.correlation_id})
            
            return ExcelAgentResponse(
                content=f"Sorry, I encountered an error: {str(e)}",
                metadata={
                    "correlation_id": self.correlation_id,
                    "error": str(e),
                    "error_type": type(e).__name__
                }
            )
    
    def chat_stream(self, message: str) -> Generator[ExcelAgentChunk, None, None]:
        """
        Process a chat message and stream the response
        
        Args:
            message: User's question or command
            
        Yields:
            ExcelAgentChunk with incremental results
        """
        start_time = time.time()
        
        try:
            # Step 1: Document parsing
            yield ExcelAgentChunk(
                content="📊 **Parsing Excel Document...**\n",
                step="parsing",
                metadata={"step": 1, "total_steps": 4}
            )
            
            # Step 2: Analysis
            yield ExcelAgentChunk(
                content="🔍 **Analyzing Your Request...**\n",
                step="analysis",
                metadata={"step": 2, "total_steps": 4}
            )
            
            # Process the message
            chat_response = self.chat_interface.process_message(message)
            
            # Step 3: Code generation
            yield ExcelAgentChunk(
                content="💻 **Generating Python Code...**\n",
                step="code_generation",
                metadata={"step": 3, "total_steps": 4}
            )
            
            # Step 4: Results
            response_content = self._format_response(chat_response)
            python_code = chat_response.get("python_code", "")
            
            yield ExcelAgentChunk(
                content=f"✅ **Analysis Complete**\n\n{response_content}\n\n**Generated Python Code:**\n```python\n{python_code}\n```",
                step="execution",
                metadata={
                    "step": 4,
                    "total_steps": 4,
                    "analysis_type": chat_response.get("type", "unknown"),
                    "execution_time": time.time() - start_time
                }
            )
            
        except Exception as e:
            error_msg = f"Error in streaming chat: {str(e)}"
            self.logger.error(error_msg, extra={'correlation_id': self.correlation_id})
            
            yield ExcelAgentChunk(
                content=f"❌ **Error:** {error_msg}",
                step="error",
                metadata={"error": str(e), "error_type": type(e).__name__}
            )
    
    def _format_response(self, chat_response: Dict[str, Any]) -> str:
        """Format the chat response for display"""
        response_type = chat_response.get("type", "unknown")
        result = chat_response.get("result", {})
        
        if response_type == "analysis":
            return self._format_analysis_response(result)
        elif response_type == "column_creation":
            return self._format_column_creation_response(result)
        elif response_type == "prediction":
            return self._format_prediction_response(result)
        elif response_type == "summary":
            return self._format_summary_response(result)
        elif response_type == "column_info":
            return self._format_column_info_response(result)
        else:
            return self._format_general_response(result)
    
    def _format_analysis_response(self, result: Dict[str, Any]) -> str:
        """Format analysis response"""
        if result.get("error"):
            return f"❌ **Error:** {result['error']}"
        
        response = f"📊 **Analysis Results**\n\n"
        
        if result.get("type") == "summary":
            response += f"• **Data Shape:** {result.get('total_rows', 0)} rows × {result.get('total_columns', 0)} columns\n"
            response += f"• **Numeric Columns:** {result.get('numeric_columns', 0)}\n"
            response += f"• **Text Columns:** {result.get('text_columns', 0)}\n"
            
            if result.get("statistics"):
                response += "\n**Statistics:**\n"
                for col, stats in result["statistics"].items():
                    response += f"• **{col}:** Mean={stats.get('mean', 0):.2f}, Std={stats.get('std', 0):.2f}\n"
        
        elif result.get("type") == "calculation":
            response += f"**Calculation Results:**\n"
            for col, value in result.get("result", {}).items():
                response += f"• **{col}:** {value:.2f}\n"
        
        elif result.get("type") == "aggregation":
            response += f"**Aggregation Results:**\n"
            if result.get("grouped_by"):
                response += f"• **Grouped by:** {result['grouped_by']}\n"
            # Add more aggregation details
        
        return response
    
    def _format_column_creation_response(self, result: Dict[str, Any]) -> str:
        """Format column creation response"""
        if result.get("error"):
            return f"❌ **Error:** {result['error']}"
        
        if result.get("success"):
            response = f"✅ **Column Created Successfully**\n\n"
            response += f"• **Column Name:** {result.get('new_column')}\n"
            response += f"• **Formula:** {result.get('formula')}\n"
            response += f"• **Sample Values:** {result.get('sample_values', [])}\n"
            return response
        
        return "❌ **Column creation failed**"
    
    def _format_prediction_response(self, result: Dict[str, Any]) -> str:
        """Format prediction response"""
        if result.get("error"):
            return f"❌ **Error:** {result['error']}"
        
        if result.get("success"):
            response = f"🔮 **Prediction Results**\n\n"
            response += f"• **Method:** {result.get('method', 'linear')}\n"
            response += f"• **Next Prediction:** {result.get('next_prediction', 0):.2f}\n"
            response += f"• **Trend:** {result.get('trend', 'unknown')}\n"
            response += f"• **Slope:** {result.get('slope', 0):.4f}\n"
            return response
        
        return "❌ **Prediction failed**"
    
    def _format_summary_response(self, result: Dict[str, Any]) -> str:
        """Format summary response"""
        response = f"📋 **Excel Document Summary**\n\n"
        
        metadata = result.get("metadata", {})
        response += f"• **File:** {os.path.basename(metadata.get('file_path', ''))}\n"
        response += f"• **Sheets:** {metadata.get('sheet_count', 0)}\n"
        response += f"• **Total Rows:** {metadata.get('total_rows', 0)}\n"
        response += f"• **Total Columns:** {metadata.get('total_columns', 0)}\n\n"
        
        sheets = result.get("sheets", {})
        for sheet_name, sheet_info in sheets.items():
            response += f"**Sheet: {sheet_name}**\n"
            response += f"• {sheet_info.get('dimensions', 'Unknown dimensions')}\n"
            response += f"• Columns: {', '.join(sheet_info.get('columns', [])[:5])}{'...' if len(sheet_info.get('columns', [])) > 5 else ''}\n"
            response += f"• Data Quality: {sheet_info.get('data_quality', {}).get('total_nulls', 0)} nulls\n\n"
        
        return response
    
    def _format_column_info_response(self, result: Dict[str, Any]) -> str:
        """Format column information response"""
        response = f"📊 **Column Information**\n\n"
        
        for col_name, col_info in result.items():
            response += f"**{col_name}**\n"
            response += f"• Type: {col_info.get('data_type', 'unknown')}\n"
            response += f"• Nulls: {col_info.get('null_count', 0)} ({col_info.get('null_percentage', 0):.1f}%)\n"
            response += f"• Unique: {col_info.get('unique_count', 0)}\n"
            response += f"• Numeric: {'Yes' if col_info.get('is_numeric') else 'No'}\n"
            response += f"• Sample: {col_info.get('sample_values', [])}\n\n"
        
        return response
    
    def _format_general_response(self, result: Dict[str, Any]) -> str:
        """Format general response"""
        if result.get("error"):
            return f"❌ **Error:** {result['error']}"
        
        response = f"📊 **Analysis Results**\n\n"
        response += f"• **Type:** {result.get('type', 'unknown')}\n"
        response += f"• **Message:** {result.get('message', 'No additional information')}\n"
        
        if result.get("sample_data"):
            response += f"\n**Sample Data:**\n"
            for i, row in enumerate(result["sample_data"][:3]):
                response += f"Row {i+1}: {row}\n"
        
        return response
    
    def get_document_info(self) -> Dict[str, Any]:
        """Get comprehensive document information"""
        return {
            "file_path": self.excel_file_path,
            "correlation_id": self.correlation_id,
            "summary": self.excel_doc.get_summary(),
            "session_history_length": len(self.session_history),
            "current_analysis": self.current_analysis
        }
    
    def save_modified_excel(self, output_path: str) -> Dict[str, Any]:
        """Save the modified Excel file"""
        try:
            result = self.excel_doc.analyzer.save_modified_excel(output_path)
            
            self.logger.info(
                "Excel file saved",
                extra={
                    'correlation_id': self.correlation_id,
                    'output_path': output_path,
                    'success': result.get('success', False)
                }
            )
            
            return result
            
        except Exception as e:
            error_msg = f"Error saving Excel file: {str(e)}"
            self.logger.error(error_msg, extra={'correlation_id': self.correlation_id})
            return {"error": error_msg}
    
    def get_session_history(self) -> List[Dict[str, Any]]:
        """Get the session history"""
        return [
            {
                "role": msg.role,
                "content": msg.content,
                "metadata": msg.metadata
            }
            for msg in self.session_history
        ]
    
    def clear_session(self):
        """Clear the session history"""
        self.session_history = []
        self.current_analysis = {}
        self.logger.info("Session cleared", extra={'correlation_id': self.correlation_id})


def create_excel_agent(excel_file_path: str, python_agent: Optional[Any] = None) -> ExcelAnalysisAgent:
    """
    Create an Excel analysis agent
    
    Args:
        excel_file_path: Path to the Excel file to analyze
        python_agent: Optional Python agent for advanced analysis
        
    Returns:
        ExcelAnalysisAgent instance
    """
    return ExcelAnalysisAgent(excel_file_path, python_agent)


def demo_excel_agent():
    """Demo function to showcase Excel agent capabilities"""
    # This would be used for testing and demonstration
    excel_file = "/Users/adminscalata/Downloads/PYTHON_AGENT/PYTHON_AGENT/68f160d2c9e792bc774c1941.xlsx"
    
    try:
        # Create the agent
        agent = create_excel_agent(excel_file)
        
        # Demo questions
        demo_questions = [
            "Show me a summary of this Excel file",
            "What columns are in the first sheet?",
            "Analyze the data in the first sheet",
            "Create a new column called 'Total' that sums all numeric columns",
            "Predict the next value for the first numeric column"
        ]
        
        print("Excel Analysis Agent Demo")
        print("=" * 50)
        
        for question in demo_questions:
            print(f"\nQuestion: {question}")
            print("-" * 30)
            
            response = agent.chat(question)
            print(f"Response: {response.content}")
            
            if response.python_code:
                print(f"\nPython Code:\n{response.python_code}")
        
        return agent
        
    except Exception as e:
        print(f"Demo failed: {str(e)}")
        return None


if __name__ == "__main__":
    # Run the demo
    demo_excel_agent()
