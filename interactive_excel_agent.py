#!/usr/bin/env python3
"""
Interactive Excel Analysis Agent

A simple interactive script to run and interact with the Excel Analysis System.
This provides a command-line interface for asking questions about Excel data.
"""

import sys
import os
from pathlib import Path

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from excel_agent import create_excel_agent
from excel_parser import ExcelDocument


def print_banner():
    """Print the system banner"""
    print("=" * 80)
    print("🤖 EXCEL ANALYSIS SYSTEM - INTERACTIVE MODE")
    print("=" * 80)
    print()
    print("Welcome to the Excel Analysis System!")
    print("Ask questions about your Excel data in natural language.")
    print("Type 'help' for available commands, 'quit' to exit.")
    print()


def print_help():
    """Print help information"""
    print("\n📚 AVAILABLE COMMANDS:")
    print("-" * 50)
    print("📊 Document Analysis:")
    print("  • 'summary' - Show document overview")
    print("  • 'columns' - List all columns and their types")
    print("  • 'structure' - Show data structure and dimensions")
    print()
    print("🔍 Data Analysis:")
    print("  • 'analyze [sheet]' - Analyze specific sheet")
    print("  • 'missing values' - Check for missing data")
    print("  • 'statistics' - Show statistical summary")
    print()
    print("🧮 Calculations:")
    print("  • 'sum [columns]' - Calculate sum of columns")
    print("  • 'average [columns]' - Calculate average of columns")
    print("  • 'correlation' - Show correlations between numeric columns")
    print()
    print("🔮 Predictions:")
    print("  • 'predict [column]' - Predict future values")
    print("  • 'trend [column]' - Analyze trend in data")
    print("  • 'forecast [column]' - Generate forecast")
    print()
    print("📝 Data Operations:")
    print("  • 'create column [name] with formula [formula]' - Add new column")
    print("  • 'filter [condition]' - Filter data based on condition")
    print("  • 'sort by [column]' - Sort data by column")
    print()
    print("💾 File Operations:")
    print("  • 'backup' - Create backup of current file")
    print("  • 'export csv [filename]' - Export to CSV")
    print("  • 'export json [filename]' - Export to JSON")
    print("  • 'save [filename]' - Save modified Excel file")
    print()
    print("🛠️ System Commands:")
    print("  • 'help' - Show this help message")
    print("  • 'info' - Show system information")
    print("  • 'quit' or 'exit' - Exit the system")
    print()


def print_system_info(agent):
    """Print system information"""
    doc_info = agent.get_document_info()
    print("\n📊 SYSTEM INFORMATION:")
    print("-" * 50)
    print(f"📁 File: {Path(doc_info['file_path']).name}")
    print(f"📋 Sheets: {doc_info['summary']['metadata']['sheet_count']}")
    print(f"📊 Total Rows: {doc_info['summary']['metadata']['total_rows']}")
    print(f"📈 Total Columns: {doc_info['summary']['metadata']['total_columns']}")
    print(f"💬 Session Messages: {doc_info['session_history_length']}")
    print()


def interactive_mode():
    """Run the interactive mode"""
    print_banner()
    
    # Get Excel file path
    excel_file = input("📁 Enter path to Excel file (or press Enter for default): ").strip()
    if not excel_file:
        excel_file = "/Users/adminscalata/Downloads/PYTHON_AGENT/PYTHON_AGENT/68f160d2c9e792bc774c1941.xlsx"
    
    # Check if file exists
    if not os.path.exists(excel_file):
        print(f"❌ Error: File '{excel_file}' not found!")
        return
    
    try:
        # Initialize the Excel Analysis Agent
        print("🔄 Initializing Excel Analysis Agent...")
        agent = create_excel_agent(excel_file)
        print("✅ Excel Analysis Agent ready!")
        print()
        
        # Show system information
        print_system_info(agent)
        
        # Interactive loop
        while True:
            try:
                # Get user input
                user_input = input("🤖 Ask about your Excel data: ").strip()
                
                if not user_input:
                    continue
                
                # Handle special commands
                if user_input.lower() in ['quit', 'exit', 'q']:
                    print("\n👋 Goodbye! Thanks for using the Excel Analysis System!")
                    break
                
                elif user_input.lower() == 'help':
                    print_help()
                    continue
                
                elif user_input.lower() == 'info':
                    print_system_info(agent)
                    continue
                
                # Process the question
                print("\n🔄 Processing your question...")
                response = agent.chat(user_input)
                
                # Display response
                print(f"\n📊 Response:")
                print("-" * 50)
                print(response.content)
                
                # Show Python code if available
                if response.python_code:
                    print(f"\n🐍 Generated Python Code:")
                    print("-" * 50)
                    print("```python")
                    print(response.python_code)
                    print("```")
                
                # Show metadata if available
                if response.metadata:
                    print(f"\n📈 Analysis Details:")
                    print(f"  • Type: {response.metadata.get('analysis_type', 'unknown')}")
                    print(f"  • Execution Time: {response.metadata.get('execution_time', 0):.2f}s")
                    print(f"  • Session Length: {response.metadata.get('session_length', 0)}")
                
                print("\n" + "=" * 80)
                
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye! Thanks for using the Excel Analysis System!")
                break
            except Exception as e:
                print(f"\n❌ Error: {str(e)}")
                print("Please try again or type 'help' for available commands.")
    
    except Exception as e:
        print(f"❌ Failed to initialize Excel Analysis Agent: {str(e)}")
        print("Please check that the Excel file is valid and try again.")


def demo_mode():
    """Run demo mode with predefined questions"""
    print("🎬 DEMO MODE - Running predefined questions")
    print("=" * 80)
    
    excel_file = "/Users/adminscalata/Downloads/PYTHON_AGENT/PYTHON_AGENT/68f160d2c9e792bc774c1941.xlsx"
    
    try:
        # Initialize agent
        print("🔄 Initializing Excel Analysis Agent...")
        agent = create_excel_agent(excel_file)
        print("✅ Excel Analysis Agent ready!")
        print()
        
        # Demo questions
        demo_questions = [
            "Show me a summary of this Excel file",
            "What columns are in the first sheet?",
            "What types of data are in each column?",
            "Are there any missing values?",
            "Show me the first few rows of data",
            "Calculate the sum of all numeric columns",
            "What is the structure of this data?",
            "Create a backup of this file"
        ]
        
        for i, question in enumerate(demo_questions, 1):
            print(f"Q{i}: {question}")
            print("-" * 50)
            
            response = agent.chat(question)
            print(f"Answer: {response.content}")
            
            if response.python_code:
                print(f"\nPython Code Generated ({len(response.python_code)} characters)")
            
            print("\n" + "=" * 80)
            print()
        
        print("🎉 Demo completed! The system is working correctly.")
        
    except Exception as e:
        print(f"❌ Demo failed: {str(e)}")


def main():
    """Main function"""
    if len(sys.argv) > 1 and sys.argv[1] == 'demo':
        demo_mode()
    else:
        interactive_mode()


if __name__ == "__main__":
    main()
