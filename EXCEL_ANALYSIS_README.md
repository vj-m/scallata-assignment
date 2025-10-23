# Excel Analysis System

A comprehensive human-in-the-loop system for Excel document analysis, manipulation, and prediction. This system provides natural language query processing, advanced data analysis, and automated Python code generation for all operations.

## 🚀 Features

### Core Capabilities
- **Excel Document Parsing**: Complete parsing of Excel files with metadata extraction
- **Natural Language Interface**: Chat-based interaction for data analysis
- **Column Type Detection**: Intelligent identification of data types and patterns
- **Data Quality Assessment**: Comprehensive analysis of data completeness and quality
- **Statistical Analysis**: Advanced calculations, correlations, and aggregations
- **Time Series Prediction**: Forecasting and trend analysis
- **Data Manipulation**: Filtering, sorting, grouping, and transformation
- **Excel File Modification**: Add, modify, and delete sheets and columns
- **Python Code Generation**: Automatic generation of Python code for all operations
- **Backup and Versioning**: File backup and modification tracking
- **Multiple Export Formats**: CSV, JSON, and Excel output

### Advanced Features
- **Machine Learning Integration**: Regression analysis and prediction models
- **Outlier Detection**: Statistical methods for identifying anomalies
- **Seasonal Analysis**: Time series decomposition and seasonal pattern detection
- **Data Transformation Suggestions**: Intelligent recommendations for data cleaning
- **Comprehensive Reporting**: Detailed analysis reports and summaries
- **Streaming Responses**: Real-time processing feedback
- **Error Handling**: Robust error management and recovery

## 📁 System Architecture

```
excel_parser.py          # Excel document parsing and metadata extraction
excel_agent.py           # Main chat interface and agent coordination
excel_data_operations.py # Advanced data manipulation and calculations
excel_column_analysis.py # Column type detection and analysis
excel_prediction_engine.py # Prediction and forecasting capabilities
excel_output_handler.py  # File modification and output generation
excel_demo.py           # Comprehensive demonstration script
```

## 🛠️ Installation

### Prerequisites
- Python 3.8+
- Required packages: pandas, numpy, scipy, scikit-learn, openpyxl

### Setup
```bash
# Install required packages
pip install pandas numpy scipy scikit-learn openpyxl

# Run the demo
python excel_demo.py
```

## 🎯 Quick Start

### Basic Usage
```python
from excel_agent import create_excel_agent

# Initialize the Excel analysis agent
agent = create_excel_agent("path/to/your/excel/file.xlsx")

# Ask questions about your data
response = agent.chat("What columns are in this Excel file?")
print(response.content)

# Get Python code for the analysis
print(response.python_code)
```

### Advanced Usage
```python
from excel_parser import ExcelDocument
from excel_data_operations import ExcelDataOperations
from excel_prediction_engine import ExcelPredictionEngine

# Load Excel document
excel_doc = ExcelDocument("data.xlsx")

# Perform calculations
data_ops = ExcelDataOperations(excel_doc)
result = data_ops.perform_calculation("Sheet1", "sum", ["Column1", "Column2"])

# Make predictions
prediction_engine = ExcelPredictionEngine(excel_doc)
prediction = prediction_engine.predict_time_series("Sheet1", "Sales", method="linear", periods=5)
```

## 💬 Natural Language Queries

The system supports various types of natural language queries:

### Document Overview
- "Show me a summary of this Excel file"
- "What sheets are in this workbook?"
- "How many rows and columns does this data have?"

### Column Analysis
- "What columns are in the first sheet?"
- "What types of data are in each column?"
- "Are there any missing values?"
- "Show me the data types and statistics"

### Data Analysis
- "Calculate the sum of all numeric columns"
- "What is the average value for each column?"
- "Find correlations between numeric columns"
- "Show me the distribution of values"

### Predictions and Forecasting
- "Predict the next 5 values for the sales column"
- "What is the trend in this data?"
- "Forecast future values using linear regression"
- "Detect seasonal patterns in the data"

### Data Manipulation
- "Create a new column that sums all numeric columns"
- "Filter rows where the value is greater than 100"
- "Sort the data by the date column"
- "Group the data by category and calculate totals"

## 🔧 API Reference

### ExcelAnalysisAgent

