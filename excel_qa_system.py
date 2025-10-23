"""
Excel Question Answering System

A comprehensive system for answering questions about Excel data using natural language.
Provides intelligent analysis and meaningful responses based on actual data.
"""

import logging
import pandas as pd
import numpy as np
from typing import Any, Dict, List, Optional, Tuple
import re
from datetime import datetime
import warnings

warnings.filterwarnings('ignore', category=FutureWarning)

logger = logging.getLogger(__name__)


class ExcelQASystem:
    """
    Advanced question answering system for Excel data analysis
    """
    
    def __init__(self, excel_file_path: str):
        self.excel_file_path = excel_file_path
        self.logger = logging.getLogger(f"{__name__}.ExcelQASystem")
        
        # Load Excel document
        self.excel_file = pd.ExcelFile(excel_file_path)
        self.sheets = {}
        self.main_sheet = None
        
        # Load all sheets
        for sheet_name in self.excel_file.sheet_names:
            df = pd.read_excel(self.excel_file, sheet_name=sheet_name)
            self.sheets[sheet_name] = df
        
        # Find the main sheet (most data)
        self.main_sheet = self._find_main_sheet()
        
        self.logger.info(f"Excel QA System initialized with {len(self.sheets)} sheets, main sheet: {self.main_sheet}")
    
    def _find_main_sheet(self) -> str:
        """Find the sheet with the most meaningful data"""
        best_sheet = None
        best_score = 0
        
        for sheet_name, df in self.sheets.items():
            if len(df) == 0 or len(df.columns) == 0:
                continue
            
            # Score based on data density and meaningful content
            score = len(df) * len(df.columns)
            
            # Bonus for sheets with actual data (not just nulls)
            non_null_ratio = df.notna().sum().sum() / (len(df) * len(df.columns)) if len(df) > 0 and len(df.columns) > 0 else 0
            score = score * (1 + non_null_ratio)
            
            # Bonus for sheets with named columns (not just "Unnamed")
            named_cols = sum(1 for col in df.columns if not col.startswith('Unnamed'))
            if named_cols > 0:
                score = score * (1 + named_cols / len(df.columns))
            
            if score > best_score:
                best_score = score
                best_sheet = sheet_name
        
        return best_sheet or self.excel_file.sheet_names[0]
    
    def answer_question(self, question: str) -> Dict[str, Any]:
        """
        Answer a natural language question about the Excel data
        
        Args:
            question: Natural language question about the data
            
        Returns:
            Dictionary with answer, analysis, and Python code
        """
        try:
            # Analyze the question to determine what type of answer is needed
            question_type = self._classify_question(question)
            
            # Get the main data
            main_df = self.sheets[self.main_sheet]
            
            # Route to appropriate handler
            if question_type == "summary":
                return self._answer_summary_question(question, main_df)
            elif question_type == "count":
                return self._answer_count_question(question, main_df)
            elif question_type == "statistics":
                return self._answer_statistics_question(question, main_df)
            elif question_type == "filter":
                return self._answer_filter_question(question, main_df)
            elif question_type == "comparison":
                return self._answer_comparison_question(question, main_df)
            elif question_type == "trend":
                return self._answer_trend_question(question, main_df)
            elif question_type == "data_quality":
                return self._answer_data_quality_question(question, main_df)
            elif question_type == "specific_value":
                return self._answer_specific_value_question(question, main_df)
            else:
                return self._answer_general_question(question, main_df)
                
        except Exception as e:
            self.logger.error(f"Error answering question: {str(e)}")
            return {
                "answer": f"Sorry, I encountered an error: {str(e)}",
                "analysis": {},
                "python_code": "",
                "error": str(e)
            }
    
    def _classify_question(self, question: str) -> str:
        """Classify the type of question being asked"""
        question_lower = question.lower()
        
        # Summary questions
        if any(word in question_lower for word in ["summary", "overview", "describe", "tell me about"]):
            return "summary"
        
        # Count questions
        elif any(word in question_lower for word in ["how many", "count", "number of", "total"]):
            return "count"
        
        # Statistics questions
        elif any(word in question_lower for word in ["average", "mean", "median", "sum", "total", "statistics"]):
            return "statistics"
        
        # Filter questions
        elif any(word in question_lower for word in ["show", "find", "filter", "where", "which"]):
            return "filter"
        
        # Comparison questions
        elif any(word in question_lower for word in ["compare", "versus", "vs", "difference", "highest", "lowest"]):
            return "comparison"
        
        # Trend questions
        elif any(word in question_lower for word in ["trend", "change", "increase", "decrease", "over time"]):
            return "trend"
        
        # Data quality questions
        elif any(word in question_lower for word in ["missing", "null", "empty", "complete", "quality"]):
            return "data_quality"
        
        # Specific value questions
        elif any(word in question_lower for word in ["what is", "value of", "amount", "price", "cost"]):
            return "specific_value"
        
        else:
            return "general"
    
    def _answer_summary_question(self, question: str, df: pd.DataFrame) -> Dict[str, Any]:
        """Answer summary questions about the data"""
        answer = f"📊 **Data Summary**\n\n"
        answer += f"• **Total Records:** {len(df):,}\n"
        answer += f"• **Total Columns:** {len(df.columns)}\n"
        answer += f"• **Data Types:** {df.dtypes.value_counts().to_dict()}\n"
        answer += f"• **Memory Usage:** {df.memory_usage(deep=True).sum() / 1024 / 1024:.1f} MB\n\n"
        
        # Column breakdown
        answer += "**Column Information:**\n"
        for col in df.columns:
            null_count = df[col].isnull().sum()
            null_pct = (null_count / len(df)) * 100
            unique_count = df[col].nunique()
            answer += f"• **{col}:** {df[col].dtype} ({null_count} nulls, {null_pct:.1f}%, {unique_count} unique)\n"
        
        # Sample data
        answer += f"\n**Sample Data (first 3 rows):**\n"
        answer += df.head(3).to_string()
        
        python_code = f"""
# Data Summary Analysis
import pandas as pd

# Load the Excel file
excel_file = pd.ExcelFile('{self.excel_file_path}')
df = pd.read_excel(excel_file, sheet_name='{self.main_sheet}')

print(f"Data Summary for {self.main_sheet}:")
print(f"Total Records: {{len(df):,}}")
print(f"Total Columns: {{len(df.columns)}}")
print(f"Data Types: {{df.dtypes.value_counts().to_dict()}}")
print(f"Memory Usage: {{df.memory_usage(deep=True).sum() / 1024 / 1024:.1f}} MB")

print("\\nColumn Information:")
for col in df.columns:
    null_count = df[col].isnull().sum()
    null_pct = (null_count / len(df)) * 100
    unique_count = df[col].nunique()
    print(f"  {{col}}: {{df[col].dtype}} ({{null_count}} nulls, {{null_pct:.1f}}%, {{unique_count}} unique)")

print("\\nSample Data:")
print(df.head(3).to_string())
"""
        
        return {
            "answer": answer,
            "analysis": {
                "total_records": len(df),
                "total_columns": len(df.columns),
                "data_types": df.dtypes.value_counts().to_dict(),
                "memory_usage_mb": df.memory_usage(deep=True).sum() / 1024 / 1024
            },
            "python_code": python_code
        }
    
    def _answer_count_question(self, question: str, df: pd.DataFrame) -> Dict[str, Any]:
        """Answer count-related questions"""
        # Extract what to count from the question
        if "rows" in question.lower() or "records" in question.lower():
            count = len(df)
            what = "rows/records"
        elif "columns" in question.lower():
            count = len(df.columns)
            what = "columns"
        else:
            # Try to find a specific column to count
            for col in df.columns:
                if col.lower() in question.lower():
                    count = len(df[col].dropna())
                    what = f"non-null values in '{col}'"
                    break
            else:
                count = len(df)
                what = "total records"
        
        answer = f"📊 **Count Result**\n\n"
        answer += f"• **{what.title()}:** {count:,}\n"
        
        if "columns" not in question.lower():
            answer += f"• **Total columns:** {len(df.columns)}\n"
            answer += f"• **Data completeness:** {((df.notna().sum().sum()) / (len(df) * len(df.columns))) * 100:.1f}%\n"
        
        python_code = f"""
# Count Analysis
import pandas as pd

# Load the Excel file
excel_file = pd.ExcelFile('{self.excel_file_path}')
df = pd.read_excel(excel_file, sheet_name='{self.main_sheet}')

print(f"Count Analysis for {self.main_sheet}:")
print(f"Total records: {{len(df):,}}")
print(f"Total columns: {{len(df.columns)}}")
print(f"Data completeness: {{((df.notna().sum().sum()) / (len(df) * len(df.columns))) * 100:.1f}}%")

# Count non-null values for each column
print("\\nNon-null counts by column:")
for col in df.columns:
    non_null_count = len(df[col].dropna())
    print(f"  {{col}}: {{non_null_count:,}}")
"""
        
        return {
            "answer": answer,
            "analysis": {"count": count, "what": what},
            "python_code": python_code
        }
    
    def _answer_statistics_question(self, question: str, df: pd.DataFrame) -> Dict[str, Any]:
        """Answer statistics questions"""
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        
        if not numeric_cols:
            return {
                "answer": "❌ **No numeric columns found for statistical analysis**",
                "analysis": {"error": "No numeric columns"},
                "python_code": ""
            }
        
        answer = f"📊 **Statistical Analysis**\n\n"
        
        # Calculate statistics
        stats = df[numeric_cols].describe()
        answer += "**Descriptive Statistics:\n**"
        answer += stats.to_string()
        
        # Additional insights
        answer += f"\n**Key Insights:**\n"
        for col in numeric_cols:
            mean_val = df[col].mean()
            std_val = df[col].std()
            min_val = df[col].min()
            max_val = df[col].max()
            answer += f"• **{col}:** Mean={mean_val:.2f}, Std={std_val:.2f}, Range=[{min_val:.2f}, {max_val:.2f}]\n"
        
        python_code = f"""
# Statistical Analysis
import pandas as pd
import numpy as np

# Load the Excel file
excel_file = pd.ExcelFile('{self.excel_file_path}')
df = pd.read_excel(excel_file, sheet_name='{self.main_sheet}')

# Find numeric columns
numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
print(f"Numeric columns: {{numeric_cols}}")

if numeric_cols:
    # Calculate descriptive statistics
    stats = df[numeric_cols].describe()
    print("\\nDescriptive Statistics:")
    print(stats)
    
    # Additional insights
    print("\\nKey Insights:")
    for col in numeric_cols:
        mean_val = df[col].mean()
        std_val = df[col].std()
        min_val = df[col].min()
        max_val = df[col].max()
        print(f"  {{col}}: Mean={{mean_val:.2f}}, Std={{std_val:.2f}}, Range=[{{min_val:.2f}}, {{max_val:.2f}}]")
else:
    print("No numeric columns found for statistical analysis")
"""
        
        return {
            "answer": answer,
            "analysis": {"numeric_columns": numeric_cols, "statistics": stats.to_dict()},
            "python_code": python_code
        }
    
    def _answer_filter_question(self, question: str, df: pd.DataFrame) -> Dict[str, Any]:
        """Answer filter-related questions"""
        # Try to extract filter criteria from the question
        filtered_df = df.copy()
        
        # Simple keyword-based filtering
        if "first" in question.lower() or "top" in question.lower():
            n = 5
            if "10" in question:
                n = 10
            elif "20" in question:
                n = 20
            filtered_df = df.head(n)
            filter_desc = f"first {n} rows"
        else:
            # Show sample data
            filtered_df = df.head(10)
            filter_desc = "sample data (first 10 rows)"
        
        answer = f"🔍 **Filtered Data**\n\n"
        answer += f"• **Filter:** {filter_desc}\n"
        answer += f"• **Results:** {len(filtered_df)} rows\n\n"
        answer += "**Data:**\n"
        answer += filtered_df.to_string()
        
        python_code = f"""
# Filter Analysis
import pandas as pd

# Load the Excel file
excel_file = pd.ExcelFile('{self.excel_file_path}')
df = pd.read_excel(excel_file, sheet_name='{self.main_sheet}')

# Apply filter
filtered_df = df.head(10)  # Show first 10 rows
print(f"Filtered data: {{len(filtered_df)}} rows")
print(filtered_df.to_string())
"""
        
        return {
            "answer": answer,
            "analysis": {"filtered_rows": len(filtered_df), "filter_description": filter_desc},
            "python_code": python_code
        }
    
    def _answer_comparison_question(self, question: str, df: pd.DataFrame) -> Dict[str, Any]:
        """Answer comparison questions"""
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        
        if not numeric_cols:
            return {
                "answer": "❌ **No numeric columns found for comparison**",
                "analysis": {"error": "No numeric columns"},
                "python_code": ""
            }
        
        answer = f"📊 **Comparison Analysis**\n\n"
        
        # Find highest and lowest values
        for col in numeric_cols:
            max_val = df[col].max()
            min_val = df[col].min()
            max_idx = df[col].idxmax()
            min_idx = df[col].idxmin()
            
            answer += f"**{col}:**\n"
            answer += f"• **Highest:** {max_val:.2f} (row {max_idx})\n"
            answer += f"• **Lowest:** {min_val:.2f} (row {min_idx})\n"
            answer += f"• **Range:** {max_val - min_val:.2f}\n\n"
        
        python_code = f"""
# Comparison Analysis
import pandas as pd
import numpy as np

# Load the Excel file
excel_file = pd.ExcelFile('{self.excel_file_path}')
df = pd.read_excel(excel_file, sheet_name='{self.main_sheet}')

# Find numeric columns
numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()

print("Comparison Analysis:")
for col in numeric_cols:
    max_val = df[col].max()
    min_val = df[col].min()
    max_idx = df[col].idxmax()
    min_idx = df[col].idxmin()
    
    print(f"\\n{{col}}:")
    print(f"  Highest: {{max_val:.2f}} (row {{max_idx}})")
    print(f"  Lowest: {{min_val:.2f}} (row {{min_idx}})")
    print(f"  Range: {{max_val - min_val:.2f}}")
"""
        
        return {
            "answer": answer,
            "analysis": {"numeric_columns": numeric_cols},
            "python_code": python_code
        }
    
    def _answer_trend_question(self, question: str, df: pd.DataFrame) -> Dict[str, Any]:
        """Answer trend-related questions"""
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        
        if not numeric_cols:
            return {
                "answer": "❌ **No numeric columns found for trend analysis**",
                "analysis": {"error": "No numeric columns"},
                "python_code": ""
            }
        
        answer = f"📈 **Trend Analysis**\n\n"
        
        for col in numeric_cols:
            data = df[col].dropna()
            if len(data) < 2:
                continue
            
            # Calculate simple trend
            x = np.arange(len(data))
            y = data.values
            slope = np.polyfit(x, y, 1)[0]
            
            trend_direction = "increasing" if slope > 0 else "decreasing" if slope < 0 else "stable"
            
            answer += f"**{col}:**\n"
            answer += f"• **Trend:** {trend_direction} (slope: {slope:.4f})\n"
            answer += f"• **Data points:** {len(data)}\n"
            answer += f"• **First value:** {data.iloc[0]:.2f}\n"
            answer += f"• **Last value:** {data.iloc[-1]:.2f}\n"
            answer += f"• **Total change:** {data.iloc[-1] - data.iloc[0]:.2f}\n\n"
        
        python_code = f"""
# Trend Analysis
import pandas as pd
import numpy as np

# Load the Excel file
excel_file = pd.ExcelFile('{self.excel_file_path}')
df = pd.read_excel(excel_file, sheet_name='{self.main_sheet}')

# Find numeric columns
numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()

print("Trend Analysis:")
for col in numeric_cols:
    data = df[col].dropna()
    if len(data) < 2:
        continue
    
    # Calculate trend
    x = np.arange(len(data))
    y = data.values
    slope = np.polyfit(x, y, 1)[0]
    
    trend_direction = "increasing" if slope > 0 else "decreasing" if slope < 0 else "stable"
    
    print(f"\\n{{col}}:")
    print(f"  Trend: {{trend_direction}} (slope: {{slope:.4f}})")
    print(f"  Data points: {{len(data)}}")
    print(f"  First value: {{data.iloc[0]:.2f}}")
    print(f"  Last value: {{data.iloc[-1]:.2f}}")
    print(f"  Total change: {{data.iloc[-1] - data.iloc[0]:.2f}}")
"""
        
        return {
            "answer": answer,
            "analysis": {"numeric_columns": numeric_cols},
            "python_code": python_code
        }
    
    def _answer_data_quality_question(self, question: str, df: pd.DataFrame) -> Dict[str, Any]:
        """Answer data quality questions"""
        answer = f"🔍 **Data Quality Analysis**\n\n"
        
        # Overall statistics
        total_cells = len(df) * len(df.columns)
        null_cells = df.isnull().sum().sum()
        completeness = ((total_cells - null_cells) / total_cells) * 100
        
        answer += f"• **Overall Completeness:** {completeness:.1f}%\n"
        answer += f"• **Total Missing Values:** {null_cells:,}\n"
        answer += f"• **Total Cells:** {total_cells:,}\n\n"
        
        # Column-wise analysis
        answer += "**Column Quality:**\n"
        for col in df.columns:
            null_count = df[col].isnull().sum()
            null_pct = (null_count / len(df)) * 100
            unique_count = df[col].nunique()
            
            quality_status = "✅ Good" if null_pct < 10 else "⚠️ Moderate" if null_pct < 50 else "❌ Poor"
            
            answer += f"• **{col}:** {quality_status} ({null_count} nulls, {null_pct:.1f}%, {unique_count} unique)\n"
        
        python_code = f"""
# Data Quality Analysis
import pandas as pd

# Load the Excel file
excel_file = pd.ExcelFile('{self.excel_file_path}')
df = pd.read_excel(excel_file, sheet_name='{self.main_sheet}')

# Overall quality
total_cells = len(df) * len(df.columns)
null_cells = df.isnull().sum().sum()
completeness = ((total_cells - null_cells) / total_cells) * 100

print(f"Data Quality Analysis for {self.main_sheet}:")
print(f"Overall Completeness: {{completeness:.1f}}%")
print(f"Total Missing Values: {{null_cells:,}}")
print(f"Total Cells: {{total_cells:,}}")

print("\\nColumn Quality:")
for col in df.columns:
    null_count = df[col].isnull().sum()
    null_pct = (null_count / len(df)) * 100
    unique_count = df[col].nunique()
    
    quality_status = "Good" if null_pct < 10 else "Moderate" if null_pct < 50 else "Poor"
    print(f"  {{col}}: {{quality_status}} ({{null_count}} nulls, {{null_pct:.1f}}%, {{unique_count}} unique)")
"""
        
        return {
            "answer": answer,
            "analysis": {
                "completeness": completeness,
                "total_missing": null_cells,
                "total_cells": total_cells
            },
            "python_code": python_code
        }
    
    def _answer_specific_value_question(self, question: str, df: pd.DataFrame) -> Dict[str, Any]:
        """Answer specific value questions"""
        # Try to find specific values mentioned in the question
        answer = f"🔍 **Specific Value Analysis**\n\n"
        
        # Look for specific terms in the question
        found_values = []
        for col in df.columns:
            if col.lower() in question.lower():
                # Show statistics for this column
                if df[col].dtype in ['int64', 'float64']:
                    stats = df[col].describe()
                    answer += f"**{col} Statistics:**\n"
                    answer += f"• Mean: {stats['mean']:.2f}\n"
                    answer += f"• Median: {stats['50%']:.2f}\n"
                    answer += f"• Min: {stats['min']:.2f}\n"
                    answer += f"• Max: {stats['max']:.2f}\n\n"
                    found_values.append(col)
                else:
                    # For text columns, show value counts
                    value_counts = df[col].value_counts().head(5)
                    answer += f"**{col} Top Values:**\n"
                    for value, count in value_counts.items():
                        answer += f"• {value}: {count}\n"
                    answer += "\n"
                    found_values.append(col)
        
        if not found_values:
            answer += "**Available columns for analysis:**\n"
            for col in df.columns:
                answer += f"• {col} ({df[col].dtype})\n"
        
        python_code = f"""
# Specific Value Analysis
import pandas as pd

# Load the Excel file
excel_file = pd.ExcelFile('{self.excel_file_path}')
df = pd.read_excel(excel_file, sheet_name='{self.main_sheet}')

print(f"Specific Value Analysis for {self.main_sheet}:")
print("\\nAvailable columns:")
for col in df.columns:
    print(f"  {{col}} ({{df[col].dtype}})")

# Show statistics for numeric columns
numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns
if len(numeric_cols) > 0:
    print("\\nNumeric column statistics:")
    stats = df[numeric_cols].describe()
    print(stats)

# Show value counts for text columns
text_cols = df.select_dtypes(include=['object']).columns
for col in text_cols[:3]:  # Show first 3 text columns
    print(f"\\n{{col}} value counts:")
    print(df[col].value_counts().head(5))
"""
        
        return {
            "answer": answer,
            "analysis": {"found_columns": found_values},
            "python_code": python_code
        }
    
    def _answer_general_question(self, question: str, df: pd.DataFrame) -> Dict[str, Any]:
        """Answer general questions"""
        answer = f"📊 **General Data Analysis**\n\n"
        answer += f"• **Dataset:** {self.main_sheet}\n"
        answer += f"• **Records:** {len(df):,}\n"
        answer += f"• **Columns:** {len(df.columns)}\n"
        answer += f"• **Data Types:** {df.dtypes.value_counts().to_dict()}\n\n"
        
        answer += "**Available Columns:**\n"
        for col in df.columns:
            null_count = df[col].isnull().sum()
            answer += f"• {col} ({df[col].dtype}) - {null_count} nulls\n"
        
        answer += f"\n**Sample Data:**\n"
        answer += df.head(3).to_string()
        
        python_code = f"""
# General Data Analysis
import pandas as pd

# Load the Excel file
excel_file = pd.ExcelFile('{self.excel_file_path}')
df = pd.read_excel(excel_file, sheet_name='{self.main_sheet}')

print(f"General Analysis for {self.main_sheet}:")
print(f"Records: {{len(df):,}}")
print(f"Columns: {{len(df.columns)}}")
print(f"Data Types: {{df.dtypes.value_counts().to_dict()}}")

print("\\nColumn Information:")
for col in df.columns:
    null_count = df[col].isnull().sum()
    print(f"  {{col}} ({{df[col].dtype}}) - {{null_count}} nulls")

print("\\nSample Data:")
print(df.head(3).to_string())
"""
        
        return {
            "answer": answer,
            "analysis": {
                "records": len(df),
                "columns": len(df.columns),
                "data_types": df.dtypes.value_counts().to_dict()
            },
            "python_code": python_code
        }
