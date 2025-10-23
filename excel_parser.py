"""
Excel Document Parser and Analyzer

This module provides comprehensive Excel document parsing, analysis, and manipulation
capabilities for the human-in-the-loop system.
"""

import logging
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Tuple, Union
from datetime import datetime, timedelta
import json
import re
from pathlib import Path
import warnings

# Suppress pandas warnings for cleaner output
warnings.filterwarnings('ignore', category=pd.errors.PerformanceWarning)

logger = logging.getLogger(__name__)


class ExcelDocument:
    """Represents a parsed Excel document with metadata and analysis capabilities"""
    
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.sheets = {}
        self.metadata = {}
        self.column_analysis = {}
        self.data_types = {}
        self._load_document()
    
    def _load_document(self):
        """Load and parse the Excel document"""
        try:
            # Read all sheets
            excel_file = pd.ExcelFile(self.file_path)
            self.sheet_names = excel_file.sheet_names
            
            for sheet_name in self.sheet_names:
                df = pd.read_excel(self.file_path, sheet_name=sheet_name)
                self.sheets[sheet_name] = df
                self._analyze_sheet(sheet_name, df)
            
            # Find the main data sheet (the one with the most rows and columns)
            self.main_sheet = self._find_main_sheet()
            
            self._generate_metadata()
            logger.info(f"Successfully loaded Excel document with {len(self.sheets)} sheets, main sheet: {self.main_sheet}")
            
        except Exception as e:
            logger.error(f"Error loading Excel document: {str(e)}")
            raise
    
    def _find_main_sheet(self):
        """Find the sheet with the most data (rows * columns)"""
        best_sheet = None
        best_score = 0
        
        for sheet_name, df in self.sheets.items():
            # Score based on rows * columns, but prioritize sheets with actual data
            score = len(df) * len(df.columns)
            
            # Bonus for sheets with non-null data
            non_null_ratio = (df.notna().sum().sum()) / (len(df) * len(df.columns)) if len(df) > 0 and len(df.columns) > 0 else 0
            score = score * (1 + non_null_ratio)
            
            if score > best_score:
                best_score = score
                best_sheet = sheet_name
        
        return best_sheet or self.sheet_names[0] if self.sheet_names else None
    
    def _analyze_sheet(self, sheet_name: str, df: pd.DataFrame):
        """Analyze a sheet and extract metadata"""
        analysis = {
            'row_count': len(df),
            'column_count': len(df.columns),
            'columns': list(df.columns),
            'data_types': df.dtypes.to_dict(),
            'null_counts': df.isnull().sum().to_dict(),
            'sample_data': df.head(5).to_dict('records'),
            'statistics': {}
        }
        
        # Calculate basic statistics for numeric columns
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            analysis['statistics'] = df[numeric_cols].describe().to_dict()
        
        self.column_analysis[sheet_name] = analysis
    
    def _generate_metadata(self):
        """Generate overall document metadata"""
        self.metadata = {
            'file_path': self.file_path,
            'sheet_count': len(self.sheets),
            'sheet_names': self.sheet_names,
            'total_rows': sum(analysis['row_count'] for analysis in self.column_analysis.values()),
            'total_columns': sum(analysis['column_count'] for analysis in self.column_analysis.values()),
            'parsed_at': datetime.now().isoformat()
        }
    
    def get_sheet(self, sheet_name: str) -> pd.DataFrame:
        """Get a specific sheet as DataFrame"""
        return self.sheets.get(sheet_name)
    
    def get_sheet_names(self) -> List[str]:
        """Get list of sheet names"""
        return self.sheet_names
    
    def get_column_info(self, sheet_name: str) -> Dict[str, Any]:
        """Get detailed column information for a sheet"""
        if sheet_name not in self.column_analysis:
            return {}
        
        analysis = self.column_analysis[sheet_name]
        column_info = {}
        
        for col in analysis['columns']:
            dtype = analysis['data_types'][col]
            null_count = analysis['null_counts'][col]
            
            column_info[col] = {
                'data_type': str(dtype),
                'null_count': int(null_count),
                'null_percentage': (null_count / analysis['row_count']) * 100 if analysis['row_count'] > 0 else 0,
                'unique_count': self.sheets[sheet_name][col].nunique(),
                'is_numeric': pd.api.types.is_numeric_dtype(dtype),
                'is_datetime': pd.api.types.is_datetime64_any_dtype(dtype),
                'sample_values': self.sheets[sheet_name][col].dropna().head(3).tolist()
            }
        
        return column_info
    
    def detect_column_types(self, sheet_name: str) -> Dict[str, str]:
        """Detect and classify column types"""
        df = self.sheets[sheet_name]
        column_types = {}
        
        for col in df.columns:
            col_data = df[col].dropna()
            
            if len(col_data) == 0:
                column_types[col] = 'empty'
            elif pd.api.types.is_numeric_dtype(col_data):
                if col_data.dtype in ['int64', 'int32', 'int16', 'int8']:
                    column_types[col] = 'integer'
                else:
                    column_types[col] = 'float'
            elif pd.api.types.is_datetime64_any_dtype(col_data):
                column_types[col] = 'datetime'
            elif col_data.dtype == 'bool':
                column_types[col] = 'boolean'
            else:
                # Check for specific patterns
                sample_values = col_data.head(10).astype(str)
                
                # Check for email pattern
                email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
                if any(re.match(email_pattern, val) for val in sample_values):
                    column_types[col] = 'email'
                # Check for phone pattern
                elif any(re.match(r'^[\+]?[1-9][\d]{0,15}$', val.replace(' ', '').replace('-', '')) for val in sample_values):
                    column_types[col] = 'phone'
                # Check for ID pattern
                elif all(re.match(r'^[A-Z0-9]+$', val) for val in sample_values):
                    column_types[col] = 'id'
                else:
                    column_types[col] = 'text'
        
        return column_types
    
    def get_summary(self) -> Dict[str, Any]:
        """Get comprehensive document summary"""
        summary = {
            'metadata': self.metadata,
            'sheets': {}
        }
        
        for sheet_name in self.sheet_names:
            analysis = self.column_analysis[sheet_name]
            column_types = self.detect_column_types(sheet_name)
            
            summary['sheets'][sheet_name] = {
                'dimensions': f"{analysis['row_count']} rows × {analysis['column_count']} columns",
                'columns': analysis['columns'],
                'column_types': column_types,
                'data_quality': {
                    'total_nulls': sum(analysis['null_counts'].values()),
                    'columns_with_nulls': len([col for col, count in analysis['null_counts'].items() if count > 0])
                }
            }
        
        return summary


