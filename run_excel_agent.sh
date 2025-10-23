#!/bin/bash

# Excel Analysis System - Quick Start Script
# This script makes it easy to run the Excel Analysis System

echo "🤖 Excel Analysis System - Quick Start"
echo "======================================"
echo ""

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed or not in PATH"
    echo "Please install Python 3.8 or higher and try again"
    exit 1
fi

# Check if required packages are installed
echo "🔍 Checking dependencies..."
python3 -c "import pandas, numpy, scipy, sklearn, openpyxl" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "📦 Installing required packages..."
    pip3 install pandas numpy scipy scikit-learn openpyxl
    if [ $? -ne 0 ]; then
        echo "❌ Failed to install required packages"
        echo "Please install them manually: pip install pandas numpy scipy scikit-learn openpyxl"
        exit 1
    fi
fi

echo "✅ Dependencies checked"
echo ""

# Show available options
echo "🚀 Choose how to run the Excel Analysis System:"
echo ""
echo "1. Interactive Mode (Recommended)"
echo "   - Chat with your Excel data in natural language"
echo "   - Ask questions and get answers with Python code"
echo ""
echo "2. Demo Mode"
echo "   - See predefined questions and answers"
echo "   - Good for testing the system"
echo ""
echo "3. Test Mode"
echo "   - Run system tests to verify everything works"
echo ""

read -p "Enter your choice (1-3): " choice

case $choice in
    1)
        echo "🔄 Starting Interactive Mode..."
        python3 interactive_excel_agent.py
        ;;
    2)
        echo "🔄 Starting Demo Mode..."
        python3 interactive_excel_agent.py demo
        ;;
    3)
        echo "🔄 Running System Tests..."
        python3 test_excel_system.py
        ;;
    *)
        echo "❌ Invalid choice. Please run the script again and choose 1, 2, or 3."
        exit 1
        ;;
esac

echo ""
echo "👋 Thanks for using the Excel Analysis System!"
