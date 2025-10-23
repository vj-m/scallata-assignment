"""
Excel Analysis System Demo

Comprehensive demonstration of the human-in-the-loop Excel analysis system.
Showcases all capabilities including parsing, analysis, predictions, and modifications.
"""

import logging
import sys
import os
from pathlib import Path

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from excel_parser import ExcelDocument
from excel_agent import ExcelAnalysisAgent, create_excel_agent
from excel_data_operations import ExcelDataOperations
from excel_column_analysis import ColumnAnalyzer
from excel_prediction_engine import ExcelPredictionEngine
from excel_output_handler import ExcelOutputHandler

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def demo_excel_analysis_system():
    """Comprehensive demo of the Excel analysis system"""
    
    print("=" * 80)
    print("EXCEL ANALYSIS SYSTEM DEMO")
    print("=" * 80)
    print()
    
    # Excel file path
    excel_file = "/Users/adminscalata/Downloads/PYTHON_AGENT/PYTHON_AGENT/68f160d2c9e792bc774c1941.xlsx"
    
    try:
        # Step 1: Initialize the Excel Analysis Agent
        print("Step 1: Initializing Excel Analysis Agent...")
        print("-" * 50)
        
        agent = create_excel_agent(excel_file)
        print(f"✅ Excel Analysis Agent initialized successfully")
        print(f"📊 Document info: {agent.get_document_info()}")
        print()
        
        # Step 2: Document Overview
        print("Step 2: Document Overview")
        print("-" * 50)
        
        response = agent.chat("Show me a summary of this Excel file")
        print(f"📋 Summary Response:")
        print(response.content)
        print()
        
        # Step 3: Column Analysis
        print("Step 3: Column Analysis")
        print("-" * 50)
        
        response = agent.chat("What columns are in the first sheet?")
        print(f"📊 Column Information:")
        print(response.content)
        print()
        
        # Step 4: Data Analysis
        print("Step 4: Data Analysis")
        print("-" * 50)
        
        response = agent.chat("Analyze the data in the first sheet")
        print(f"🔍 Analysis Results:")
        print(response.content)
        print()
        
        # Step 5: Advanced Operations Demo
        print("Step 5: Advanced Operations Demo")
        print("-" * 50)
        
        # Initialize specialized components
        excel_doc = agent.excel_doc
        data_ops = ExcelDataOperations(excel_doc)
        column_analyzer = ColumnAnalyzer(excel_doc)
        prediction_engine = ExcelPredictionEngine(excel_doc)
        output_handler = ExcelOutputHandler(excel_doc)
        
        # Column analysis
        if excel_doc.sheet_names:
            sheet_name = excel_doc.sheet_names[0]
            print(f"🔍 Analyzing columns in sheet: {sheet_name}")
            
            column_analysis = column_analyzer.analyze_columns(sheet_name)
            if "error" not in column_analysis:
                print(f"📊 Found {column_analysis['total_columns']} columns")
                print(f"📈 Insights: {column_analysis['insights']}")
            else:
                print(f"❌ Column analysis error: {column_analysis['error']}")
            print()
        
        # Step 6: Prediction Demo
        print("Step 6: Prediction Capabilities")
        print("-" * 50)
        
        # Try to predict values for numeric columns
        if excel_doc.sheet_names:
            sheet_name = excel_doc.sheet_names[0]
            df = excel_doc.get_sheet(sheet_name)
            numeric_cols = df.select_dtypes(include=['number']).columns
            
            if len(numeric_cols) > 0:
                target_col = numeric_cols[0]
                print(f"🔮 Predicting values for column: {target_col}")
                
                prediction_result = prediction_engine.predict_time_series(
                    sheet_name, target_col, method="linear", periods=3
                )
                
                if "error" not in prediction_result:
                    print(f"✅ Prediction successful:")
                    print(f"   Method: {prediction_result['method']}")
                    print(f"   Predictions: {prediction_result['predictions']}")
                    print(f"   Trend: {prediction_result['trend']}")
                else:
                    print(f"❌ Prediction error: {prediction_result['error']}")
            else:
                print("ℹ️  No numeric columns found for prediction")
        print()
        
        # Step 7: Data Operations Demo
        print("Step 7: Data Operations Demo")
        print("-" * 50)
        
        if excel_doc.sheet_names:
            sheet_name = excel_doc.sheet_names[0]
            df = excel_doc.get_sheet(sheet_name)
            numeric_cols = df.select_dtypes(include=['number']).columns
            
            if len(numeric_cols) > 0:
                print(f"📊 Performing calculations on sheet: {sheet_name}")
                
                # Sum calculation
                calc_result = data_ops.perform_calculation(sheet_name, "sum", list(numeric_cols))
                if "error" not in calc_result:
                    print(f"✅ Sum calculation successful:")
                    for col, value in calc_result['result'].items():
                        print(f"   {col}: {value:.2f}")
                else:
                    print(f"❌ Calculation error: {calc_result['error']}")
            else:
                print("ℹ️  No numeric columns found for calculations")
        print()
        
        # Step 8: Output and Modification Demo
        print("Step 8: Output and Modification Demo")
        print("-" * 50)
        
        # Create backup
        backup_result = output_handler.create_backup()
        if "error" not in backup_result:
            print(f"✅ Backup created: {backup_result['backup_path']}")
        else:
            print(f"❌ Backup error: {backup_result['error']}")
        
        # Create summary report
        summary_path = "/tmp/excel_summary_report.xlsx"
        summary_result = output_handler.create_summary_report(summary_path)
        if "error" not in summary_result:
            print(f"✅ Summary report created: {summary_result['output_path']}")
            print(f"   Sheets analyzed: {summary_result['sheets_analyzed']}")
            print(f"   Total rows: {summary_result['total_rows']}")
            print(f"   Total columns: {summary_result['total_columns']}")
        else:
            print(f"❌ Summary report error: {summary_result['error']}")
        print()
        
        # Step 9: Chat Interface Demo
        print("Step 9: Interactive Chat Interface Demo")
        print("-" * 50)
        
        demo_questions = [
            "What is the structure of this Excel file?",
            "Show me the first few rows of data",
            "Are there any missing values?",
            "What types of data are in each column?"
        ]
        
        for i, question in enumerate(demo_questions, 1):
            print(f"Q{i}: {question}")
            response = agent.chat(question)
            print(f"A{i}: {response.content[:200]}...")
            if response.python_code:
                print(f"   Python code generated: {len(response.python_code)} characters")
            print()
        
        # Step 10: Streaming Demo
        print("Step 10: Streaming Response Demo")
        print("-" * 50)
        
        print("🔄 Streaming analysis for: 'Analyze the data quality'")
        for chunk in agent.chat_stream("Analyze the data quality"):
            print(f"   {chunk.content.strip()}")
        print()
        
        # Step 11: System Capabilities Summary
        print("Step 11: System Capabilities Summary")
        print("-" * 50)
        
        capabilities = [
            "✅ Excel document parsing and metadata extraction",
            "✅ Natural language query processing",
            "✅ Column type detection and analysis",
            "✅ Data quality assessment",
            "✅ Statistical calculations and aggregations",
            "✅ Time series prediction and forecasting",
            "✅ Data filtering and manipulation",
            "✅ Excel file modification and output",
            "✅ Python code generation for all operations",
            "✅ Backup and versioning support",
            "✅ Multiple export formats (CSV, JSON, Excel)",
            "✅ Comprehensive reporting and documentation"
        ]
        
        for capability in capabilities:
            print(f"   {capability}")
        print()
        
        print("=" * 80)
        print("DEMO COMPLETED SUCCESSFULLY")
        print("=" * 80)
        print()
        print("The Excel Analysis System provides a comprehensive human-in-the-loop")
        print("solution for Excel document analysis, manipulation, and prediction.")
        print("All operations include Python code generation for transparency and")
        print("reproducibility.")
        
        return agent
        
    except Exception as e:
        print(f"❌ Demo failed with error: {str(e)}")
        logger.error(f"Demo error: {str(e)}")
        return None


