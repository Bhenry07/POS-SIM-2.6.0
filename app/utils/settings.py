from pydantic_settings import BaseSettings
from pydantic import Field
from pathlib import Path
import json

CONFIG_PATH = Path("data/config.json")

class AppSettings(BaseSettings):
    # --- existing fields ---
    target_host: str = "192.168.1.53"
    target_port: int = 8654
    message_format: str = "TEXT"     # TEXT | JSON | MNR_JSON
    line_timestamp: str = "EPOCH"    # EPOCH | ISO | NONE
    target_proto: str = "TCP"        # TCP | UDP
    history_retention: int = 5000
    rate_tps: int = 5

    # POS identity (make sure these exist!)
    site_id: str = "1"
    terminal_id: str = "Register1"
    operator: str = "1000"
    operator_name: str = "Joe"

    # NEW: legacy translator compatibility toggle
    translator_compat: bool = False

settings = AppSettings()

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

class Settings(BaseSettings):
    # --- Network defaults ---
    target_host: str = Field("127.0.0.1")
    target_port: int = Field(8654)
    target_proto: str = Field("TCP")              # <-- default to TCP now
    message_format: str = Field("TEXT")           # TEXT | JSON | MNR_JSON
    line_timestamp: str = Field("EPOCH")

    # --- POS defaults (what you asked for) ---
    site_id: str = Field("1")
    terminal_id: str = Field("Register1")
    operator: str = Field("1000")
    operator_name: str = Field("Joe")

    # --- Simulator defaults ---
    rate_tps: int = Field(5)
    history_retention: int = Field(5000)
    profile_name: str = Field("Default")
    debug_enabled: bool = Field(True)
    log_level: str = Field("INFO")

    translator_compat: bool = False  # NEW: when true, format for legacy translator

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
