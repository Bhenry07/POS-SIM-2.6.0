"""
NVR Configuration Updater
Automatically updates NVR XML config with cameras from POS app vertical configs
"""

import json
import uuid
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import List, Dict

class NVRConfigUpdater:
    """Updates NVR XML configuration with cameras from POS app"""
    
    def __init__(self, app_base_dir: str = None):
        """
        Initialize the updater
        
        Args:
            app_base_dir: Base directory of POS app (defaults to current directory)
        """
        if app_base_dir:
            self.app_base_dir = Path(app_base_dir)
        else:
            self.app_base_dir = Path(__file__).parent
        
        self.verticals_dir = self.app_base_dir / "data" / "verticals"
        self.cameras = []
    
    def load_cameras_from_verticals(self, vertical_types: List[str] = None):
        """
        Load all camera configurations from vertical config files
        
        Args:
            vertical_types: List of vertical types to load (e.g., ['banking', 'retail'])
                           If None, loads all available verticals
        """
        self.cameras = []
        
        # If no specific verticals specified, find all available
        if vertical_types is None:
            vertical_types = [d.name for d in self.verticals_dir.iterdir() 
                            if d.is_dir() and (d / "config.json").exists()]
        
        for vertical_type in vertical_types:
            config_path = self.verticals_dir / vertical_type / "config.json"
            
            if not config_path.exists():
                print(f"⚠️  Config not found: {vertical_type}")
                continue
            
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                
                # Extract cameras from all sites
                for site in config.get("sites", []):
                    for terminal in site.get("terminals", []):
                        camera_info = {
                            "name": terminal.get("terminal_name", terminal.get("terminal_id")),
                            "terminal_id": terminal.get("terminal_id"),
                            "camera_id": terminal.get("camera_id"),
                            "rtsp_url": terminal.get("rtsp_url"),
                            "rtsp_port": terminal.get("rtsp_port", 8554),
                            "site_name": site.get("site_name", ""),
                            "vertical_type": vertical_type,
                            "terminal_type": terminal.get("terminal_type", "Register")
                        }
                        self.cameras.append(camera_info)
                
                print(f"✓ Loaded {len([c for c in self.cameras if c['vertical_type'] == vertical_type])} cameras from {vertical_type}")
                
            except Exception as e:
                print(f"❌ Error loading {vertical_type}: {e}")
        
        print(f"\n📷 Total cameras loaded: {len(self.cameras)}")
        return self.cameras
    
    def generate_camera_xml(self, camera_info: Dict, index: int) -> ET.Element:
        """
        Generate XML element for a single camera
        
        Args:
            camera_info: Dictionary with camera configuration
            index: Camera index number
        
        Returns:
            ET.Element: XML element for the camera
        """
        camera = ET.Element("CAMERA")
        
        # Generate unique UUIDs for this camera
        camera_uuid = str(uuid.uuid4())
        encoder_uuid = str(uuid.uuid4())
        dome_uuid = str(uuid.uuid4())
        
        # Basic camera properties
        ET.SubElement(camera, "UI").set("value", f"{{{camera_uuid},{index}}}")
        ET.SubElement(camera, "ENABLED").set("value", "true")
        ET.SubElement(camera, "LOCKED").set("value", "false")
        ET.SubElement(camera, "NAME").set("value", camera_info["name"])
        ET.SubElement(camera, "BRAND").set("value", "Generic")
        ET.SubElement(camera, "MODEL").set("value", "Generic")
        ET.SubElement(camera, "ADDRESS").set("value", camera_info["rtsp_url"])
        ET.SubElement(camera, "PORT").set("value", "0")
        ET.SubElement(camera, "USER").set("value", "")
        
        # Empty encrypted password (default)
        ET.SubElement(camera, "PASSWD").set("value", 
            "e1ca5639b7eea4506189b27ef05024aa25dfa78ec8b5f04de02c98c5d78a5a764af82b534ae00f9402b2bb4cf39eca4a"
            "5991397d16822ce7171517adee6193bc11fa046b0d7a42ecda6ffd1e1dc079dd892207f939291231a2391ebf7cc134618"
            "de1b7954da14de5c7413e8aa798daf64c55c2142c268b0fdb85fa5452ba8c3ef5ec4992a300b10c586232b6240aec87e"
            "7a674f127dc2ea3f2b9acc53e6c6c6dcbf7d45f3212d9276529db44501c4659ae9a3e52b02dea6aa461c952b4ed17be7"
            "08e22213424de86970ca17201a563e36a7319d6e5a89df4d8f1dd612be5ab150696b6bfb4676abdab2788afeda3597f0"
            "6616ed365377c7426e9464c98d8d399")
        camera.find("PASSWD").set("format", "c01")
        
        ET.SubElement(camera, "SOURCE_NAME").set("value", "")
        ET.SubElement(camera, "SOURCE_CHAN").set("value", "0")
        ET.SubElement(camera, "SHARPNESS").set("value", "0")
        ET.SubElement(camera, "BRIGHTNESS").set("value", "0")
        ET.SubElement(camera, "CONTRAST").set("value", "0")
        ET.SubElement(camera, "DOMEUI").set("value", f"{{{dome_uuid},{index}}}")
        ET.SubElement(camera, "CRITICAL").set("value", "false")
        ET.SubElement(camera, "DP3BI_STREAM_ENABLED").set("value", "false")
        ET.SubElement(camera, "TEXTANALYTICS_PROTOCOL").set("value", "")
        ET.SubElement(camera, "TEXTANALYTICS_USE").set("value", "disabled")
        ET.SubElement(camera, "LIVEONLY_CAMERA").set("value", "false")
        
        # Image properties
        image_props = ET.SubElement(camera, "IMAGEPROPERTIES")
        ET.SubElement(image_props, "CLOCKWISE_ROTATION").set("value", "0")
        ET.SubElement(image_props, "VERTICAL_FLIP").set("value", "false")
        ET.SubElement(image_props, "HORIZONTAL_FLIP").set("value", "false")
        
        # Lens properties
        lens_props = ET.SubElement(camera, "LENSPROPERTIES")
        ET.SubElement(lens_props, "LENS_TYPE").set("value", "")
        ET.SubElement(lens_props, "MOUNTING").set("value", "wall")
        ET.SubElement(lens_props, "VIEWING_MODE").set("value", "ptz")
        
        ET.SubElement(camera, "CAMERADATA").set("value", "")
        ET.SubElement(camera, "SECURE_CONNECTION").set("value", "false")
        
        # Certificate
        certificate = ET.SubElement(camera, "CERTIFICATE")
        ET.SubElement(certificate, "SERIAL").set("value", "0" * 42)
        ET.SubElement(certificate, "ISSUER").set("value", "")
        
        # AI Analytics
        ai_analytics = ET.SubElement(camera, "AIANALYTICS")
        ET.SubElement(ai_analytics, "ENABLED").set("value", "false")
        ET.SubElement(ai_analytics, "AI_MODEL_USED").set("value", "")
        
        ET.SubElement(camera, "ENFORCE_AUTH").set("value", "false")
        
        # Encoders
        encoders = ET.SubElement(camera, "ENCODERS")
        encoder = ET.SubElement(encoders, "ENCODER")
        ET.SubElement(encoder, "UI").set("value", f"{{{encoder_uuid},0}}")
        ET.SubElement(encoder, "NAME").set("value", "Encoder 1")
        ET.SubElement(encoder, "INDEX").set("value", "0")
        ET.SubElement(encoder, "TYPE").set("value", "Device Dependent")
        ET.SubElement(encoder, "RESOLUTION").set("value", "Device Dependent")
        ET.SubElement(encoder, "CLOUD_ENABLED").set("value", "false")
        ET.SubElement(encoder, "URL").set("value", camera_info["rtsp_url"])
        ET.SubElement(encoder, "ADD_INFO").set("value", "0")
        ET.SubElement(encoder, "CODEC").set("value", "Device Dependent")
        ET.SubElement(encoder, "TRANSPORT").set("value", "RTSP/RTP")
        ET.SubElement(encoder, "PORT").set("value", "0")
        ET.SubElement(encoder, "ENCODERDATA").set("value", "")
        
        # Encoder defaults
        defaults = ET.SubElement(encoders, "DEFAULTS")
        ET.SubElement(defaults, "HIGH").set("value", f"{{{encoder_uuid},0}}")
        ET.SubElement(defaults, "MID").set("value", f"{{{encoder_uuid},0}}")
        ET.SubElement(defaults, "LOW").set("value", f"{{{encoder_uuid},0}}")
        
        # Shadow sectors
        shadow_sectors = ET.SubElement(camera, "SHADOWSECTORS")
        ET.SubElement(shadow_sectors, "ENABLED").set("value", "false")
        
        # Import sector
        import_sector = ET.SubElement(camera, "IMPORTSECTOR")
        ET.SubElement(import_sector, "ENABLED").set("value", "false")
        ET.SubElement(import_sector, "ONSCHEDULERCONNECT").set("value", "false")
        ET.SubElement(import_sector, "ONCLIENTCONNECT").set("value", "false")
        
        # Privacy patches and DeePath settings (empty)
        ET.SubElement(camera, "PRIVACYPATCHES")
        ET.SubElement(camera, "DEEPATH_SETTINGS")
        
        return camera
    
    def update_nvr_config(self, nvr_config_path: str, output_path: str = None):
        """
        Update NVR config file with cameras from POS app
        
        Args:
            nvr_config_path: Path to existing NVR config XML file
            output_path: Path for updated config (defaults to adding '_updated' suffix)
        """
        if not self.cameras:
            print("❌ No cameras loaded. Run load_cameras_from_verticals() first.")
            return
        
        # Parse existing XML
        try:
            tree = ET.parse(nvr_config_path)
            root = tree.getroot()
        except Exception as e:
            print(f"❌ Error parsing NVR config: {e}")
            return
        
        # Find the main CAMERAS section (direct child of CONFIGURATION, before SECTORS)
        # Path: /SNAPSHOT/CONFIGURATION/CAMERAS
        config_section = root.find(".//CONFIGURATION")
        if config_section is None:
            print("❌ CONFIGURATION section not found in config")
            return
        
        cameras_section = None
        for child in config_section:
            if child.tag == "CAMERAS":
                cameras_section = child
                break
        
        if cameras_section is None:
            print("❌ Main CAMERAS section not found in CONFIGURATION")
            return
        
        # Clear existing cameras
        cameras_section.clear()
        
        # Add all cameras from POS app
        print(f"\n📝 Adding {len(self.cameras)} cameras to config...")
        for idx, camera_info in enumerate(self.cameras):
            camera_element = self.generate_camera_xml(camera_info, idx)
            cameras_section.append(camera_element)
            print(f"  ✓ Added: {camera_info['name']} ({camera_info['rtsp_url']})")
        
        # Determine output path
        if output_path is None:
            input_path = Path(nvr_config_path)
            output_path = input_path.parent / f"{input_path.stem}_updated{input_path.suffix}"
        
        # Save updated XML with proper formatting
        self._save_xml_with_formatting(tree, output_path)
        
        print(f"\n✅ Updated config saved to: {output_path}")
        print(f"📷 Total cameras in config: {len(self.cameras)}")
    
    def _save_xml_with_formatting(self, tree: ET.ElementTree, output_path: str):
        """Save XML with proper indentation"""
        # Convert to string and add proper formatting
        from xml.dom import minidom
        
        xml_str = ET.tostring(tree.getroot(), encoding='unicode')
        dom = minidom.parseString(xml_str)
        pretty_xml = dom.toprettyxml(indent="\t")
        
        # Remove extra blank lines
        lines = [line for line in pretty_xml.split('\n') if line.strip()]
        pretty_xml = '\n'.join(lines)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(pretty_xml)
    
    def print_camera_summary(self):
        """Print summary of loaded cameras"""
        if not self.cameras:
            print("No cameras loaded.")
            return
        
        print("\n" + "="*80)
        print("CAMERA SUMMARY")
        print("="*80)
        
        # Group by vertical
        by_vertical = {}
        for camera in self.cameras:
            vertical = camera['vertical_type']
            if vertical not in by_vertical:
                by_vertical[vertical] = []
            by_vertical[vertical].append(camera)
        
        for vertical, cameras in by_vertical.items():
            print(f"\n{vertical.upper()} ({len(cameras)} cameras):")
            for camera in cameras:
                print(f"  • {camera['name']:40} | {camera['rtsp_url']}")
        
        print("\n" + "="*80)


def main():
    """Main execution function"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Update NVR config with cameras from POS app")
    parser.add_argument("nvr_config", help="Path to NVR XML config file")
    parser.add_argument("-o", "--output", help="Output path for updated config")
    parser.add_argument("-v", "--verticals", nargs="+", 
                       help="Specific verticals to load (default: all)")
    parser.add_argument("-s", "--summary", action="store_true",
                       help="Print camera summary before updating")
    
    args = parser.parse_args()
    
    # Create updater
    updater = NVRConfigUpdater()
    
    # Load cameras
    print("🔍 Loading cameras from POS app...\n")
    updater.load_cameras_from_verticals(args.verticals)
    
    if args.summary or not args.nvr_config:
        updater.print_camera_summary()
    
    if args.nvr_config:
        # Update NVR config
        updater.update_nvr_config(args.nvr_config, args.output)
        print("\n🎉 Done!")


if __name__ == "__main__":
    main()
