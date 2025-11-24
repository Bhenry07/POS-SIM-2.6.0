"""
Debug Configuration
Centralized debug settings and toggles for logging control
"""

import os
from typing import Dict, Set


class DebugConfig:
    """Debug configuration singleton"""
    
    _instance = None
    _initialized = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not self._initialized:
            # Console debug output toggle
            self.debug_console = os.getenv("DEBUG_CONSOLE", "false").lower() == "true"
            
            # Enabled log categories (from environment or default)
            enabled_cats = os.getenv("ENABLED_LOG_CATEGORIES", "error,system,api")
            self.enabled_categories: Set[str] = set(cat.strip() for cat in enabled_cats.split(","))
            
            # Available log categories
            self.available_categories = {
                "ai", "transaction", "video", "analytics", 
                "rtsp", "debug", "error", "system", "api"
            }
            
            # File logging toggle
            self.file_logging = os.getenv("FILE_LOGGING", "true").lower() == "true"
            
            # Print statement debug toggle
            self.debug_print_enabled = os.getenv("DEBUG_PRINT", "false").lower() == "true"
            
            self._initialized = True
    
    def is_category_enabled(self, category: str) -> bool:
        """Check if a log category is enabled"""
        return category in self.enabled_categories
    
    def enable_category(self, category: str) -> bool:
        """Enable a log category"""
        if category in self.available_categories:
            self.enabled_categories.add(category)
            return True
        return False
    
    def disable_category(self, category: str) -> bool:
        """Disable a log category"""
        if category in self.enabled_categories:
            self.enabled_categories.discard(category)
            return True
        return False
    
    def enable_all_categories(self):
        """Enable all log categories"""
        self.enabled_categories = self.available_categories.copy()
    
    def disable_all_categories(self):
        """Disable all log categories (keeps error and system)"""
        self.enabled_categories = {"error", "system"}
    
    def get_status(self) -> Dict:
        """Get current debug configuration status"""
        return {
            "debug_console": self.debug_console,
            "file_logging": self.file_logging,
            "debug_print_enabled": self.debug_print_enabled,
            "enabled_categories": list(self.enabled_categories),
            "available_categories": list(self.available_categories)
        }
    
    def set_console_debug(self, enabled: bool):
        """Toggle console debug output"""
        self.debug_console = enabled
    
    def set_file_logging(self, enabled: bool):
        """Toggle file logging"""
        self.file_logging = enabled
    
    def set_debug_print(self, enabled: bool):
        """Toggle debug print statements"""
        self.debug_print_enabled = enabled
    
    def update_settings(self, settings: Dict):
        """
        Update debug settings from dictionary
        
        Args:
            settings: Dictionary of settings to update
        """
        if "log_level" in settings:
            self.log_level = settings["log_level"]
        
        if "debug_console" in settings:
            self.debug_console = settings["debug_console"]
        
        if "file_logging" in settings:
            self.file_logging = settings["file_logging"]
        
        if "debug_print_enabled" in settings:
            self.debug_print_enabled = settings["debug_print_enabled"]
        
        # Handle category toggles
        for key, value in settings.items():
            if key.startswith("log_category_"):
                category = key.replace("log_category_", "")
                if value:
                    self.enable_category(category)
                else:
                    self.disable_category(category)


# Global instance
debug_config = DebugConfig()

# Initialize log_level if not already set
if not hasattr(debug_config, "log_level"):
    debug_config.log_level = os.getenv("LOG_LEVEL", "basic").lower()
