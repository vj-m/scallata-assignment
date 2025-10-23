"""
Excel Output Handler

Handles Excel file modification, output generation, and file operations.
Provides comprehensive Excel file manipulation capabilities with backup and versioning.
"""

import logging
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Tuple, Union
from datetime import datetime
import os
import shutil
from pathlib import Path
import warnings

warnings.filterwarnings('ignore', category=FutureWarning)

logger = logging.getLogger(__name__)


class ExcelOutputHandler:
    """Handles Excel file output and modifications"""
    
    def __init__(self, excel_doc):
        self.doc = excel_doc
        self.logger = logging.getLogger(f"{__name__}.ExcelOutputHandler")
        self.modifications = []
        self.backup_path = None
    
    def create_backup(self, backup_dir: str = None) -> Dict[str, Any]:
        """
        Create a backup of the original Excel file
        
        Args:
            backup_dir: Directory to store backup (if None, uses same directory as original)
            
        Returns:
            Dictionary with backup information
        """
        try:
            original_path = Path(self.doc.file_path)
            
            if backup_dir is None:
                backup_dir = original_path.parent
            else:
                backup_dir = Path(backup_dir)
                backup_dir.mkdir(parents=True, exist_ok=True)
            
            # Create backup filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_filename = f"{original_path.stem}_backup_{timestamp}{original_path.suffix}"
            backup_path = backup_dir / backup_filename
            
            # Copy the file
            shutil.copy2(original_path, backup_path)
            self.backup_path = str(backup_path)
            
            self.logger.info(f"Backup created: {backup_path}")
            
            return {
                "success": True,
                "backup_path": str(backup_path),
                "original_path": str(original_path),
                "backup_size": os.path.getsize(backup_path),
                "created_at": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error creating backup: {str(e)}")
            return {"error": f"Backup creation error: {str(e)}"}
    
    def save_modified_excel(self, output_path: str, include_metadata: bool = True) -> Dict[str, Any]:
        """
        Save the modified Excel file
        
        Args:
            output_path: Path where to save the modified file
            include_metadata: Whether to include modification metadata
            
        Returns:
            Dictionary with save results
        """
        try:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Create Excel writer
            with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
                for sheet_name, df in self.doc.sheets.items():
                    # Write the sheet
                    df.to_excel(writer, sheet_name=sheet_name, index=False)
                    
                    # Add metadata sheet if requested
                    if include_metadata and self.modifications:
                        self._add_metadata_sheet(writer)
            
            # Log the save operation
            self.modifications.append({
                "type": "save",
                "timestamp": datetime.now().isoformat(),
                "output_path": str(output_path),
                "sheets_saved": list(self.doc.sheets.keys())
            })
            
            self.logger.info(f"Excel file saved: {output_path}")
            
            return {
                "success": True,
                "output_path": str(output_path),
                "sheets_saved": list(self.doc.sheets.keys()),
                "file_size": os.path.getsize(output_path),
                "modifications_count": len(self.modifications)
            }
            
        except Exception as e:
            self.logger.error(f"Error saving Excel file: {str(e)}")
            return {"error": f"Save error: {str(e)}"}
    
    def add_new_sheet(self, sheet_name: str, data: pd.DataFrame, position: int = None) -> Dict[str, Any]:
        """
        Add a new sheet to the Excel file
        
        Args:
            sheet_name: Name of the new sheet
            data: DataFrame to add
            position: Position to insert the sheet (if None, adds at the end)
            
        Returns:
            Dictionary with operation results
        """
        try:
            if sheet_name in self.doc.sheets:
                return {"error": f"Sheet '{sheet_name}' already exists"}
            
            # Add the sheet
            self.doc.sheets[sheet_name] = data.copy()
            
            # Update sheet names
            if position is None:
                self.doc.sheet_names.append(sheet_name)
            else:
                self.doc.sheet_names.insert(position, sheet_name)
            
            # Log the modification
            self.modifications.append({
                "type": "add_sheet",
                "timestamp": datetime.now().isoformat(),
                "sheet_name": sheet_name,
                "rows": len(data),
                "columns": len(data.columns)
            })
            
            self.logger.info(f"Added new sheet: {sheet_name}")
            
            return {
                "success": True,
                "sheet_name": sheet_name,
                "rows": len(data),
                "columns": len(data.columns),
                "python_code": self._generate_add_sheet_code(sheet_name, data)
            }
            
        except Exception as e:
            self.logger.error(f"Error adding sheet: {str(e)}")
            return {"error": f"Add sheet error: {str(e)}"}
    
    def modify_sheet(self, sheet_name: str, modifications: Dict[str, Any]) -> Dict[str, Any]:
        """
        Modify an existing sheet
        
        Args:
            sheet_name: Name of the sheet to modify
            modifications: Dictionary of modifications to apply
            
        Returns:
            Dictionary with modification results
        """
        try:
            if sheet_name not in self.doc.sheets:
                return {"error": f"Sheet '{sheet_name}' not found"}
            
            df = self.doc.sheets[sheet_name].copy()
            original_shape = df.shape
            
            # Apply modifications
            for mod_type, mod_data in modifications.items():
                if mod_type == "add_column":
                    df = self._add_column(df, mod_data)
                elif mod_type == "remove_column":
                    df = self._remove_column(df, mod_data)
                elif mod_type == "rename_column":
                    df = self._rename_column(df, mod_data)
                elif mod_type == "filter_rows":
                    df = self._filter_rows(df, mod_data)
                elif mod_type == "sort_data":
                    df = self._sort_data(df, mod_data)
                elif mod_type == "update_values":
                    df = self._update_values(df, mod_data)
            
            # Update the sheet
            self.doc.sheets[sheet_name] = df
            
            # Log the modification
            self.modifications.append({
                "type": "modify_sheet",
                "timestamp": datetime.now().isoformat(),
                "sheet_name": sheet_name,
                "original_shape": original_shape,
                "new_shape": df.shape,
                "modifications": list(modifications.keys())
            })
            
            self.logger.info(f"Modified sheet: {sheet_name}")
            
            return {
                "success": True,
                "sheet_name": sheet_name,
                "original_shape": original_shape,
                "new_shape": df.shape,
                "modifications_applied": list(modifications.keys()),
                "python_code": self._generate_modify_sheet_code(sheet_name, modifications)
            }
            
        except Exception as e:
            self.logger.error(f"Error modifying sheet: {str(e)}")
            return {"error": f"Modify sheet error: {str(e)}"}
    
    def _add_column(self, df: pd.DataFrame, column_data: Dict[str, Any]) -> pd.DataFrame:
        """Add a new column to the DataFrame"""
        column_name = column_data["name"]
        column_values = column_data.get("values")
        column_formula = column_data.get("formula")
        
        if column_values is not None:
            df[column_name] = column_values
        elif column_formula is not None:
            # Simple formula evaluation (in practice, you'd need a proper formula parser)
            if column_formula == "sum_numeric":
                numeric_cols = df.select_dtypes(include=[np.number]).columns
                df[column_name] = df[numeric_cols].sum(axis=1)
            elif column_formula == "mean_numeric":
                numeric_cols = df.select_dtypes(include=[np.number]).columns
                df[column_name] = df[numeric_cols].mean(axis=1)
            else:
                # Default to zero
                df[column_name] = 0
        
        return df
    
    def _remove_column(self, df: pd.DataFrame, column_data: Dict[str, Any]) -> pd.DataFrame:
        """Remove a column from the DataFrame"""
        column_name = column_data["name"]
        if column_name in df.columns:
            df = df.drop(columns=[column_name])
        return df
    
    def _rename_column(self, df: pd.DataFrame, column_data: Dict[str, Any]) -> pd.DataFrame:
        """Rename a column in the DataFrame"""
        old_name = column_data["old_name"]
        new_name = column_data["new_name"]
        
        if old_name in df.columns:
            df = df.rename(columns={old_name: new_name})
        
        return df
    
    def _filter_rows(self, df: pd.DataFrame, filter_data: Dict[str, Any]) -> pd.DataFrame:
        """Filter rows in the DataFrame"""
        column = filter_data["column"]
        condition = filter_data["condition"]
        value = filter_data["value"]
        
        if column in df.columns:
            if condition == "equals":
                df = df[df[column] == value]
            elif condition == "greater_than":
                df = df[df[column] > value]
            elif condition == "less_than":
                df = df[df[column] < value]
            elif condition == "contains":
                df = df[df[column].astype(str).str.contains(str(value), na=False)]
        
        return df
    
    def _sort_data(self, df: pd.DataFrame, sort_data: Dict[str, Any]) -> pd.DataFrame:
        """Sort the DataFrame"""
        column = sort_data["column"]
        ascending = sort_data.get("ascending", True)
        
        if column in df.columns:
            df = df.sort_values(by=column, ascending=ascending)
        
        return df
    
    def _update_values(self, df: pd.DataFrame, update_data: Dict[str, Any]) -> pd.DataFrame:
        """Update values in the DataFrame"""
        column = update_data["column"]
        condition = update_data["condition"]
        old_value = update_data.get("old_value")
        new_value = update_data["new_value"]
        
        if column in df.columns:
            if condition == "replace_all":
                df[column] = new_value
            elif condition == "replace_where":
                df.loc[df[column] == old_value, column] = new_value
        
        return df
    
    def _add_metadata_sheet(self, writer):
        """Add a metadata sheet with modification history"""
        metadata_data = []
        
        for i, mod in enumerate(self.modifications):
            metadata_data.append({
                "Modification #": i + 1,
                "Type": mod["type"],
                "Timestamp": mod["timestamp"],
                "Details": str(mod.get("sheet_name", "")) + " " + str(mod.get("modifications", ""))
            })
        
        metadata_df = pd.DataFrame(metadata_data)
        metadata_df.to_excel(writer, sheet_name="Modification_History", index=False)
    
    def export_to_csv(self, sheet_name: str, output_path: str) -> Dict[str, Any]:
        """
        Export a sheet to CSV format
        
        Args:
            sheet_name: Name of the sheet to export
            output_path: Path for the CSV file
            
        Returns:
            Dictionary with export results
        """
        try:
            if sheet_name not in self.doc.sheets:
                return {"error": f"Sheet '{sheet_name}' not found"}
            
            df = self.doc.sheets[sheet_name]
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            df.to_csv(output_path, index=False)
            
            self.logger.info(f"Exported sheet to CSV: {output_path}")
            
            return {
                "success": True,
                "sheet_name": sheet_name,
                "output_path": str(output_path),
                "rows": len(df),
                "columns": len(df.columns),
                "file_size": os.path.getsize(output_path)
            }
            
        except Exception as e:
            self.logger.error(f"Error exporting to CSV: {str(e)}")
            return {"error": f"CSV export error: {str(e)}"}
    
    def export_to_json(self, sheet_name: str, output_path: str, orient: str = "records") -> Dict[str, Any]:
        """
        Export a sheet to JSON format
        
        Args:
            sheet_name: Name of the sheet to export
            output_path: Path for the JSON file
            orient: JSON orientation (records, index, values, etc.)
            
        Returns:
            Dictionary with export results
        """
        try:
            if sheet_name not in self.doc.sheets:
                return {"error": f"Sheet '{sheet_name}' not found"}
            
            df = self.doc.sheets[sheet_name]
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            df.to_json(output_path, orient=orient, date_format='iso')
            
            self.logger.info(f"Exported sheet to JSON: {output_path}")
            
            return {
                "success": True,
                "sheet_name": sheet_name,
                "output_path": str(output_path),
                "orient": orient,
                "rows": len(df),
                "columns": len(df.columns),
                "file_size": os.path.getsize(output_path)
            }
            
        except Exception as e:
            self.logger.error(f"Error exporting to JSON: {str(e)}")
            return {"error": f"JSON export error: {str(e)}"}
    
    def create_summary_report(self, output_path: str) -> Dict[str, Any]:
        """
        Create a comprehensive summary report
        
        Args:
            output_path: Path for the summary report
            
        Returns:
            Dictionary with report creation results
        """
        try:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Create summary data
            summary_data = []
            
            for sheet_name, df in self.doc.sheets.items():
                summary_data.append({
                    "Sheet Name": sheet_name,
                    "Rows": len(df),
                    "Columns": len(df.columns),
                    "Numeric Columns": len(df.select_dtypes(include=[np.number]).columns),
                    "Text Columns": len(df.select_dtypes(include=['object']).columns),
                    "Null Values": df.isnull().sum().sum(),
                    "Memory Usage (MB)": df.memory_usage(deep=True).sum() / 1024 / 1024
                })
            
            summary_df = pd.DataFrame(summary_data)
            
            # Save summary report
            with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
                summary_df.to_excel(writer, sheet_name="Summary", index=False)
                
                # Add detailed analysis for each sheet
                for sheet_name, df in self.doc.sheets.items():
                    # Basic statistics
                    numeric_cols = df.select_dtypes(include=[np.number]).columns
                    if len(numeric_cols) > 0:
                        stats_df = df[numeric_cols].describe()
                        stats_df.to_excel(writer, sheet_name=f"{sheet_name}_Stats")
                    
                    # Data types
                    dtype_df = pd.DataFrame({
                        "Column": df.columns,
                        "Data Type": df.dtypes.astype(str),
                        "Null Count": df.isnull().sum(),
                        "Unique Count": df.nunique()
                    })
                    dtype_df.to_excel(writer, sheet_name=f"{sheet_name}_Types", index=False)
            
            self.logger.info(f"Created summary report: {output_path}")
            
            return {
                "success": True,
                "output_path": str(output_path),
                "sheets_analyzed": len(self.doc.sheets),
                "total_rows": sum(len(df) for df in self.doc.sheets.values()),
                "total_columns": sum(len(df.columns) for df in self.doc.sheets.values())
            }
            
        except Exception as e:
            self.logger.error(f"Error creating summary report: {str(e)}")
            return {"error": f"Summary report error: {str(e)}"}
    
    def _generate_add_sheet_code(self, sheet_name: str, data: pd.DataFrame) -> str:
        """Generate Python code for adding a sheet"""
        return f"""
# Add new sheet '{sheet_name}'
import pandas as pd

# Create new sheet data
new_sheet_data = pd.DataFrame({data.to_dict('records')})

# Add to Excel file
with pd.ExcelWriter('output_file.xlsx', engine='openpyxl', mode='a') as writer:
    new_sheet_data.to_excel(writer, sheet_name='{sheet_name}', index=False)

print(f"Added sheet '{sheet_name}' with {{len(data)}} rows and {{len(data.columns)}} columns")
"""
    
    def _generate_modify_sheet_code(self, sheet_name: str, modifications: Dict[str, Any]) -> str:
        """Generate Python code for sheet modifications"""
        code = f"""
# Modify sheet '{sheet_name}'
import pandas as pd

# Load the Excel file
excel_file = pd.ExcelFile('{self.doc.file_path}')
df = pd.read_excel(excel_file, sheet_name='{sheet_name}')

# Apply modifications
"""
        
        for mod_type, mod_data in modifications.items():
            if mod_type == "add_column":
                code += f"df['{mod_data['name']}'] = {mod_data.get('values', [0] * len(df))}\n"
            elif mod_type == "remove_column":
                code += f"df = df.drop(columns=['{mod_data['name']}'])\n"
            elif mod_type == "rename_column":
                code += f"df = df.rename(columns={{'{mod_data['old_name']}': '{mod_data['new_name']}'}})\n"
            elif mod_type == "filter_rows":
                code += f"df = df[df['{mod_data['column']}'] {mod_data['condition']} {mod_data['value']}]\n"
            elif mod_type == "sort_data":
                code += f"df = df.sort_values(by='{mod_data['column']}', ascending={mod_data.get('ascending', True)})\n"
        
        code += f"""
# Save modified sheet
df.to_excel('modified_{sheet_name}.xlsx', index=False)
print(f"Modified sheet '{sheet_name}' with {{len(df)}} rows and {{len(df.columns)}} columns")
"""
        
        return code
    
    def get_modification_history(self) -> List[Dict[str, Any]]:
        """Get the complete modification history"""
        return self.modifications.copy()
    
    def clear_modifications(self):
        """Clear the modification history"""
        self.modifications = []
        self.logger.info("Modification history cleared")
    
    def restore_from_backup(self) -> Dict[str, Any]:
        """
        Restore the Excel file from backup
        
        Returns:
            Dictionary with restore results
        """
        try:
            if self.backup_path is None or not os.path.exists(self.backup_path):
                return {"error": "No backup available or backup file not found"}
            
            # Copy backup to original location
            shutil.copy2(self.backup_path, self.doc.file_path)
            
            # Reload the document
            self.doc = type(self.doc)(self.doc.file_path)
            
            self.logger.info(f"Restored from backup: {self.backup_path}")
            
            return {
                "success": True,
                "restored_from": self.backup_path,
                "restored_at": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error restoring from backup: {str(e)}")
            return {"error": f"Restore error: {str(e)}"}
