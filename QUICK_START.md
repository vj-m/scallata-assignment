# 🚀 Excel Analysis System - Quick Start Guide

## How to Run and Interact with the System

### 🎯 **3 Easy Ways to Get Started**

#### **Method 1: Quick Start Script (Easiest)**
```bash
./run_excel_agent.sh
```
This will guide you through the setup and let you choose how to run the system.

#### **Method 2: Interactive Mode (Recommended)**
```bash
python interactive_excel_agent.py
```
Start chatting with your Excel data immediately!

#### **Method 3: Demo Mode (See it in Action)**
```bash
python interactive_excel_agent.py demo
```
Watch the system answer predefined questions about your Excel file.

---

## 🎮 **Interactive Usage**

### **Starting the System**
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

### **Example Interactions**

#### **Basic Questions**
```
🤖 Ask about your Excel data: What columns are in this file?
📊 Response: [Shows detailed column information]

🤖 Ask about your Excel data: Show me a summary
📊 Response: [Shows document overview with statistics]

🤖 Ask about your Excel data: Are there any missing values?
📊 Response: [Shows missing value analysis]
```

#### **Calculations**
```
🤖 Ask about your Excel data: Calculate the sum of all numeric columns
📊 Response: [Shows calculation results]
🐍 Generated Python Code: [Shows Python code for the calculation]
```

#### **Predictions**
```
🤖 Ask about your Excel data: Predict the next 5 values for sales
📊 Response: [Shows prediction results with confidence intervals]
🐍 Generated Python Code: [Shows Python code for the prediction]
```

#### **Data Manipulation**
```
🤖 Ask about your Excel data: Create a new column called 'Total' that sums all numeric columns
📊 Response: [Shows column creation results]
🐍 Generated Python Code: [Shows Python code for column creation]
```

---

## 📋 **Available Commands**

### **Document Analysis**
- `summary` - Show document overview
- `columns` - List all columns and their types
- `structure` - Show data structure and dimensions

### **Data Analysis**
- `analyze [sheet]` - Analyze specific sheet
- `missing values` - Check for missing data
- `statistics` - Show statistical summary

### **Calculations**
- `sum [columns]` - Calculate sum of columns
- `average [columns]` - Calculate average of columns
- `correlation` - Show correlations between numeric columns

### **Predictions**
- `predict [column]` - Predict future values
- `trend [column]` - Analyze trend in data
- `forecast [column]` - Generate forecast

### **Data Operations**
- `create column [name] with formula [formula]` - Add new column
- `filter [condition]` - Filter data based on condition
- `sort by [column]` - Sort data by column

### **File Operations**
- `backup` - Create backup of current file
- `export csv [filename]` - Export to CSV
- `export json [filename]` - Export to JSON
- `save [filename]` - Save modified Excel file

### **System Commands**
- `help` - Show help message
- `info` - Show system information
- `quit` or `exit` - Exit the system

---

## 🔧 **Programmatic Usage**

### **Basic Usage**
```python
from excel_agent import create_excel_agent

# Initialize the system
agent = create_excel_agent("your_file.xlsx")

# Ask questions
response = agent.chat("What columns are in this Excel file?")
print(response.content)
print(response.python_code)
```

### **Streaming Responses**
```python
# Get real-time feedback
for chunk in agent.chat_stream("Analyze the data quality"):
    print(chunk.content)
```

### **Advanced Operations**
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

---

## 📊 **Example Workflows**

### **1. Data Exploration**
```
1. "Show me a summary of this Excel file"
2. "What columns are in the first sheet?"
3. "What types of data are in each column?"
4. "Are there any missing values?"
```

### **2. Statistical Analysis**
```
1. "Calculate the sum of all numeric columns"
2. "What is the average value for each column?"
3. "Show correlations between numeric columns"
4. "Are there any outliers in the data?"
```

### **3. Time Series Analysis**
```
1. "What is the trend in the sales column?"
2. "Predict the next 10 values for sales"
3. "Are there seasonal patterns in the data?"
4. "Create a forecast for the next quarter"
```

### **4. Data Manipulation**
```
1. "Create a new column that sums all numeric columns"
2. "Show only rows where amount > 1000"
3. "Sort the data by date column"
4. "Group by category and calculate totals"
```

---

## 🛠️ **Prerequisites**

### **Required Packages**
```bash
pip install pandas numpy scipy scikit-learn openpyxl
```

### **Python Version**
- Python 3.8 or higher

### **System Requirements**
- At least 2GB RAM (4GB recommended)
- 100MB free disk space

---

## 🐛 **Troubleshooting**

### **Common Issues**

#### **1. File Not Found**
```
❌ Error: File 'data.xlsx' not found!
Solution: Check the file path and make sure the file exists
```

#### **2. Missing Dependencies**
```
❌ Error: Missing optional dependency 'openpyxl'
Solution: Run: pip install openpyxl scikit-learn scipy
```

#### **3. No Numeric Columns**
```
ℹ️ No numeric columns found for calculation
Solution: Check if your data has numeric columns, or use text analysis instead
```

#### **4. Memory Issues**
```
❌ Error: Insufficient memory
Solution: Use smaller files or increase system memory
```

### **Getting Help**
- Type `help` in interactive mode
- Use `info` to see system status
- Check error messages for specific issues
- Read the full documentation in README.md

---

## 🎯 **Best Practices**

### **1. Start Simple**
- Begin with basic questions about structure
- Gradually move to more complex analysis
- Use the help command to see available options

### **2. Be Specific**
- Use exact column names when possible
- Specify sheet names for multi-sheet files
- Ask for specific calculations or analysis

### **3. Use Python Code**
- Review generated Python code for understanding
- Modify and run code independently
- Use code as learning material

### **4. Save Your Work**
- Create backups before modifications
- Export results to different formats
- Save modified files with new names

---

## 🚀 **Ready to Start?**

### **Quick Start (30 seconds)**
```bash
# 1. Install dependencies
pip install pandas numpy scipy scikit-learn openpyxl

# 2. Run the system
python interactive_excel_agent.py

# 3. Start asking questions!
```

### **Or use the guided script**
```bash
./run_excel_agent.sh
```

---

## 📚 **More Information**

- **Full Documentation**: README.md
- **Usage Guide**: USAGE_GUIDE.md
- **System Summary**: SYSTEM_SUMMARY.md
- **API Reference**: Check individual module files

---

**🎉 You're all set! Start analyzing your Excel data with natural language queries and get Python code for every operation!**
