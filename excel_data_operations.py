"""
Excel Data Operations Module

Advanced data manipulation, calculations, and analysis functions for Excel documents.
Provides comprehensive data processing capabilities with natural language interface.
"""

import logging
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Tuple, Union
from datetime import datetime, timedelta
import re
from scipy import stats
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler
import warnings

warnings.filterwarnings('ignore', category=FutureWarning)

logger = logging.getLogger(__name__)


class ExcelDataOperations:
    """Advanced data operations for Excel analysis"""
    
    def __init__(self, excel_doc):
        self.doc = excel_doc
        self.logger = logging.getLogger(f"{__name__}.ExcelDataOperations")
    
    def perform_calculation(self, sheet_name: str, calculation: str, columns: List[str] = None) -> Dict[str, Any]:
        """
        Perform various calculations on Excel data
        
        Args:
            sheet_name: Name of the sheet to operate on
            calculation: Type of calculation to perform
            columns: Specific columns to use (if None, uses all numeric columns)
            
        Returns:
            Dictionary with calculation results
        """
        try:
            df = self.doc.get_sheet(sheet_name)
            if df is None:
                return {"error": f"Sheet '{sheet_name}' not found"}
            
            # Determine columns to use
            if columns is None:
                numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
            else:
                numeric_cols = [col for col in columns if col in df.columns and pd.api.types.is_numeric_dtype(df[col])]
            
            if len(numeric_cols) == 0:
                return {"error": "No numeric columns found for calculation"}
            
            # Perform calculation based on type
            calculation_lower = calculation.lower()
            
            if "sum" in calculation_lower:
                result = self._calculate_sum(df, numeric_cols)
            elif "average" in calculation_lower or "mean" in calculation_lower:
                result = self._calculate_mean(df, numeric_cols)
            elif "median" in calculation_lower:
                result = self._calculate_median(df, numeric_cols)
            elif "standard deviation" in calculation_lower or "std" in calculation_lower:
                result = self._calculate_std(df, numeric_cols)
            elif "variance" in calculation_lower:
                result = self._calculate_variance(df, numeric_cols)
            elif "correlation" in calculation_lower:
                result = self._calculate_correlation(df, numeric_cols)
            elif "regression" in calculation_lower:
                result = self._calculate_regression(df, numeric_cols)
            elif "percentile" in calculation_lower:
                result = self._calculate_percentiles(df, numeric_cols)
            else:
                return {"error": f"Calculation type '{calculation}' not supported"}
            
            return {
                "success": True,
                "calculation": calculation,
                "columns_used": numeric_cols,
                "result": result,
                "python_code": self._generate_calculation_code(sheet_name, calculation, numeric_cols, result)
            }
            
        except Exception as e:
            self.logger.error(f"Error in calculation: {str(e)}")
            return {"error": f"Calculation error: {str(e)}"}
    
    def _calculate_sum(self, df: pd.DataFrame, columns: List[str]) -> Dict[str, float]:
        """Calculate sum for specified columns"""
        return df[columns].sum().to_dict()
    
    def _calculate_mean(self, df: pd.DataFrame, columns: List[str]) -> Dict[str, float]:
        """Calculate mean for specified columns"""
        return df[columns].mean().to_dict()
    
    def _calculate_median(self, df: pd.DataFrame, columns: List[str]) -> Dict[str, float]:
        """Calculate median for specified columns"""
        return df[columns].median().to_dict()
    
    def _calculate_std(self, df: pd.DataFrame, columns: List[str]) -> Dict[str, float]:
        """Calculate standard deviation for specified columns"""
        return df[columns].std().to_dict()
    
    def _calculate_variance(self, df: pd.DataFrame, columns: List[str]) -> Dict[str, float]:
        """Calculate variance for specified columns"""
        return df[columns].var().to_dict()
    
    def _calculate_correlation(self, df: pd.DataFrame, columns: List[str]) -> Dict[str, Any]:
        """Calculate correlation matrix for specified columns"""
        if len(columns) < 2:
            return {"error": "Need at least 2 columns for correlation"}
        
        corr_matrix = df[columns].corr()
        return {
            "correlation_matrix": corr_matrix.to_dict(),
            "strong_correlations": self._find_strong_correlations(corr_matrix)
        }
    
    def _find_strong_correlations(self, corr_matrix: pd.DataFrame, threshold: float = 0.7) -> List[Dict[str, Any]]:
        """Find strong correlations in the correlation matrix"""
        strong_corrs = []
        for i in range(len(corr_matrix.columns)):
            for j in range(i+1, len(corr_matrix.columns)):
                corr_value = corr_matrix.iloc[i, j]
                if abs(corr_value) >= threshold:
                    strong_corrs.append({
                        "column1": corr_matrix.columns[i],
                        "column2": corr_matrix.columns[j],
                        "correlation": corr_value,
                        "strength": "strong" if abs(corr_value) >= 0.8 else "moderate"
                    })
        return strong_corrs
    
    def _calculate_regression(self, df: pd.DataFrame, columns: List[str]) -> Dict[str, Any]:
        """Perform linear regression analysis"""
        if len(columns) < 2:
            return {"error": "Need at least 2 columns for regression"}
        
        # Use first column as target, others as features
        target_col = columns[0]
        feature_cols = columns[1:]
        
        # Prepare data
        X = df[feature_cols].dropna()
        y = df[target_col].dropna()
        
        # Align data
        common_idx = X.index.intersection(y.index)
        X = X.loc[common_idx]
        y = y.loc[common_idx]
        
        if len(X) < 2:
            return {"error": "Insufficient data for regression"}
        
        # Fit regression
        model = LinearRegression()
        model.fit(X, y)
        
        # Calculate metrics
        y_pred = model.predict(X)
        r2_score = model.score(X, y)
        
        return {
            "target_column": target_col,
            "feature_columns": feature_cols,
            "coefficients": dict(zip(feature_cols, model.coef_)),
            "intercept": model.intercept_,
            "r2_score": r2_score,
            "predictions": y_pred.tolist()
        }
    
    def _calculate_percentiles(self, df: pd.DataFrame, columns: List[str]) -> Dict[str, Any]:
        """Calculate percentiles for specified columns"""
        percentiles = [25, 50, 75, 90, 95, 99]
        result = {}
        
        for col in columns:
            result[col] = {}
            for p in percentiles:
                result[col][f"p{p}"] = np.percentile(df[col].dropna(), p)
        
        return result
    
    def apply_filter(self, sheet_name: str, filter_conditions: Dict[str, Any]) -> Dict[str, Any]:
        """
        Apply filters to Excel data
        
        Args:
            sheet_name: Name of the sheet to filter
            filter_conditions: Dictionary of filter conditions
            
        Returns:
            Dictionary with filtered results
        """
        try:
            df = self.doc.get_sheet(sheet_name)
            if df is None:
                return {"error": f"Sheet '{sheet_name}' not found"}
            
            filtered_df = df.copy()
            
            # Apply filters
            for column, condition in filter_conditions.items():
                if column not in df.columns:
                    continue
                
                if isinstance(condition, dict):
                    # Range filter
                    if "min" in condition:
                        filtered_df = filtered_df[filtered_df[column] >= condition["min"]]
                    if "max" in condition:
                        filtered_df = filtered_df[filtered_df[column] <= condition["max"]]
                    if "equals" in condition:
                        filtered_df = filtered_df[filtered_df[column] == condition["equals"]]
                    if "contains" in condition:
                        filtered_df = filtered_df[filtered_df[column].astype(str).str.contains(condition["contains"], na=False)]
                elif isinstance(condition, list):
                    # Value list filter
                    filtered_df = filtered_df[filtered_df[column].isin(condition)]
                else:
                    # Direct value filter
                    filtered_df = filtered_df[filtered_df[column] == condition]
            
            return {
                "success": True,
                "original_rows": len(df),
                "filtered_rows": len(filtered_df),
                "filter_conditions": filter_conditions,
                "filtered_data": filtered_df.head(10).to_dict('records'),
                "python_code": self._generate_filter_code(sheet_name, filter_conditions)
            }
            
        except Exception as e:
            self.logger.error(f"Error applying filter: {str(e)}")
            return {"error": f"Filter error: {str(e)}"}
    
    def group_and_aggregate(self, sheet_name: str, group_columns: List[str], agg_columns: List[str], agg_functions: List[str]) -> Dict[str, Any]:
        """
        Group data and perform aggregations
        
        Args:
            sheet_name: Name of the sheet to group
            group_columns: Columns to group by
            agg_columns: Columns to aggregate
            agg_functions: Functions to apply (sum, mean, count, etc.)
            
        Returns:
            Dictionary with grouped results
        """
        try:
            df = self.doc.get_sheet(sheet_name)
            if df is None:
                return {"error": f"Sheet '{sheet_name}' not found"}
            
            # Validate columns exist
            missing_group_cols = [col for col in group_columns if col not in df.columns]
            missing_agg_cols = [col for col in agg_columns if col not in df.columns]
            
            if missing_group_cols:
                return {"error": f"Group columns not found: {missing_group_cols}"}
            if missing_agg_cols:
                return {"error": f"Aggregate columns not found: {missing_agg_cols}"}
            
            # Create aggregation dictionary
            agg_dict = {}
            for col in agg_columns:
                agg_dict[col] = agg_functions
            
            # Perform grouping and aggregation
            grouped = df.groupby(group_columns).agg(agg_dict)
            
            return {
                "success": True,
                "group_columns": group_columns,
                "aggregated_columns": agg_columns,
                "aggregation_functions": agg_functions,
                "result": grouped.to_dict('index'),
                "python_code": self._generate_groupby_code(sheet_name, group_columns, agg_columns, agg_functions)
            }
            
        except Exception as e:
            self.logger.error(f"Error in group and aggregate: {str(e)}")
            return {"error": f"Group and aggregate error: {str(e)}"}
    
    def create_pivot_table(self, sheet_name: str, index_columns: List[str], value_columns: List[str], agg_function: str = "sum") -> Dict[str, Any]:
        """
        Create a pivot table
        
        Args:
            sheet_name: Name of the sheet to pivot
            index_columns: Columns to use as index
            value_columns: Columns to aggregate
            agg_function: Aggregation function to use
            
        Returns:
            Dictionary with pivot table results
        """
        try:
            df = self.doc.get_sheet(sheet_name)
            if df is None:
                return {"error": f"Sheet '{sheet_name}' not found"}
            
            # Validate columns
            missing_index_cols = [col for col in index_columns if col not in df.columns]
            missing_value_cols = [col for col in value_columns if col not in df.columns]
            
            if missing_index_cols:
                return {"error": f"Index columns not found: {missing_index_cols}"}
            if missing_value_cols:
                return {"error": f"Value columns not found: {missing_value_cols}"}
            
            # Create pivot table
            pivot = df.pivot_table(
                index=index_columns,
                values=value_columns,
                aggfunc=agg_function,
                fill_value=0
            )
            
            return {
                "success": True,
                "index_columns": index_columns,
                "value_columns": value_columns,
                "aggregation_function": agg_function,
                "pivot_table": pivot.to_dict('index'),
                "python_code": self._generate_pivot_code(sheet_name, index_columns, value_columns, agg_function)
            }
            
        except Exception as e:
            self.logger.error(f"Error creating pivot table: {str(e)}")
            return {"error": f"Pivot table error: {str(e)}"}
    
    def detect_outliers(self, sheet_name: str, columns: List[str] = None, method: str = "iqr") -> Dict[str, Any]:
        """
        Detect outliers in the data
        
        Args:
            sheet_name: Name of the sheet to analyze
            columns: Columns to check for outliers (if None, uses all numeric columns)
            method: Method to use for outlier detection (iqr, zscore, isolation_forest)
            
        Returns:
            Dictionary with outlier detection results
        """
        try:
            df = self.doc.get_sheet(sheet_name)
            if df is None:
                return {"error": f"Sheet '{sheet_name}' not found"}
            
            # Determine columns to analyze
            if columns is None:
                numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
            else:
                numeric_cols = [col for col in columns if col in df.columns and pd.api.types.is_numeric_dtype(df[col])]
            
            if len(numeric_cols) == 0:
                return {"error": "No numeric columns found for outlier detection"}
            
            outliers = {}
            
            for col in numeric_cols:
                data = df[col].dropna()
                
                if method == "iqr":
                    Q1 = data.quantile(0.25)
                    Q3 = data.quantile(0.75)
                    IQR = Q3 - Q1
                    lower_bound = Q1 - 1.5 * IQR
                    upper_bound = Q3 + 1.5 * IQR
                    outlier_mask = (data < lower_bound) | (data > upper_bound)
                
                elif method == "zscore":
                    z_scores = np.abs(stats.zscore(data))
                    outlier_mask = z_scores > 3
                
                else:
                    return {"error": f"Outlier detection method '{method}' not supported"}
                
                outlier_indices = data[outlier_mask].index.tolist()
                outliers[col] = {
                    "outlier_count": len(outlier_indices),
                    "outlier_percentage": (len(outlier_indices) / len(data)) * 100,
                    "outlier_indices": outlier_indices,
                    "outlier_values": data[outlier_mask].tolist()
                }
            
            return {
                "success": True,
                "method": method,
                "columns_analyzed": numeric_cols,
                "outliers": outliers,
                "python_code": self._generate_outlier_code(sheet_name, numeric_cols, method)
            }
            
        except Exception as e:
            self.logger.error(f"Error detecting outliers: {str(e)}")
            return {"error": f"Outlier detection error: {str(e)}"}
    
    def _generate_calculation_code(self, sheet_name: str, calculation: str, columns: List[str], result: Dict[str, Any]) -> str:
        """Generate Python code for calculations"""
        code = f"""
# {calculation.title()} calculation for sheet '{sheet_name}'
import pandas as pd
import numpy as np

# Load the Excel file
excel_file = pd.ExcelFile('{self.doc.file_path}')
df = pd.read_excel(excel_file, sheet_name='{sheet_name}')

# Select numeric columns
numeric_cols = {columns}

# Perform {calculation} calculation
"""
        
        if "sum" in calculation.lower():
            code += f"result = df[numeric_cols].sum()\n"
        elif "mean" in calculation.lower():
            code += f"result = df[numeric_cols].mean()\n"
        elif "correlation" in calculation.lower():
            code += f"result = df[numeric_cols].corr()\n"
        elif "regression" in calculation.lower():
            code += f"""
from sklearn.linear_model import LinearRegression

# Prepare data for regression
X = df[{columns[1:]}]  # Features
y = df['{columns[0]}']  # Target

# Fit regression model
model = LinearRegression()
model.fit(X, y)

# Get results
coefficients = model.coef_
intercept = model.intercept_
r2_score = model.score(X, y)
"""
        
        code += f"""
print("Calculation Results:")
for col, value in result.items():
    print(f"{{col}}: {{value:.4f}}")
"""
        
        return code
    
    def _generate_filter_code(self, sheet_name: str, filter_conditions: Dict[str, Any]) -> str:
        """Generate Python code for filtering"""
        code = f"""
# Filter data in sheet '{sheet_name}'
import pandas as pd

# Load the Excel file
excel_file = pd.ExcelFile('{self.doc.file_path}')
df = pd.read_excel(excel_file, sheet_name='{sheet_name}')

# Apply filters
filtered_df = df.copy()
"""
        
        for column, condition in filter_conditions.items():
            if isinstance(condition, dict):
                if "min" in condition:
                    code += f"filtered_df = filtered_df[filtered_df['{column}'] >= {condition['min']}]\n"
                if "max" in condition:
                    code += f"filtered_df = filtered_df[filtered_df['{column}'] <= {condition['max']}]\n"
            elif isinstance(condition, list):
                code += f"filtered_df = filtered_df[filtered_df['{column}'].isin({condition})]\n"
            else:
                code += f"filtered_df = filtered_df[filtered_df['{column}'] == {repr(condition)}]\n"
        
        code += f"""
print(f"Original rows: {{len(df)}}")
print(f"Filtered rows: {{len(filtered_df)}}")
print("Filtered data:")
print(filtered_df.head())
"""
        
        return code
    
    def _generate_groupby_code(self, sheet_name: str, group_columns: List[str], agg_columns: List[str], agg_functions: List[str]) -> str:
        """Generate Python code for groupby operations"""
        return f"""
# Group and aggregate data in sheet '{sheet_name}'
import pandas as pd

# Load the Excel file
excel_file = pd.ExcelFile('{self.doc.file_path}')
df = pd.read_excel(excel_file, sheet_name='{sheet_name}')

# Group by columns and aggregate
grouped = df.groupby({group_columns}).agg({{
    col: {agg_functions} for col in {agg_columns}
}})

print("Grouped and aggregated data:")
print(grouped)
"""
    
    def _generate_pivot_code(self, sheet_name: str, index_columns: List[str], value_columns: List[str], agg_function: str) -> str:
        """Generate Python code for pivot tables"""
        return f"""
# Create pivot table for sheet '{sheet_name}'
import pandas as pd

# Load the Excel file
excel_file = pd.ExcelFile('{self.doc.file_path}')
df = pd.read_excel(excel_file, sheet_name='{sheet_name}')

# Create pivot table
pivot = df.pivot_table(
    index={index_columns},
    values={value_columns},
    aggfunc='{agg_function}',
    fill_value=0
)

print("Pivot table:")
print(pivot)
"""
    
    def _generate_outlier_code(self, sheet_name: str, columns: List[str], method: str) -> str:
        """Generate Python code for outlier detection"""
        return f"""
# Detect outliers in sheet '{sheet_name}'
import pandas as pd
import numpy as np
from scipy import stats

# Load the Excel file
excel_file = pd.ExcelFile('{self.doc.file_path}')
df = pd.read_excel(excel_file, sheet_name='{sheet_name}')

# Analyze each column for outliers
for col in {columns}:
    data = df[col].dropna()
    
    if '{method}' == 'iqr':
        Q1 = data.quantile(0.25)
        Q3 = data.quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        outliers = data[(data < lower_bound) | (data > upper_bound)]
    
    elif '{method}' == 'zscore':
        z_scores = np.abs(stats.zscore(data))
        outliers = data[z_scores > 3]
    
    print(f"Column {{col}}: {{len(outliers)}} outliers found")
    if len(outliers) > 0:
        print(f"Outlier values: {{outliers.tolist()}}")
"""
