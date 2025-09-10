from pydantic_settings import BaseSettings
from pydantic import Field
from pathlib import Path
import json

CONFIG_PATH = Path("data/config.json")


# Only keep required fields
class AppSettings(BaseSettings):
    target_host: str = "192.168.1.53"
    target_port: int = 8654
    message_format: str = "TEXT"     # TEXT | JSON | MNR_JSON
    line_timestamp: str = "EPOCH"    # EPOCH | ISO | NONE
    target_proto: str = "TCP"        # TCP | UDP
    site_id: str = "1"
    terminal_id: str = "Register1"
    operator: str = "1000"
    operator_name: str = "Joe"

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


# Only keep required fields
class Settings(BaseSettings):
    target_host: str = Field("127.0.0.1")
    target_port: int = Field(8654)
    target_proto: str = Field("TCP")
    message_format: str = Field("TEXT")
    line_timestamp: str = Field("EPOCH")
    site_id: str = Field("1")
    terminal_id: str = Field("Register1")
    operator: str = Field("1000")
    operator_name: str = Field("Joe")

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
