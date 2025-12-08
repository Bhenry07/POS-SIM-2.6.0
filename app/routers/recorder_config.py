# app/routers/recorder_config.py
from fastapi import APIRouter, Request, HTTPException, Body, UploadFile, File
from fastapi.responses import HTMLResponse, Response, JSONResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from pathlib import Path
from typing import List, Optional, Dict, Any
import uuid
import json
import xml.etree.ElementTree as ET
from xml.dom import minidom

router = APIRouter(tags=["recorder_config"])
templates = Jinja2Templates(directory="app/templates")

# Global variable to store original XML for 1:1 modification
original_xml_content = None

class CameraConfig(BaseModel):
    name: str
    ip_address: str
    port: int = 80
    username: str = "admin"
    password: str = ""
    rtsp_path: str = "/stream1"
    enabled: bool = True

class DataPortConfig(BaseModel):
    name: str
    port: int
    brand: str = "CustomParser"
    model: str = "Text Capture"
    enabled: bool = True

class RecorderConfigRequest(BaseModel):
    cameras: List[CameraConfig]
    dataports: List[DataPortConfig]

@router.get("/recorder-config-generator", response_class=HTMLResponse)
async def recorder_config_generator(request: Request):
    """Render the recorder config generator page."""
    return templates.TemplateResponse(
        "pages/recorder_config_generator.html",
        {"request": request, "page": "recorder-config-generator"}
    )

