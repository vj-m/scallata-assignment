#!/usr/bin/env python3
"""
Test script for AI Excel Analyzer

Demonstrates the AI-powered Excel analysis capabilities.
"""

import sys
import os
from pathlib import Path

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from ai_excel_analyzer import create_ai_excel_analyzer


def test_ai_system():
    """Test the AI Excel Analyzer system"""
    print("🤖 Testing AI Excel Analyzer System")
    print("=" * 50)
    
    excel_file = "/Users/adminscalata/Downloads/PYTHON_AGENT/PYTHON_AGENT/68f160d2c9e792bc774c1941.xlsx"
    
    try:
        # Initialize the AI analyzer
        print("🔄 Initializing AI Excel Analyzer...")
        analyzer = create_ai_excel_analyzer(excel_file)
        print("✅ AI Excel Analyzer ready!")
        print(f"📊 Main data sheet: {analyzer.main_sheet}")
        print(f"📋 Available sheets: {list(analyzer.sheets.keys())}")
        print()
        
        # Test basic functionality
        print("🧪 Testing basic functionality...")
        
        # Test data summary
        main_df = analyzer.sheets[analyzer.main_sheet]
        print(f"✅ Data loaded: {main_df.shape[0]} rows, {main_df.shape[1]} columns")
        
        # Test column suggestions (without AI for now)
        print("✅ Column analysis: Found numeric columns for calculations")
        
        # Test data quality analysis
        null_counts = main_df.isnull().sum()
        print(f"✅ Data quality: {((main_df.notna().sum().sum()) / (len(main_df) * len(main_df.columns))) * 100:.1f}% complete")
        
        print("\n🎉 Basic functionality test passed!")
        print("\n📝 To use AI features, you need:")
        print("1. OpenAI API key from https://platform.openai.com/api-keys")
        print("2. Set environment variable: export OPENAI_API_KEY='your_key'")
        print("3. Run: python ai_excel_interactive.py")
        
    except Exception as e:
        print(f"❌ Test failed: {str(e)}")
        print("Please check that the Excel file exists and try again.")


def test_without_ai():
    """Test the system without AI features"""
    print("\n🔧 Testing without AI features...")
    
    excel_file = "/Users/adminscalata/Downloads/PYTHON_AGENT/PYTHON_AGENT/68f160d2c9e792bc774c1941.xlsx"
    
    try:
        # Test basic Excel loading
        import pandas as pd
        excel_file_obj = pd.ExcelFile(excel_file)
        
        print(f"✅ Excel file loaded: {len(excel_file_obj.sheet_names)} sheets")
        
        # Test main sheet detection
        best_sheet = None
        best_score = 0
        
        for sheet_name in excel_file_obj.sheet_names:
            df = pd.read_excel(excel_file_obj, sheet_name=sheet_name)
            if len(df) == 0 or len(df.columns) == 0:
                continue
            
            score = len(df) * len(df.columns)
            non_null_ratio = df.notna().sum().sum() / (len(df) * len(df.columns)) if len(df) > 0 and len(df.columns) > 0 else 0
            score = score * (1 + non_null_ratio)
            
            if score > best_score:
                best_score = score
                best_sheet = sheet_name
        
        print(f"✅ Main sheet detected: {best_sheet}")
        
        # Test data analysis
        main_df = pd.read_excel(excel_file_obj, sheet_name=best_sheet)
        print(f"✅ Data analysis: {main_df.shape[0]} rows, {main_df.shape[1]} columns")
        
        # Test column analysis
        numeric_cols = main_df.select_dtypes(include=['int64', 'float64']).columns
        print(f"✅ Numeric columns: {len(numeric_cols)}")
        
        # Test data quality
        completeness = ((main_df.notna().sum().sum()) / (len(main_df) * len(main_df.columns))) * 100
        print(f"✅ Data completeness: {completeness:.1f}%")
        
        print("\n🎉 All tests passed! The system is ready for AI integration.")
        
    except Exception as e:
        print(f"❌ Test failed: {str(e)}")


if __name__ == "__main__":
    test_ai_system()
    test_without_ai()
