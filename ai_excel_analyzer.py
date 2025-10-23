"""
AI-Powered Excel Analyzer

Uses OpenAI API to intelligently analyze Excel data, suggest improvements,
and automatically add/modify columns based on AI insights.
"""

import pandas as pd
import numpy as np
import openai
import json
import logging
from typing import Any, Dict, List, Optional, Tuple
import os
from datetime import datetime
import warnings

warnings.filterwarnings('ignore', category=FutureWarning)

logger = logging.getLogger(__name__)


class AIExcelAnalyzer:
    """
    AI-powered Excel analyzer that uses OpenAI to understand data and suggest improvements
    """
    
    def __init__(self, excel_file_path: str, openai_api_key: str = None):
        self.excel_file_path = excel_file_path
        self.logger = logging.getLogger(f"{__name__}.AIExcelAnalyzer")
        
        # Initialize OpenAI
        if openai_api_key:
            openai.api_key = openai_api_key
        elif os.getenv('OPENAI_API_KEY'):
            openai.api_key = os.getenv('OPENAI_API_KEY')
        else:
            raise ValueError("OpenAI API key required. Set OPENAI_API_KEY environment variable or pass openai_api_key parameter")
        
        # Load Excel data
        self.excel_file = pd.ExcelFile(excel_file_path)
        self.sheets = {}
        self.main_sheet = None
        
        # Load all sheets
        for sheet_name in self.excel_file.sheet_names:
            df = pd.read_excel(self.excel_file, sheet_name=sheet_name)
            self.sheets[sheet_name] = df
        
        # Find the main sheet
        self.main_sheet = self._find_main_sheet()
        
        self.logger.info(f"AI Excel Analyzer initialized with {len(self.sheets)} sheets, main sheet: {self.main_sheet}")
    
    def _find_main_sheet(self) -> str:
        """Find the sheet with the most meaningful data"""
        best_sheet = None
        best_score = 0
        
        for sheet_name, df in self.sheets.items():
            if len(df) == 0 or len(df.columns) == 0:
                continue
            
            # Score based on data density and meaningful content
            score = len(df) * len(df.columns)
            
            # Bonus for sheets with actual data
            non_null_ratio = df.notna().sum().sum() / (len(df) * len(df.columns)) if len(df) > 0 and len(df.columns) > 0 else 0
            score = score * (1 + non_null_ratio)
            
            # Bonus for sheets with named columns
            named_cols = sum(1 for col in df.columns if not col.startswith('Unnamed'))
            if named_cols > 0:
                score = score * (1 + named_cols / len(df.columns))
            
            if score > best_score:
                best_score = score
                best_sheet = sheet_name
        
        return best_sheet or self.excel_file.sheet_names[0]
    
    def analyze_with_ai(self, question: str = None) -> Dict[str, Any]:
        """
        Use AI to analyze the Excel data and provide intelligent insights
        """
        try:
            # Get the main data
            main_df = self.sheets[self.main_sheet]
            
            # Prepare data summary for AI
            data_summary = self._prepare_data_summary(main_df)
            
            # Create AI prompt
            if question:
                prompt = self._create_analysis_prompt(data_summary, question)
            else:
                prompt = self._create_general_analysis_prompt(data_summary)
            
            # Call OpenAI API
            response = self._call_openai_api(prompt)
            
            # Parse AI response
            ai_insights = self._parse_ai_response(response)
            
            # Generate Python code for the analysis
            python_code = self._generate_analysis_code(ai_insights, main_df)
            
            return {
                "ai_insights": ai_insights,
                "python_code": python_code,
                "data_summary": data_summary,
                "recommendations": ai_insights.get("recommendations", []),
                "suggested_columns": ai_insights.get("suggested_columns", [])
            }
            
        except Exception as e:
            self.logger.error(f"Error in AI analysis: {str(e)}")
            return {
                "error": str(e),
                "ai_insights": {},
                "python_code": ""
            }
    
    def _prepare_data_summary(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Prepare a comprehensive data summary for AI analysis"""
        return {
            "shape": df.shape,
            "columns": list(df.columns),
            "dtypes": df.dtypes.to_dict(),
            "null_counts": df.isnull().sum().to_dict(),
            "null_percentages": (df.isnull().sum() / len(df) * 100).to_dict(),
            "unique_counts": df.nunique().to_dict(),
            "sample_data": df.head(5).to_dict(),
            "statistical_summary": df.describe().to_dict() if len(df.select_dtypes(include=[np.number]).columns) > 0 else {},
            "memory_usage": df.memory_usage(deep=True).sum() / 1024 / 1024
        }
    
    def _create_analysis_prompt(self, data_summary: Dict[str, Any], question: str) -> str:
        """Create a prompt for AI analysis based on a specific question"""
        prompt = f"""
You are an expert data analyst with access to Excel data. Please analyze the following data and answer the user's question.

DATA SUMMARY:
- Shape: {data_summary['shape']}
- Columns: {data_summary['columns']}
- Data Types: {data_summary['dtypes']}
- Missing Values: {data_summary['null_counts']}
- Missing Percentages: {data_summary['null_percentages']}
- Unique Values: {data_summary['unique_counts']}
- Sample Data: {data_summary['sample_data']}
- Statistical Summary: {data_summary['statistical_summary']}
- Memory Usage: {data_summary['memory_usage']:.2f} MB

USER QUESTION: {question}

Please provide:
1. A detailed analysis answering the question
2. Key insights about the data
3. Recommendations for data improvement
4. Suggested new columns that could be useful
5. Data quality issues and how to fix them

Format your response as JSON with the following structure:
{{
    "analysis": "Your detailed analysis here",
    "insights": ["insight1", "insight2", "insight3"],
    "recommendations": ["recommendation1", "recommendation2"],
    "suggested_columns": [
        {{"name": "column_name", "description": "what this column would contain", "formula": "how to calculate it"}},
        {{"name": "column_name2", "description": "what this column would contain", "formula": "how to calculate it"}}
    ],
    "data_quality_issues": ["issue1", "issue2"],
    "improvements": ["improvement1", "improvement2"]
}}
"""
        return prompt
    
    def _create_general_analysis_prompt(self, data_summary: Dict[str, Any]) -> str:
        """Create a general analysis prompt"""
        prompt = f"""
You are an expert data analyst. Please analyze the following Excel data and provide comprehensive insights.

DATA SUMMARY:
- Shape: {data_summary['shape']}
- Columns: {data_summary['columns']}
- Data Types: {data_summary['dtypes']}
- Missing Values: {data_summary['null_counts']}
- Missing Percentages: {data_summary['null_percentages']}
- Unique Values: {data_summary['unique_counts']}
- Sample Data: {data_summary['sample_data']}
- Statistical Summary: {data_summary['statistical_summary']}
- Memory Usage: {data_summary['memory_usage']:.2f} MB

Please provide:
1. A comprehensive analysis of the data
2. Key insights and patterns
3. Data quality assessment
4. Recommendations for improvement
5. Suggested new columns that would add value
6. Business insights and recommendations

Format your response as JSON with the following structure:
{{
    "analysis": "Your comprehensive analysis here",
    "insights": ["insight1", "insight2", "insight3"],
    "recommendations": ["recommendation1", "recommendation2"],
    "suggested_columns": [
        {{"name": "column_name", "description": "what this column would contain", "formula": "how to calculate it"}},
        {{"name": "column_name2", "description": "what this column would contain", "formula": "how to calculate it"}}
    ],
    "data_quality_issues": ["issue1", "issue2"],
    "improvements": ["improvement1", "improvement2"],
    "business_insights": ["insight1", "insight2"]
}}
"""
        return prompt
    
    def _call_openai_api(self, prompt: str) -> str:
        """Call OpenAI API with the prompt"""
        try:
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an expert data analyst specializing in Excel data analysis and business intelligence."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=2000,
                temperature=0.3
            )
            return response.choices[0].message.content
        except Exception as e:
            self.logger.error(f"OpenAI API error: {str(e)}")
            raise
    
    def _parse_ai_response(self, response: str) -> Dict[str, Any]:
        """Parse the AI response and extract structured data"""
        try:
            # Try to extract JSON from the response
            start_idx = response.find('{')
            end_idx = response.rfind('}') + 1
            
            if start_idx != -1 and end_idx != -1:
                json_str = response[start_idx:end_idx]
                return json.loads(json_str)
            else:
                # Fallback: create a structured response from the text
                return {
                    "analysis": response,
                    "insights": ["AI analysis completed"],
                    "recommendations": ["Review the analysis above"],
                    "suggested_columns": [],
                    "data_quality_issues": [],
                    "improvements": []
                }
        except json.JSONDecodeError:
            # If JSON parsing fails, return the raw response
            return {
                "analysis": response,
                "insights": ["AI analysis completed"],
                "recommendations": ["Review the analysis above"],
                "suggested_columns": [],
                "data_quality_issues": [],
                "improvements": []
            }
    
    def _generate_analysis_code(self, ai_insights: Dict[str, Any], df: pd.DataFrame) -> str:
        """Generate Python code based on AI insights"""
        code_parts = []
        
        # Basic data loading
        code_parts.append(f"""
# AI-Powered Excel Analysis
import pandas as pd
import numpy as np
from datetime import datetime

# Load the Excel file
excel_file = pd.ExcelFile('{self.excel_file_path}')
df = pd.read_excel(excel_file, sheet_name='{self.main_sheet}')

print(f"AI Analysis for {self.main_sheet}")
print(f"Shape: {{df.shape}}")
print(f"Columns: {{list(df.columns)}}")
""")
        
        # Data quality analysis
        code_parts.append("""
# Data Quality Analysis
print("\\n=== DATA QUALITY ANALYSIS ===")
for col in df.columns:
    null_count = df[col].isnull().sum()
    null_pct = (null_count / len(df)) * 100
    unique_count = df[col].nunique()
    print(f"{col}: {null_count} nulls ({null_pct:.1f}%), {unique_count} unique")
""")
        
        # Statistical analysis
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        if numeric_cols:
            code_parts.append(f"""
# Statistical Analysis
print("\\n=== STATISTICAL ANALYSIS ===")
numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
if numeric_cols:
    stats = df[numeric_cols].describe()
    print(stats)
""")
        
        # Suggested columns
        suggested_columns = ai_insights.get("suggested_columns", [])
        if suggested_columns:
            code_parts.append("""
# Suggested New Columns
print("\\n=== SUGGESTED NEW COLUMNS ===")
""")
            for col in suggested_columns:
                if isinstance(col, dict) and "name" in col and "formula" in col:
                    code_parts.append(f"""
# {col.get('description', 'New column')}
# df['{col['name']}'] = {col['formula']}
""")
        
        # Data improvements
        code_parts.append("""
# Data Improvements
print("\\n=== DATA IMPROVEMENTS ===")
print("1. Handle missing values")
print("2. Standardize data formats")
print("3. Create derived columns")
print("4. Validate data quality")
""")
        
        return "".join(code_parts)
    
    def suggest_columns(self) -> List[Dict[str, str]]:
        """Get AI suggestions for new columns"""
        try:
            analysis = self.analyze_with_ai("What new columns would be useful for this data?")
            return analysis.get("suggested_columns", [])
        except Exception as e:
            self.logger.error(f"Error getting column suggestions: {str(e)}")
            return []
    
    def improve_data_quality(self) -> Dict[str, Any]:
        """Get AI suggestions for improving data quality"""
        try:
            analysis = self.analyze_with_ai("What data quality issues exist and how can they be fixed?")
            return {
                "issues": analysis.get("data_quality_issues", []),
                "improvements": analysis.get("improvements", []),
                "recommendations": analysis.get("recommendations", [])
            }
        except Exception as e:
            self.logger.error(f"Error analyzing data quality: {str(e)}")
            return {"error": str(e)}
    
    def get_business_insights(self) -> Dict[str, Any]:
        """Get AI-generated business insights"""
        try:
            analysis = self.analyze_with_ai("What business insights can you provide about this data?")
            return {
                "insights": analysis.get("insights", []),
                "business_insights": analysis.get("business_insights", []),
                "recommendations": analysis.get("recommendations", [])
            }
        except Exception as e:
            self.logger.error(f"Error getting business insights: {str(e)}")
            return {"error": str(e)}
    
    def create_enhanced_excel(self, output_path: str = None) -> str:
        """Create an enhanced Excel file with AI-suggested improvements"""
        try:
            if not output_path:
                output_path = f"enhanced_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            
            # Get AI analysis
            analysis = self.analyze_with_ai()
            
            # Start with the original data
            enhanced_df = self.sheets[self.main_sheet].copy()
            
            # Add AI-suggested columns
            suggested_columns = analysis.get("suggested_columns", [])
            for col in suggested_columns:
                if isinstance(col, dict) and "name" in col:
                    try:
                        # Try to create the suggested column
                        if "formula" in col:
                            # This is a simplified version - in practice, you'd need more sophisticated formula parsing
                            if "sum" in col["formula"].lower():
                                # Sum of numeric columns
                                numeric_cols = enhanced_df.select_dtypes(include=[np.number]).columns
                                if len(numeric_cols) > 0:
                                    enhanced_df[col["name"]] = enhanced_df[numeric_cols].sum(axis=1)
                            elif "count" in col["formula"].lower():
                                # Count of non-null values
                                enhanced_df[col["name"]] = enhanced_df.notna().sum(axis=1)
                            else:
                                # Default: create a placeholder column
                                enhanced_df[col["name"]] = f"AI Suggested: {col.get('description', 'New column')}"
                        else:
                            # Create a placeholder column
                            enhanced_df[col["name"]] = f"AI Suggested: {col.get('description', 'New column')}"
                    except Exception as e:
                        self.logger.warning(f"Could not create column {col['name']}: {str(e)}")
                        # Create a placeholder column
                        enhanced_df[col["name"]] = f"AI Suggested: {col.get('description', 'New column')}"
            
            # Save the enhanced Excel file
            with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
                enhanced_df.to_excel(writer, sheet_name='Enhanced_Data', index=False)
                
                # Add a summary sheet
                summary_data = {
                    'AI Analysis': ['Analysis Date', 'Original Rows', 'Original Columns', 'Enhanced Columns', 'AI Suggestions'],
                    'Value': [datetime.now().strftime('%Y-%m-%d %H:%M:%S'), 
                             len(self.sheets[self.main_sheet]), 
                             len(self.sheets[self.main_sheet].columns),
                             len(enhanced_df.columns),
                             len(suggested_columns)]
                }
                summary_df = pd.DataFrame(summary_data)
                summary_df.to_excel(writer, sheet_name='AI_Summary', index=False)
            
            self.logger.info(f"Enhanced Excel file created: {output_path}")
            return output_path
            
        except Exception as e:
            self.logger.error(f"Error creating enhanced Excel file: {str(e)}")
            raise


def create_ai_excel_analyzer(excel_file_path: str, openai_api_key: str = None) -> AIExcelAnalyzer:
    """
    Create an AI-powered Excel analyzer
    """
    return AIExcelAnalyzer(excel_file_path, openai_api_key)