def demo_specific_features():
    """Demo specific advanced features"""
    
    print("\n" + "=" * 80)
    print("ADVANCED FEATURES DEMO")
    print("=" * 80)
    print()
    
    excel_file = "/Users/adminscalata/Downloads/PYTHON_AGENT/PYTHON_AGENT/68f160d2c9e792bc774c1941.xlsx"
    
    try:
        # Initialize components
        excel_doc = ExcelDocument(excel_file)
        column_analyzer = ColumnAnalyzer(excel_doc)
        prediction_engine = ExcelPredictionEngine(excel_doc)
        output_handler = ExcelOutputHandler(excel_doc)
        
        if not excel_doc.sheet_names:
            print("❌ No sheets found in Excel file")
            return
        
        sheet_name = excel_doc.sheet_names[0]
        print(f"📊 Analyzing sheet: {sheet_name}")
        print()
        
        # Advanced column analysis
        print("1. Advanced Column Analysis")
        print("-" * 30)
        
        column_analysis = column_analyzer.analyze_columns(sheet_name)
        if "error" not in column_analysis:
            print(f"   Total columns: {column_analysis['total_columns']}")
            
            for col_name, col_info in column_analysis['columns'].items():
                print(f"   📋 {col_name}:")
                print(f"      Type: {col_info.get('detected_type', 'unknown')}")
                print(f"      Nulls: {col_info.get('null_percentage', 0):.1f}%")
                print(f"      Unique: {col_info.get('unique_count', 0)}")
                
                suggestions = col_info.get('suggestions', [])
                if suggestions:
                    print(f"      Suggestions: {suggestions[0]}")
                print()
        else:
            print(f"❌ Column analysis error: {column_analysis['error']}")
        
        # Data transformation suggestions
        print("2. Data Transformation Suggestions")
        print("-" * 30)
        
        transformations = column_analyzer.suggest_data_transformations(sheet_name)
        if "error" not in transformations:
            for category, suggestions in transformations['transformations'].items():
                if suggestions:
                    print(f"   {category.title()}:")
                    for suggestion in suggestions:
                        print(f"      • {suggestion}")
                    print()
        else:
            print(f"❌ Transformation suggestions error: {transformations['error']}")
        
        # Prediction capabilities
        print("3. Prediction Capabilities")
        print("-" * 30)
        
        df = excel_doc.get_sheet(sheet_name)
        numeric_cols = df.select_dtypes(include=['number']).columns
        
        if len(numeric_cols) > 0:
            target_col = numeric_cols[0]
            print(f"   🔮 Time series prediction for: {target_col}")
            
            # Linear prediction
            linear_result = prediction_engine.predict_time_series(
                sheet_name, target_col, method="linear", periods=5
            )
            
            if "error" not in linear_result:
                print(f"      Method: {linear_result['method']}")
                print(f"      Predictions: {[f'{p:.2f}' for p in linear_result['predictions']]}")
                print(f"      Trend: {linear_result['trend']}")
                print(f"      R² Score: {linear_result['r2_score']:.3f}")
            else:
                print(f"      ❌ Linear prediction error: {linear_result['error']}")
            
            # Trend analysis
            print(f"   📈 Trend analysis for: {target_col}")
            trend_result = prediction_engine.detect_trends(sheet_name, target_col)
            
            if "error" not in trend_result:
                print(f"      Direction: {trend_result['trend_direction']}")
                print(f"      Strength: {trend_result['trend_strength']:.3f}")
                print(f"      Magnitude: {trend_result['trend_magnitude']:.2f}")
            else:
                print(f"      ❌ Trend analysis error: {trend_result['error']}")
        else:
            print("   ℹ️  No numeric columns available for prediction")
        
        print()
        
        # Output capabilities
        print("4. Output and Export Capabilities")
        print("-" * 30)
        
        # Create backup
        backup_result = output_handler.create_backup("/tmp")
        if "error" not in backup_result:
            print(f"   ✅ Backup created: {backup_result['backup_path']}")
        else:
            print(f"   ❌ Backup error: {backup_result['error']}")
        
        # Export to CSV
        csv_path = "/tmp/excel_export.csv"
        csv_result = output_handler.export_to_csv(sheet_name, csv_path)
        if "error" not in csv_result:
            print(f"   ✅ CSV export: {csv_result['output_path']} ({csv_result['rows']} rows)")
        else:
            print(f"   ❌ CSV export error: {csv_result['error']}")
        
        # Export to JSON
        json_path = "/tmp/excel_export.json"
        json_result = output_handler.export_to_json(sheet_name, json_path)
        if "error" not in json_result:
            print(f"   ✅ JSON export: {json_result['output_path']} ({json_result['rows']} rows)")
        else:
            print(f"   ❌ JSON export error: {json_result['error']}")
        
        print()
        print("✅ Advanced features demo completed successfully!")
        
    except Exception as e:
        print(f"❌ Advanced features demo failed: {str(e)}")
        logger.error(f"Advanced features demo error: {str(e)}")


if __name__ == "__main__":
    print("Starting Excel Analysis System Demo...")
    print()
    
    # Run main demo
    agent = demo_excel_analysis_system()
    
    if agent:
        # Run advanced features demo
        demo_specific_features()
        
        print("\n" + "=" * 80)
        print("DEMO COMPLETION SUMMARY")
        print("=" * 80)
        print()
        print("The Excel Analysis System successfully demonstrated:")
        print("• Complete Excel document parsing and analysis")
        print("• Natural language query processing")
        print("• Advanced column type detection and analysis")
        print("• Statistical calculations and predictions")
        print("• Data manipulation and export capabilities")
        print("• Python code generation for all operations")
        print("• File backup and versioning")
        print("• Multiple output formats")
        print()
        print("The system is ready for production use with comprehensive")
        print("human-in-the-loop capabilities for Excel data analysis.")
    else:
        print("❌ Demo failed - please check the Excel file and try again.")