@router.get("/api/recorder-config/import-cameras")
async def import_cameras_from_verticals():
    """Import camera configurations from all vertical configs."""
    try:
        cameras = []
        dataports = []
        
        # Read vertical configs
        verticals_path = Path("data/verticals")
        if not verticals_path.exists():
            return JSONResponse({"cameras": [], "dataports": []})
        
        # Track unique ports for dataports
        ports_seen = set()
        
        for vertical_dir in verticals_path.iterdir():
            if not vertical_dir.is_dir():
                continue
                
            config_file = vertical_dir / "config.json"
            if not config_file.exists():
                continue
            
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                
                vertical_type = config.get("vertical_type", vertical_dir.name)
                
                # Process each site and terminal
                for site in config.get("sites", []):
                    for terminal in site.get("terminals", []):
                        rtsp_url = terminal.get("rtsp_url", "")
                        
                        # Extract camera info from RTSP URL
                        # Format: rtsp://127.0.0.1:8554/banking/fnb001_tel1
                        if rtsp_url:
                            parts = rtsp_url.split("://")
                            if len(parts) == 2:
                                host_path = parts[1].split("/", 1)
                                host_port = host_path[0].split(":")
                                
                                ip = host_port[0] if len(host_port) > 0 else "127.0.0.1"
                                port = int(host_port[1]) if len(host_port) > 1 else 554
                                path = "/" + host_path[1] if len(host_path) > 1 else "/stream1"
                                
                                camera = {
                                    "name": terminal.get("terminal_name", terminal.get("terminal_id", "Camera")),
                                    "ip": ip,  # Use "ip" to match frontend expectations
                                    "ip_address": ip,
                                    "port": port,
                                    "username": "admin",
                                    "password": "",
                                    "rtsp_path": path,
                                    "enabled": True,
                                    "terminal_id": terminal.get("terminal_id", ""),
                                    "camera_id": terminal.get("camera_id", "")
                                }
                                cameras.append(camera)
                        
                        # Create dataport for each unique destination port
                        dest_port = terminal.get("destination_port")
                        if dest_port and dest_port not in ports_seen:
                            ports_seen.add(dest_port)
                            dataport = {
                                "name": f"{vertical_type.title()}DataPort",
                                "port": dest_port,
                                "brand": "CustomParser",
                                "model": "Text Capture",
                                "enabled": True
                            }
                            dataports.append(dataport)
            
            except Exception as e:
                print(f"Error reading {config_file}: {e}")
                continue
        
        return JSONResponse({
            "cameras": cameras,
            "dataports": sorted(dataports, key=lambda x: x["port"])
        })
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/api/recorder-config/parse-xml")
async def parse_xml_config(file: UploadFile = File(...)):
    """Parse an existing recorder config XML file and store it for later modification."""
    import traceback
    try:
        content = await file.read()
        print(f"Read {len(content)} bytes from file")
        
        # Store the original XML content globally so we can modify and re-export it
        global original_xml_content
        original_xml_content = content
        
        # Debug: Check file size and first 500 chars
        print(f"📤 File size: {len(content)} bytes")
        print(f"📤 First 200 chars: {content[:200]}")
        
        # Find ALL occurrences of <CAMERAS> in the file
        cameras_occurrences = []
        search_pos = 0
        while True:
            pos = content.find(b'<CAMERAS>', search_pos)
            if pos == -1:
                break
            # Get context before this <CAMERAS> tag to see what section it's in
            context_start = max(0, pos - 150)
            context_end = min(len(content), pos + 600)
            context = content[context_start:context_end]
            cameras_occurrences.append({
                'position': pos,
                'context': context.decode('utf-8', errors='ignore')
            })
            search_pos = pos + 1
        
        print(f"\n📤 Found {len(cameras_occurrences)} <CAMERAS> sections in file:")
        for i, occ in enumerate(cameras_occurrences):
            print(f"\n📤 CAMERAS SECTION #{i+1} at byte position {occ['position']}:")
            print(f"{occ['context']}")
            print("=" * 100)
        
        root = ET.fromstring(content)
        print("XML parsed successfully")
        
        # CRITICAL FIX: Search specifically in CONFIGURATION/CAMERAS, not just any CAMERAS
        cameras_section = root.find("./CONFIGURATION/CAMERAS")
        if cameras_section is not None:
            camera_elems = cameras_section.findall("CAMERA")
            print(f"📤 Uploaded XML has {len(camera_elems)} CAMERA elements")
            if len(camera_elems) > 0:
                first_cam = camera_elems[0]
                children = [child.tag for child in first_cam]
                print(f"📤 First CAMERA children: {children[:15]}")
                
                # Check if NAME exists
                name_elem = first_cam.find("NAME")
                if name_elem is not None:
                    print(f"📤 ✅ NAME element found with value: {name_elem.get('value')}")
                else:
                    print(f"📤 ❌ NAME element NOT FOUND!")
                    # Try to see raw XML of first camera
                    raw_camera_xml = ET.tostring(first_cam, encoding='unicode')[:500]
                    print(f"📤 Raw first camera XML: {raw_camera_xml}")
        
        cameras = []
        dataports = []
        system_config = {}
        network_config = {}
        time_config = {}
        storage_config = {}
        regional_config = {}
        stats_config = {}
        
        def safe_get(element, path, attr="value", default=""):
            """Safely get attribute from XML element."""
            try:
                elem = element.find(path) if path else element
                if elem is not None:
                    return elem.get(attr, default)
                return default
            except:
                return default
        
        def safe_bool(element, path, default=False):
            """Safely get boolean value from XML element."""
            try:
                val = safe_get(element, path)
                return val.lower() == "true" if val else default
            except:
                return default
        
        # Parse system configuration
        system_section = root.find(".//SYSTEM/DESCRIPTION")
        if system_section is not None:
            system_config = {
                "serial": safe_get(system_section, "SERIAL"),
                "name": safe_get(system_section, "NAME"),
                "release": safe_get(system_section, "SOFTWARERELEASE"),
                "execmode": safe_get(system_section, "EXECUTIONMODE"),
                "maxusers": safe_get(system_section, "MAXSYSTEMUSERS"),
                "maxdefinedusers": safe_get(system_section, "MAXDEFINEDUSERS"),
                "motionsamplestime": safe_get(system_section, "MOTIONSAMPLESTIME"),
                "passwdminchar": safe_get(system_section, "PASSWDMINCHAR"),
                "timejumpthreshold": safe_get(system_section, "TIMEJUMPTHRESHOLD"),
                "enabledeepath2": safe_bool(system_section, "ENABLEDEEPATH2"),
                "disablelocalusers": safe_bool(system_section, "DISABLELOCALUSERS"),
                "enablehwcriticalalerts": safe_bool(system_section, "ENABLEHWCRITICALALERTS"),
                "enabletimejumpthreshold": safe_bool(system_section, "ENABLETIMEJUMPTHRESHOLD"),
            }
        
        # Parse network configuration
        network_section = root.find(".//SYSTEM/NETWORK")
        if network_section is not None:
            email_section = network_section.find("EMAIL")
            network_config = {
                "videoport": safe_get(network_section, "VIDEOPORT"),
                "publicaddress": safe_get(network_section, "PUBLICADDRESS"),
                "publicport": safe_get(network_section, "PUBLICPORT"),
                "usedns": safe_bool(network_section, "USEDNS"),
                "useencryptedsockets": safe_bool(network_section, "USEENCRYPTEDSOCKETS"),
                "rtspenable": safe_bool(network_section, "RTSP_ENABLE"),
            }
            if email_section is not None:
                network_config.update({
                    "smtpserver": safe_get(email_section, "SMTPSERVER"),
                    "smtpaddress": safe_get(email_section, "SMTPADDRESS"),
                    "emailuserid": safe_get(email_section, "USERID"),
                    "emailsecurity": safe_get(email_section, "SECURITY"),
                })
        
        # Parse time settings
        time_section = root.find(".//SYSTEM/NVR/TIMESETTINGS")
        if time_section is not None:
            timezone_elem = time_section.find(".//TIMEZONE/NAME")
            timesync_elem = time_section.find(".//TIMESYNC")
            shutdown_elem = root.find(".//SYSTEM/NVR/POWER/SHUTDOWNDELAY")
            
            # Find NTP method by iterating through METHOD elements
            ntp_address = ""
            methods = time_section.findall(".//METHODS/METHOD")
            for method in methods:
                type_elem = method.find("TYPE")
                if type_elem is not None and type_elem.get("value") == "ntp":
                    address_elem = method.find("TYPEDATA/ADDRESS")
                    if address_elem is not None:
                        ntp_address = address_elem.get("value", "")
                    break
            
            time_config = {
                "timezone": safe_get(timezone_elem, None) if timezone_elem is not None else "",
                "syncenabled": safe_bool(timesync_elem, "ENABLED") if timesync_elem is not None else False,
                "syncmethod": safe_get(timesync_elem, "SELECTEDMETHOD") if timesync_elem is not None else "",
                "ntpaddress": ntp_address,
                "ntpenabled": safe_bool(time_section, ".//NTPSERVER/ENABLED"),
                "shutdowndelay": safe_get(shutdown_elem, None) if shutdown_elem is not None else "",
            }
        
        # Parse storage configuration
        storage_section = root.find(".//SYSTEM/NVR")
        if storage_section is not None:
            storage_config = {
                "autodisks": safe_bool(storage_section, "AUTODISKS"),
                "enablesleepmode": safe_bool(storage_section, "ENABLESLEEPMODE"),
                "sleepmodepercentage": safe_get(storage_section, "SLEEPMODEMICROSDARCHIVEPERCENTAGE"),
            }
        
        # Parse regional settings
        regional_section = root.find(".//SYSTEM/REGIONAL_SETTINGS")
        if regional_section is not None:
            regional_config = {
                "autorecording": safe_bool(regional_section, "AUTOMATIC_RECORDING"),
                "seproban": safe_bool(regional_section, "SEPROBAN"),
                "sira": safe_bool(regional_section, "SIRA"),
            }
        
        # Parse statistics
        stats_section = root.find(".//SYSTEM/STATISTICS")
        if stats_section is not None:
            stats_config = {
                "retentiondays": safe_get(stats_section, "RETENTION_DAYS"),
                "samplingsec": safe_get(stats_section, "SAMPLING_SEC"),
            }
        
        # Parse cameras - specifically CONFIGURATION/CAMERAS
        cameras_section = root.find("./CONFIGURATION/CAMERAS")
        if cameras_section is not None:
            for idx, camera_elem in enumerate(cameras_section.findall("CAMERA")):
                try:
                    desc = camera_elem.find("DESCRIPTION")
                    conn = camera_elem.find("CONNECTION")
                    
                    if desc is not None and conn is not None:
                        port_val = safe_get(conn, "PORT", default="554")
                        camera = {
                            "name": safe_get(desc, "NAME", default=f"Camera {idx+1}"),
                            "ip_address": safe_get(conn, "IP", default="192.168.1.100"),
                            "port": int(port_val) if port_val.isdigit() else 554,
                            "username": safe_get(conn, "USERNAME", default="admin"),
                            "password": safe_get(conn, "PASSWORD"),
                            "rtsp_path": safe_get(conn, "RTSPPATH", default="/stream1"),
                            "enabled": safe_bool(desc, "ENABLED", default=True)
                        }
                        cameras.append(camera)
                except Exception as e:
                    print(f"Error parsing camera {idx}: {e}")
                    continue
        
        # Parse dataports
        dataports_section = root.find(".//DATAPORTS")
        if dataports_section is not None:
            for idx, dataport_elem in enumerate(dataports_section.findall("DATAPORT")):
                try:
                    desc = dataport_elem.find("DESCRIPTION")
                    conn_data = dataport_elem.find("CONNECTIONDATA")
                    
                    if desc is not None:
                        # Check connection type (TCP, SERIAL, etc.)
                        connection_type = safe_get(desc, "CONNECTION", default="TCP")
                        
                        # Get port based on connection type
                        if connection_type == "TCP" and conn_data is not None:
                            port_val = safe_get(conn_data, "PORT", default="1000")
                            port_display = int(port_val) if port_val and port_val.isdigit() else 1000
                        elif connection_type == "SERIAL" and conn_data is not None:
                            com_val = safe_get(conn_data, "COM", default="-1")
                            port_display = f"COM{com_val}" if com_val != "-1" else "Serial"
                        else:
                            port_display = "N/A"
                        
                        dataport = {
                            "name": safe_get(desc, "NAME", default=f"DataPort {idx+1}"),
                            "tcp_port": port_display if connection_type == "TCP" else "",
                            "port": port_display,
                            "brand": safe_get(desc, "BRAND", default="CustomParser"),
                            "model": safe_get(desc, "MODEL", default="Text Capture"),
                            "connection_type": connection_type,
                            "enabled": True
                        }
                        dataports.append(dataport)
                except Exception as e:
                    print(f"Error parsing dataport {idx}: {e}")
                    traceback.print_exc()
                    continue
        
        return JSONResponse({
            "cameras": cameras,
            "dataports": dataports,
            "system": system_config,
            "network": network_config,
            "time": time_config,
            "storage": storage_config,
            "regional": regional_config,
            "statistics": stats_config,
        })
    
    except ET.ParseError as e:
        print(f"XML Parse Error: {str(e)}")
        traceback.print_exc()
        raise HTTPException(status_code=400, detail=f"Invalid XML file: {str(e)}")
    except Exception as e:
        print(f"Error parsing XML: {str(e)}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@router.post("/api/recorder-config/save")
async def save_recorder_config(config: Dict[str, Any] = Body(...)):
    """Save changes to the in-memory XML without downloading - updates original_xml_content."""
    global original_xml_content
    
    try:
        if original_xml_content is None:
            raise HTTPException(status_code=400, detail="No XML file uploaded. Please upload an XML file first.")
        
        # Parse the current XML
        root = ET.fromstring(original_xml_content)
        configuration = root.find("CONFIGURATION")
        
        if configuration is None:
            raise HTTPException(status_code=400, detail="Invalid XML structure: missing CONFIGURATION")
        
        # Update cameras
        if "cameras" in config and len(config["cameras"]) > 0:
            print(f"Saving {len(config['cameras'])} cameras to memory")
            cameras_section = configuration.find("./CAMERAS")
            if cameras_section is not None:
                existing_cameras = cameras_section.findall("CAMERA")
                print(f"Found {len(existing_cameras)} existing cameras in XML")
                
                for idx, camera_data in enumerate(config["cameras"]):
                    if idx < len(existing_cameras):
                        camera_elem = existing_cameras[idx]
                        print(f"Saving camera {idx}: {camera_data.get('name', 'Unknown')}")
                        
                        # Update NAME
                        name_elem = camera_elem.find("NAME")
                        if name_elem is not None and "name" in camera_data and camera_data["name"]:
                            name_elem.set("value", camera_data["name"])
                            print(f"  ✅ Name saved: '{camera_data['name']}'")
                        
                        # Update ADDRESS
                        address_elem = camera_elem.find("ADDRESS")
                        if address_elem is not None:
                            if "ip" in camera_data and "port" in camera_data and "rtsp_path" in camera_data:
                                protocol = camera_data.get("protocol", "rtsp")
                                rtsp_url = f"{protocol}://{camera_data['ip']}:{camera_data['port']}{camera_data['rtsp_path']}"
                                address_elem.set("value", rtsp_url)
                                print(f"  Address saved: {rtsp_url}")
                            elif "ip" in camera_data:
                                address_elem.set("value", camera_data["ip"])
                        
                        # Update USER
                        user_elem = camera_elem.find("USER")
                        if user_elem is not None and "username" in camera_data:
                            user_elem.set("value", camera_data["username"])
        
        # Update the in-memory XML
        original_xml_content = ET.tostring(root, encoding='utf-8', xml_declaration=False)
        print("✅ Changes saved to memory successfully")
        
        return JSONResponse(content={"message": "Changes saved successfully"})
        
    except Exception as e:
        import traceback
        print(f"Error saving changes: {str(e)}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error saving changes: {str(e)}")

@router.post("/api/recorder-config/generate")
async def generate_recorder_config(config: Dict[str, Any] = Body(...)):
    """Generate a recorder configuration XML file by modifying the original uploaded XML."""
    try:
        global original_xml_content
        
        print(f"=== Generate Config Called ===")
        print(f"Original XML exists: {original_xml_content is not None}")
        print(f"Number of cameras in request: {len(config.get('cameras', []))}")
        
        # If no original XML was uploaded, return error
        if original_xml_content is None:
            raise HTTPException(status_code=400, detail="No XML file uploaded. Please upload an XML file first using the 'Load XML' button.")
        
        # Parse the original XML
        root = ET.fromstring(original_xml_content)
        configuration = root.find("CONFIGURATION")
        
        if configuration is None:
            raise HTTPException(status_code=400, detail="Invalid XML structure: CONFIGURATION not found")
        
        # Update cameras if provided
        if "cameras" in config and config["cameras"]:
            print(f"Updating {len(config['cameras'])} cameras")
            cameras_section = configuration.find("./CAMERAS")
            if cameras_section is not None:
                # Update each camera by index
                existing_cameras = cameras_section.findall("CAMERA")
                print(f"Found {len(existing_cameras)} existing cameras in XML")
                
                for idx, camera_data in enumerate(config["cameras"]):
                    if idx < len(existing_cameras):
                        camera_elem = existing_cameras[idx]
                        print(f"Updating camera {idx}: {camera_data.get('name', 'Unknown')}")
                        
                        # Debug: print ALL children with their tags and text
                        print(f"  Total children: {len(list(camera_elem))}")
                        for i, child in enumerate(camera_elem):
                            if i < 20:  # Print first 20 children
                                print(f"    Child {i}: tag='{child.tag}', attrib={child.attrib}")
                        
                        # Update NAME (direct child of CAMERA)
                        name_elem = camera_elem.find("NAME")
                        if name_elem is not None:
                            old_name = name_elem.get("value", "")
                            print(f"  Found NAME element with value: '{old_name}'")
                            if "name" in camera_data and camera_data["name"]:
                                name_elem.set("value", camera_data["name"])
                                # Verify the update
                                new_name = name_elem.get("value", "")
                                print(f"  ✅ Name set to: '{new_name}' (was '{old_name}')")
                            else:
                                print(f"  ⚠️ No new name provided in camera_data")
                        else:
                            print(f"  ❌ WARNING: NAME element not found in camera {idx}")
                        
                        # Update ADDRESS (could be IP or full RTSP URL)
                        address_elem = camera_elem.find("ADDRESS")
                        if address_elem is not None:
                            # Build RTSP URL from components if they exist
                            if "ip" in camera_data and "port" in camera_data and "rtsp_path" in camera_data:
                                protocol = camera_data.get("protocol", "rtsp")
                                rtsp_url = f"{protocol}://{camera_data['ip']}:{camera_data['port']}{camera_data['rtsp_path']}"
                                address_elem.set("value", rtsp_url)
                                print(f"  Address: {rtsp_url}")
                            elif "ip" in camera_data:
                                address_elem.set("value", camera_data["ip"])
                                print(f"  Address (IP only): {camera_data['ip']}")
                        
                        # Update USER
                        user_elem = camera_elem.find("USER")
                        if user_elem is not None and "username" in camera_data:
                            user_elem.set("value", camera_data["username"])
                            print(f"  Username: {camera_data['username']}")
        
        # Convert back to XML bytes - preserve original formatting
        xml_bytes = ET.tostring(root, encoding='utf-8', xml_declaration=False)
        
        # Debug: verify the first camera NAME in the final XML
        xml_str = xml_bytes.decode('utf-8')
        if '<NAME value="' in xml_str:
            start_idx = xml_str.find('<NAME value="')
            end_idx = xml_str.find('"', start_idx + 14)
            first_name = xml_str[start_idx + 13:end_idx]
            print(f"🔍 First NAME in final XML: '{first_name}'")
        
        print("XML generation completed successfully")
        print(f"Generated XML size: {len(xml_bytes)} bytes")
        
        return Response(
            content=xml_bytes,
            media_type="application/xml",
            headers={
                "Content-Disposition": "attachment; filename=recorder_config.xml"
            }
        )
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

# Keep the old complex generation logic commented for reference
@router.post("/api/recorder-config/generate-from-scratch")
async def generate_recorder_config_from_scratch(config: RecorderConfigRequest = Body(...)):
    """Generate a NEW recorder configuration XML file from scratch (not preserving original)."""
    try:
        # Create root element
        root = ET.Element("SNAPSHOT")
        configuration = ET.SubElement(root, "CONFIGURATION")
        
        # Add cameras section
        cameras_section = ET.SubElement(configuration, "CAMERAS")
        for idx, camera in enumerate(config.cameras):
            if camera.enabled:
                camera_elem = ET.SubElement(cameras_section, "CAMERA")
                ui_guid = str(uuid.uuid4())
                
                # Add camera UI
                ui = ET.SubElement(camera_elem, "UI")
                ui.set("value", f"{{{ui_guid},{idx}}}")
                
                # Add camera description
                description = ET.SubElement(camera_elem, "DESCRIPTION")
                
                name = ET.SubElement(description, "NAME")
                name.set("value", camera.name)
                
                enabled = ET.SubElement(description, "ENABLED")
                enabled.set("value", "true")
                
                # Add connection details
                connection = ET.SubElement(camera_elem, "CONNECTION")
                
                ip = ET.SubElement(connection, "IP")
                ip.set("value", camera.ip_address)
                
                port = ET.SubElement(connection, "PORT")
                port.set("value", str(camera.port))
                
                username = ET.SubElement(connection, "USERNAME")
                username.set("value", camera.username)
                
                password = ET.SubElement(connection, "PASSWORD")
                password.set("value", camera.password)
                
                rtsp = ET.SubElement(connection, "RTSPPATH")
                rtsp.set("value", camera.rtsp_path)
        
        # Add text insertion section
        textinsertion = ET.SubElement(configuration, "TEXTINSERTION")
        dataports_section = ET.SubElement(textinsertion, "DATAPORTS")
        textsources_section = ET.SubElement(textinsertion, "TEXTSOURCES")
        
        for idx, dataport in enumerate(config.dataports):
            if dataport.enabled:
                # Create dataport
                dataport_elem = ET.SubElement(dataports_section, "DATAPORT")
                dp_guid = str(uuid.uuid4())
                
                dp_ui = ET.SubElement(dataport_elem, "UI")
                dp_ui.set("value", f"{{{dp_guid},{idx}}}")
                
                dp_desc = ET.SubElement(dataport_elem, "DESCRIPTION")
                
                dp_name = ET.SubElement(dp_desc, "NAME")
                dp_name.set("value", dataport.name)
                
                dp_brand = ET.SubElement(dp_desc, "BRAND")
                dp_brand.set("value", dataport.brand)
                
                dp_model = ET.SubElement(dp_desc, "MODEL")
                dp_model.set("value", dataport.model)
                
                dp_protocol = ET.SubElement(dp_desc, "EXPORTEDPROTOCOLNAME")
                dp_protocol.set("value", "Custom")
                
                dp_type = ET.SubElement(dp_desc, "EXPORTEDPROTOCOLTYPE")
                dp_type.set("value", "parsed")
                
                dp_conn = ET.SubElement(dp_desc, "CONNECTION")
                dp_conn.set("value", "TCPSERVER")
                
                # PTS Protocol section
                pts = ET.SubElement(dp_desc, "PTS_PROTOCOL")
                pts_enabled = ET.SubElement(pts, "ENABLED")
                pts_enabled.set("value", "false")
                pts_name = ET.SubElement(pts, "NAME")
                pts_name.set("value", "")
                pts_version = ET.SubElement(pts, "VERSION")
                pts_version.set("value", "")
                pts_auto = ET.SubElement(pts, "AUTOUPDATE")
                pts_auto.set("value", "false")
                pts_raw = ET.SubElement(pts, "ISRAW")
                pts_raw.set("value", "false")
                pts_grammar = ET.SubElement(pts, "GRAMMAR")
                pts_grammar.set("value", "")
                
                # Connection data
                conn_data = ET.SubElement(dataport_elem, "CONNECTIONDATA")
                port_elem = ET.SubElement(conn_data, "PORT")
                port_elem.set("value", str(dataport.port))
                
                # Create corresponding text source
                textsource_elem = ET.SubElement(textsources_section, "TEXTSOURCE")
                ts_guid = str(uuid.uuid4())
                
                ts_ui = ET.SubElement(textsource_elem, "UI")
                ts_ui.set("value", f"{{{ts_guid},{idx}}}")
                
                ts_desc = ET.SubElement(textsource_elem, "DESCRIPTION")
                
                ts_enabled = ET.SubElement(ts_desc, "ENABLED")
                ts_enabled.set("value", "true")
                
                ts_source = ET.SubElement(ts_desc, "SOURCE_UI")
                ts_source.set("value", f"{{{dp_guid},{idx}}}")
                
                ts_name = ET.SubElement(ts_desc, "NAME")
                ts_name.set("value", dataport.name)
                
                ts_title = ET.SubElement(ts_desc, "TITLE")
                ts_title.set("value", "")
                
                ts_prefix = ET.SubElement(ts_desc, "PREFIX")
                ts_prefix.set("value", "")
                
                ts_type = ET.SubElement(ts_desc, "TYPE")
                ts_type.set("value", "Other")
                
                ts_keyword = ET.SubElement(ts_desc, "KEYWORD")
                ts_keyword.set("value", "")
                
                ts_grouptag = ET.SubElement(ts_desc, "GROUPTAG")
                ts_grouptag.set("value", "")
                
                ts_protocol = ET.SubElement(ts_desc, "PROTOCOLDATA")
                ts_protocol.set("value", "")
                
                # Empty cameras element
                ts_cameras = ET.SubElement(textsource_elem, "CAMERAS")
        
        # Add filters and telnet port
        filters = ET.SubElement(textinsertion, "FILTERS")
        telnet = ET.SubElement(textinsertion, "TELNETPORT")
        telnet.set("value", "0")
        
        # Convert to pretty XML string
        xml_str = ET.tostring(root, encoding='unicode')
        dom = minidom.parseString(xml_str)
        pretty_xml = dom.toprettyxml(indent="\t")
        
        # Remove extra blank lines
        lines = [line for line in pretty_xml.split('\n') if line.strip()]
        pretty_xml = '\n'.join(lines)
        
        return Response(
            content=pretty_xml,
            media_type="application/xml",
            headers={
                "Content-Disposition": "attachment; filename=recorder_config.xml"
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
