# app/routers/config.py
from fastapi import APIRouter, HTTPException, Body
from pydantic import BaseModel, RootModel
class TerminalConfig(BaseModel):
    terminal_id: str = ""
    site_id: str = ""
    operator: str = ""
    operator_name: str = ""

class TerminalsList(RootModel[list[TerminalConfig]]):
    pass
from pathlib import Path
import json

from app.utils.settings import settings, CONFIG_PATH, reload_settings_from_disk

router = APIRouter(prefix="/api", tags=["config"])

# Keys we allow to be persisted

# Only allow required fields
_ALLOWED_KEYS = {
    "target_host", "target_port", "target_proto",
    "message_format", "line_timestamp",
    "site_id", "terminal_id", "operator", "operator_name",
    "terminals"
}
@router.get("/config/terminals")
def get_terminals():
    """Return the list of up to 6 terminal configs."""
    persisted = _safe_read(CONFIG_PATH)
    return persisted.get("terminals", [])

@router.put("/config/terminals")
def put_terminals(terminals: TerminalsList = Body(...)):
    """Replace the list of terminal configs (max 6)."""
    terminals_list = terminals.root
    print("[DEBUG] Received terminals payload:", terminals_list)
    if not isinstance(terminals_list, list) or len(terminals_list) > 6:
        raise HTTPException(400, "terminals must be a list of up to 6 configs")
    current = _safe_read(CONFIG_PATH)
    # Convert TerminalConfig objects to dicts
    current["terminals"] = [t.model_dump() for t in terminals_list]
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    CONFIG_PATH.write_text(json.dumps(current, indent=2), encoding="utf-8")
    reload_settings_from_disk()
    return {"ok": True, "terminals": current["terminals"]}

@router.delete("/config/terminals/{idx}")
def delete_terminal(idx: int):
    """Delete a terminal config by index."""
    current = _safe_read(CONFIG_PATH)
    terminals = current.get("terminals", [])
    if not (0 <= idx < len(terminals)):
        raise HTTPException(404, "Terminal index out of range")
    terminals.pop(idx)
    current["terminals"] = terminals
    CONFIG_PATH.write_text(json.dumps(current, indent=2), encoding="utf-8")
    reload_settings_from_disk()
    return {"ok": True, "terminals": terminals}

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
