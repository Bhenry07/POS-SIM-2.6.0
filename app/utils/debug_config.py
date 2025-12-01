"""
Debug Configuration
Centralized debug settings and toggles for logging control
"""

import os
import json
from pathlib import Path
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
            # Define config file path
            self.config_file = Path(__file__).parent.parent.parent / "data" / "debug_config.json"
            
            # Available log categories
            self.available_categories = {
                "ai", "transaction", "video", "analytics", 
                "rtsp", "debug", "error", "system", "api"
            }
            
            # Load from persisted config or use defaults
            self._load_config()
            
            self._initialized = True
    
    def _load_config(self):
        """Load configuration from file or environment variables"""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    self.debug_console = config.get("debug_console", False)
                    self.file_logging = config.get("file_logging", True)
                    self.debug_print_enabled = config.get("debug_print_enabled", False)
                    enabled_cats = config.get("enabled_categories", ["error", "system", "api"])
                    self.enabled_categories: Set[str] = set(enabled_cats)
                    return
            except Exception as e:
                print(f"Warning: Failed to load debug config from {self.config_file}: {e}")
        
        # Fallback to environment variables or defaults
        self.debug_console = os.getenv("DEBUG_CONSOLE", "false").lower() == "true"
        enabled_cats = os.getenv("ENABLED_LOG_CATEGORIES", "error,system,api")
        self.enabled_categories: Set[str] = set(cat.strip() for cat in enabled_cats.split(","))
        self.file_logging = os.getenv("FILE_LOGGING", "true").lower() == "true"
        self.debug_print_enabled = os.getenv("DEBUG_PRINT", "false").lower() == "true"
        
        # Save initial config to file
        self._save_config()
    
    def _save_config(self):
        """Persist configuration to file"""
        try:
            # Ensure data directory exists
            self.config_file.parent.mkdir(parents=True, exist_ok=True)
            
            config = {
                "debug_console": self.debug_console,
                "file_logging": self.file_logging,
                "debug_print_enabled": self.debug_print_enabled,
                "enabled_categories": list(self.enabled_categories)
            }
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2)
        except Exception as e:
            print(f"Warning: Failed to save debug config to {self.config_file}: {e}")
    
    def is_category_enabled(self, category: str) -> bool:
        """Check if a log category is enabled"""
        return category in self.enabled_categories
    
    def enable_category(self, category: str) -> bool:
        """Enable a log category"""
        if category in self.available_categories:
            self.enabled_categories.add(category)
            self._save_config()
            return True
        return False
    
    def disable_category(self, category: str) -> bool:
        """Disable a log category"""
        if category in self.enabled_categories:
            self.enabled_categories.discard(category)
            self._save_config()
            return True
        return False
    
    def enable_all_categories(self):
        """Enable all log categories"""
        self.enabled_categories = self.available_categories.copy()
        self._save_config()
    
    def disable_all_categories(self):
        """Disable all log categories (keeps error and system)"""
        self.enabled_categories = {"error", "system"}
        self._save_config()
    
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
        self._save_config()
    
    def set_file_logging(self, enabled: bool):
        """Toggle file logging"""
        self.file_logging = enabled
        self._save_config()
    
    def set_debug_print(self, enabled: bool):
        """Toggle debug print statements"""
        self.debug_print_enabled = enabled
        self._save_config()
    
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
        
        # Save after bulk update
        self._save_config()


# Global instance
debug_config = DebugConfig()

# Initialize log_level if not already set
if not hasattr(debug_config, "log_level"):
    debug_config.log_level = os.getenv("LOG_LEVEL", "basic").lower()
