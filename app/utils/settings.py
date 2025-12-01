import os, sys
from pydantic_settings import BaseSettings
from pydantic import Field
from pathlib import Path
from typing import List, Dict, Any
import json

def get_base_dir():
    """Get the base directory for the application"""
    if getattr(sys, 'frozen', False):
        return Path(os.getcwd())
    else:
        return Path(__file__).parent.parent.parent

CONFIG_PATH = get_base_dir() / "data" / "config.json"

class Settings(BaseSettings):
    target_host: str = Field("192.168.1.53")
    target_port: int = Field(1003)  # Changed from 8654 to 1003 for recorder
    target_proto: str = Field("TCP")
    message_format: str = Field("TEXT")
    line_timestamp: str = Field("EPOCH")
    site_id: str = Field("1")
    terminal_id: str = Field("Register1")
    operator: str = Field("1000")
    operator_name: str = Field("Joe")
    terminals: List[Dict[str, Any]] = Field(default_factory=list)  # Array of terminal configurations
    # Diagnostics/Audit
    write_troubleshoot_json: bool = Field(False, description="If true, write TROUBLESHOOT.json audit files per transaction")
    audit_enabled: bool = True  # Controls transaction file storing
    save_text_messages: bool = Field(False, description="If true, save transaction text messages to data/outgoing folder")
    # Development Mode
    dev_mode: bool = Field(False, description="Enable development mode - bypasses authentication for testing")
    dev_user_email: str = Field("brandon.henry@example.com", description="Email of user to auto-login as in dev mode")

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()

def _read_user_cfg() -> dict:
    if CONFIG_PATH.exists():
        try:
            return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}

def reload_settings_from_disk():
    """Apply persisted overrides to the in-memory settings singleton."""
    overrides = _read_user_cfg()
    for k, v in overrides.items():
        # Skip dev_mode - it should only be set via .env file
        if k == "dev_mode":
            continue
        # coerce simple types for safety
        if hasattr(settings, k):
            setattr(settings, k, v)
