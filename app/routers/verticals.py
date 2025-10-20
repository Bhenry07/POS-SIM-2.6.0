from fastapi import APIRouter, HTTPException, Request, UploadFile, File, Depends
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from typing import Dict, Any, List
from app.services.vertical_manager import vertical_manager
from app.services.vm_protection import vm_protection
from app.utils.logger import get_logger
from app.utils.auth import PermissionChecker, get_current_user
from app.models.auth import User
from app.utils.structured_exceptions import (
    StructuredHTTPException, 
    create_validation_error, 
    create_not_found_error, 
    create_system_error
)
from app.utils.error_codes import ErrorCodes
from pathlib import Path
import os
import json

router = APIRouter(prefix="/api/verticals", tags=["verticals"])
logger = get_logger("verticals_api")

# Add template handling for catalog editor
templates = Jinja2Templates(directory="app/templates")

# Terminal automation status tracking
# Format: {vertical_type: {terminal_id: {"status": "running"|"stopped", "task": task_ref, "frequency": seconds}}}
terminal_automation_status: Dict[str, Dict[str, Dict]] = {}

@router.get("/", dependencies=[Depends(PermissionChecker("view_vertical"))])
async def list_verticals():
    """Get all available verticals with summary info"""
    try:
        verticals = []
        for vertical_type in vertical_manager.get_available_verticals():
            summary = vertical_manager.get_vertical_summary(vertical_type)
            verticals.append(summary)
        
        return {"verticals": verticals}
    except Exception as e:
        logger.error(f"Error listing verticals: {e}")
        raise create_system_error(
            ErrorCodes.SERVICE_UNAVAILABLE,
            technical_details=f"Failed to retrieve verticals: {str(e)}",
            custom_message="Unable to load vertical list. Please try again in a moment."
        )

