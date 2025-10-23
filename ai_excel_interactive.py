#!/usr/bin/env python3
"""
AI-Powered Excel Interactive System

Uses OpenAI API to provide intelligent Excel data analysis, column suggestions,
and automated data improvements.
"""

import sys
import os
from pathlib import Path

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from ai_excel_analyzer import AIExcelAnalyzer, create_ai_excel_analyzer


def print_banner():
    """Print the system banner"""
    print("=" * 80)
    print("🤖 AI-POWERED EXCEL ANALYZER")
    print("=" * 80)
    print()
    print("Uses OpenAI to intelligently analyze your Excel data!")
    print("Get AI insights, column suggestions, and automated improvements.")
    print("Type 'help' for commands, 'quit' to exit.")
    print()


def print_help():
    """Print help with available commands"""
    print("\n📚 AVAILABLE COMMANDS:")
    print("-" * 50)
    print("🔍 **Analysis Commands:**")
    print("  • 'analyze' - Get comprehensive AI analysis")
    print("  • 'insights' - Get business insights")
    print("  • 'quality' - Analyze data quality")
    print("  • 'suggest' - Get column suggestions")
    print()
    print("📊 **Data Commands:**")
    print("  • 'summary' - Show data summary")
    print("  • 'columns' - List all columns")
    print("  • 'sample' - Show sample data")
    print()
    print("🔧 **Improvement Commands:**")
    print("  • 'enhance' - Create enhanced Excel file")
    print("  • 'improve' - Get improvement suggestions")
    print("  • 'fix' - Get data quality fixes")
    print()
    print("💬 **Question Commands:**")
    print("  • Ask any question about your data")
    print("  • 'What insights can you provide?'")
    print("  • 'What columns should I add?'")
    print("  • 'How can I improve this data?'")
    print()


def interactive_mode():
    """Run the interactive AI-powered mode"""
    print_banner()
    
    # Get Excel file path
    excel_file = input("📁 Enter path to Excel file (or press Enter for default): ").strip()
    if not excel_file:
        excel_file = "/Users/adminscalata/Downloads/PYTHON_AGENT/PYTHON_AGENT/68f160d2c9e792bc774c1941.xlsx"
    
    # Check if file exists
    if not os.path.exists(excel_file):
        print(f"❌ Error: File '{excel_file}' not found!")
        return
    
    # Get OpenAI API key
    openai_key = input("🔑 Enter OpenAI API key (or press Enter to use environment variable): ").strip()
    if not openai_key:
        openai_key = None
    
    try:
        # Initialize the AI Excel Analyzer
        print("🔄 Initializing AI Excel Analyzer...")
        analyzer = create_ai_excel_analyzer(excel_file, openai_key)
        print("✅ AI Excel Analyzer ready!")
        print(f"📊 Main data sheet: {analyzer.main_sheet}")
        print(f"📋 Available sheets: {list(analyzer.sheets.keys())}")
        print()
        
        # Interactive loop
        while True:
            try:
                # Get user command
                command = input("🤖 AI Excel Analyzer > ").strip()
                
                if not command:
                    continue
                
                # Handle special commands
                if command.lower() in ['quit', 'exit', 'q']:
                    print("\n👋 Goodbye! Thanks for using the AI Excel Analyzer!")
                    break
                
                elif command.lower() == 'help':
                    print_help()
                    continue
                
                # Process the command
                print("\n🔄 AI is analyzing your request...")
                result = process_command(analyzer, command)
                
                # Display the result
                if result:
                    print(f"\n🤖 **AI Response:**")
                    print("-" * 50)
                    print(result.get('response', 'No response generated'))
                    
                    if result.get('python_code'):
                        print(f"\n🐍 **Generated Python Code:**")
                        print("-" * 50)
                        print("```python")
                        print(result['python_code'])
                        print("```")
                    
                    if result.get('suggestions'):
                        print(f"\n💡 **AI Suggestions:**")
                        for suggestion in result['suggestions']:
                            print(f"  • {suggestion}")
                    
                    if result.get('enhanced_file'):
                        print(f"\n📁 **Enhanced file created:** {result['enhanced_file']}")
                
                print("\n" + "=" * 80)
                
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye! Thanks for using the AI Excel Analyzer!")
                break
            except Exception as e:
                print(f"\n❌ Error: {str(e)}")
                print("Please try again or type 'help' for available commands.")
    
    except Exception as e:
        print(f"❌ Failed to initialize AI Excel Analyzer: {str(e)}")
        print("Please check your OpenAI API key and try again.")


