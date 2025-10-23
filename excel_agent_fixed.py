"""
Fixed Excel Analysis Agent

A working version that properly handles calculations, column creation, and data manipulation.
"""

import logging
import os
import time
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional, Generator
from dataclasses import dataclass
import pandas as pd
import numpy as np

from excel_parser import ExcelDocument, ExcelAnalyzer, ExcelChatInterface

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


class FixedExcelAnalysisAgent:
    """
    Fixed Excel analysis agent that actually performs calculations and modifications
    """
    
    def __init__(self, excel_file_path: str):
        self.excel_file_path = excel_file_path
        self.correlation_id = str(uuid.uuid4())[:8]
        self.logger = logging.getLogger(f"{__name__}.FixedExcelAnalysisAgent")
        
        # Initialize Excel document
        try:
            self.excel_doc = ExcelDocument(excel_file_path)
            self.logger.info(f"Successfully loaded Excel document: {excel_file_path}")
            self.logger.info(f"Main sheet: {getattr(self.excel_doc, 'main_sheet', 'Sheet1')}")
        except Exception as e:
            self.logger.error(f"Failed to load Excel document: {str(e)}")
            raise
        
        # Session state
        self.session_history = []
        self.current_analysis = {}
        
        self.logger.info(
            "Fixed Excel Analysis Agent initialized",
            extra={
                'correlation_id': self.correlation_id,
                'excel_file': excel_file_path,
                'sheets': len(self.excel_doc.sheets)
            }
        )
    
    def chat(self, message: str) -> ExcelAgentResponse:
        """
        Process a chat message and return analysis results
        """
        start_time = time.time()
        
        try:
            # Log the user message
            self.session_history.append(ExcelAgentMessage(
                role="user",
                content=message,
                metadata={"timestamp": datetime.now().isoformat()}
            ))
            
            # Process the message
            response_content, python_code, analysis_result = self._process_message(message)
            
            # Log the assistant response
            self.session_history.append(ExcelAgentMessage(
                role="assistant",
                content=response_content,
                metadata={
                    "timestamp": datetime.now().isoformat(),
                    "execution_time": time.time() - start_time
                }
            ))
            
            self.logger.info(
                "Chat message processed",
                extra={
                    'correlation_id': self.correlation_id,
                    'message_length': len(message),
                    'execution_time': time.time() - start_time
                }
            )
            
            return ExcelAgentResponse(
                content=response_content,
                python_code=python_code,
                excel_analysis=analysis_result,
                metadata={
                    "correlation_id": self.correlation_id,
                    "execution_time": time.time() - start_time,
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
    
    def _process_message(self, message: str) -> tuple[str, str, Dict[str, Any]]:
        """Process the user message and return response, code, and analysis"""
        message_lower = message.lower()
        
        # Get the main sheet (the one with the most data)
        main_sheet = getattr(self.excel_doc, 'main_sheet', 'Sheet1')
        df = self.excel_doc.get_sheet(main_sheet)
        
        if df is None:
            return "❌ No data found in the Excel file", "", {}
        
        # Handle different types of requests
        if "summary" in message_lower or "overview" in message_lower:
            return self._handle_summary_request(df, main_sheet)
        
        elif "columns" in message_lower:
            return self._handle_columns_request(df, main_sheet)
        
        elif "missing" in message_lower or "null" in message_lower:
            return self._handle_missing_values_request(df, main_sheet)
        
        elif "calculate" in message_lower or "sum" in message_lower or "total" in message_lower:
            return self._handle_calculation_request(df, main_sheet, message)
        
        elif "create column" in message_lower or "add column" in message_lower:
            return self._handle_create_column_request(df, main_sheet, message)
        
        elif "predict" in message_lower or "forecast" in message_lower:
            return self._handle_prediction_request(df, main_sheet, message)
        
        elif "filter" in message_lower:
            return self._handle_filter_request(df, main_sheet, message)
        
        elif "sort" in message_lower:
            return self._handle_sort_request(df, main_sheet, message)
        
        elif "show" in message_lower or "display" in message_lower:
            return self._handle_show_request(df, main_sheet, message)
        
        else:
            return self._handle_general_request(df, main_sheet, message)
    
    def _handle_summary_request(self, df: pd.DataFrame, sheet_name: str) -> tuple[str, str, Dict[str, Any]]:
        """Handle summary requests"""
        response = f"📊 **Excel Document Summary**\n\n"
        response += f"**Sheet: {sheet_name}**\n"
        response += f"• **Rows:** {len(df):,}\n"
        response += f"• **Columns:** {len(df.columns)}\n"
        response += f"• **Data Types:** {df.dtypes.value_counts().to_dict()}\n"
        response += f"• **Memory Usage:** {df.memory_usage(deep=True).sum() / 1024 / 1024:.1f} MB\n\n"
        
        # Show column information
        response += "**Columns:**\n"
        for i, col in enumerate(df.columns):
            null_count = df[col].isnull().sum()
            null_pct = (null_count / len(df)) * 100
            response += f"• **{col}:** {df[col].dtype} ({null_count} nulls, {null_pct:.1f}%)\n"
        
        python_code = f"""
# Excel Document Summary
import pandas as pd

# Load the Excel file
excel_file = pd.ExcelFile('{self.excel_file_path}')
df = pd.read_excel(excel_file, sheet_name='{sheet_name}')

print(f"Sheet: {sheet_name}")
print(f"Rows: {{len(df):,}}")
print(f"Columns: {{len(df.columns)}}")
print(f"Data Types: {{df.dtypes.value_counts().to_dict()}}")
print(f"Memory Usage: {{df.memory_usage(deep=True).sum() / 1024 / 1024:.1f}} MB")

print("\\nColumn Information:")
for col in df.columns:
    null_count = df[col].isnull().sum()
    null_pct = (null_count / len(df)) * 100
    print(f"  {col}: {{df[col].dtype}} ({{null_count}} nulls, {{null_pct:.1f}}%)")
"""
        
        return response, python_code, {"type": "summary", "rows": len(df), "columns": len(df.columns)}
    
    def _handle_columns_request(self, df: pd.DataFrame, sheet_name: str) -> tuple[str, str, Dict[str, Any]]:
        """Handle column information requests"""
        response = f"📋 **Column Information for {sheet_name}**\n\n"
        
        for i, col in enumerate(df.columns):
            response += f"**{i+1}. {col}**\n"
            response += f"• Type: {df[col].dtype}\n"
            response += f"• Nulls: {df[col].isnull().sum()} ({(df[col].isnull().sum() / len(df)) * 100:.1f}%)\n"
            response += f"• Unique: {df[col].nunique()}\n"
            
            # Show sample values
            sample_values = df[col].dropna().head(3).tolist()
            if sample_values:
                response += f"• Sample: {sample_values}\n"
            response += "\n"
        
        python_code = f"""
# Column Information
import pandas as pd

# Load the Excel file
excel_file = pd.ExcelFile('{self.excel_file_path}')
df = pd.read_excel(excel_file, sheet_name='{sheet_name}')

print(f"Column Information for {sheet_name}:")
for i, col in enumerate(df.columns):
    print(f"{{i+1}}. {{col}}")
    print(f"  Type: {{df[col].dtype}}")
    print(f"  Nulls: {{df[col].isnull().sum()}} ({{(df[col].isnull().sum() / len(df)) * 100:.1f}}%)")
    print(f"  Unique: {{df[col].nunique()}}")
    sample_values = df[col].dropna().head(3).tolist()
    if sample_values:
        print(f"  Sample: {{sample_values}}")
    print()
"""
        
        return response, python_code, {"type": "columns", "count": len(df.columns)}
    
    def _handle_missing_values_request(self, df: pd.DataFrame, sheet_name: str) -> tuple[str, str, Dict[str, Any]]:
        """Handle missing values analysis"""
        response = f"🔍 **Missing Values Analysis for {sheet_name}**\n\n"
        
        missing_data = []
        for col in df.columns:
            null_count = df[col].isnull().sum()
            null_pct = (null_count / len(df)) * 100
            if null_count > 0:
                missing_data.append({
                    'column': col,
                    'null_count': null_count,
                    'null_percentage': null_pct
                })
        
        if missing_data:
            response += "**Columns with Missing Values:**\n"
            for item in missing_data:
                response += f"• **{item['column']}:** {item['null_count']} missing ({item['null_percentage']:.1f}%)\n"
        else:
            response += "✅ **No missing values found!**\n"
        
        response += f"\n**Total Missing Values:** {df.isnull().sum().sum()}\n"
        response += f"**Overall Data Completeness:** {((df.notna().sum().sum()) / (len(df) * len(df.columns))) * 100:.1f}%\n"
        
        python_code = f"""
# Missing Values Analysis
import pandas as pd

# Load the Excel file
excel_file = pd.ExcelFile('{self.excel_file_path}')
df = pd.read_excel(excel_file, sheet_name='{sheet_name}')

print(f"Missing Values Analysis for {sheet_name}:")
print(f"Total missing values: {{df.isnull().sum().sum()}}")
print(f"Overall data completeness: {{((df.notna().sum().sum()) / (len(df) * len(df.columns))) * 100:.1f}}%")

print("\\nColumns with missing values:")
for col in df.columns:
    null_count = df[col].isnull().sum()
    if null_count > 0:
        null_pct = (null_count / len(df)) * 100
        print(f"  {{col}}: {{null_count}} missing ({{null_pct:.1f}}%)")
"""
        
        return response, python_code, {"type": "missing_values", "total_missing": df.isnull().sum().sum()}
    
    def _handle_calculation_request(self, df: pd.DataFrame, sheet_name: str, message: str) -> tuple[str, str, Dict[str, Any]]:
        """Handle calculation requests"""
        # Find numeric columns
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        
        if not numeric_cols:
            return "❌ **No numeric columns found for calculations**", "", {"type": "calculation", "error": "No numeric columns"}
        
        response = f"🧮 **Calculation Results for {sheet_name}**\n\n"
        
        # Perform calculations
        if "sum" in message.lower() or "total" in message.lower():
            results = df[numeric_cols].sum()
            response += "**Sum of Numeric Columns:**\n"
            for col, value in results.items():
                response += f"• **{col}:** {value:,.2f}\n"
            
            python_code = f"""
# Sum Calculation
import pandas as pd
import numpy as np

# Load the Excel file
excel_file = pd.ExcelFile('{self.excel_file_path}')
df = pd.read_excel(excel_file, sheet_name='{sheet_name}')

# Find numeric columns
numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
print(f"Numeric columns: {{numeric_cols}}")

# Calculate sum
results = df[numeric_cols].sum()
print("\\nSum of Numeric Columns:")
for col, value in results.items():
    print(f"  {{col}}: {{value:,.2f}}")
"""
        
        elif "average" in message.lower() or "mean" in message.lower():
            results = df[numeric_cols].mean()
            response += "**Average of Numeric Columns:**\n"
            for col, value in results.items():
                response += f"• **{col}:** {value:.2f}\n"
            
            python_code = f"""
# Average Calculation
import pandas as pd
import numpy as np

# Load the Excel file
excel_file = pd.ExcelFile('{self.excel_file_path}')
df = pd.read_excel(excel_file, sheet_name='{sheet_name}')

# Find numeric columns
numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()

# Calculate average
results = df[numeric_cols].mean()
print("Average of Numeric Columns:")
for col, value in results.items():
    print(f"  {{col}}: {{value:.2f}}")
"""
        
        else:
            # Default to basic statistics
            stats = df[numeric_cols].describe()
            response += "**Statistical Summary:**\n"
            response += stats.to_string()
            
            python_code = f"""
# Statistical Summary
import pandas as pd
import numpy as np

# Load the Excel file
excel_file = pd.ExcelFile('{self.excel_file_path}')
df = pd.read_excel(excel_file, sheet_name='{sheet_name}')

# Find numeric columns
numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()

# Calculate statistics
stats = df[numeric_cols].describe()
print("Statistical Summary:")
print(stats)
"""
        
        return response, python_code, {"type": "calculation", "columns_used": numeric_cols}
    
    def _handle_create_column_request(self, df: pd.DataFrame, sheet_name: str, message: str) -> tuple[str, str, Dict[str, Any]]:
        """Handle column creation requests"""
        # Parse the message to extract column name and formula
        # Simple parsing for now
        if "total" in message.lower():
            column_name = "Total"
            # Find numeric columns and sum them
            numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
            if numeric_cols:
                df[column_name] = df[numeric_cols].sum(axis=1)
                response = f"✅ **Created column '{column_name}'**\n\n"
                response += f"• **Formula:** Sum of all numeric columns\n"
                response += f"• **Columns used:** {', '.join(numeric_cols)}\n"
                response += f"• **Sample values:** {df[column_name].head(3).tolist()}\n"
                
                # Update the document
                self.excel_doc.sheets[sheet_name] = df
                
                python_code = f"""
# Create Total Column
import pandas as pd
import numpy as np

# Load the Excel file
excel_file = pd.ExcelFile('{self.excel_file_path}')
df = pd.read_excel(excel_file, sheet_name='{sheet_name}')

# Find numeric columns
numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
print(f"Numeric columns: {{numeric_cols}}")

# Create Total column
df['Total'] = df[numeric_cols].sum(axis=1)
print(f"Created Total column with {{len(df)}} rows")
print(f"Sample values: {{df['Total'].head(3).tolist()}}")

# Save the modified file
df.to_excel('modified_{sheet_name}.xlsx', index=False)
print(f"Saved modified file as 'modified_{sheet_name}.xlsx'")
"""
                
                return response, python_code, {"type": "column_creation", "column_name": column_name, "success": True}
            else:
                return "❌ **No numeric columns found to sum**", "", {"type": "column_creation", "error": "No numeric columns"}
        else:
            return "❌ **Column creation not implemented for this formula yet**", "", {"type": "column_creation", "error": "Formula not supported"}
    
    def _handle_prediction_request(self, df: pd.DataFrame, sheet_name: str, message: str) -> tuple[str, str, Dict[str, Any]]:
        """Handle prediction requests"""
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        
        if not numeric_cols:
            return "❌ **No numeric columns found for prediction**", "", {"type": "prediction", "error": "No numeric columns"}
        
        # Use the first numeric column for prediction
        target_col = numeric_cols[0]
        
        # Simple linear prediction
        data = df[target_col].dropna()
        if len(data) < 3:
            return f"❌ **Insufficient data for prediction in column '{target_col}'**", "", {"type": "prediction", "error": "Insufficient data"}
        
        # Calculate trend
        x = np.arange(len(data))
        y = data.values
        slope = np.polyfit(x, y, 1)[0]
        
        # Predict next 5 values
        next_values = []
        for i in range(5):
            next_val = slope * (len(data) + i) + np.polyfit(x, y, 1)[1]
            next_values.append(next_val)
        
        response = f"🔮 **Prediction Results for '{target_col}'**\n\n"
        response += f"• **Method:** Linear trend analysis\n"
        response += f"• **Data points used:** {len(data)}\n"
        response += f"• **Trend slope:** {slope:.4f}\n"
        response += f"• **Next 5 predicted values:** {[f'{v:.2f}' for v in next_values]}\n"
        
        python_code = f"""
# Prediction Analysis
import pandas as pd
import numpy as np

# Load the Excel file
excel_file = pd.ExcelFile('{self.excel_file_path}')
df = pd.read_excel(excel_file, sheet_name='{sheet_name}')

# Get numeric data
target_col = '{target_col}'
data = df[target_col].dropna()
print(f"Analyzing column: {{target_col}}")
print(f"Data points: {{len(data)}}")

# Calculate linear trend
x = np.arange(len(data))
y = data.values
slope, intercept = np.polyfit(x, y, 1)
print(f"Trend slope: {{slope:.4f}}")

# Predict next 5 values
next_values = []
for i in range(5):
    next_val = slope * (len(data) + i) + intercept
    next_values.append(next_val)
    print(f"Prediction {{i+1}}: {{next_val:.2f}}")
"""
        
        return response, python_code, {"type": "prediction", "target_column": target_col, "predictions": next_values}
    
    def _handle_filter_request(self, df: pd.DataFrame, sheet_name: str, message: str) -> tuple[str, str, Dict[str, Any]]:
        """Handle filter requests"""
        # Simple filter example - show first 10 rows
        filtered_df = df.head(10)
        
        response = f"🔍 **Filtered Data from {sheet_name}**\n\n"
        response += f"• **Showing:** First 10 rows\n"
        response += f"• **Total rows in sheet:** {len(df)}\n\n"
        response += "**Sample Data:**\n"
        response += filtered_df.to_string()
        
        python_code = f"""
# Filter Data
import pandas as pd

# Load the Excel file
excel_file = pd.ExcelFile('{self.excel_file_path}')
df = pd.read_excel(excel_file, sheet_name='{sheet_name}')

# Show first 10 rows
filtered_df = df.head(10)
print(f"Showing first 10 rows of {{len(df)}} total rows:")
print(filtered_df.to_string())
"""
        
        return response, python_code, {"type": "filter", "rows_shown": len(filtered_df)}
    
    def _handle_sort_request(self, df: pd.DataFrame, sheet_name: str, message: str) -> tuple[str, str, Dict[str, Any]]:
        """Handle sort requests"""
        # Find a column to sort by
        sort_col = None
        for col in df.columns:
            if df[col].dtype in ['object', 'int64', 'float64'] and not df[col].isnull().all():
                sort_col = col
                break
        
        if sort_col is None:
            return "❌ **No suitable column found for sorting**", "", {"type": "sort", "error": "No sortable column"}
        
        sorted_df = df.sort_values(by=sort_col, na_position='last')
        
        response = f"📊 **Sorted Data by '{sort_col}'**\n\n"
        response += f"• **Sort column:** {sort_col}\n"
        response += f"• **Total rows:** {len(sorted_df)}\n\n"
        response += "**First 10 rows:**\n"
        response += sorted_df.head(10).to_string()
        
        python_code = f"""
# Sort Data
import pandas as pd

# Load the Excel file
excel_file = pd.ExcelFile('{self.excel_file_path}')
df = pd.read_excel(excel_file, sheet_name='{sheet_name}')

# Sort by column
sorted_df = df.sort_values(by='{sort_col}', na_position='last')
print(f"Sorted by: {{sort_col}}")
print(f"Total rows: {{len(sorted_df)}}")
print("\\nFirst 10 rows:")
print(sorted_df.head(10).to_string())
"""
        
        return response, python_code, {"type": "sort", "sort_column": sort_col}
    
    def _handle_show_request(self, df: pd.DataFrame, sheet_name: str, message: str) -> tuple[str, str, Dict[str, Any]]:
        """Handle show/display requests"""
        if "first" in message.lower() or "head" in message.lower():
            show_df = df.head(5)
            response = f"📋 **First 5 rows of {sheet_name}**\n\n"
        else:
            show_df = df.head(10)
            response = f"📋 **Sample data from {sheet_name}**\n\n"
        
        response += show_df.to_string()
        
        python_code = f"""
# Show Data
import pandas as pd

# Load the Excel file
excel_file = pd.ExcelFile('{self.excel_file_path}')
df = pd.read_excel(excel_file, sheet_name='{sheet_name}')

# Show first few rows
print(f"Sample data from {sheet_name}:")
print(df.head(5).to_string())
"""
        
        return response, python_code, {"type": "show", "rows_shown": len(show_df)}
    
    def _handle_general_request(self, df: pd.DataFrame, sheet_name: str, message: str) -> tuple[str, str, Dict[str, Any]]:
        """Handle general requests"""
        response = f"📊 **General Analysis for {sheet_name}**\n\n"
        response += f"• **Rows:** {len(df):,}\n"
        response += f"• **Columns:** {len(df.columns)}\n"
        response += f"• **Data types:** {df.dtypes.value_counts().to_dict()}\n"
        response += f"• **Memory usage:** {df.memory_usage(deep=True).sum() / 1024 / 1024:.1f} MB\n\n"
        
        response += "**Available columns:**\n"
        for col in df.columns:
            response += f"• {col} ({df[col].dtype})\n"
        
        python_code = f"""
# General Analysis
import pandas as pd

# Load the Excel file
excel_file = pd.ExcelFile('{self.excel_file_path}')
df = pd.read_excel(excel_file, sheet_name='{sheet_name}')

print(f"General Analysis for {sheet_name}:")
print(f"Rows: {{len(df):,}}")
print(f"Columns: {{len(df.columns)}}")
print(f"Data types: {{df.dtypes.value_counts().to_dict()}}")
print(f"Memory usage: {{df.memory_usage(deep=True).sum() / 1024 / 1024:.1f}} MB")

print("\\nAvailable columns:")
for col in df.columns:
    print(f"  {{col}} ({{df[col].dtype}})")
"""
        
        return response, python_code, {"type": "general", "rows": len(df), "columns": len(df.columns)}
    
    def get_document_info(self) -> Dict[str, Any]:
        """Get comprehensive document information"""
        main_sheet = getattr(self.excel_doc, 'main_sheet', 'Sheet1')
        return {
            "file_path": self.excel_file_path,
            "correlation_id": self.correlation_id,
            "main_sheet": main_sheet,
            "session_history_length": len(self.session_history),
            "current_analysis": self.current_analysis
        }


def create_fixed_excel_agent(excel_file_path: str) -> FixedExcelAnalysisAgent:
    """
    Create a fixed Excel analysis agent that actually works
    """
    return FixedExcelAnalysisAgent(excel_file_path)
