"""
Excel Column Analysis Module

Advanced column identification, type detection, and pattern recognition for Excel data.
Provides intelligent column analysis with suggestions for data processing.
"""

import logging
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Tuple, Union
import re
from datetime import datetime, timedelta
from collections import Counter
import warnings

warnings.filterwarnings('ignore', category=FutureWarning)

logger = logging.getLogger(__name__)


class ColumnAnalyzer:
    """Advanced column analysis and type detection"""
    
    def __init__(self, excel_doc):
        self.doc = excel_doc
        self.logger = logging.getLogger(f"{__name__}.ColumnAnalyzer")
    
    def analyze_columns(self, sheet_name: str) -> Dict[str, Any]:
        """
        Perform comprehensive column analysis
        
        Args:
            sheet_name: Name of the sheet to analyze
            
        Returns:
            Dictionary with detailed column analysis
        """
        try:
            df = self.doc.get_sheet(sheet_name)
            if df is None:
                return {"error": f"Sheet '{sheet_name}' not found"}
            
            analysis = {
                "sheet_name": sheet_name,
                "total_columns": len(df.columns),
                "columns": {}
            }
            
            for col in df.columns:
                col_analysis = self._analyze_single_column(df, col)
                analysis["columns"][col] = col_analysis
            
            # Add overall insights
            analysis["insights"] = self._generate_insights(analysis["columns"])
            
            return analysis
            
        except Exception as e:
            self.logger.error(f"Error analyzing columns: {str(e)}")
            return {"error": f"Column analysis error: {str(e)}"}
    
    def _analyze_single_column(self, df: pd.DataFrame, column: str) -> Dict[str, Any]:
        """Analyze a single column in detail"""
        col_data = df[column].dropna()
        
        if len(col_data) == 0:
            return {
                "type": "empty",
                "data_type": "empty",
                "null_count": len(df[column]),
                "null_percentage": 100.0,
                "unique_count": 0,
                "suggestions": ["Column is completely empty - consider removing or filling with data"]
            }
        
        # Basic statistics
        analysis = {
            "column_name": column,
            "data_type": str(df[column].dtype),
            "null_count": df[column].isnull().sum(),
            "null_percentage": (df[column].isnull().sum() / len(df)) * 100,
            "unique_count": col_data.nunique(),
            "duplicate_count": len(col_data) - col_data.nunique(),
            "sample_values": col_data.head(5).tolist()
        }
        
        # Detect column type
        detected_type = self._detect_column_type(col_data)
        analysis["detected_type"] = detected_type
        
        # Type-specific analysis
        if detected_type == "numeric":
            analysis.update(self._analyze_numeric_column(col_data))
        elif detected_type == "datetime":
            analysis.update(self._analyze_datetime_column(col_data))
        elif detected_type == "categorical":
            analysis.update(self._analyze_categorical_column(col_data))
        elif detected_type == "text":
            analysis.update(self._analyze_text_column(col_data))
        elif detected_type == "boolean":
            analysis.update(self._analyze_boolean_column(col_data))
        elif detected_type == "id":
            analysis.update(self._analyze_id_column(col_data))
        elif detected_type == "email":
            analysis.update(self._analyze_email_column(col_data))
        elif detected_type == "phone":
            analysis.update(self._analyze_phone_column(col_data))
        
        # Generate suggestions
        analysis["suggestions"] = self._generate_column_suggestions(analysis)
        
        return analysis
    
    def _detect_column_type(self, col_data: pd.Series) -> str:
        """Detect the semantic type of a column"""
        # Check for empty column
        if len(col_data) == 0:
            return "empty"
        
        # Check for boolean
        if col_data.dtype == 'bool' or col_data.nunique() <= 2:
            unique_vals = col_data.unique()
            if all(val in [True, False, 1, 0, 'True', 'False', 'true', 'false', '1', '0'] for val in unique_vals):
                return "boolean"
        
        # Check for numeric
        if pd.api.types.is_numeric_dtype(col_data):
            return "numeric"
        
        # Check for datetime
        if pd.api.types.is_datetime64_any_dtype(col_data):
            return "datetime"
        
        # Convert to string for pattern matching
        str_data = col_data.astype(str)
        
        # Check for email pattern
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if all(re.match(email_pattern, val) for val in str_data.head(10)):
            return "email"
        
        # Check for phone pattern
        phone_pattern = r'^[\+]?[1-9][\d]{0,15}$'
        clean_phone = str_data.str.replace(r'[\s\-\(\)]', '', regex=True)
        if all(re.match(phone_pattern, val) for val in clean_phone.head(10)):
            return "phone"
        
        # Check for ID pattern (alphanumeric, consistent format)
        if all(re.match(r'^[A-Za-z0-9]+$', val) for val in str_data.head(10)) and col_data.nunique() == len(col_data):
            return "id"
        
        # Check for categorical (low cardinality)
        if col_data.nunique() <= 20 and col_data.nunique() < len(col_data) * 0.5:
            return "categorical"
        
        # Check for datetime strings
        try:
            pd.to_datetime(str_data.head(10), errors='raise')
            return "datetime"
        except:
            pass
        
        # Check for numeric strings
        try:
            pd.to_numeric(str_data.head(10), errors='raise')
            return "numeric"
        except:
            pass
        
        # Default to text
        return "text"
    
    def _analyze_numeric_column(self, col_data: pd.Series) -> Dict[str, Any]:
        """Analyze numeric column"""
        analysis = {
            "type": "numeric",
            "statistics": {
                "mean": float(col_data.mean()),
                "median": float(col_data.median()),
                "std": float(col_data.std()),
                "min": float(col_data.min()),
                "max": float(col_data.max()),
                "range": float(col_data.max() - col_data.min()),
                "skewness": float(col_data.skew()),
                "kurtosis": float(col_data.kurtosis())
            },
            "distribution": self._analyze_distribution(col_data),
            "outliers": self._detect_outliers(col_data)
        }
        
        # Check for potential issues
        issues = []
        if col_data.std() == 0:
            issues.append("No variation in data (all values are the same)")
        if col_data.isnull().sum() > len(col_data) * 0.1:
            issues.append("High percentage of missing values")
        if abs(col_data.skew()) > 2:
            issues.append("Highly skewed distribution")
        
        analysis["issues"] = issues
        return analysis
    
    def _analyze_datetime_column(self, col_data: pd.Series) -> Dict[str, Any]:
        """Analyze datetime column"""
        # Convert to datetime if not already
        if not pd.api.types.is_datetime64_any_dtype(col_data):
            col_data = pd.to_datetime(col_data, errors='coerce')
        
        analysis = {
            "type": "datetime",
            "date_range": {
                "earliest": col_data.min().isoformat() if not col_data.empty else None,
                "latest": col_data.max().isoformat() if not col_data.empty else None,
                "span_days": (col_data.max() - col_data.min()).days if not col_data.empty else 0
            },
            "time_patterns": self._analyze_time_patterns(col_data)
        }
        
        return analysis
    
    def _analyze_categorical_column(self, col_data: pd.Series) -> Dict[str, Any]:
        """Analyze categorical column"""
        value_counts = col_data.value_counts()
        
        analysis = {
            "type": "categorical",
            "unique_values": col_data.nunique(),
            "most_common": value_counts.head(5).to_dict(),
            "value_distribution": (value_counts / len(col_data) * 100).round(2).to_dict(),
            "entropy": self._calculate_entropy(col_data)
        }
        
        return analysis
    
    def _analyze_text_column(self, col_data: pd.Series) -> Dict[str, Any]:
        """Analyze text column"""
        str_data = col_data.astype(str)
        
        analysis = {
            "type": "text",
            "text_statistics": {
                "avg_length": str_data.str.len().mean(),
                "max_length": str_data.str.len().max(),
                "min_length": str_data.str.len().min(),
                "total_words": str_data.str.split().str.len().sum()
            },
            "common_words": self._find_common_words(str_data),
            "text_patterns": self._analyze_text_patterns(str_data)
        }
        
        return analysis
    
    def _analyze_boolean_column(self, col_data: pd.Series) -> Dict[str, Any]:
        """Analyze boolean column"""
        value_counts = col_data.value_counts()
        
        analysis = {
            "type": "boolean",
            "true_count": value_counts.get(True, 0) + value_counts.get(1, 0) + value_counts.get('True', 0),
            "false_count": value_counts.get(False, 0) + value_counts.get(0, 0) + value_counts.get('False', 0),
            "true_percentage": (value_counts.get(True, 0) + value_counts.get(1, 0) + value_counts.get('True', 0)) / len(col_data) * 100
        }
        
        return analysis
    
    def _analyze_id_column(self, col_data: pd.Series) -> Dict[str, Any]:
        """Analyze ID column"""
        analysis = {
            "type": "id",
            "format_analysis": self._analyze_id_format(col_data),
            "uniqueness": {
                "is_unique": col_data.nunique() == len(col_data),
                "duplicate_count": len(col_data) - col_data.nunique()
            }
        }
        
        return analysis
    
    def _analyze_email_column(self, col_data: pd.Series) -> Dict[str, Any]:
        """Analyze email column"""
        str_data = col_data.astype(str)
        
        analysis = {
            "type": "email",
            "domain_analysis": self._analyze_email_domains(str_data),
            "validity": {
                "valid_emails": str_data.str.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$').sum(),
                "invalid_emails": (~str_data.str.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')).sum()
            }
        }
        
        return analysis
    
    def _analyze_phone_column(self, col_data: pd.Series) -> Dict[str, Any]:
        """Analyze phone column"""
        str_data = col_data.astype(str)
        clean_phone = str_data.str.replace(r'[\s\-\(\)]', '', regex=True)
        
        analysis = {
            "type": "phone",
            "format_analysis": {
                "lengths": clean_phone.str.len().value_counts().to_dict(),
                "common_formats": self._analyze_phone_formats(str_data)
            }
        }
        
        return analysis
    
    def _analyze_distribution(self, col_data: pd.Series) -> Dict[str, Any]:
        """Analyze data distribution"""
        try:
            # Calculate percentiles
            percentiles = [10, 25, 50, 75, 90, 95, 99]
            perc_values = {f"p{p}": float(np.percentile(col_data, p)) for p in percentiles}
            
            # Check for normal distribution
            from scipy import stats
            _, p_value = stats.normaltest(col_data)
            
            return {
                "percentiles": perc_values,
                "is_normal": p_value > 0.05,
                "normality_p_value": float(p_value)
            }
        except:
            return {"error": "Could not analyze distribution"}
    
    def _detect_outliers(self, col_data: pd.Series) -> Dict[str, Any]:
        """Detect outliers using IQR method"""
        Q1 = col_data.quantile(0.25)
        Q3 = col_data.quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        
        outliers = col_data[(col_data < lower_bound) | (col_data > upper_bound)]
        
        return {
            "outlier_count": len(outliers),
            "outlier_percentage": (len(outliers) / len(col_data)) * 100,
            "outlier_values": outliers.tolist()
        }
    
    def _analyze_time_patterns(self, col_data: pd.Series) -> Dict[str, Any]:
        """Analyze time patterns in datetime data"""
        if col_data.empty:
            return {}
        
        # Extract time components
        patterns = {
            "hour_distribution": col_data.dt.hour.value_counts().to_dict(),
            "day_of_week": col_data.dt.dayofweek.value_counts().to_dict(),
            "month_distribution": col_data.dt.month.value_counts().to_dict(),
            "year_range": {
                "start": int(col_data.dt.year.min()),
                "end": int(col_data.dt.year.max())
            }
        }
        
        return patterns
    
    def _calculate_entropy(self, col_data: pd.Series) -> float:
        """Calculate entropy of categorical data"""
        value_counts = col_data.value_counts()
        probabilities = value_counts / len(col_data)
        entropy = -sum(p * np.log2(p) for p in probabilities if p > 0)
        return float(entropy)
    
    def _find_common_words(self, str_data: pd.Series) -> Dict[str, int]:
        """Find most common words in text data"""
        all_words = []
        for text in str_data:
            words = re.findall(r'\b\w+\b', text.lower())
            all_words.extend(words)
        
        word_counts = Counter(all_words)
        return dict(word_counts.most_common(10))
    
    def _analyze_text_patterns(self, str_data: pd.Series) -> Dict[str, Any]:
        """Analyze text patterns"""
        patterns = {
            "contains_numbers": str_data.str.contains(r'\d').sum(),
            "contains_special_chars": str_data.str.contains(r'[!@#$%^&*(),.?":{}|<>]').sum(),
            "all_uppercase": str_data.str.isupper().sum(),
            "all_lowercase": str_data.str.islower().sum(),
            "title_case": str_data.str.istitle().sum()
        }
        
        return patterns
    
    def _analyze_id_format(self, col_data: pd.Series) -> Dict[str, Any]:
        """Analyze ID format patterns"""
        str_data = col_data.astype(str)
        
        return {
            "lengths": str_data.str.len().value_counts().to_dict(),
            "starts_with_letter": str_data.str.match(r'^[A-Za-z]').sum(),
            "starts_with_number": str_data.str.match(r'^\d').sum(),
            "contains_hyphens": str_data.str.contains('-').sum(),
            "contains_underscores": str_data.str.contains('_').sum()
        }
    
    def _analyze_email_domains(self, str_data: pd.Series) -> Dict[str, int]:
        """Analyze email domains"""
        domains = str_data.str.extract(r'@([^.]+\.\w+)')[0].value_counts()
        return domains.head(10).to_dict()
    
    def _analyze_phone_formats(self, str_data: pd.Series) -> Dict[str, int]:
        """Analyze phone number formats"""
        # Remove common separators
        clean_phone = str_data.str.replace(r'[\s\-\(\)]', '', regex=True)
        
        # Analyze patterns
        patterns = {
            "10_digits": clean_phone.str.len().eq(10).sum(),
            "11_digits": clean_phone.str.len().eq(11).sum(),
            "international": clean_phone.str.startswith('+').sum(),
            "with_parentheses": str_data.str.contains(r'\(\d{3}\)').sum(),
            "with_dashes": str_data.str.contains(r'\d{3}-\d{3}-\d{4}').sum()
        }
        
        return patterns
    
    def _generate_column_suggestions(self, analysis: Dict[str, Any]) -> List[str]:
        """Generate suggestions for column improvement"""
        suggestions = []
        
        # Data quality suggestions
        if analysis.get("null_percentage", 0) > 20:
            suggestions.append("High percentage of missing values - consider data imputation or removal")
        
        if analysis.get("duplicate_count", 0) > len(analysis.get("sample_values", [])) * 0.1:
            suggestions.append("Many duplicate values - consider data deduplication")
        
        # Type-specific suggestions
        detected_type = analysis.get("detected_type", "unknown")
        
        if detected_type == "numeric":
            if analysis.get("statistics", {}).get("std", 0) == 0:
                suggestions.append("No variation in numeric data - all values are identical")
            if analysis.get("outliers", {}).get("outlier_percentage", 0) > 5:
                suggestions.append("High percentage of outliers - consider outlier treatment")
        
        elif detected_type == "datetime":
            if analysis.get("date_range", {}).get("span_days", 0) < 1:
                suggestions.append("Very short time span - consider if this is time series data")
        
        elif detected_type == "categorical":
            if analysis.get("unique_values", 0) > 50:
                suggestions.append("High cardinality categorical data - consider grouping or encoding")
            if analysis.get("entropy", 0) < 1:
                suggestions.append("Low entropy - data is highly concentrated in few categories")
        
        elif detected_type == "text":
            if analysis.get("text_statistics", {}).get("avg_length", 0) < 3:
                suggestions.append("Very short text values - consider if this should be categorical")
        
        elif detected_type == "email":
            if analysis.get("validity", {}).get("invalid_emails", 0) > 0:
                suggestions.append("Some invalid email addresses found - consider data cleaning")
        
        elif detected_type == "phone":
            if analysis.get("format_analysis", {}).get("10_digits", 0) == 0:
                suggestions.append("Phone numbers may not be in standard format - consider standardization")
        
        return suggestions
    
    def _generate_insights(self, columns_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Generate overall insights from column analysis"""
        insights = {
            "data_quality": {
                "high_null_columns": [],
                "duplicate_heavy_columns": [],
                "outlier_heavy_columns": []
            },
            "data_types": {
                "numeric_columns": [],
                "categorical_columns": [],
                "datetime_columns": [],
                "text_columns": [],
                "id_columns": []
            },
            "recommendations": []
        }
        
        for col_name, col_analysis in columns_analysis.items():
            # Categorize by data quality
            if col_analysis.get("null_percentage", 0) > 30:
                insights["data_quality"]["high_null_columns"].append(col_name)
            
            if col_analysis.get("duplicate_count", 0) > 100:
                insights["data_quality"]["duplicate_heavy_columns"].append(col_name)
            
            if col_analysis.get("outliers", {}).get("outlier_percentage", 0) > 10:
                insights["data_quality"]["outlier_heavy_columns"].append(col_name)
            
            # Categorize by type
            detected_type = col_analysis.get("detected_type", "unknown")
            if detected_type == "numeric":
                insights["data_types"]["numeric_columns"].append(col_name)
            elif detected_type == "categorical":
                insights["data_types"]["categorical_columns"].append(col_name)
            elif detected_type == "datetime":
                insights["data_types"]["datetime_columns"].append(col_name)
            elif detected_type == "text":
                insights["data_types"]["text_columns"].append(col_name)
            elif detected_type == "id":
                insights["data_types"]["id_columns"].append(col_name)
        
        # Generate recommendations
        if len(insights["data_quality"]["high_null_columns"]) > 0:
            insights["recommendations"].append("Consider data imputation for columns with high null percentages")
        
        if len(insights["data_types"]["numeric_columns"]) > 2:
            insights["recommendations"].append("Multiple numeric columns available for correlation analysis")
        
        if len(insights["data_types"]["datetime_columns"]) > 0:
            insights["recommendations"].append("Time series analysis possible with datetime columns")
        
        return insights
    
    def suggest_data_transformations(self, sheet_name: str) -> Dict[str, Any]:
        """Suggest data transformations based on column analysis"""
        analysis = self.analyze_columns(sheet_name)
        if "error" in analysis:
            return analysis
        
        transformations = {
            "cleaning": [],
            "encoding": [],
            "scaling": [],
            "feature_engineering": []
        }
        
        for col_name, col_analysis in analysis["columns"].items():
            detected_type = col_analysis.get("detected_type", "unknown")
            
            # Cleaning suggestions
            if col_analysis.get("null_percentage", 0) > 0:
                transformations["cleaning"].append(f"Handle missing values in '{col_name}'")
            
            if detected_type == "text" and col_analysis.get("text_patterns", {}).get("contains_special_chars", 0) > 0:
                transformations["cleaning"].append(f"Clean special characters in '{col_name}'")
            
            # Encoding suggestions
            if detected_type == "categorical":
                transformations["encoding"].append(f"Apply one-hot encoding to '{col_name}'")
            
            # Scaling suggestions
            if detected_type == "numeric" and col_analysis.get("statistics", {}).get("std", 0) > 100:
                transformations["scaling"].append(f"Apply standardization to '{col_name}'")
            
            # Feature engineering suggestions
            if detected_type == "datetime":
                transformations["feature_engineering"].append(f"Extract time features from '{col_name}' (hour, day, month)")
            
            if detected_type == "text":
                transformations["feature_engineering"].append(f"Extract text features from '{col_name}' (length, word count)")
        
        return {
            "sheet_name": sheet_name,
            "transformations": transformations,
            "python_code": self._generate_transformation_code(sheet_name, transformations)
        }
    
    def _generate_transformation_code(self, sheet_name: str, transformations: Dict[str, List[str]]) -> str:
        """Generate Python code for data transformations"""
        code = f"""
# Data transformations for sheet '{sheet_name}'
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.impute import SimpleImputer

# Load the Excel file
excel_file = pd.ExcelFile('{self.doc.file_path}')
df = pd.read_excel(excel_file, sheet_name='{sheet_name}')

# Data cleaning
"""
        
        if transformations["cleaning"]:
            code += "# Handle missing values\n"
            code += "df = df.fillna(df.mean())  # For numeric columns\n"
            code += "df = df.fillna(df.mode().iloc[0])  # For categorical columns\n\n"
        
        if transformations["encoding"]:
            code += "# Categorical encoding\n"
            code += "categorical_cols = df.select_dtypes(include=['object']).columns\n"
            code += "df_encoded = pd.get_dummies(df, columns=categorical_cols)\n\n"
        
        if transformations["scaling"]:
            code += "# Feature scaling\n"
            code += "numeric_cols = df.select_dtypes(include=[np.number]).columns\n"
            code += "scaler = StandardScaler()\n"
            code += "df[numeric_cols] = scaler.fit_transform(df[numeric_cols])\n\n"
        
        if transformations["feature_engineering"]:
            code += "# Feature engineering\n"
            code += "# Extract time features from datetime columns\n"
            code += "datetime_cols = df.select_dtypes(include=['datetime64']).columns\n"
            code += "for col in datetime_cols:\n"
            code += "    df[f'{col}_hour'] = df[col].dt.hour\n"
            code += "    df[f'{col}_day'] = df[col].dt.day\n"
            code += "    df[f'{col}_month'] = df[col].dt.month\n\n"
        
        code += "print('Data transformations completed')\n"
        code += "print(f'Final shape: {df.shape}')\n"
        
        return code
