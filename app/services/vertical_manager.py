import json
import os
from pathlib import Path
from typing import Dict, List, Optional
from app.models.verticals import VerticalConfig, VerticalCatalog, VerticalType, TerminalConfig
from app.utils.settings import get_base_dir, settings
from app.utils.enhanced_logger import get_enhanced_logger

logger = get_enhanced_logger("verticals")

class VerticalManager:
    """Manages multi-vertical configurations and operations"""
    
    def __init__(self):
        self.base_dir = get_base_dir()
        self.verticals_dir = self.base_dir / "data" / "verticals"
        self.verticals_dir.mkdir(parents=True, exist_ok=True)
        
        # Cache for loaded configurations
        self._config_cache: Dict[str, VerticalConfig] = {}
        self._catalog_cache: Dict[str, VerticalCatalog] = {}
    
    def get_available_verticals(self) -> List[str]:
        """Get list of available vertical types"""
        verticals = []
        for item in self.verticals_dir.iterdir():
            if item.is_dir() and (item / "config.json").exists():
                verticals.append(item.name)
        return sorted(verticals)
    
    def load_vertical_config(self, vertical_type: str) -> Optional[VerticalConfig]:
        """Load configuration for a specific vertical"""
        if vertical_type in self._config_cache:
            return self._config_cache[vertical_type]
            
        config_path = self.verticals_dir / vertical_type / "config.json"
        if not config_path.exists():
            logger.warning(f"Config not found for vertical: {vertical_type}")
            return None
            
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config_data = json.load(f)
            
            # Validate and create VerticalConfig object
            config = VerticalConfig(**config_data)
            self._config_cache[vertical_type] = config
            return config
            
        except Exception as e:
            logger.error(f"Error loading config for {vertical_type}: {e}")
            return None
    
    def load_vertical_catalog(self, vertical_type: str) -> Optional[VerticalCatalog]:
        """Load product catalog for a specific vertical"""
        if vertical_type in self._catalog_cache:
            return self._catalog_cache[vertical_type]
            
        catalog_path = self.verticals_dir / vertical_type / "catalog.json"
        if not catalog_path.exists():
            logger.warning(f"Catalog not found for vertical: {vertical_type}")
            return None
            
        try:
            with open(catalog_path, 'r', encoding='utf-8') as f:
                catalog_data = json.load(f)
            
            catalog = VerticalCatalog(**catalog_data)
            self._catalog_cache[vertical_type] = catalog
            return catalog
            
        except Exception as e:
            logger.error(f"Error loading catalog for {vertical_type}: {e}")
            return None
    
    def get_all_terminals(self, vertical_type: str) -> List[TerminalConfig]:
        """Get all terminals across all sites for a vertical"""
        config = self.load_vertical_config(vertical_type)
        if not config:
            return []
            
        terminals = []
        for site in config.sites:
            terminals.extend(site.terminals)
        return terminals
    
    def get_terminal_by_id(self, vertical_type: str, terminal_id: str) -> Optional[TerminalConfig]:
        """Get specific terminal configuration"""
        terminals = self.get_all_terminals(vertical_type)
        for terminal in terminals:
            if terminal.terminal_id == terminal_id:
                return terminal
        return None
    
    def get_rtsp_urls_for_vertical(self, vertical_type: str) -> List[str]:
        """Get all RTSP URLs for a vertical"""
        terminals = self.get_all_terminals(vertical_type)
        return [terminal.rtsp_url for terminal in terminals]
    
    def get_vertical_summary(self, vertical_type: str) -> Dict:
        """Get summary information for a vertical"""
        config = self.load_vertical_config(vertical_type)
        catalog = self.load_vertical_catalog(vertical_type)
        
        if not config:
            return {"error": f"Vertical {vertical_type} not found"}
        
        terminals = self.get_all_terminals(vertical_type)
        
        return {
            "vertical_type": config.vertical_type,
            "chain_name": config.chain_name,
            "base_rtsp_port": config.base_rtsp_port,
            "total_sites": len(config.sites),
            "total_terminals": len(terminals),
            "terminal_list": [t.terminal_id for t in terminals],
            "rtsp_urls": [t.rtsp_url for t in terminals],
            "supports_returns": config.supports_returns,
            "supports_exchanges": config.supports_exchanges,
            "supports_employee_discount": config.supports_employee_discount,
            "employee_discount_percent": config.employee_discount_percent,
            "average_transaction_value": config.average_transaction_value,
            "total_products": len(catalog.items) if catalog else 0
        }
    
    def create_new_vertical(self, vertical_data: Dict) -> bool:
        """Create a new vertical configuration with custom terminal naming"""
        try:
            vertical_type = vertical_data.get("vertical_type")
            if not vertical_type:
                raise ValueError("vertical_type is required")
            
            # Extract parameters
            chain_name = vertical_data.get("chain_name", "")
            site_count = vertical_data.get("site_count", 1)
            terminals_per_site = vertical_data.get("terminals_per_site", 2)
            terminal_naming_per_site = vertical_data.get("terminal_naming_per_site", [])
            base_rtsp_port = vertical_data.get("base_rtsp_port", 8554)
            
            # Generate terminals with custom naming
            terminals_data = self.generate_terminal_ids(
                chain_name, site_count, terminals_per_site, terminal_naming_per_site
            )
            
            # Group terminals by site
            sites_dict = {}
            for terminal in terminals_data:
                site_id = terminal["site_id"]
                if site_id not in sites_dict:
                    sites_dict[site_id] = {
                        "site_id": site_id,
                        "site_name": f"{chain_name} - {site_id}",
                        "terminals": [],
                        "timezone": "America/New_York",
                        "terminal_naming_template": terminal.get("terminal_type", "Register")
                    }
                
                # Create terminal config with RTSP URL
                terminal_config = {
                    "terminal_id": terminal["terminal_id"],
                    "terminal_name": terminal["terminal_name"],
                    "terminal_type": terminal.get("terminal_type", "Register"),
                    "camera_id": terminal["camera_id"],
                    "rtsp_url": f"rtsp://127.0.0.1:{base_rtsp_port}/{vertical_type.lower()}/{terminal['camera_id'].replace('cam_', '')}",
                    "rtsp_port": base_rtsp_port,
                    "operator_id": terminal["operator_id"],
                    "operator_name": terminal["operator_name"],
                    # default: no specific video assigned yet
                    "video_file": None
                }
                sites_dict[site_id]["terminals"].append(terminal_config)
            
            # Create the final vertical configuration
            vertical_config = {
                "vertical_type": vertical_type,
                "chain_name": chain_name,
                "base_rtsp_port": base_rtsp_port,
                "sites": list(sites_dict.values()),
                # Per-vertical connection/message settings (inherit current global defaults)
                "target_host": getattr(settings, "target_host", "127.0.0.1"),
                "target_port": int(getattr(settings, "target_port", 1003)),
                "target_proto": getattr(settings, "target_proto", "TCP"),
                "message_format": getattr(settings, "message_format", "TEXT"),
                "line_timestamp": getattr(settings, "line_timestamp", "EPOCH"),
                "transaction_patterns": {
                    "sale": 0.7,
                    "return": 0.1,
                    "exchange": 0.15,
                    "employee": 0.05
                },
                "payment_methods": ["cash", "credit", "debit", "mobile_pay", "gift_card"],
                "item_categories": ["main", "sides", "drinks", "desserts"],
                "average_transaction_value": vertical_data.get("average_transaction_value", 25.0),
                "peak_hours": [[11, 13], [17, 19]],
                "customer_flow_multiplier": 1.0,
                "supports_returns": vertical_data.get("supports_returns", True),
                "supports_exchanges": vertical_data.get("supports_exchanges", True),
                "supports_employee_discount": vertical_data.get("supports_employee_discount", True),
                "employee_discount_percent": 15.0,
                "supports_loyalty": True
            }
            
            # Create directory structure
            vertical_dir = self.verticals_dir / vertical_type
            vertical_dir.mkdir(exist_ok=True)
            # Ensure per-vertical videos directory exists
            videos_dir = vertical_dir / "videos"
            videos_dir.mkdir(exist_ok=True)
            
            # Save configuration
            config_path = vertical_dir / "config.json"
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(vertical_config, f, indent=2)
            
            # Create empty catalog if not provided
            catalog_path = vertical_dir / "catalog.json"
            if not catalog_path.exists():
                empty_catalog = {
                    "vertical_type": vertical_type,
                    "chain_name": vertical_data.get("chain_name", ""),
                    "items": [],
                    "transaction_patterns": {},
                    "seasonal_multipliers": {}
                }
                with open(catalog_path, 'w', encoding='utf-8') as f:
                    json.dump(empty_catalog, f, indent=2)
            
            # Clear cache
            self._config_cache.pop(vertical_type, None)
            self._catalog_cache.pop(vertical_type, None)
            
            logger.info(f"Created new vertical: {vertical_type}")
            return True
            
        except Exception as e:
            logger.error(f"Error creating vertical: {e}")
            return False
    
    def update_vertical_config(self, vertical_type: str, config_data: Dict) -> bool:
        """Update configuration for a vertical"""
        try:
            config_path = self.verticals_dir / vertical_type / "config.json"
            
            # CRITICAL: Load existing config first to preserve all fields
            existing_config = {}
            if config_path.exists():
                with open(config_path, 'r', encoding='utf-8') as f:
                    existing_config = json.load(f)
            
            # Merge incoming changes into existing config (preserves sites, terminals, catalogs)
            def deep_merge(base: Dict, updates: Dict) -> Dict:
                """Deep merge updates into base, preserving nested structures"""
                merged = base.copy()
                for key, value in updates.items():
                    if key in merged and isinstance(merged[key], dict) and isinstance(value, dict):
                        merged[key] = deep_merge(merged[key], value)
                    else:
                        merged[key] = value
                return merged
            
            merged_config = deep_merge(existing_config, config_data)
            
            # Normalize connection fields between top-level and transaction_control.destination
            tc = merged_config.get("transaction_control", {})
            dest = tc.get("destination", {}) if tc else {}
            
            # Sync all connection fields bidirectionally
            # Priority: transaction_control.destination is the source of truth
            if dest:
                # If transaction_control.destination exists, sync FROM it TO root level
                merged_config["target_host"] = dest.get("host", merged_config.get("target_host", "127.0.0.1"))
                merged_config["target_port"] = dest.get("port", merged_config.get("target_port", 1003))
                merged_config["target_proto"] = dest.get("protocol", merged_config.get("target_proto", "TCP"))
                merged_config["message_format"] = dest.get("format", merged_config.get("message_format", "TEXT"))
            else:
                # If no destination, create it from root level
                if not tc:
                    tc = {}
                dest = {
                    "host": merged_config.get("target_host", "127.0.0.1"),
                    "port": merged_config.get("target_port", 1003),
                    "protocol": merged_config.get("target_proto", "TCP"),
                    "format": merged_config.get("message_format", "TEXT"),
                    "endpoint": "/api/transactions"
                }
                tc["destination"] = dest
            
            # Sync enabled
            if "enabled" in tc:
                merged_config["transaction_control"]["enabled"] = tc["enabled"]
            elif "transaction_control" in merged_config and "enabled" in merged_config["transaction_control"]:
                tc["enabled"] = merged_config["transaction_control"]["enabled"]
            
            merged_config["transaction_control"] = tc

            # Write merged config back to file
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(merged_config, f, indent=2)

            # Clear cache
            self._config_cache.pop(vertical_type, None)

            logger.info(f"Updated config for vertical: {vertical_type}")
            return True

        except Exception as e:
            logger.error(f"Error updating vertical config: {e}")
            return False
    
    def update_vertical_catalog(self, vertical_type: str, catalog_data: Dict) -> bool:
        """Update catalog for a vertical"""
        try:
            catalog_path = self.verticals_dir / vertical_type / "catalog.json"
            with open(catalog_path, 'w', encoding='utf-8') as f:
                json.dump(catalog_data, f, indent=2)
            
            # Clear cache
            self._catalog_cache.pop(vertical_type, None)
            
            logger.info(f"Updated catalog for vertical: {vertical_type}")
            return True
            
        except Exception as e:
            logger.error(f"Error updating vertical catalog: {e}")
            return False
    
    def generate_terminal_ids(self, chain_name: str, site_count: int, terminals_per_site: int, 
                             terminal_naming_per_site: List[str] = None) -> List[Dict]:
        """Generate terminal configurations for a new chain with customizable naming"""
        terminals = []
        
        # Default naming if not provided
        if not terminal_naming_per_site:
            terminal_naming_per_site = ["Register"] * site_count
        
        for site_num in range(1, site_count + 1):
            site_id = f"{chain_name[:2].upper()}{site_num:03d}"
            
            # Get terminal type for this site (Register, Teller, POS, etc.)
            terminal_type = terminal_naming_per_site[site_num - 1] if site_num - 1 < len(terminal_naming_per_site) else "Register"
            
            for terminal_num in range(1, terminals_per_site + 1):
                # Generate terminal ID with custom naming
                if terminal_type.lower() == "register":
                    terminal_id = f"{site_id}_Register{terminal_num}"
                    terminal_name = f"Register {terminal_num}"
                    camera_suffix = f"reg{terminal_num}"
                elif terminal_type.lower() == "teller":
                    terminal_id = f"{site_id}_Teller{terminal_num}"
                    terminal_name = f"Teller {terminal_num}"
                    camera_suffix = f"tel{terminal_num}"
                elif terminal_type.lower() == "pos":
                    terminal_id = f"{site_id}_POS{terminal_num}"
                    terminal_name = f"POS {terminal_num}"
                    camera_suffix = f"pos{terminal_num}"
                elif terminal_type.lower() == "counter":
                    terminal_id = f"{site_id}_Counter{terminal_num}"
                    terminal_name = f"Counter {terminal_num}"
                    camera_suffix = f"cnt{terminal_num}"
                else:
                    # Custom terminal type
                    terminal_id = f"{site_id}_{terminal_type}{terminal_num}"
                    terminal_name = f"{terminal_type} {terminal_num}"
                    camera_suffix = f"{terminal_type.lower()[:3]}{terminal_num}"
                
                camera_id = f"cam_{site_id.lower()}_{camera_suffix}"
                
                terminal = {
                    "site_id": site_id,
                    "terminal_id": terminal_id,
                    "terminal_name": terminal_name,
                    "terminal_type": terminal_type,
                    "camera_id": camera_id,
                    "operator_id": f"{site_num:02d}{terminal_num}",
                    "operator_name": f"Operator_{site_num}_{terminal_num}"
                }
                terminals.append(terminal)
        
        return terminals

# Global instance
vertical_manager = VerticalManager()