@router.get("/{vertical_type}", dependencies=[Depends(PermissionChecker("view_vertical"))])
async def get_vertical_details(vertical_type: str):
    """Get detailed information for a specific vertical"""
    try:
        config = vertical_manager.load_vertical_config(vertical_type)
        catalog = vertical_manager.load_vertical_catalog(vertical_type)
        
        if not config:
            raise create_not_found_error(
                ErrorCodes.VERTICAL_NOT_FOUND,
                resource_type="vertical",
                resource_id=vertical_type,
                custom_message=f"The vertical '{vertical_type}' could not be found. It may have been deleted or the name is incorrect."
            )
        
        return {
            "config": config.dict() if config else None,
            "catalog": catalog.dict() if catalog else None,
            "summary": vertical_manager.get_vertical_summary(vertical_type)
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting vertical details: {e}")
        raise create_system_error(
            ErrorCodes.SERVICE_UNAVAILABLE,
            technical_details=f"Failed to get details for {vertical_type}: {str(e)}",
            custom_message=f"Unable to load details for vertical '{vertical_type}'. Please try again."
        )

@router.post("/", dependencies=[Depends(PermissionChecker("create_vertical"))])
async def create_vertical(payload: Dict[str, Any]):
    """Create a new vertical configuration"""
    try:
        # Validate required fields
        if not payload.get("vertical_type"):
            raise create_validation_error(
                ErrorCodes.MISSING_REQUIRED_FIELD,
                resource_type="vertical",
                custom_message="Vertical type is required to create a new vertical.",
                technical_details="Missing 'vertical_type' in request payload"
            )
        
        if not payload.get("chain_name"):
            raise create_validation_error(
                ErrorCodes.INVALID_CHAIN_NAME,
                resource_type="vertical",
                resource_id=payload.get("vertical_type"),
                custom_message="Chain name is required when creating a vertical.",
                technical_details="Missing 'chain_name' in request payload"
            )
        
        # Check if vertical already exists
        existing_config = vertical_manager.load_vertical_config(payload.get("vertical_type"))
        if existing_config:
            raise create_validation_error(
                ErrorCodes.DUPLICATE_VERTICAL_NAME,
                resource_type="vertical",
                resource_id=payload.get("vertical_type"),
                custom_message=f"A vertical named '{payload.get('vertical_type')}' already exists."
            )
        
        success = vertical_manager.create_new_vertical(payload)
        if not success:
            raise create_system_error(
                ErrorCodes.PROCESSING_FAILED,
                technical_details="vertical_manager.create_new_vertical() returned False",
                custom_message="Failed to create the vertical due to an internal error. Please try again."
            )
        
        return {"message": "Vertical created successfully", "vertical_type": payload.get("vertical_type")}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating vertical: {e}")
        raise create_system_error(
            ErrorCodes.PROCESSING_FAILED,
            technical_details=f"Failed to create vertical: {str(e)}",
            custom_message="An unexpected error occurred while creating the vertical. Please try again."
        )

@router.put("/{vertical_type}", dependencies=[Depends(PermissionChecker("edit_vertical"))])
async def update_vertical(vertical_type: str, payload: Dict[str, Any]):
    """Update existing vertical configuration"""
    try:
        success = vertical_manager.update_vertical_config(vertical_type, payload)
        if not success:
            raise HTTPException(400, f"Failed to update vertical {vertical_type}")
        
        return {"message": "Vertical updated successfully", "vertical_type": vertical_type}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating vertical: {e}")
        raise HTTPException(500, f"Failed to update {vertical_type}")

@router.get("/{vertical_type}/terminals", dependencies=[Depends(PermissionChecker("view_vertical"))])
async def get_vertical_terminals(vertical_type: str):
    """Get all terminals for a vertical"""
    try:
        config = vertical_manager.load_vertical_config(vertical_type)
        if not config:
            raise HTTPException(404, f"Vertical {vertical_type} not found")
        
        terminals = vertical_manager.get_all_terminals(vertical_type)
        return {
            "vertical_type": vertical_type,
            "chain_name": config.chain_name,
            "base_rtsp_port": config.base_rtsp_port,
            "terminals": [
                {
                    "terminal_id": t.terminal_id,
                    "terminal_name": t.terminal_name,
                    "camera_id": t.camera_id,
                    "rtsp_url": t.rtsp_url,
                    "rtsp_port": t.rtsp_port,
                    "operator_id": t.operator_id,
                    "operator_name": t.operator_name,
                    "site_id": next((s.site_id for s in config.sites for term in s.terminals if term.terminal_id == t.terminal_id), None)
                }
                for t in terminals
            ]
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting terminals: {e}")
        raise HTTPException(500, f"Failed to get terminals for {vertical_type}")

@router.get("/{vertical_type}/catalog", dependencies=[Depends(PermissionChecker("view_vertical"))])
async def get_vertical_catalog(vertical_type: str):
    """Get product catalog for a vertical"""
    try:
        catalog = vertical_manager.load_vertical_catalog(vertical_type)
        if not catalog:
            raise HTTPException(404, f"Catalog for {vertical_type} not found")
        
        return {
            "vertical_type": catalog.vertical_type,
            "chain_name": catalog.chain_name,
            "items": [
                {
                    "sku": item.sku,
                    "name": item.name,
                    "price": item.price,
                    "category": item.category,
                    "description": item.description,
                    "cost": item.cost,
                    "returnable": item.returnable,
                    "exchangeable": item.exchangeable,
                    "age_restricted": item.age_restricted,
                    "loyalty_points": item.loyalty_points
                }
                for item in catalog.items
            ],
            "transaction_patterns": catalog.transaction_patterns,
            "seasonal_multipliers": catalog.seasonal_multipliers,
            "categories": list(set(item.category for item in catalog.items))
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting catalog: {e}")
        raise HTTPException(500, f"Failed to get catalog for {vertical_type}")

@router.post("/generate_terminals", dependencies=[Depends(PermissionChecker("create_vertical"))])
async def generate_terminals(payload: Dict[str, Any]):
    """Generate terminal configurations for a new chain with customizable naming"""
    try:
        chain_name = payload.get("chain_name")
        site_count = int(payload.get("site_count", 1))
        terminals_per_site = int(payload.get("terminals_per_site", 2))
        terminal_naming_per_site = payload.get("terminal_naming_per_site", [])
        
        if not chain_name:
            raise create_validation_error(
                ErrorCodes.INVALID_CHAIN_NAME,
                resource_type="vertical",
                custom_message="Chain name is required to generate terminal configurations.",
                technical_details="Missing 'chain_name' in request payload"
            )
        
        terminals = vertical_manager.generate_terminal_ids(
            chain_name, site_count, terminals_per_site, terminal_naming_per_site
        )
        
        return {
            "chain_name": chain_name,
            "site_count": site_count,
            "terminals_per_site": terminals_per_site,
            "terminal_naming_per_site": terminal_naming_per_site,
            "total_terminals": len(terminals),
            "terminals": terminals
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating terminals: {e}")
        raise HTTPException(500, "Failed to generate terminals")

@router.get("/{vertical_type}/rtsp_urls", dependencies=[Depends(PermissionChecker("view_streams"))])
async def get_vertical_rtsp_urls(vertical_type: str):
    """Get all RTSP URLs for a vertical (for MediaMTX configuration)"""
    try:
        urls = vertical_manager.get_rtsp_urls_for_vertical(vertical_type)
        config = vertical_manager.load_vertical_config(vertical_type)
        
        if not config:
            raise HTTPException(404, f"Vertical {vertical_type} not found")
        
        return {
            "vertical_type": vertical_type,
            "chain_name": config.chain_name,
            "base_rtsp_port": config.base_rtsp_port,
            "rtsp_urls": urls,
            "total_streams": len(urls)
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting RTSP URLs: {e}")
        raise HTTPException(500, f"Failed to get RTSP URLs for {vertical_type}")

    
@router.get("/{vertical_type}/videos", dependencies=[Depends(PermissionChecker("view_streams"))])
async def list_vertical_videos(vertical_type: str):
    """List available videos for a vertical (in data/verticals/<type>/videos)."""
    try:
        base_dir = vertical_manager.verticals_dir / vertical_type / "videos"
        if not base_dir.exists():
            return {"vertical_type": vertical_type, "videos": []}
        videos = [p.name for p in base_dir.iterdir() if p.is_file()]
        return {"vertical_type": vertical_type, "videos": videos}
    except Exception as e:
        logger.error(f"Error listing videos: {e}")
        raise HTTPException(500, f"Failed to list videos for {vertical_type}")

@router.post("/{vertical_type}/videos", dependencies=[Depends(PermissionChecker("configure_streams"))])
async def upload_vertical_video(vertical_type: str, file: UploadFile = File(...)):
    """Upload a video into data/verticals/<type>/videos."""
    try:
        videos_dir = vertical_manager.verticals_dir / vertical_type / "videos"
        videos_dir.mkdir(parents=True, exist_ok=True)
        dest = videos_dir / file.filename
        # Save file in chunks
        with dest.open("wb") as f:
            while True:
                chunk = await file.read(1024 * 1024)
                if not chunk:
                    break
                f.write(chunk)
        return {"message": "uploaded", "filename": file.filename}
    except Exception as e:
        logger.error(f"Error uploading video: {e}")
        raise HTTPException(500, f"Failed to upload video for {vertical_type}")

@router.post("/{vertical_type}/videos/multiple", dependencies=[Depends(PermissionChecker("configure_streams"))])
async def upload_multiple_vertical_videos(vertical_type: str, files: list[UploadFile] = File(...)):
    """Upload multiple videos into data/verticals/<type>/videos."""
    try:
        videos_dir = vertical_manager.verticals_dir / vertical_type / "videos"
        videos_dir.mkdir(parents=True, exist_ok=True)
        
        uploaded_files = []
        failed_files = []
        
        for file in files:
            try:
                dest = videos_dir / file.filename
                # Save file in chunks
                with dest.open("wb") as f:
                    while True:
                        chunk = await file.read(1024 * 1024)
                        if not chunk:
                            break
                        f.write(chunk)
                uploaded_files.append(file.filename)
            except Exception as e:
                logger.error(f"Error uploading video {file.filename}: {e}")
                failed_files.append({"filename": file.filename, "error": str(e)})
        
        return {
            "message": "upload_complete",
            "uploaded_count": len(uploaded_files),
            "failed_count": len(failed_files),
            "uploaded_files": uploaded_files,
            "failed_files": failed_files
        }
    except Exception as e:
        logger.error(f"Error uploading videos: {e}")
        raise HTTPException(500, f"Failed to upload videos for {vertical_type}")

@router.delete("/{vertical_type}/videos/{filename}", dependencies=[Depends(PermissionChecker("configure_streams"))])
async def delete_vertical_video(vertical_type: str, filename: str):
    """Delete a video from data/verticals/<type>/videos."""
    try:
        path = vertical_manager.verticals_dir / vertical_type / "videos" / filename
        if not path.exists():
            raise HTTPException(404, "Video not found")
        path.unlink()
        return {"message": "deleted", "filename": filename}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting video: {e}")
        raise HTTPException(500, f"Failed to delete video for {vertical_type}")

@router.put("/{vertical_type}/catalog", dependencies=[Depends(PermissionChecker("edit_catalog_items"))])
async def update_vertical_catalog(vertical_type: str, catalog_data: Dict[str, Any]):
    """Update the product catalog for a vertical"""
    try:
        success = vertical_manager.update_vertical_catalog(vertical_type, catalog_data)
        if not success:
            raise HTTPException(400, f"Failed to update catalog for {vertical_type}")
        
        return {"message": "Catalog updated successfully", "vertical_type": vertical_type}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating vertical catalog: {e}")
        raise HTTPException(500, f"Failed to update catalog for {vertical_type}")

@router.post("/test-transaction-connection", dependencies=[Depends(PermissionChecker("send_transaction"))])
async def test_transaction_connection(connection_data: Dict[str, Any]):
    """Test a transaction destination connection and send test message"""
    try:
        host = connection_data.get("host", "127.0.0.1")
        port = int(connection_data.get("port", 8080))
        protocol = connection_data.get("protocol", "TCP")
        endpoint = connection_data.get("endpoint", "/api/transactions")
        vertical_type = connection_data.get("vertical_type", "Unknown")
        
        import socket
        import time
        import json
        from datetime import datetime
        
        if protocol.upper() in ["TCP", "HTTP", "HTTPS"]:
            # Test TCP connection
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5.0)
            try:
                result = sock.connect_ex((host, port))
                if result == 0:
                    # Send test message after successful connection
                    test_message = f"{vertical_type.title()} Transaction Test successful - {datetime.now().isoformat()}"
                    
                    if protocol.upper() == "TCP":
                        # Send raw TCP message
                        sock.send(test_message.encode('utf-8'))
                    else:
                        # For HTTP/HTTPS, send as JSON payload
                        test_payload = {
                            "test": True,
                            "message": test_message,
                            "vertical_type": vertical_type,
                            "timestamp": datetime.now().isoformat(),
                            "source": "POS-Sim-UI"
                        }
                        json_data = json.dumps(test_payload).encode('utf-8')
                        
                        # Send HTTP POST request
                        http_request = f"POST {endpoint} HTTP/1.1\r\n"
                        http_request += f"Host: {host}:{port}\r\n"
                        http_request += "Content-Type: application/json\r\n"
                        http_request += f"Content-Length: {len(json_data)}\r\n"
                        http_request += "Connection: close\r\n\r\n"
                        
                        sock.send(http_request.encode('utf-8'))
                        sock.send(json_data)
                    
                    return {
                        "success": True,
                        "message": f"Successfully connected to {host}:{port} and sent test message",
                        "test_message": test_message,
                        "protocol": protocol,
                        "response_time_ms": 50  # Simulated
                    }
                else:
                    raise ConnectionError(f"Cannot connect to {host}:{port}")
            finally:
                sock.close()
        elif protocol.upper() == "UDP":
            # Test UDP connection (send a test packet)
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.settimeout(5.0)
            try:
                test_message = f"{vertical_type.title()} Transaction Test successful - {datetime.now().isoformat()}"
                sock.sendto(test_message.encode('utf-8'), (host, port))
                return {
                    "success": True,
                    "message": f"Test message sent to {host}:{port} via UDP",
                    "test_message": test_message,
                    "protocol": protocol
                }
            finally:
                sock.close()
        else:
            raise ValueError(f"Unsupported protocol: {protocol}")
            
    except Exception as e:
        logger.error(f"Transaction connection test failed: {e}")
        raise HTTPException(400, f"Connection test failed: {str(e)}")

@router.put("/{vertical_type}/transaction-control", dependencies=[Depends(PermissionChecker("edit_vertical"))])
async def update_transaction_control(vertical_type: str, transaction_control: Dict[str, Any]):
    """Update transaction control settings for a vertical"""
    try:
        # Validate vertical type
        if vertical_type not in ["banking", "qsr", "retail"]:
            raise HTTPException(400, "Invalid vertical type")
        
        config_path = os.path.join("data", "verticals", vertical_type, "config.json")
        
        # Read existing config
        if not os.path.exists(config_path):
            raise HTTPException(404, f"Config file not found for {vertical_type}")
        
        with open(config_path, 'r') as f:
            config = json.load(f)
        
        # Update transaction control section
        config["transaction_control"] = transaction_control
        
        # Save updated config
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2)
        
        logger.info(f"Updated transaction control settings for {vertical_type}")
        return {"message": "Transaction control settings updated successfully", "vertical_type": vertical_type}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating transaction control: {e}")
        raise HTTPException(500, f"Failed to update transaction control for {vertical_type}")

@router.put("/{vertical_type}/bad-actors", dependencies=[Depends(PermissionChecker("create_bad_actor_scenarios"))])
async def update_bad_actors(vertical_type: str, bad_actors: Dict[str, Any]):
    """Update bad actors configuration for a vertical"""
    try:
        # Validate vertical type
        if vertical_type not in ["banking", "qsr", "retail"]:
            raise HTTPException(400, "Invalid vertical type")
        
        config_path = os.path.join("data", "verticals", vertical_type, "config.json")
        
        # Read existing config
        if not os.path.exists(config_path):
            raise HTTPException(404, f"Config file not found for {vertical_type}")
        
        with open(config_path, 'r') as f:
            config = json.load(f)
        
        # Update bad actors section
        config["bad_actors"] = bad_actors
        
        # Save updated config
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2)
        
        logger.info(f"Updated bad actors configuration for {vertical_type}")
        return {"message": "Bad actors configuration updated successfully", "vertical_type": vertical_type}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating bad actors: {e}")
        raise HTTPException(500, f"Failed to update bad actors for {vertical_type}")

@router.get("/vm-protection/status", dependencies=[Depends(PermissionChecker("view_system_resources"))])
async def get_vm_protection_status():
    """Get VM protection monitoring status"""
    try:
        status = vm_protection.get_status_report()
        return {
            "status": "success",
            "vm_protection": status,
            "timestamp": json.loads(json.dumps(status, default=str))
        }
    except Exception as e:
        logger.error(f"Error getting VM protection status: {e}")
        raise HTTPException(500, f"Failed to get VM protection status: {e}")

@router.get("/{vertical_type}/terminal-status", dependencies=[Depends(PermissionChecker("view_vertical"))])
async def get_terminal_status(vertical_type: str):
    """Get the current automation status for all terminals in a vertical"""
    try:
        # Initialize status dict for this vertical if it doesn't exist
        if vertical_type not in terminal_automation_status:
            terminal_automation_status[vertical_type] = {}
        
        # Build response without the task objects (they can't be serialized)
        terminals_status = {}
        for terminal_id, terminal_info in terminal_automation_status.get(vertical_type, {}).items():
            terminals_status[terminal_id] = {
                "status": terminal_info.get("status", "stopped"),
                "frequency": terminal_info.get("frequency"),
                "last_transaction": terminal_info.get("last_transaction")
            }
        
        return {
            "vertical_type": vertical_type,
            "terminals": terminals_status
        }
    except Exception as e:
        logger.error(f"Error getting terminal status: {e}")
        raise HTTPException(500, f"Failed to get terminal status for {vertical_type}")

@router.post("/{vertical_type}/terminals/{terminal_id}/start-transactions", dependencies=[Depends(PermissionChecker("send_transaction"))])
async def start_terminal_transactions(vertical_type: str, terminal_id: str):
    """Start transaction automation for a specific terminal"""
    try:
        # Validate vertical type
        if vertical_type not in ["banking", "qsr", "retail"]:
            raise HTTPException(400, "Invalid vertical type")
        
        # Load vertical config
        config_path = os.path.join("data", "verticals", vertical_type, "config.json")
        if not os.path.exists(config_path):
            raise HTTPException(404, f"Config file not found for {vertical_type}")
        
        with open(config_path, 'r') as f:
            config = json.load(f)
        
        # Find the terminal
        terminal_found = False
        for site in config.get("sites", []):
            for terminal in site.get("terminals", []):
                if terminal["terminal_id"] == terminal_id:
                    terminal_found = True
                    break
            if terminal_found:
                break
        
        if not terminal_found:
            raise HTTPException(404, f"Terminal {terminal_id} not found in {vertical_type}")
        
        # Get transaction control settings
        transaction_control = config.get("transaction_control", {})
        terminal_control = transaction_control.get("terminal_control", {}).get(terminal_id, {})
        
        # Use terminal-specific frequency or default
        frequency_seconds = terminal_control.get("frequency_override") or transaction_control.get("frequency", {}).get("base_seconds", 300)
        
        # Start transaction automation for this terminal
        from app.services.automation.random_transaction import send_random_transaction
        import asyncio
        
        # Create a simple background task to send transactions
        # This is a basic implementation - you might want to use a proper task queue
        async def send_periodic_transactions():
            while True:
                try:
                    await send_random_transaction([terminal_id], 1, 5, None, vertical_type)
                    await asyncio.sleep(frequency_seconds)
                except Exception as e:
                    logger.error(f"Error sending transaction for {terminal_id}: {e}")
                    break
        
        # Start the background task (note: this is simplified, in production use proper task management)
        task = asyncio.create_task(send_periodic_transactions())
        
        # Track the terminal status
        if vertical_type not in terminal_automation_status:
            terminal_automation_status[vertical_type] = {}
        terminal_automation_status[vertical_type][terminal_id] = {
            "status": "running",
            "task": task,
            "frequency": frequency_seconds,
            "last_transaction": None
        }
        
        logger.info(f"Started transaction automation for terminal {terminal_id} in {vertical_type}")
        return {
            "message": f"Transaction automation started for terminal {terminal_id}",
            "terminal_id": terminal_id,
            "vertical_type": vertical_type,
            "frequency_seconds": frequency_seconds
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error starting terminal transactions: {e}")
        raise HTTPException(500, f"Failed to start transactions for terminal {terminal_id}")

@router.post("/{vertical_type}/terminals/{terminal_id}/stop-transactions", dependencies=[Depends(PermissionChecker("send_transaction"))])
async def stop_terminal_transactions(vertical_type: str, terminal_id: str):
    """Stop transaction automation for a specific terminal"""
    try:
        # Cancel the running task if it exists
        if (vertical_type in terminal_automation_status and 
            terminal_id in terminal_automation_status[vertical_type]):
            terminal_info = terminal_automation_status[vertical_type][terminal_id]
            if "task" in terminal_info and terminal_info["task"]:
                terminal_info["task"].cancel()
            
            # Update status to stopped
            terminal_automation_status[vertical_type][terminal_id]["status"] = "stopped"
        
        logger.info(f"Stopped transaction automation for terminal {terminal_id} in {vertical_type}")
        return {
            "message": f"Transaction automation stopped for terminal {terminal_id}",
            "terminal_id": terminal_id,
            "vertical_type": vertical_type
        }
        
    except Exception as e:
        logger.error(f"Error stopping terminal transactions: {e}")
        raise HTTPException(500, f"Failed to stop transactions for terminal {terminal_id}")

@router.post("/{vertical_type}/terminals/{terminal_id}/update-frequency", dependencies=[Depends(PermissionChecker("edit_automation"))])
async def update_terminal_frequency(vertical_type: str, terminal_id: str, request: Request):
    """Update the transaction frequency for a specific terminal"""
    try:
        body = await request.json()
        frequency_seconds = body.get("frequency")
        
        if not frequency_seconds or frequency_seconds < 1:
            raise HTTPException(400, "Frequency must be at least 1 second")
        
        # Update the frequency in the status tracker
        if (vertical_type in terminal_automation_status and 
            terminal_id in terminal_automation_status[vertical_type]):
            terminal_automation_status[vertical_type][terminal_id]["frequency"] = frequency_seconds
            
            # If terminal is running, restart it with new frequency
            terminal_info = terminal_automation_status[vertical_type][terminal_id]
            if terminal_info["status"] == "running":
                # Cancel existing task
                if "task" in terminal_info and terminal_info["task"]:
                    terminal_info["task"].cancel()
                
                # Start new task with updated frequency
                from app.services.automation.random_transaction import send_random_transaction
                import asyncio
                
                async def send_periodic_transactions():
                    while True:
                        try:
                            await send_random_transaction([terminal_id], 1, 5, None, vertical_type)
                            await asyncio.sleep(frequency_seconds)
                        except Exception as e:
                            logger.error(f"Error sending transaction for {terminal_id}: {e}")
                            break
                
                task = asyncio.create_task(send_periodic_transactions())
                terminal_automation_status[vertical_type][terminal_id]["task"] = task
        else:
            # Terminal not currently tracked, just note the frequency
            if vertical_type not in terminal_automation_status:
                terminal_automation_status[vertical_type] = {}
            terminal_automation_status[vertical_type][terminal_id] = {
                "status": "stopped",
                "task": None,
                "frequency": frequency_seconds,
                "last_transaction": None
            }
        
        logger.info(f"Updated frequency for terminal {terminal_id} in {vertical_type} to {frequency_seconds} seconds")
        return {
            "message": f"Frequency updated for terminal {terminal_id}",
            "terminal_id": terminal_id,
            "vertical_type": vertical_type,
            "frequency_seconds": frequency_seconds
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating terminal frequency: {e}")
        raise HTTPException(500, f"Failed to update frequency for terminal {terminal_id}")


# Advanced Configuration Endpoints
@router.get("/{vertical_type}/advanced-config", dependencies=[Depends(PermissionChecker("view_vertical"))])
async def get_advanced_config(vertical_type: str):
    """Get advanced configuration settings for a vertical"""
    try:
        config = vertical_manager.get_vertical_config(vertical_type)
        
        # Extract or create advanced configuration section
        advanced_config = config.get("advanced_settings", {
            "api_settings": {
                "webhook_url": "",
                "webhook_enabled": False,
                "webhook_authentication": {
                    "type": "none",  # none, bearer_token, api_key, basic_auth
                    "bearer_token": "",
                    "api_key": "",
                    "basic_username": "",
                    "basic_password": ""
                },
                "webhook_events": ["transaction_start", "transaction_complete", "terminal_status_change"],
                "retry_attempts": 3,
                "timeout_seconds": 30
            },
            "custom_fields": {
                "enabled": False,
                "fields": [
                    {"name": "employee_id", "type": "string", "required": False, "default": ""},
                    {"name": "department", "type": "select", "options": ["Electronics", "Clothing", "Grocery"], "default": ""},
                    {"name": "discount_code", "type": "string", "required": False, "default": ""}
                ]
            },
            "data_export": {
                "auto_export_enabled": False,
                "export_format": "json",  # json, csv, xml
                "export_destination": "local",  # local, ftp, sftp, webhook
                "export_schedule": "daily",  # hourly, daily, weekly
                "export_path": "/exports/",
                "retention_days": 30
            },
            "integration": {
                "external_pos_system": {
                    "enabled": False,
                    "system_type": "generic",  # generic, square, stripe, toast
                    "api_endpoint": "",
                    "api_key": "",
                    "sync_enabled": False
                },
                "database_sync": {
                    "enabled": False,
                    "connection_string": "",
                    "sync_interval": 300,  # seconds
                    "tables": ["transactions", "products", "customers"]
                }
            },
            "performance": {
                "max_concurrent_transactions": 10,
                "transaction_buffer_size": 100,
                "memory_limit_mb": 512,
                "log_level": "INFO",
                "enable_profiling": False
            },
            "security": {
                "encrypt_data": True,
                "require_ssl": True,
                "allowed_ips": [],
                "rate_limiting": {
                    "enabled": False,
                    "requests_per_minute": 60
                }
            }
        })
        
        return {"advanced_config": advanced_config}
        
    except Exception as e:
        logger.error(f"Error getting advanced config for {vertical_type}: {e}")
        raise create_system_error(
            ErrorCodes.SERVICE_UNAVAILABLE,
            technical_details=f"Failed to get advanced config: {str(e)}",
            custom_message="Unable to load advanced configuration. Please try again."
        )


@router.put("/{vertical_type}/advanced-config", dependencies=[Depends(PermissionChecker("edit_vertical"))])
async def update_advanced_config(vertical_type: str, advanced_config: Dict[str, Any]):
    """Update advanced configuration settings for a vertical"""
    try:
        # Get current config
        config = vertical_manager.get_vertical_config(vertical_type)
        
        # Update advanced settings section
        config["advanced_settings"] = advanced_config
        
        # Save updated config
        vertical_manager.save_vertical_config(vertical_type, config)
        
        logger.info(f"Updated advanced config for vertical {vertical_type}")
        return {
            "message": f"Advanced configuration updated for {vertical_type}",
            "success": True
        }
        
    except Exception as e:
        logger.error(f"Error updating advanced config for {vertical_type}: {e}")
        raise create_system_error(
            ErrorCodes.SERVICE_UNAVAILABLE,
            technical_details=f"Failed to update advanced config: {str(e)}",
            custom_message="Unable to save advanced configuration. Please try again."
        )


@router.post("/{vertical_type}/test-webhook", dependencies=[Depends(PermissionChecker("edit_vertical"))])
async def test_webhook(vertical_type: str, webhook_config: Dict[str, Any]):
    """Test webhook configuration"""
    try:
        import requests
        import time
        
        webhook_url = webhook_config.get("webhook_url")
        if not webhook_url:
            raise HTTPException(400, "Webhook URL is required")
        
        # Prepare test payload
        test_payload = {
            "event": "test",
            "vertical_type": vertical_type,
            "timestamp": int(time.time()),
            "data": {
                "message": "This is a test webhook from POS Simulator",
                "source": "pos-sim-ui"
            }
        }
        
        # Prepare headers based on authentication
        headers = {"Content-Type": "application/json"}
        auth_config = webhook_config.get("webhook_authentication", {})
        auth_type = auth_config.get("type", "none")
        
        if auth_type == "bearer_token" and auth_config.get("bearer_token"):
            headers["Authorization"] = f"Bearer {auth_config['bearer_token']}"
        elif auth_type == "api_key" and auth_config.get("api_key"):
            headers["X-API-Key"] = auth_config["api_key"]
        
        # Make the request
        timeout = webhook_config.get("timeout_seconds", 30)
        
        if auth_type == "basic_auth" and auth_config.get("basic_username"):
            auth = (auth_config["basic_username"], auth_config.get("basic_password", ""))
            response = requests.post(webhook_url, json=test_payload, headers=headers, timeout=timeout, auth=auth)
        else:
            response = requests.post(webhook_url, json=test_payload, headers=headers, timeout=timeout)
        
        # Check response
        success = 200 <= response.status_code < 300
        
        return {
            "success": success,
            "status_code": response.status_code,
            "response_body": response.text[:500],  # Limit response size
            "message": "Webhook test successful" if success else f"Webhook test failed with status {response.status_code}"
        }
        
    except requests.exceptions.Timeout:
        return {
            "success": False,
            "message": "Webhook test failed: Request timed out"
        }
    except requests.exceptions.ConnectionError:
        return {
            "success": False,
            "message": "Webhook test failed: Could not connect to the webhook URL"
        }
    except Exception as e:
        logger.error(f"Error testing webhook for {vertical_type}: {e}")
        return {
            "success": False,
            "message": f"Webhook test failed: {str(e)}"
        }