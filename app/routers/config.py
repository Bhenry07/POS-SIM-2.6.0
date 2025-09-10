# app/routers/config.py
from fastapi import APIRouter, HTTPException
from pathlib import Path
import json

from app.utils.settings import settings, CONFIG_PATH, reload_settings_from_disk

router = APIRouter(prefix="/api", tags=["config"])

# Keys we allow to be persisted
_ALLOWED_KEYS = {
    # network / protocol / formatting
    "target_host", "target_port", "target_proto",
    "message_format", "line_timestamp",
    # POS identity
    "site_id", "terminal_id", "operator", "operator_name",
    # simulator
    "history_retention", "rate_tps",
    # legacy/translator mode
    "translator_compat",
}

_OPTIONS = {
    "target_proto": ["TCP", "UDP"],
    "message_format": ["TEXT", "JSON", "MNR_JSON"],
    "line_timestamp": ["EPOCH", "ISO", "NONE"],
}

def _safe_read(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        # If the file is malformed, ignore it rather than breaking the page
        return {}

def _effective_cfg() -> dict:
    persisted = _safe_read(CONFIG_PATH)
    snap = {k: v for k, v in settings.__dict__.items() if not k.startswith("_")}
    snap.update(persisted)
    return snap

@router.get("/config")
def get_config() -> dict:
    """Effective config = defaults + persisted overrides."""
    return _effective_cfg()

@router.get("/config/options")
def get_config_options() -> dict:
    """Dropdown sources for the settings page."""
    return _OPTIONS

@router.put("/config")
def put_config(update: dict):
    """Persist allowed keys to data/config.json and hot-reload."""
    try:
        current = _safe_read(CONFIG_PATH)
        # Only accept whitelisted keys
        for k, v in update.items():
            if k in _ALLOWED_KEYS:
                current[k] = v
        CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
        CONFIG_PATH.write_text(json.dumps(current, indent=2), encoding="utf-8")

        # Apply to running app
        reload_settings_from_disk()
        return _effective_cfg()
    except Exception as e:
        raise HTTPException(500, f"Failed to save config: {e}")

# Convenience alias if some code tries /api/config/effective
@router.get("/config/effective")
def get_config_effective():
    return get_config()
