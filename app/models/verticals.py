from enum import Enum
from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Union
from datetime import time

class VerticalType(str, Enum):
    QSR = "qsr"                 # Quick Service Restaurant  
    RETAIL = "retail"           # General Retail
    CSTORE = "c-store"          # Convenience Store
    BANKING = "banking"         # Financial Services
    PHARMACY = "pharmacy"       # Pharmacy/Healthcare
    GROCERY = "grocery"         # Grocery/Supermarket
    GAS = "gas"                 # Gas Station
    HOTEL = "hotel"             # Hospitality

class TransactionType(str, Enum):
    SALE = "sale"
    RETURN = "return"
    EXCHANGE = "exchange"
    VOID = "void"
    REFUND = "refund"
    EMPLOYEE_DISCOUNT = "employee_discount"
    LOYALTY_REDEMPTION = "loyalty_redemption"

class PaymentMethod(str, Enum):
    CASH = "cash"
    CREDIT_CARD = "credit_card"
    DEBIT_CARD = "debit_card"
    MOBILE_PAY = "mobile_pay"
    GIFT_CARD = "gift_card"
    CHECK = "check"
    STORE_CREDIT = "store_credit"

class TransactionMode(str, Enum):
    RANDOM = "random"  # Generate random transactions
    AI_SYNC = "ai_sync"  # Use AI-generated transactions synced with video

class TerminalConfig(BaseModel):
    terminal_id: str
    terminal_name: str
    camera_id: str
    rtsp_url: str
    rtsp_port: int
    operator_id: str = "001"
    operator_name: str = "System"
    terminal_type: str = "Register"  # Register, Teller, POS, Counter, etc.
    # Optional per-terminal video file (stored under data/verticals/<vertical_type>/videos/)
    video_file: Optional[str] = None
    # Transaction generation mode
    transaction_mode: TransactionMode = TransactionMode.RANDOM
    # Path to AI-generated metadata JSON file (used when transaction_mode is AI_SYNC)
    ai_metadata_file: Optional[str] = None
    # Preferred metadata path (takes priority over ai_metadata_file)
    metadata_path: Optional[str] = None
    # Transaction destination settings (optional terminal-specific overrides)
    destination_host: Optional[str] = None
    destination_port: Optional[int] = None

class SiteConfig(BaseModel):
    site_id: str
    site_name: str
    address: Optional[str] = None
    terminals: List[TerminalConfig]
    timezone: str = "America/New_York"
    terminal_naming_template: str = "Register"  # Default template for this site
    
class VerticalConfig(BaseModel):
    vertical_type: VerticalType
    chain_name: str
    base_rtsp_port: int  # 8554 for QSR, 8556 for Retail, etc.
    sites: List[SiteConfig]
    transaction_patterns: Dict[str, float]  # weighted probabilities
    payment_methods: List[PaymentMethod]
    item_categories: List[str]
    average_transaction_value: float
    peak_hours: List[tuple[int, int]]
    customer_flow_multiplier: float = 1.0
    
    # Modern POS features
    supports_returns: bool = True
    supports_exchanges: bool = True
    supports_employee_discount: bool = True
    employee_discount_percent: float = 15.0
    supports_loyalty: bool = True
    # Optional automation settings block and passthrough for future keys
    automation_settings: Optional[Dict] = None

    class Config:
        extra = "allow"
    
class VerticalItem(BaseModel):
    sku: str
    name: str
    price: float
    category: str
    description: Optional[str] = None
    cost: Optional[float] = None  # For margin calculations
    returnable: bool = True
    exchangeable: bool = True
    age_restricted: bool = False
    loyalty_points: int = 1
    
class VerticalCatalog(BaseModel):
    vertical_type: VerticalType
    chain_name: str
    items: List[VerticalItem]
    transaction_patterns: Dict[str, float]
    seasonal_multipliers: Optional[Dict[str, float]] = None