class ExcelAnalyzer:
    """Advanced Excel data analysis and manipulation"""
    
    def __init__(self, excel_doc: ExcelDocument):
        self.doc = excel_doc
        self.logger = logging.getLogger(f"{__name__}.ExcelAnalyzer")
    
    def answer_question(self, question: str, sheet_name: str = None) -> Dict[str, Any]:
        """Answer questions about the Excel data"""
        try:
            # If no sheet specified, use the first one
            if sheet_name is None:
                sheet_name = self.doc.sheet_names[0]
            
            df = self.doc.get_sheet(sheet_name)
            if df is None:
                return {"error": f"Sheet '{sheet_name}' not found"}
            
            # Parse the question and determine analysis type
            analysis_type = self._classify_question(question)
            
            if analysis_type == "summary":
                return self._generate_summary(df, question)
            elif analysis_type == "calculation":
                return self._perform_calculation(df, question)
            elif analysis_type == "filter":
                return self._apply_filter(df, question)
            elif analysis_type == "aggregation":
                return self._perform_aggregation(df, question)
            elif analysis_type == "comparison":
                return self._perform_comparison(df, question)
            else:
                return self._general_analysis(df, question)
                
        except Exception as e:
            self.logger.error(f"Error answering question: {str(e)}")
            return {"error": str(e)}
    
    def _classify_question(self, question: str) -> str:
        """Classify the type of question being asked"""
        question_lower = question.lower()
        
        if any(word in question_lower for word in ["sum", "total", "average", "mean", "count", "max", "min"]):
            return "aggregation"
        elif any(word in question_lower for word in ["filter", "where", "show only", "find"]):
            return "filter"
        elif any(word in question_lower for word in ["calculate", "compute", "formula"]):
            return "calculation"
        elif any(word in question_lower for word in ["compare", "versus", "vs", "difference"]):
            return "comparison"
        elif any(word in question_lower for word in ["summary", "overview", "describe"]):
            return "summary"
        else:
            return "general"
    
    def _generate_summary(self, df: pd.DataFrame, question: str) -> Dict[str, Any]:
        """Generate summary statistics"""
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        
        summary = {
            "type": "summary",
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "numeric_columns": len(numeric_cols),
            "text_columns": len(df.columns) - len(numeric_cols)
        }
        
        if len(numeric_cols) > 0:
            summary["statistics"] = df[numeric_cols].describe().to_dict()
        
        return summary
    
    def _perform_calculation(self, df: pd.DataFrame, question: str) -> Dict[str, Any]:
        """Perform calculations on the data"""
        try:
            # Extract column names and operations from question
            # This is a simplified implementation
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            
            if len(numeric_cols) == 0:
                return {"error": "No numeric columns found for calculations"}
            
            # Simple calculation examples
            if "sum" in question.lower():
                result = df[numeric_cols].sum().to_dict()
            elif "average" in question.lower() or "mean" in question.lower():
                result = df[numeric_cols].mean().to_dict()
            elif "max" in question.lower():
                result = df[numeric_cols].max().to_dict()
            elif "min" in question.lower():
                result = df[numeric_cols].min().to_dict()
            else:
                return {"error": "Calculation type not recognized"}
            
            return {
                "type": "calculation",
                "result": result,
                "columns_used": list(numeric_cols)
            }
            
        except Exception as e:
            return {"error": f"Calculation error: {str(e)}"}
    
    def _apply_filter(self, df: pd.DataFrame, question: str) -> Dict[str, Any]:
        """Apply filters to the data"""
        # This is a simplified implementation
        # In a real system, you'd use NLP to parse filter conditions
        return {
            "type": "filter",
            "message": "Filter functionality requires more specific implementation",
            "available_columns": list(df.columns)
        }
    
    def _perform_aggregation(self, df: pd.DataFrame, question: str) -> Dict[str, Any]:
        """Perform data aggregation"""
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        
        if len(numeric_cols) == 0:
            return {"error": "No numeric columns for aggregation"}
        
        # Group by categorical columns if they exist
        categorical_cols = df.select_dtypes(include=['object']).columns
        
        if len(categorical_cols) > 0:
            # Use first categorical column for grouping
            group_col = categorical_cols[0]
            grouped = df.groupby(group_col)[numeric_cols].agg(['sum', 'mean', 'count']).to_dict()
            return {
                "type": "aggregation",
                "grouped_by": group_col,
                "result": grouped
            }
        else:
            # Overall aggregation
            result = df[numeric_cols].agg(['sum', 'mean', 'count', 'min', 'max']).to_dict()
            return {
                "type": "aggregation",
                "result": result
            }
    
    def _perform_comparison(self, df: pd.DataFrame, question: str) -> Dict[str, Any]:
        """Perform data comparisons"""
        # Simplified comparison logic
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        
        if len(numeric_cols) < 2:
            return {"error": "Need at least 2 numeric columns for comparison"}
        
        # Compare first two numeric columns
        col1, col2 = numeric_cols[0], numeric_cols[1]
        
        comparison = {
            "type": "comparison",
            "columns": [col1, col2],
            "correlation": df[col1].corr(df[col2]),
            "difference_mean": (df[col1] - df[col2]).mean(),
            "col1_stats": df[col1].describe().to_dict(),
            "col2_stats": df[col2].describe().to_dict()
        }
        
        return comparison
    
    def _general_analysis(self, df: pd.DataFrame, question: str) -> Dict[str, Any]:
        """Perform general analysis"""
        return {
            "type": "general",
            "message": f"Analyzing {len(df)} rows and {len(df.columns)} columns",
            "sample_data": df.head(3).to_dict('records'),
            "column_info": self.doc.get_column_info(self.doc.sheet_names[0])
        }
    
    def create_new_column(self, sheet_name: str, column_name: str, formula: str) -> Dict[str, Any]:
        """Create a new calculated column"""
        try:
            df = self.doc.get_sheet(sheet_name)
            if df is None:
                return {"error": f"Sheet '{sheet_name}' not found"}
            
            # Parse and execute formula
            # This is a simplified implementation - in practice, you'd need a proper formula parser
            if "sum" in formula.lower():
                # Simple sum example
                numeric_cols = df.select_dtypes(include=[np.number]).columns
                if len(numeric_cols) > 0:
                    df[column_name] = df[numeric_cols].sum(axis=1)
                else:
                    return {"error": "No numeric columns for sum calculation"}
            elif "average" in formula.lower() or "mean" in formula.lower():
                numeric_cols = df.select_dtypes(include=[np.number]).columns
                if len(numeric_cols) > 0:
                    df[column_name] = df[numeric_cols].mean(axis=1)
                else:
                    return {"error": "No numeric columns for average calculation"}
            else:
                return {"error": f"Formula '{formula}' not supported yet"}
            
            # Update the document
            self.doc.sheets[sheet_name] = df
            
            return {
                "success": True,
                "new_column": column_name,
                "formula": formula,
                "sample_values": df[column_name].head(5).tolist()
            }
            
        except Exception as e:
            return {"error": f"Error creating column: {str(e)}"}
    
    def predict_values(self, sheet_name: str, target_column: str, method: str = "linear") -> Dict[str, Any]:
        """Predict future values for a column"""
        try:
            df = self.doc.get_sheet(sheet_name)
            if df is None:
                return {"error": f"Sheet '{sheet_name}' not found"}
            
            if target_column not in df.columns:
                return {"error": f"Column '{target_column}' not found"}
            
            if not pd.api.types.is_numeric_dtype(df[target_column]):
                return {"error": f"Column '{target_column}' is not numeric"}
            
            # Simple linear prediction
            data = df[target_column].dropna()
            if len(data) < 2:
                return {"error": "Insufficient data for prediction"}
            
            # Create time series
            x = np.arange(len(data))
            y = data.values
            
            if method == "linear":
                # Simple linear regression
                coeffs = np.polyfit(x, y, 1)
                next_value = coeffs[0] * len(data) + coeffs[1]
                
                return {
                    "success": True,
                    "method": method,
                    "next_prediction": float(next_value),
                    "trend": "increasing" if coeffs[0] > 0 else "decreasing",
                    "slope": float(coeffs[0])
                }
            else:
                return {"error": f"Prediction method '{method}' not supported"}
                
        except Exception as e:
            return {"error": f"Prediction error: {str(e)}"}
    
    def save_modified_excel(self, output_path: str) -> Dict[str, Any]:
        """Save the modified Excel file"""
        try:
            with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
                for sheet_name, df in self.doc.sheets.items():
                    df.to_excel(writer, sheet_name=sheet_name, index=False)
            
            return {
                "success": True,
                "output_path": output_path,
                "sheets_saved": list(self.doc.sheets.keys())
            }
            
        except Exception as e:
            return {"error": f"Error saving Excel file: {str(e)}"}


