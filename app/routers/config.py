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

# ===== SMTP SETTINGS =====

class SmtpSettings(BaseModel):
    smtp_server: str = ""
    smtp_port: int = 587
    smtp_use_tls: bool = True
    smtp_username: str = ""
    smtp_password: str = ""
    smtp_from_email: str = ""
    smtp_from_name: str = "POS Simulator"
    smtp_test_email: str = ""
    additional_recipients: str = ""
    
    # Alert preferences
    alert_stream_stopped: bool = True
    alert_transaction_stopped: bool = True
    alert_feed_error: bool = True
    alert_terminal_offline: bool = True
    alert_analysis_complete: bool = False
    alert_high_transaction_volume: bool = False
    alert_disk_space_low: bool = True

class SmtpTestRequest(BaseModel):
    recipient: str
    smtp_server: str
    smtp_port: int
    smtp_use_tls: bool
    smtp_username: str
    smtp_password: str
    smtp_from_email: str
    smtp_from_name: str
    additional_recipients: str = ""  # Add additional recipients field

@router.get("/settings/smtp")
def get_smtp_settings():
    """Get current SMTP settings"""
    current = _safe_read(CONFIG_PATH)
    return {
        "smtp_server": current.get("smtp_server", ""),
        "smtp_port": current.get("smtp_port", 587),
        "smtp_use_tls": current.get("smtp_use_tls", True),
        "smtp_username": current.get("smtp_username", ""),
        "smtp_password": current.get("smtp_password", ""),
        "smtp_from_email": current.get("smtp_from_email", ""),
        "smtp_from_name": current.get("smtp_from_name", "POS Simulator"),
        "smtp_test_email": current.get("smtp_test_email", ""),
        "additional_recipients": current.get("additional_recipients", ""),
        
        # Alert preferences with defaults
        "alert_stream_stopped": current.get("alert_stream_stopped", True),
        "alert_transaction_stopped": current.get("alert_transaction_stopped", True),
        "alert_feed_error": current.get("alert_feed_error", True),
        "alert_terminal_offline": current.get("alert_terminal_offline", True),
        "alert_analysis_complete": current.get("alert_analysis_complete", False),
        "alert_high_transaction_volume": current.get("alert_high_transaction_volume", False),
        "alert_disk_space_low": current.get("alert_disk_space_low", True)
    }

@router.post("/settings/smtp")
def save_smtp_settings(settings_data: SmtpSettings):
    """Save SMTP settings"""
    try:
        current = _safe_read(CONFIG_PATH)
        
        # Update SMTP settings
        current["smtp_server"] = settings_data.smtp_server
        current["smtp_port"] = settings_data.smtp_port
        current["smtp_use_tls"] = settings_data.smtp_use_tls
        current["smtp_username"] = settings_data.smtp_username
        current["smtp_password"] = settings_data.smtp_password
        current["smtp_from_email"] = settings_data.smtp_from_email
        current["smtp_from_name"] = settings_data.smtp_from_name
        current["smtp_test_email"] = settings_data.smtp_test_email
        current["additional_recipients"] = settings_data.additional_recipients
        
        # Save alert preferences
        current["alert_stream_stopped"] = settings_data.alert_stream_stopped
        current["alert_transaction_stopped"] = settings_data.alert_transaction_stopped
        current["alert_feed_error"] = settings_data.alert_feed_error
        current["alert_terminal_offline"] = settings_data.alert_terminal_offline
        current["alert_analysis_complete"] = settings_data.alert_analysis_complete
        current["alert_high_transaction_volume"] = settings_data.alert_high_transaction_volume
        current["alert_disk_space_low"] = settings_data.alert_disk_space_low
        
        CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
        CONFIG_PATH.write_text(json.dumps(current, indent=2), encoding="utf-8")
        
        return {"ok": True, "message": "SMTP settings saved successfully"}
    except Exception as e:
        raise HTTPException(500, f"Failed to save SMTP settings: {e}")

@router.post("/settings/smtp/test")
async def test_smtp_connection(test_request: SmtpTestRequest):
    """Test SMTP connection by sending a test email"""
    import smtplib
    from email.mime.text import MIMEText
    from email.mime.multipart import MIMEMultipart
    from datetime import datetime
    
    try:
        # Validate required fields
        if not test_request.smtp_server:
            raise HTTPException(400, "SMTP server is required")
        if not test_request.smtp_from_email:
            raise HTTPException(400, "From email is required")
        if not test_request.recipient:
            raise HTTPException(400, "Recipient email is required")
        
        # Build recipient list: primary + additional recipients
        recipients = [test_request.recipient]
        if test_request.additional_recipients:
            additional_emails = [email.strip() for email in test_request.additional_recipients.split(",") if email.strip()]
            recipients.extend(additional_emails)
        
        all_recipients = ", ".join(recipients)
        
        # Debug logging
        print(f"\n📧 EMAIL SEND DEBUG:")
        print(f"  Primary recipient: {test_request.recipient}")
        print(f"  Additional recipients input: '{test_request.additional_recipients}'")
        print(f"  Parsed recipient list: {recipients}")
        print(f"  Total recipients: {len(recipients)}")
        
        # Create test email
        msg = MIMEMultipart()
        msg['From'] = f"{test_request.smtp_from_name} <{test_request.smtp_from_email}>"
        msg['To'] = all_recipients
        msg['Subject'] = "POS Simulator - SMTP Test Email"
        
        body = f"""
        <html>
          <body style="font-family: Arial, sans-serif; padding: 20px;">
            <h2 style="color: #00AEEF;">SMTP Connection Test Successful</h2>
            <p>This is a test email from the POS Simulator system.</p>
            <p><strong>Configuration Details:</strong></p>
            <ul>
              <li>SMTP Server: {test_request.smtp_server}</li>
              <li>SMTP Port: {test_request.smtp_port}</li>
              <li>TLS Enabled: {test_request.smtp_use_tls}</li>
              <li>From: {test_request.smtp_from_name} &lt;{test_request.smtp_from_email}&gt;</li>
              <li>Recipients: {len(recipients)} ({all_recipients})</li>
              <li>Test Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</li>
            </ul>
            <p style="color: #666; margin-top: 30px; font-size: 12px;">
              If you received this email, your SMTP settings are configured correctly.
            </p>
          </body>
        </html>
        """
        
        msg.attach(MIMEText(body, 'html'))
        
        # Connect and send
        if test_request.smtp_use_tls:
            server = smtplib.SMTP(test_request.smtp_server, test_request.smtp_port)
            server.starttls()
        else:
            server = smtplib.SMTP(test_request.smtp_server, test_request.smtp_port)
        
        if test_request.smtp_username and test_request.smtp_password:
            server.login(test_request.smtp_username, test_request.smtp_password)
        
        # Send to all recipients explicitly
        server.sendmail(test_request.smtp_from_email, recipients, msg.as_string())
        server.quit()
        
        return {
            "ok": True,
            "message": f"Test email sent successfully to {len(recipients)} recipient(s): {all_recipients}"
        }
        
    except smtplib.SMTPAuthenticationError:
        raise HTTPException(401, "SMTP authentication failed. Check username and password.")
    except smtplib.SMTPConnectError:
        raise HTTPException(503, f"Could not connect to SMTP server {test_request.smtp_server}:{test_request.smtp_port}")
    except Exception as e:
        raise HTTPException(500, f"SMTP test failed: {str(e)}")