Main interface for Excel analysis with chat capabilities.

```python
class ExcelAnalysisAgent:
    def __init__(self, excel_file_path: str, python_agent: Optional[PythonAgent] = None)
    def chat(self, message: str, stream: bool = False) -> ExcelAgentResponse
    def chat_stream(self, message: str) -> Generator[ExcelAgentChunk, None, None]
    def get_document_info(self) -> Dict[str, Any]
    def save_modified_excel(self, output_path: str) -> Dict[str, Any]
```

### ExcelDocument

Core Excel document parser and analyzer.

```python
class ExcelDocument:
    def __init__(self, file_path: str)
    def get_sheet(self, sheet_name: str) -> pd.DataFrame
    def get_column_info(self, sheet_name: str) -> Dict[str, Any]
    def detect_column_types(self, sheet_name: str) -> Dict[str, str]
    def get_summary(self) -> Dict[str, Any]
```

### ExcelDataOperations

Advanced data manipulation and calculation engine.

```python
class ExcelDataOperations:
    def perform_calculation(self, sheet_name: str, calculation: str, columns: List[str] = None) -> Dict[str, Any]
    def apply_filter(self, sheet_name: str, filter_conditions: Dict[str, Any]) -> Dict[str, Any]
    def group_and_aggregate(self, sheet_name: str, group_columns: List[str], agg_columns: List[str], agg_functions: List[str]) -> Dict[str, Any]
    def detect_outliers(self, sheet_name: str, columns: List[str] = None, method: str = "iqr") -> Dict[str, Any]
```

### ExcelPredictionEngine

Prediction and forecasting capabilities.

```python
class ExcelPredictionEngine:
    def predict_time_series(self, sheet_name: str, target_column: str, method: str = "linear", periods: int = 5) -> Dict[str, Any]
    def predict_regression(self, sheet_name: str, target_column: str, feature_columns: List[str] = None, method: str = "linear") -> Dict[str, Any]
    def detect_trends(self, sheet_name: str, column: str) -> Dict[str, Any]
    def estimate_missing_values(self, sheet_name: str, column: str, method: str = "mean") -> Dict[str, Any]
```

## 📊 Supported Data Types

### Column Type Detection
- **Numeric**: Integer, float, decimal numbers
- **Categorical**: Limited unique values, categories
- **DateTime**: Date and time values
- **Text**: String data, descriptions
- **Boolean**: True/false values
- **ID**: Unique identifiers, codes
- **Email**: Email addresses
- **Phone**: Phone numbers
- **Empty**: Missing or null data

### Prediction Methods
- **Linear**: Linear regression for time series
- **Exponential**: Exponential growth/decay models
- **Seasonal**: Seasonal pattern detection
- **Polynomial**: Polynomial regression
- **Random Forest**: Ensemble learning for complex patterns

### Statistical Operations
- **Descriptive**: Mean, median, mode, standard deviation
- **Correlation**: Pearson, Spearman correlations
- **Regression**: Linear, Ridge, Lasso regression
- **Outlier Detection**: IQR, Z-score methods
- **Trend Analysis**: Linear trend detection
- **Seasonality**: Seasonal pattern analysis

## 🔍 Example Use Cases

### Financial Analysis
```python
# Analyze financial data
agent = create_excel_agent("financial_data.xlsx")

# Calculate portfolio metrics
response = agent.chat("Calculate the Sharpe ratio for each investment")
print(response.content)

# Predict future returns
response = agent.chat("Predict next month's returns using linear regression")
print(response.python_code)
```

### Sales Forecasting
```python
# Sales data analysis
agent = create_excel_agent("sales_data.xlsx")

# Detect trends
response = agent.chat("What is the trend in sales over time?")
print(response.content)

# Forecast future sales
response = agent.chat("Predict sales for the next quarter")
print(response.python_code)
```

### Data Quality Assessment
```python
# Data quality analysis
agent = create_excel_agent("customer_data.xlsx")

# Check data quality
response = agent.chat("Are there any missing values or outliers?")
print(response.content)

# Suggest data cleaning
response = agent.chat("What data cleaning steps should I take?")
print(response.content)
```

## 🚀 Advanced Features

### Custom Python Code Generation
Every operation generates corresponding Python code:

```python
# Example generated code for correlation analysis
import pandas as pd
import numpy as np

# Load the Excel file
excel_file = pd.ExcelFile('data.xlsx')
df = pd.read_excel(excel_file, sheet_name='Sheet1')

# Calculate correlation matrix
numeric_cols = df.select_dtypes(include=[np.number]).columns
correlation_matrix = df[numeric_cols].corr()

print("Correlation Matrix:")
print(correlation_matrix)
```

### Streaming Responses
Get real-time feedback during analysis:

```python
# Stream analysis progress
for chunk in agent.chat_stream("Analyze the data quality"):
    print(f"Step: {chunk.step} - {chunk.content}")
```

### File Modification and Backup
```python
# Create backup before modifications
output_handler = ExcelOutputHandler(excel_doc)
backup_result = output_handler.create_backup()

# Modify data
modifications = {
    "add_column": {"name": "Total", "formula": "sum_numeric"},
    "filter_rows": {"column": "Amount", "condition": "greater_than", "value": 100}
}
result = output_handler.modify_sheet("Sheet1", modifications)

# Save modified file
output_handler.save_modified_excel("modified_data.xlsx")
```

## 📈 Performance and Scalability

### Optimizations
- **Lazy Loading**: Sheets loaded only when needed
- **Memory Management**: Efficient data handling for large files
- **Caching**: Repeated operations cached for performance
- **Parallel Processing**: Multi-threaded analysis where possible

### Limitations
- **File Size**: Recommended maximum 100MB Excel files
- **Memory Usage**: ~2-3x file size in memory
- **Processing Time**: Varies by operation complexity

## 🔧 Configuration

### Environment Variables
```bash
# Optional: Set logging level
export EXCEL_LOG_LEVEL=INFO

# Optional: Set cache directory
export EXCEL_CACHE_DIR=/tmp/excel_cache
```

### Custom Configuration
```python
# Custom agent configuration
from python_agent import create_python_agent

# Create Python agent for advanced analysis
python_agent = create_python_agent(
    catalog="main",
    database="default",
    table_id_list=[]
)

# Initialize Excel agent with Python agent
excel_agent = create_excel_agent("data.xlsx", python_agent)
```

## 🐛 Troubleshooting

### Common Issues

1. **File Not Found**
   ```
   Error: Excel file not found
   Solution: Check file path and permissions
   ```

2. **Memory Issues**
   ```
   Error: Insufficient memory
   Solution: Use smaller files or increase system memory
   ```

3. **Column Type Detection**
   ```
   Error: Unable to detect column type
   Solution: Check data format and consistency
   ```

### Debug Mode
```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Run with detailed logging
agent = create_excel_agent("data.xlsx")
```

## 📚 Examples and Tutorials

### Basic Analysis
```python
# Load and analyze Excel file
agent = create_excel_agent("sample_data.xlsx")

# Get document summary
response = agent.chat("Show me a summary of this file")
print(response.content)

# Analyze specific columns
response = agent.chat("What types of data are in each column?")
print(response.content)
```

### Advanced Analytics
```python
# Time series analysis
response = agent.chat("Predict the next 10 values for the sales column")
print(response.content)
print(response.python_code)

# Statistical analysis
response = agent.chat("Calculate correlations between all numeric columns")
print(response.content)
```

### Data Manipulation
```python
# Create new columns
response = agent.chat("Create a new column called 'Total' that sums all numeric columns")
print(response.content)

# Filter data
response = agent.chat("Show only rows where the amount is greater than 1000")
print(response.content)
```

## 🤝 Contributing

### Development Setup
```bash
# Clone the repository
git clone <repository-url>
cd excel-analysis-system

# Install development dependencies
pip install -r requirements-dev.txt

# Run tests
python -m pytest tests/

# Run demo
python excel_demo.py
```

### Code Style
- Follow PEP 8 guidelines
- Use type hints for all functions
- Include comprehensive docstrings
- Write unit tests for new features

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Built on top of pandas, numpy, and scikit-learn
- Inspired by modern data analysis workflows
- Designed for human-in-the-loop data science

## 📞 Support

For questions, issues, or contributions:
- Create an issue in the repository
- Check the documentation and examples
- Review the troubleshooting guide

---

**Excel Analysis System** - Making Excel data analysis accessible through natural language and automated Python code generation.