class ExcelChatInterface:
    """Chat interface for Excel analysis"""
    
    def __init__(self, excel_doc: ExcelDocument):
        self.doc = excel_doc
        self.analyzer = ExcelAnalyzer(excel_doc)
        self.logger = logging.getLogger(f"{__name__}.ExcelChatInterface")
    
    def process_message(self, message: str) -> Dict[str, Any]:
        """Process a chat message and return response"""
        try:
            # Parse the message for commands
            if message.lower().startswith("analyze"):
                return self._handle_analyze_command(message)
            elif message.lower().startswith("create column"):
                return self._handle_create_column_command(message)
            elif message.lower().startswith("predict"):
                return self._handle_predict_command(message)
            elif message.lower().startswith("show"):
                return self._handle_show_command(message)
            else:
                return self._handle_general_question(message)
                
        except Exception as e:
            self.logger.error(f"Error processing message: {str(e)}")
            return {"error": str(e), "message": "Sorry, I encountered an error processing your request."}
    
    def _handle_analyze_command(self, message: str) -> Dict[str, Any]:
        """Handle analyze commands"""
        # Extract sheet name if specified
        sheet_name = None
        if "sheet:" in message.lower():
            parts = message.split("sheet:")
            if len(parts) > 1:
                sheet_name = parts[1].strip().split()[0]
                message = parts[0].strip()
        
        result = self.analyzer.answer_question(message, sheet_name)
        return {
            "type": "analysis",
            "result": result,
            "python_code": self._generate_python_code(message, result)
        }
    
    def _handle_create_column_command(self, message: str) -> Dict[str, Any]:
        """Handle column creation commands"""
        # Parse: "create column <name> with formula <formula> in sheet <sheet>"
        parts = message.split()
        if len(parts) < 6:
            return {"error": "Invalid create column command. Use: create column <name> with formula <formula> in sheet <sheet>"}
        
        column_name = parts[2]
        formula = " ".join(parts[5:parts.index("in")]) if "in" in parts else " ".join(parts[5:])
        sheet_name = parts[-1] if "in" in parts else self.doc.sheet_names[0]
        
        result = self.analyzer.create_new_column(sheet_name, column_name, formula)
        return {
            "type": "column_creation",
            "result": result,
            "python_code": self._generate_column_creation_code(column_name, formula, sheet_name)
        }
    
    def _handle_predict_command(self, message: str) -> Dict[str, Any]:
        """Handle prediction commands"""
        # Parse: "predict <column> in sheet <sheet>"
        parts = message.split()
        if len(parts) < 2:
            return {"error": "Invalid predict command. Use: predict <column> in sheet <sheet>"}
        
        target_column = parts[1]
        sheet_name = parts[-1] if "in" in parts else self.doc.sheet_names[0]
        
        result = self.analyzer.predict_values(sheet_name, target_column)
        return {
            "type": "prediction",
            "result": result,
            "python_code": self._generate_prediction_code(target_column, sheet_name)
        }
    
    def _handle_show_command(self, message: str) -> Dict[str, Any]:
        """Handle show commands"""
        if "summary" in message.lower():
            summary = self.doc.get_summary()
            return {
                "type": "summary",
                "result": summary,
                "python_code": self._generate_summary_code()
            }
        elif "columns" in message.lower():
            sheet_name = self.doc.sheet_names[0]
            column_info = self.doc.get_column_info(sheet_name)
            return {
                "type": "column_info",
                "result": column_info,
                "python_code": self._generate_column_info_code(sheet_name)
            }
        else:
            return {"error": "Unknown show command"}
    
    def _handle_general_question(self, message: str) -> Dict[str, Any]:
        """Handle general questions"""
        result = self.analyzer.answer_question(message)
        return {
            "type": "general",
            "result": result,
            "python_code": self._generate_python_code(message, result)
        }
    
    def _generate_python_code(self, question: str, result: Dict[str, Any]) -> str:
        """Generate Python code for the analysis"""
        if result.get("error"):
            return f"# Error: {result['error']}"
        
        code = f"""
# Analysis for: {question}
import pandas as pd
import numpy as np

# Load the Excel file
excel_file = pd.ExcelFile('{self.doc.file_path}')
df = pd.read_excel(excel_file, sheet_name='{self.doc.sheet_names[0]}')

# Analysis code based on the question
"""
        
        if result.get("type") == "calculation":
            code += f"""
# Calculate {question}
numeric_cols = df.select_dtypes(include=[np.number]).columns
result = df[numeric_cols].sum()  # or other calculation
print(result)
"""
        elif result.get("type") == "summary":
            code += f"""
# Generate summary
print(f"Data shape: {{df.shape}}")
print(f"Columns: {{list(df.columns)}}")
print(df.describe())
"""
        
        return code
    
    def _generate_column_creation_code(self, column_name: str, formula: str, sheet_name: str) -> str:
        """Generate Python code for column creation"""
        return f"""
# Create new column: {column_name}
import pandas as pd

# Load the Excel file
excel_file = pd.ExcelFile('{self.doc.file_path}')
df = pd.read_excel(excel_file, sheet_name='{sheet_name}')

# Create new column with formula: {formula}
numeric_cols = df.select_dtypes(include=[np.number]).columns
df['{column_name}'] = df[numeric_cols].sum(axis=1)  # Example formula

# Save the modified file
df.to_excel('modified_{sheet_name}.xlsx', index=False)
print(f"Created column '{column_name}' with {len(df)} rows")
"""
    
    def _generate_prediction_code(self, target_column: str, sheet_name: str) -> str:
        """Generate Python code for prediction"""
        return f"""
# Predict values for column: {target_column}
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression

# Load the Excel file
excel_file = pd.ExcelFile('{self.doc.file_path}')
df = pd.read_excel(excel_file, sheet_name='{sheet_name}')

# Prepare data for prediction
data = df['{target_column}'].dropna()
x = np.arange(len(data)).reshape(-1, 1)
y = data.values

# Train linear regression model
model = LinearRegression()
model.fit(x, y)

# Predict next value
next_value = model.predict([[len(data)]])
print(f"Next predicted value: {{next_value[0]:.2f}}")
"""
    
    def _generate_summary_code(self) -> str:
        """Generate Python code for summary"""
        return f"""
# Generate Excel document summary
import pandas as pd

# Load the Excel file
excel_file = pd.ExcelFile('{self.doc.file_path}')

print("Excel Document Summary:")
print(f"Number of sheets: {{len(excel_file.sheet_names)}}")
print(f"Sheet names: {{excel_file.sheet_names}}")

for sheet_name in excel_file.sheet_names:
    df = pd.read_excel(excel_file, sheet_name=sheet_name)
    print(f"\\nSheet: {{sheet_name}}")
    print(f"  Shape: {{df.shape}}")
    print(f"  Columns: {{list(df.columns)}}")
    print(f"  Data types: {{df.dtypes.to_dict()}}")
"""
    
    def _generate_column_info_code(self, sheet_name: str) -> str:
        """Generate Python code for column information"""
        return f"""
# Get detailed column information
import pandas as pd

# Load the Excel file
excel_file = pd.ExcelFile('{self.doc.file_path}')
df = pd.read_excel(excel_file, sheet_name='{sheet_name}')

print("Column Information:")
for col in df.columns:
    print(f"\\nColumn: {{col}}")
    print(f"  Data type: {{df[col].dtype}}")
    print(f"  Null count: {{df[col].isnull().sum()}}")
    print(f"  Unique values: {{df[col].nunique()}}")
    print(f"  Sample values: {{df[col].dropna().head(3).tolist()}}")
"""
