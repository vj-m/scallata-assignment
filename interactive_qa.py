#!/usr/bin/env python3
"""
Interactive Excel Question Answering System

A conversational interface for asking questions about Excel data and getting intelligent answers.
"""

import sys
import os
from pathlib import Path

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from excel_qa_system import ExcelQASystem


def print_banner():
    """Print the system banner"""
    print("=" * 80)
    print("🤖 EXCEL QUESTION ANSWERING SYSTEM")
    print("=" * 80)
    print()
    print("Ask intelligent questions about your Excel data!")
    print("The system will analyze your data and provide meaningful answers.")
    print("Type 'help' for example questions, 'quit' to exit.")
    print()


def print_help():
    """Print help with example questions"""
    print("\n📚 EXAMPLE QUESTIONS YOU CAN ASK:")
    print("-" * 50)
    print("📊 **Data Overview:**")
    print("  • 'What is the summary of this data?'")
    print("  • 'How many rows and columns are there?'")
    print("  • 'What columns are available?'")
    print("  • 'Show me the structure of this data'")
    print()
    print("🔍 **Data Analysis:**")
    print("  • 'What are the statistics for numeric columns?'")
    print("  • 'What is the average value for each column?'")
    print("  • 'Show me the highest and lowest values'")
    print("  • 'What trends do you see in the data?'")
    print()
    print("📈 **Specific Insights:**")
    print("  • 'How many missing values are there?'")
    print("  • 'What is the data quality like?'")
    print("  • 'Show me the first 10 rows'")
    print("  • 'What are the most common values?'")
    print()
    print("🔮 **Predictions & Trends:**")
    print("  • 'What trends do you see in the data?'")
    print("  • 'How has the data changed over time?'")
    print("  • 'What patterns can you identify?'")
    print()
    print("💡 **Business Questions:**")
    print("  • 'What insights can you provide about this data?'")
    print("  • 'What should I focus on in this dataset?'")
    print("  • 'Are there any anomalies or outliers?'")
    print()


def interactive_mode():
    """Run the interactive question answering mode"""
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
        # Initialize the Excel QA System
        print("🔄 Initializing Excel Question Answering System...")
        qa_system = ExcelQASystem(excel_file)
        print("✅ Excel QA System ready!")
        print(f"📊 Main data sheet: {qa_system.main_sheet}")
        print(f"📋 Available sheets: {list(qa_system.sheets.keys())}")
        print()
        
        # Interactive loop
        while True:
            try:
                # Get user question
                question = input("❓ Ask a question about your Excel data: ").strip()
                
                if not question:
                    continue
                
                # Handle special commands
                if question.lower() in ['quit', 'exit', 'q']:
                    print("\n👋 Goodbye! Thanks for using the Excel QA System!")
                    break
                
                elif question.lower() == 'help':
                    print_help()
                    continue
                
                # Process the question
                print("\n🔄 Analyzing your question...")
                result = qa_system.answer_question(question)
                
                # Display the answer
                print(f"\n📊 **Answer:**")
                print("-" * 50)
                print(result['answer'])
                
                # Show Python code if available
                if result.get('python_code'):
                    print(f"\n🐍 **Generated Python Code:**")
                    print("-" * 50)
                    print("```python")
                    print(result['python_code'])
                    print("```")
                
                # Show analysis metadata if available
                if result.get('analysis'):
                    analysis = result['analysis']
                    if 'error' not in analysis:
                        print(f"\n📈 **Analysis Details:**")
                        for key, value in analysis.items():
                            if isinstance(value, (int, float)):
                                print(f"  • {key.replace('_', ' ').title()}: {value:,}")
                            else:
                                print(f"  • {key.replace('_', ' ').title()}: {value}")
                
                print("\n" + "=" * 80)
                
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye! Thanks for using the Excel QA System!")
                break
            except Exception as e:
                print(f"\n❌ Error: {str(e)}")
                print("Please try again or type 'help' for example questions.")
    
    except Exception as e:
        print(f"❌ Failed to initialize Excel QA System: {str(e)}")
        print("Please check that the Excel file is valid and try again.")


def demo_mode():
    """Run demo mode with predefined questions"""
    print("🎬 DEMO MODE - Running intelligent questions")
    print("=" * 80)
    
    excel_file = "/Users/adminscalata/Downloads/PYTHON_AGENT/PYTHON_AGENT/68f160d2c9e792bc774c1941.xlsx"
    
    try:
        # Initialize QA system
        print("🔄 Initializing Excel Question Answering System...")
        qa_system = ExcelQASystem(excel_file)
        print("✅ Excel QA System ready!")
        print(f"📊 Main data sheet: {qa_system.main_sheet}")
        print()
        
        # Demo questions
        demo_questions = [
            "What is the summary of this data?",
            "How many rows and columns are there?",
            "What columns are available?",
            "What are the statistics for numeric columns?",
            "How many missing values are there?",
            "What is the data quality like?",
            "Show me the first 10 rows",
            "What trends do you see in the data?",
            "What insights can you provide about this data?"
        ]
        
        for i, question in enumerate(demo_questions, 1):
            print(f"Q{i}: {question}")
            print("-" * 50)
            
            result = qa_system.answer_question(question)
            print(f"Answer: {result['answer']}")
            
            if result.get('python_code'):
                print(f"\nPython Code Generated ({len(result['python_code'])} characters)")
            
            print("\n" + "=" * 80)
            print()
        
        print("🎉 Demo completed! The Excel QA System is working correctly.")
        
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
