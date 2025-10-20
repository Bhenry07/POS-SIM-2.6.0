"""
Error models and schemas for structured error responses.
"""
from typing import List, Dict, Optional, Any
from pydantic import BaseModel
from enum import Enum


class ErrorCategory(str, Enum):
    """Error categories for better organization and handling."""
    VALIDATION = "VALIDATION"      # 1000-1999: Input validation errors
    PERMISSION = "PERMISSION"      # 2000-2999: Access control errors  
    RESOURCE = "RESOURCE"          # 3000-3999: Resource not found, conflicts
    SYSTEM = "SYSTEM"              # 4000-4999: Internal system errors
    EXTERNAL = "EXTERNAL"          # 5000-5999: External service errors


class RecoveryAction(BaseModel):
    """Defines an actionable recovery option for users."""
    label: str                     # "View Existing Verticals"
    action: str                    # "navigate", "retry", "refresh", "contact"
    url: Optional[str] = None      # For navigation actions
    method: Optional[str] = None   # For API retry actions
    data: Optional[Dict[str, Any]] = None  # For retry with modified data
    icon: Optional[str] = None     # Icon for UI display


class StructuredErrorResponse(BaseModel):
    """Complete structured error response with all user guidance."""
    # Core error information
    error_code: str                # "DUPLICATE_VERTICAL_NAME"
    category: ErrorCategory        # VALIDATION, PERMISSION, etc.
    http_status: int              # 400, 403, 404, 500
    
    # User-facing content
    title: str                    # "Vertical Name Already Exists"
    message: str                  # "A vertical with this name already exists"
    
    # Helpful guidance
    suggestions: List[str] = []   # ["Try a different name", "Update existing"]
    recovery_actions: List[RecoveryAction] = []  # Actionable buttons/links
    
    # Technical details (for debugging, not user-facing)
    technical_message: Optional[str] = None  # Full exception details
    request_id: Optional[str] = None         # For support tracking
    timestamp: Optional[str] = None          # When error occurred
    
    # Context information
    resource_type: Optional[str] = None      # "vertical", "user", "transaction"
    resource_id: Optional[str] = None        # Specific resource identifier
    user_permissions: Optional[List[str]] = None  # User's current permissions
    
    # Additional help
    documentation_url: Optional[str] = None   # Link to relevant docs
    contact_support: bool = False             # Whether to show support contact


class ErrorPageContext(BaseModel):
    """Context data for error page rendering."""
    error: StructuredErrorResponse
    page_title: str
    show_technical_details: bool = False     # Only for developers/admins
    show_navigation: bool = True             # Show site navigation
    breadcrumb_path: Optional[List[Dict]] = None  # Navigation breadcrumbs
    user_role: Optional[str] = None          # Current user's role