def process_command(analyzer: AIExcelAnalyzer, command: str) -> dict:
    """Process a user command and return the result"""
    command_lower = command.lower()
    
    try:
        if command_lower == 'analyze':
            # Get comprehensive AI analysis
            analysis = analyzer.analyze_with_ai()
            return {
                'response': analysis.get('ai_insights', {}).get('analysis', 'Analysis completed'),
                'python_code': analysis.get('python_code', ''),
                'suggestions': analysis.get('recommendations', [])
            }
        
        elif command_lower == 'insights':
            # Get business insights
            insights = analyzer.get_business_insights()
            return {
                'response': f"Business Insights: {insights.get('insights', [])}",
                'suggestions': insights.get('recommendations', [])
            }
        
        elif command_lower == 'quality':
            # Analyze data quality
            quality = analyzer.improve_data_quality()
            return {
                'response': f"Data Quality Issues: {quality.get('issues', [])}",
                'suggestions': quality.get('improvements', [])
            }
        
        elif command_lower == 'suggest':
            # Get column suggestions
            suggestions = analyzer.suggest_columns()
            return {
                'response': f"AI suggests {len(suggestions)} new columns",
                'suggestions': [f"{col.get('name', 'Unknown')}: {col.get('description', 'No description')}" for col in suggestions]
            }
        
        elif command_lower == 'summary':
            # Show data summary
            main_df = analyzer.sheets[analyzer.main_sheet]
            return {
                'response': f"Data Summary: {main_df.shape[0]} rows, {main_df.shape[1]} columns",
                'suggestions': [f"Columns: {', '.join(main_df.columns)}"]
            }
        
        elif command_lower == 'columns':
            # List all columns
            main_df = analyzer.sheets[analyzer.main_sheet]
            return {
                'response': f"Available columns: {', '.join(main_df.columns)}",
                'suggestions': [f"Total columns: {len(main_df.columns)}"]
            }
        
        elif command_lower == 'sample':
            # Show sample data
            main_df = analyzer.sheets[analyzer.main_sheet]
            return {
                'response': f"Sample data (first 3 rows):\n{main_df.head(3).to_string()}",
                'suggestions': [f"Total rows: {len(main_df)}"]
            }
        
        elif command_lower == 'enhance':
            # Create enhanced Excel file
            enhanced_file = analyzer.create_enhanced_excel()
            return {
                'response': f"Enhanced Excel file created with AI suggestions",
                'enhanced_file': enhanced_file,
                'suggestions': ["Review the enhanced file for AI-suggested improvements"]
            }
        
        elif command_lower == 'improve':
            # Get improvement suggestions
            analysis = analyzer.analyze_with_ai("How can I improve this data?")
            return {
                'response': analysis.get('ai_insights', {}).get('analysis', 'Improvement analysis completed'),
                'suggestions': analysis.get('recommendations', [])
            }
        
        elif command_lower == 'fix':
            # Get data quality fixes
            quality = analyzer.improve_data_quality()
            return {
                'response': f"Data quality fixes: {quality.get('improvements', [])}",
                'suggestions': quality.get('recommendations', [])
            }
        
        else:
            # Treat as a question for AI analysis
            analysis = analyzer.analyze_with_ai(command)
            return {
                'response': analysis.get('ai_insights', {}).get('analysis', 'AI analysis completed'),
                'python_code': analysis.get('python_code', ''),
                'suggestions': analysis.get('recommendations', [])
            }
    
    except Exception as e:
        return {
            'response': f"Error processing command: {str(e)}",
            'suggestions': ["Please try again or type 'help' for available commands"]
        }


def demo_mode():
    """Run demo mode with AI analysis"""
    print("🎬 AI DEMO MODE - Running intelligent analysis")
    print("=" * 80)
    
    excel_file = "/Users/adminscalata/Downloads/PYTHON_AGENT/PYTHON_AGENT/68f160d2c9e792bc774c1941.xlsx"
    
    try:
        # Initialize AI analyzer
        print("🔄 Initializing AI Excel Analyzer...")
        analyzer = create_ai_excel_analyzer(excel_file)
        print("✅ AI Excel Analyzer ready!")
        print(f"📊 Main data sheet: {analyzer.main_sheet}")
        print()
        
        # Demo commands
        demo_commands = [
            "analyze",
            "insights", 
            "quality",
            "suggest",
            "summary"
        ]
        
        for i, command in enumerate(demo_commands, 1):
            print(f"Demo {i}: {command}")
            print("-" * 50)
            
            result = process_command(analyzer, command)
            print(f"Response: {result.get('response', 'No response')}")
            
            if result.get('suggestions'):
                print(f"Suggestions: {result['suggestions']}")
            
            print("\n" + "=" * 80)
            print()
        
        print("🎉 AI Demo completed! The system is working correctly.")
        
    except Exception as e:
        print(f"❌ Demo failed: {str(e)}")
        print("Note: This demo requires a valid OpenAI API key to work fully.")


def main():
    """Main function"""
    if len(sys.argv) > 1 and sys.argv[1] == 'demo':
        demo_mode()
    else:
        interactive_mode()


if __name__ == "__main__":
    main()
