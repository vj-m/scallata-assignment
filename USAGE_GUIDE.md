# Excel Analysis System - Usage Guide

## 🚀 Quick Start

### Method 1: Interactive Mode (Recommended)
```bash
python interactive_excel_agent.py
```

### Method 2: Demo Mode
```bash
python interactive_excel_agent.py demo
```

### Method 3: Programmatic Usage
```python
from excel_agent import create_excel_agent

# Initialize the system
agent = create_excel_agent("your_file.xlsx")

# Ask questions
response = agent.chat("What columns are in this Excel file?")
print(response.content)
print(response.python_code)
```

## 📋 Prerequisites

### Required Packages
```bash
pip install pandas numpy scipy scikit-learn openpyxl
```

### Python Version
- Python 3.8 or higher

## 🎯 How to Use

### 1. Interactive Mode

Run the interactive script:
```bash
python interactive_excel_agent.py
```

You'll see:
```
🤖 EXCEL ANALYSIS SYSTEM - INTERACTIVE MODE
================================================================================

Welcome to the Excel Analysis System!
Ask questions about your Excel data in natural language.
Type 'help' for available commands, 'quit' to exit.

📁 Enter path to Excel file (or press Enter for default): 
```

### 2. Available Commands

Type any of these commands or ask natural language questions:

#### 📊 Document Analysis
- `summary` - Show document overview
- `columns` - List all columns and their types
- `structure` - Show data structure and dimensions

#### 🔍 Data Analysis
- `analyze [sheet]` - Analyze specific sheet
- `missing values` - Check for missing data
- `statistics` - Show statistical summary

#### 🧮 Calculations
- `sum [columns]` - Calculate sum of columns
- `average [columns]` - Calculate average of columns
- `correlation` - Show correlations between numeric columns

#### 🔮 Predictions
- `predict [column]` - Predict future values
- `trend [column]` - Analyze trend in data
- `forecast [column]` - Generate forecast

#### 📝 Data Operations
- `create column [name] with formula [formula]` - Add new column
- `filter [condition]` - Filter data based on condition
- `sort by [column]` - Sort data by column

#### 💾 File Operations
- `backup` - Create backup of current file
- `export csv [filename]` - Export to CSV
- `export json [filename]` - Export to JSON
- `save [filename]` - Save modified Excel file

#### 🛠️ System Commands
- `help` - Show help message
- `info` - Show system information
- `quit` or `exit` - Exit the system

### 3. Example Interactions

#### Basic Questions
```
🤖 Ask about your Excel data: What columns are in this file?
📊 Response: [Shows column information with types and statistics]

🤖 Ask about your Excel data: Show me a summary
📊 Response: [Shows document overview with sheet information]

🤖 Ask about your Excel data: Are there any missing values?
📊 Response: [Shows missing value analysis]
```

#### Calculations
```
🤖 Ask about your Excel data: Calculate the sum of all numeric columns
📊 Response: [Shows calculation results]
🐍 Generated Python Code: [Shows Python code for the calculation]
```

#### Predictions
```
🤖 Ask about your Excel data: Predict the next 5 values for column X
📊 Response: [Shows prediction results with confidence intervals]
🐍 Generated Python Code: [Shows Python code for the prediction]
```

#### Data Manipulation
```
🤖 Ask about your Excel data: Create a new column called 'Total' that sums all numeric columns
📊 Response: [Shows column creation results]
🐍 Generated Python Code: [Shows Python code for column creation]
```

## 🔧 Advanced Usage

### Programmatic Interface

```python
from excel_agent import create_excel_agent

# Initialize the agent
agent = create_excel_agent("data.xlsx")

# Ask questions
response = agent.chat("What is the structure of this data?")
print(response.content)

# Get Python code
print(response.python_code)

# Stream responses
for chunk in agent.chat_stream("Analyze the data quality"):
    print(chunk.content)
```

### Direct Component Usage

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
prediction = prediction_engine.predict_time_series("Sheet1", "Sales", periods=5)
```

## 📊 Example Workflows

### 1. Data Exploration
```
1. Start with: "Show me a summary of this Excel file"
2. Then ask: "What columns are in the first sheet?"
3. Follow up: "What types of data are in each column?"
4. Check quality: "Are there any missing values?"
```

### 2. Statistical Analysis
```
1. Calculate: "Calculate the sum of all numeric columns"
2. Get averages: "What is the average value for each column?"
3. Find correlations: "Show correlations between numeric columns"
4. Detect outliers: "Are there any outliers in the data?"
```

### 3. Time Series Analysis
```
1. Check trends: "What is the trend in the sales column?"
2. Make predictions: "Predict the next 10 values for sales"
3. Analyze seasonality: "Are there seasonal patterns in the data?"
4. Generate forecasts: "Create a forecast for the next quarter"
```

### 4. Data Manipulation
```
1. Create columns: "Create a new column that sums all numeric columns"
2. Filter data: "Show only rows where amount > 1000"
3. Sort data: "Sort the data by date column"
4. Group data: "Group by category and calculate totals"
```

## 🐛 Troubleshooting

### Common Issues

#### 1. File Not Found
```
❌ Error: File 'data.xlsx' not found!
Solution: Check the file path and make sure the file exists
```

#### 2. Missing Dependencies
```
❌ Error: Missing optional dependency 'openpyxl'
Solution: Run: pip install openpyxl scikit-learn scipy
```

#### 3. No Numeric Columns
```
ℹ️ No numeric columns found for calculation
Solution: Check if your data has numeric columns, or use text analysis instead
```

#### 4. Memory Issues
```
❌ Error: Insufficient memory
Solution: Use smaller files or increase system memory
```

### Debug Mode

Enable detailed logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Run your analysis
agent = create_excel_agent("data.xlsx")
```

## 📈 Performance Tips

### For Large Files
- Use specific sheet names instead of analyzing all sheets
- Filter data before analysis
- Use streaming responses for long operations

### For Better Results
- Ask specific questions rather than general ones
- Use column names when available
- Specify sheet names for multi-sheet files

## 🎯 Best Practices

### 1. Start Simple
- Begin with basic questions about structure
- Gradually move to more complex analysis
- Use the help command to see available options

### 2. Be Specific
- Use exact column names when possible
- Specify sheet names for multi-sheet files
- Ask for specific calculations or analysis

### 3. Use Python Code
- Review generated Python code for understanding
- Modify and run code independently
- Use code as learning material

### 4. Save Your Work
- Create backups before modifications
- Export results to different formats
- Save modified files with new names

## 🆘 Getting Help

### Built-in Help
- Type `help` in interactive mode
- Use `info` to see system status
- Check error messages for specific issues

### Documentation
- Read the README.md for complete documentation
- Check the API reference for technical details
- Review examples in the demo scripts

### Common Commands
- `help` - Show all available commands
- `info` - Show system information
- `quit` - Exit the system
- `backup` - Create file backup
- `summary` - Show document overview

---

**Ready to start? Run `python interactive_excel_agent.py` and begin analyzing your Excel data!** 🚀
