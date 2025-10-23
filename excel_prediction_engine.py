"""
Excel Prediction Engine

Advanced prediction and estimation capabilities for Excel data analysis.
Supports time series forecasting, regression predictions, and trend analysis.
"""

import logging
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Tuple, Union
from datetime import datetime, timedelta
import warnings
from sklearn.linear_model import LinearRegression, Ridge, Lasso
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score
from scipy import stats
import re

warnings.filterwarnings('ignore', category=FutureWarning)

logger = logging.getLogger(__name__)


class ExcelPredictionEngine:
    """Advanced prediction and estimation engine for Excel data"""
    
    def __init__(self, excel_doc):
        self.doc = excel_doc
        self.logger = logging.getLogger(f"{__name__}.ExcelPredictionEngine")
        self.models = {}
        self.scalers = {}
    
    def predict_time_series(self, sheet_name: str, target_column: str, 
                          method: str = "linear", periods: int = 5) -> Dict[str, Any]:
        """
        Predict future values for time series data
        
        Args:
            sheet_name: Name of the sheet containing the data
            target_column: Column to predict
            method: Prediction method (linear, exponential, seasonal)
            periods: Number of future periods to predict
            
        Returns:
            Dictionary with prediction results
        """
        try:
            df = self.doc.get_sheet(sheet_name)
            if df is None:
                return {"error": f"Sheet '{sheet_name}' not found"}
            
            if target_column not in df.columns:
                return {"error": f"Column '{target_column}' not found"}
            
            # Prepare time series data
            data = df[target_column].dropna()
            if len(data) < 3:
                return {"error": "Insufficient data for time series prediction"}
            
            # Create time index
            time_index = np.arange(len(data))
            
            if method == "linear":
                result = self._linear_time_series_prediction(data, time_index, periods)
            elif method == "exponential":
                result = self._exponential_time_series_prediction(data, time_index, periods)
            elif method == "seasonal":
                result = self._seasonal_time_series_prediction(data, time_index, periods)
            elif method == "polynomial":
                result = self._polynomial_time_series_prediction(data, time_index, periods)
            else:
                return {"error": f"Time series method '{method}' not supported"}
            
            # Add metadata
            result.update({
                "method": method,
                "target_column": target_column,
                "periods_predicted": periods,
                "data_points_used": len(data),
                "python_code": self._generate_time_series_code(sheet_name, target_column, method, periods)
            })
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error in time series prediction: {str(e)}")
            return {"error": f"Time series prediction error: {str(e)}"}
    
    def _linear_time_series_prediction(self, data: pd.Series, time_index: np.ndarray, periods: int) -> Dict[str, Any]:
        """Linear time series prediction"""
        # Fit linear regression
        model = LinearRegression()
        X = time_index.reshape(-1, 1)
        y = data.values
        
        model.fit(X, y)
        
        # Predict future values
        future_time = np.arange(len(data), len(data) + periods)
        future_predictions = model.predict(future_time.reshape(-1, 1))
        
        # Calculate trend
        trend = "increasing" if model.coef_[0] > 0 else "decreasing"
        
        return {
            "success": True,
            "predictions": future_predictions.tolist(),
            "trend": trend,
            "slope": float(model.coef_[0]),
            "intercept": float(model.intercept_),
            "r2_score": float(model.score(X, y)),
            "confidence_interval": self._calculate_confidence_interval(data, future_predictions)
        }
    
    def _exponential_time_series_prediction(self, data: pd.Series, time_index: np.ndarray, periods: int) -> Dict[str, Any]:
        """Exponential time series prediction"""
        # Log transform for exponential fitting
        log_data = np.log(data + 1)  # Add 1 to handle zeros
        
        # Fit linear regression on log data
        model = LinearRegression()
        X = time_index.reshape(-1, 1)
        y = log_data.values
        
        model.fit(X, y)
        
        # Predict future values
        future_time = np.arange(len(data), len(data) + periods)
        log_predictions = model.predict(future_time.reshape(-1, 1))
        future_predictions = np.exp(log_predictions) - 1
        
        return {
            "success": True,
            "predictions": future_predictions.tolist(),
            "trend": "exponential",
            "growth_rate": float(model.coef_[0]),
            "r2_score": float(model.score(X, y))
        }
    
    def _seasonal_time_series_prediction(self, data: pd.Series, time_index: np.ndarray, periods: int) -> Dict[str, Any]:
        """Seasonal time series prediction"""
        # Simple seasonal decomposition
        if len(data) < 12:  # Need at least 12 points for seasonal analysis
            return {"error": "Insufficient data for seasonal analysis (need at least 12 points)"}
        
        # Calculate seasonal component (assuming 12-month seasonality)
        seasonal_period = 12
        seasonal_avg = data.groupby(data.index % seasonal_period).mean()
        
        # Predict using seasonal pattern
        future_predictions = []
        for i in range(periods):
            seasonal_idx = (len(data) + i) % seasonal_period
            future_predictions.append(seasonal_avg.iloc[seasonal_idx])
        
        return {
            "success": True,
            "predictions": future_predictions,
            "trend": "seasonal",
            "seasonal_period": seasonal_period,
            "seasonal_pattern": seasonal_avg.tolist()
        }
    
    def _polynomial_time_series_prediction(self, data: pd.Series, time_index: np.ndarray, periods: int) -> Dict[str, Any]:
        """Polynomial time series prediction"""
        # Fit polynomial regression (degree 2)
        coeffs = np.polyfit(time_index, data.values, 2)
        poly_func = np.poly1d(coeffs)
        
        # Predict future values
        future_time = np.arange(len(data), len(data) + periods)
        future_predictions = poly_func(future_time)
        
        return {
            "success": True,
            "predictions": future_predictions.tolist(),
            "trend": "polynomial",
            "coefficients": coeffs.tolist(),
            "r2_score": float(np.corrcoef(data.values, poly_func(time_index))[0, 1]**2)
        }
    
    def predict_regression(self, sheet_name: str, target_column: str, 
                          feature_columns: List[str] = None, 
                          method: str = "linear") -> Dict[str, Any]:
        """
        Predict values using regression analysis
        
        Args:
            sheet_name: Name of the sheet containing the data
            target_column: Column to predict
            feature_columns: Columns to use as features (if None, uses all numeric columns)
            method: Regression method (linear, ridge, lasso, random_forest)
            
        Returns:
            Dictionary with regression results
        """
        try:
            df = self.doc.get_sheet(sheet_name)
            if df is None:
                return {"error": f"Sheet '{sheet_name}' not found"}
            
            if target_column not in df.columns:
                return {"error": f"Target column '{target_column}' not found"}
            
            # Determine feature columns
            if feature_columns is None:
                numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
                feature_columns = [col for col in numeric_cols if col != target_column]
            
            # Validate feature columns
            missing_features = [col for col in feature_columns if col not in df.columns]
            if missing_features:
                return {"error": f"Feature columns not found: {missing_features}"}
            
            # Prepare data
            X = df[feature_columns].dropna()
            y = df[target_column].dropna()
            
            # Align data
            common_idx = X.index.intersection(y.index)
            X = X.loc[common_idx]
            y = y.loc[common_idx]
            
            if len(X) < 5:
                return {"error": "Insufficient data for regression analysis"}
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
            
            # Scale features
            scaler = StandardScaler()
            X_train_scaled = scaler.fit_transform(X_train)
            X_test_scaled = scaler.transform(X_test)
            
            # Train model
            if method == "linear":
                model = LinearRegression()
            elif method == "ridge":
                model = Ridge(alpha=1.0)
            elif method == "lasso":
                model = Lasso(alpha=1.0)
            elif method == "random_forest":
                model = RandomForestRegressor(n_estimators=100, random_state=42)
            else:
                return {"error": f"Regression method '{method}' not supported"}
            
            model.fit(X_train_scaled, y_train)
            
            # Make predictions
            y_pred = model.predict(X_test_scaled)
            
            # Calculate metrics
            mse = mean_squared_error(y_test, y_pred)
            r2 = r2_score(y_test, y_pred)
            
            # Feature importance (if available)
            feature_importance = None
            if hasattr(model, 'feature_importances_'):
                feature_importance = dict(zip(feature_columns, model.feature_importances_))
            elif hasattr(model, 'coef_'):
                feature_importance = dict(zip(feature_columns, model.coef_))
            
            return {
                "success": True,
                "method": method,
                "target_column": target_column,
                "feature_columns": feature_columns,
                "metrics": {
                    "mse": float(mse),
                    "rmse": float(np.sqrt(mse)),
                    "r2_score": float(r2)
                },
                "feature_importance": feature_importance,
                "predictions": {
                    "actual": y_test.tolist(),
                    "predicted": y_pred.tolist()
                },
                "python_code": self._generate_regression_code(sheet_name, target_column, feature_columns, method)
            }
            
        except Exception as e:
            self.logger.error(f"Error in regression prediction: {str(e)}")
            return {"error": f"Regression prediction error: {str(e)}"}
    
    def estimate_missing_values(self, sheet_name: str, column: str, method: str = "mean") -> Dict[str, Any]:
        """
        Estimate missing values in a column
        
        Args:
            sheet_name: Name of the sheet containing the data
            column: Column with missing values
            method: Estimation method (mean, median, mode, linear_interpolation)
            
        Returns:
            Dictionary with estimation results
        """
        try:
            df = self.doc.get_sheet(sheet_name)
            if df is None:
                return {"error": f"Sheet '{sheet_name}' not found"}
            
            if column not in df.columns:
                return {"error": f"Column '{column}' not found"}
            
            original_data = df[column].copy()
            missing_count = original_data.isnull().sum()
            
            if missing_count == 0:
                return {"error": "No missing values found in the column"}
            
            # Estimate missing values
            if method == "mean":
                estimated_value = original_data.mean()
                df[column] = original_data.fillna(estimated_value)
            elif method == "median":
                estimated_value = original_data.median()
                df[column] = original_data.fillna(estimated_value)
            elif method == "mode":
                estimated_value = original_data.mode().iloc[0] if not original_data.mode().empty else original_data.mean()
                df[column] = original_data.fillna(estimated_value)
            elif method == "linear_interpolation":
                df[column] = original_data.interpolate(method='linear')
            else:
                return {"error": f"Estimation method '{method}' not supported"}
            
            # Update the document
            self.doc.sheets[sheet_name] = df
            
            return {
                "success": True,
                "column": column,
                "method": method,
                "missing_values_filled": int(missing_count),
                "estimated_value": float(estimated_value) if method != "linear_interpolation" else "Multiple values",
                "python_code": self._generate_missing_values_code(sheet_name, column, method)
            }
            
        except Exception as e:
            self.logger.error(f"Error estimating missing values: {str(e)}")
            return {"error": f"Missing values estimation error: {str(e)}"}
    
    def detect_trends(self, sheet_name: str, column: str) -> Dict[str, Any]:
        """
        Detect trends in time series data
        
        Args:
            sheet_name: Name of the sheet containing the data
            column: Column to analyze for trends
            
        Returns:
            Dictionary with trend analysis results
        """
        try:
            df = self.doc.get_sheet(sheet_name)
            if df is None:
                return {"error": f"Sheet '{sheet_name}' not found"}
            
            if column not in df.columns:
                return {"error": f"Column '{column}' not found"}
            
            data = df[column].dropna()
            if len(data) < 3:
                return {"error": "Insufficient data for trend analysis"}
            
            # Calculate trend using linear regression
            time_index = np.arange(len(data))
            slope, intercept, r_value, p_value, std_err = stats.linregress(time_index, data.values)
            
            # Determine trend direction
            if p_value < 0.05:  # Statistically significant
                if slope > 0:
                    trend_direction = "increasing"
                else:
                    trend_direction = "decreasing"
                trend_strength = abs(r_value)
            else:
                trend_direction = "no significant trend"
                trend_strength = 0
            
            # Calculate trend magnitude
            trend_magnitude = slope * len(data)  # Total change over the period
            
            # Detect seasonality
            seasonal_pattern = self._detect_seasonality(data)
            
            return {
                "success": True,
                "column": column,
                "trend_direction": trend_direction,
                "trend_strength": float(trend_strength),
                "trend_magnitude": float(trend_magnitude),
                "slope": float(slope),
                "r_squared": float(r_value**2),
                "p_value": float(p_value),
                "seasonal_pattern": seasonal_pattern,
                "python_code": self._generate_trend_analysis_code(sheet_name, column)
            }
            
        except Exception as e:
            self.logger.error(f"Error detecting trends: {str(e)}")
            return {"error": f"Trend detection error: {str(e)}"}
    
    def _detect_seasonality(self, data: pd.Series) -> Dict[str, Any]:
        """Detect seasonal patterns in data"""
        if len(data) < 12:
            return {"detected": False, "reason": "Insufficient data for seasonality detection"}
        
        # Check for 12-month seasonality
        if len(data) >= 24:  # Need at least 2 years
            monthly_avg = data.groupby(data.index % 12).mean()
            seasonal_variance = monthly_avg.var()
            overall_variance = data.var()
            
            if seasonal_variance > overall_variance * 0.1:  # 10% threshold
                return {
                    "detected": True,
                    "period": 12,
                    "seasonal_strength": float(seasonal_variance / overall_variance),
                    "monthly_pattern": monthly_avg.tolist()
                }
        
        return {"detected": False, "reason": "No significant seasonal pattern detected"}
    
    def _calculate_confidence_interval(self, data: pd.Series, predictions: np.ndarray, confidence: float = 0.95) -> List[Dict[str, float]]:
        """Calculate confidence intervals for predictions"""
        try:
            # Calculate standard error
            residuals = data - np.polyval(np.polyfit(range(len(data)), data.values, 1), range(len(data)))
            std_error = np.std(residuals)
            
            # Calculate confidence intervals
            alpha = 1 - confidence
            t_value = stats.t.ppf(1 - alpha/2, len(data) - 2)
            
            intervals = []
            for i, pred in enumerate(predictions):
                margin_error = t_value * std_error * np.sqrt(1 + 1/len(data) + (len(data) + i)**2 / np.sum((np.arange(len(data)) - np.mean(range(len(data))))**2))
                intervals.append({
                    "lower": float(pred - margin_error),
                    "upper": float(pred + margin_error),
                    "prediction": float(pred)
                })
            
            return intervals
        except:
            return [{"lower": float(p), "upper": float(p), "prediction": float(p)} for p in predictions]
    
    def _generate_time_series_code(self, sheet_name: str, target_column: str, method: str, periods: int) -> str:
        """Generate Python code for time series prediction"""
        code = f"""
# Time series prediction for '{target_column}' in sheet '{sheet_name}'
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from scipy import stats

# Load the Excel file
excel_file = pd.ExcelFile('{self.doc.file_path}')
df = pd.read_excel(excel_file, sheet_name='{sheet_name}')

# Prepare time series data
data = df['{target_column}'].dropna()
time_index = np.arange(len(data))

# {method.title()} time series prediction
"""
        
        if method == "linear":
            code += """
# Linear trend prediction
model = LinearRegression()
X = time_index.reshape(-1, 1)
y = data.values
model.fit(X, y)

# Predict future values
future_time = np.arange(len(data), len(data) + {periods})
predictions = model.predict(future_time.reshape(-1, 1))

print(f"Predictions for next {periods} periods:")
for i, pred in enumerate(predictions):
    print(f"Period {{len(data) + i + 1}}: {{pred:.2f}}")
"""
        elif method == "exponential":
            code += """
# Exponential trend prediction
log_data = np.log(data + 1)
model = LinearRegression()
X = time_index.reshape(-1, 1)
y = log_data.values
model.fit(X, y)

# Predict future values
future_time = np.arange(len(data), len(data) + {periods})
log_predictions = model.predict(future_time.reshape(-1, 1))
predictions = np.exp(log_predictions) - 1

print(f"Exponential predictions for next {periods} periods:")
for i, pred in enumerate(predictions):
    print(f"Period {{len(data) + i + 1}}: {{pred:.2f}}")
"""
        
        return code
    
    def _generate_regression_code(self, sheet_name: str, target_column: str, feature_columns: List[str], method: str) -> str:
        """Generate Python code for regression prediction"""
        return f"""
# Regression prediction for '{target_column}' in sheet '{sheet_name}'
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression, Ridge, Lasso
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score

# Load the Excel file
excel_file = pd.ExcelFile('{self.doc.file_path}')
df = pd.read_excel(excel_file, sheet_name='{sheet_name}')

# Prepare data
X = df[{feature_columns}].dropna()
y = df['{target_column}'].dropna()

# Align data
common_idx = X.index.intersection(y.index)
X = X.loc[common_idx]
y = y.loc[common_idx]

# Split data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Scale features
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# Train {method} model
"""
        
        if method == "linear":
            code += "model = LinearRegression()\n"
        elif method == "ridge":
            code += "model = Ridge(alpha=1.0)\n"
        elif method == "lasso":
            code += "model = Lasso(alpha=1.0)\n"
        elif method == "random_forest":
            code += "model = RandomForestRegressor(n_estimators=100, random_state=42)\n"
        
        code += f"""
model.fit(X_train_scaled, y_train)

# Make predictions
y_pred = model.predict(X_test_scaled)

# Calculate metrics
mse = mean_squared_error(y_test, y_pred)
r2 = r2_score(y_test, y_pred)

print(f"Model Performance:")
print(f"RMSE: {{np.sqrt(mse):.2f}}")
print(f"R² Score: {{r2:.2f}}")

# Feature importance
if hasattr(model, 'feature_importances_'):
    importance = dict(zip({feature_columns}, model.feature_importances_))
    print("Feature Importance:")
    for feature, imp in importance.items():
        print(f"  {{feature}}: {{imp:.3f}}")
"""
        
        return code
    
    def _generate_missing_values_code(self, sheet_name: str, column: str, method: str) -> str:
        """Generate Python code for missing values estimation"""
        return f"""
# Estimate missing values in '{column}' in sheet '{sheet_name}'
import pandas as pd
import numpy as np

# Load the Excel file
excel_file = pd.ExcelFile('{self.doc.file_path}')
df = pd.read_excel(excel_file, sheet_name='{sheet_name}')

# Original data
original_data = df['{column}'].copy()
missing_count = original_data.isnull().sum()

print(f"Original missing values: {{missing_count}}")

# Estimate missing values using {method} method
"""
        
        if method == "mean":
            code += f"estimated_value = original_data.mean()\ndf['{column}'] = original_data.fillna(estimated_value)\n"
        elif method == "median":
            code += f"estimated_value = original_data.median()\ndf['{column}'] = original_data.fillna(estimated_value)\n"
        elif method == "mode":
            code += f"estimated_value = original_data.mode().iloc[0] if not original_data.mode().empty else original_data.mean()\ndf['{column}'] = original_data.fillna(estimated_value)\n"
        elif method == "linear_interpolation":
            code += f"df['{column}'] = original_data.interpolate(method='linear')\n"
        
        code += f"""
print(f"Missing values after estimation: {{df['{column}'].isnull().sum()}}")
print("Estimation completed successfully")
"""
        
        return code
    
    def _generate_trend_analysis_code(self, sheet_name: str, column: str) -> str:
        """Generate Python code for trend analysis"""
        return f"""
# Trend analysis for '{column}' in sheet '{sheet_name}'
import pandas as pd
import numpy as np
from scipy import stats

# Load the Excel file
excel_file = pd.ExcelFile('{self.doc.file_path}')
df = pd.read_excel(excel_file, sheet_name='{sheet_name}')

# Prepare data
data = df['{column}'].dropna()
time_index = np.arange(len(data))

# Calculate trend using linear regression
slope, intercept, r_value, p_value, std_err = stats.linregress(time_index, data.values)

# Determine trend direction
if p_value < 0.05:
    if slope > 0:
        trend_direction = "increasing"
    else:
        trend_direction = "decreasing"
    trend_strength = abs(r_value)
else:
    trend_direction = "no significant trend"
    trend_strength = 0

print(f"Trend Analysis for '{column}':")
print(f"Direction: {{trend_direction}}")
print(f"Strength: {{trend_strength:.3f}}")
print(f"Slope: {{slope:.4f}}")
print(f"R²: {{r_value**2:.3f}}")
print(f"P-value: {{p_value:.3f}}")

# Calculate trend magnitude
trend_magnitude = slope * len(data)
print(f"Total change over period: {{trend_magnitude:.2f}}")
"""
