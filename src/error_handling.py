"""
Error handling utilities for WorldForge
"""
import traceback
import logging
from typing import Optional, Any, Dict, List
from datetime import datetime


class ErrorHandler:
    """Centralized error handling for WorldForge"""
    
    def __init__(self, log_file: str = "worldforge.log"):
        self.log_file = log_file
        self.setup_logging()
    
    def setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def log_error(self, error: Exception, context: str = "", data: Optional[Dict] = None):
        """Log an error with context"""
        error_msg = f"Error in {context}: {str(error)}"
        self.logger.error(error_msg)
        self.logger.error(traceback.format_exc())
        
        if data:
            self.logger.error(f"Error data: {data}")
    
    def handle_file_error(self, error: Exception, file_path: str, operation: str):
        """Handle file operation errors"""
        context = f"File {operation} for {file_path}"
        self.log_error(error, context)
        
        # Return user-friendly message
        return f"Error {operation} file: {file_path}"
    
    def handle_database_error(self, error: Exception, operation: str, table: str = ""):
        """Handle database operation errors"""
        context = f"Database {operation}"
        if table:
            context += f" on table {table}"
        
        self.log_error(error, context)
        
        # Return user-friendly message
        return f"Database error during {operation}"
    
    def handle_ui_error(self, error: Exception, component: str, action: str):
        """Handle UI operation errors"""
        context = f"UI {action} in {component}"
        self.log_error(error, context)
        
        # Return user-friendly message
        return f"UI error in {component} during {action}"
    
    def handle_validation_error(self, error: Exception, entity_type: str, field: str):
        """Handle validation errors"""
        context = f"Validation error for {entity_type} field {field}"
        self.log_error(error, context)
        
        # Return user-friendly message
        return f"Validation error: {field} is invalid"
    
    def create_error_dialog(self, title: str, message: str, details: str = ""):
        """Create an error dialog"""
        import dearpygui.dearpygui as dpg
        
        def close_dialog():
            dpg.delete_item("error_dialog")
        
        with dpg.window(
            tag="error_dialog",
            label=title,
            modal=True,
            no_close=True,
            width=400,
            height=300
        ):
            dpg.add_text(message)
            if details:
                dpg.add_separator()
                dpg.add_text("Details:")
                dpg.add_text(details, wrap=380)
            dpg.add_separator()
            dpg.add_button(label="OK", callback=close_dialog, width=100)
    
    def safe_execute(self, func, *args, **kwargs):
        """Safely execute a function with error handling"""
        try:
            return func(*args, **kwargs)
        except Exception as e:
            self.log_error(e, f"Safe execute for {func.__name__}")
            return None
    
    def validate_required_fields(self, data: Dict, required_fields: List[str]) -> List[str]:
        """Validate required fields and return missing fields"""
        missing_fields = []
        for field in required_fields:
            if field not in data or not data[field]:
                missing_fields.append(field)
        return missing_fields
    
    def validate_file_path(self, file_path: str) -> bool:
        """Validate file path exists and is accessible"""
        try:
            import os
            return os.path.exists(file_path) and os.access(file_path, os.R_OK)
        except Exception:
            return False
    
    def validate_image_file(self, file_path: str) -> bool:
        """Validate image file format"""
        try:
            from PIL import Image
            with Image.open(file_path) as img:
                return img.format in ['PNG', 'JPEG', 'JPG', 'BMP', 'GIF']
        except Exception:
            return False
    
    def get_error_summary(self) -> str:
        """Get a summary of recent errors"""
        try:
            with open(self.log_file, 'r') as f:
                lines = f.readlines()
                error_lines = [line for line in lines if 'ERROR' in line]
                return f"Recent errors: {len(error_lines)}"
        except Exception:
            return "Error summary not available"


# Global error handler instance
error_handler = ErrorHandler()
