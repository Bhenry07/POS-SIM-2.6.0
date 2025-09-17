from pydantic_settings import BaseSettings
from pydantic import Field
from pathlib import Path
from typing import List, Dict, Any
import json

CONFIG_PATH = Path("data/config.json")

class Settings(BaseSettings):
    target_host: str = Field("192.168.1.53")
    target_port: int = Field(8654)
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
        # coerce simple types for safety
        if hasattr(settings, k):
            setattr(settings, k, v)
