"""
Centralized error code registry with predefined error responses.
"""
from typing import List, Dict
from app.models.errors import ErrorCategory, RecoveryAction


class ErrorCodes:
    """
    Centralized error code registry organized by category.
    Format: {CATEGORY}{NUMBER} - e.g., VALIDATION1001, PERMISSION2001
    """
    
    # ═══════════════════════════════════════════════════════════════
    # VALIDATION ERRORS (1000-1999)
    # ═══════════════════════════════════════════════════════════════
    
    # Vertical-related validation
    DUPLICATE_VERTICAL_NAME = "VALIDATION1001"
    INVALID_VERTICAL_TYPE = "VALIDATION1002"
    MISSING_VERTICAL_CONFIG = "VALIDATION1003"
    INVALID_CHAIN_NAME = "VALIDATION1004"
    
    # User-related validation
    DUPLICATE_USERNAME = "VALIDATION1101"
    INVALID_EMAIL_FORMAT = "VALIDATION1102"
    WEAK_PASSWORD = "VALIDATION1103"
    MISSING_REQUIRED_FIELD = "VALIDATION1104"
    
    # File/Upload validation
    INVALID_FILE_TYPE = "VALIDATION1201"
    FILE_TOO_LARGE = "VALIDATION1202"
    CORRUPTED_FILE = "VALIDATION1203"
    INVALID_CSV_FORMAT = "VALIDATION1204"
    
    # Data validation
    INVALID_JSON_FORMAT = "VALIDATION1301"
    OUT_OF_RANGE_VALUE = "VALIDATION1302"
    INVALID_DATE_FORMAT = "VALIDATION1303"
    
    # ═══════════════════════════════════════════════════════════════
    # PERMISSION ERRORS (2000-2999)
    # ═══════════════════════════════════════════════════════════════
    
    INSUFFICIENT_PERMISSIONS = "PERMISSION2001"
    AUTHENTICATION_REQUIRED = "PERMISSION2002"
    SESSION_EXPIRED = "PERMISSION2003"
    ACCOUNT_DISABLED = "PERMISSION2004"
    ROLE_NOT_AUTHORIZED = "PERMISSION2005"
    RESOURCE_ACCESS_DENIED = "PERMISSION2006"
    
    # ═══════════════════════════════════════════════════════════════
    # RESOURCE ERRORS (3000-3999)
    # ═══════════════════════════════════════════════════════════════
    
    # Not Found (3000-3099)
    VERTICAL_NOT_FOUND = "RESOURCE3001"
    USER_NOT_FOUND = "RESOURCE3002"
    PROFILE_NOT_FOUND = "RESOURCE3003"
    CATALOG_NOT_FOUND = "RESOURCE3004"
    VIDEO_NOT_FOUND = "RESOURCE3005"
    TRANSACTION_NOT_FOUND = "RESOURCE3006"
    
    # Conflicts (3100-3199)
    RESOURCE_IN_USE = "RESOURCE3101"
    CONCURRENT_MODIFICATION = "RESOURCE3102"
    DEPENDENCY_EXISTS = "RESOURCE3103"
    
    # State Issues (3200-3299)
    RESOURCE_NOT_READY = "RESOURCE3201"
    OPERATION_NOT_ALLOWED = "RESOURCE3202"
    INVALID_STATE_TRANSITION = "RESOURCE3203"
    
    # ═══════════════════════════════════════════════════════════════
    # SYSTEM ERRORS (4000-4999)
    # ═══════════════════════════════════════════════════════════════
    
    # Database errors (4000-4099)
    DATABASE_CONNECTION_FAILED = "SYSTEM4001"
    DATABASE_QUERY_FAILED = "SYSTEM4002"
    DATABASE_TIMEOUT = "SYSTEM4003"
    MIGRATION_FAILED = "SYSTEM4004"
    
    # File system errors (4100-4199)
    FILE_SYSTEM_ERROR = "SYSTEM4101"
    DISK_SPACE_FULL = "SYSTEM4102"
    PERMISSION_DENIED_FILE = "SYSTEM4103"
    DIRECTORY_NOT_FOUND = "SYSTEM4104"
    
    # Configuration errors (4200-4299)
    MISSING_CONFIGURATION = "SYSTEM4201"
    INVALID_CONFIGURATION = "SYSTEM4202"
    SERVICE_UNAVAILABLE = "SYSTEM4203"
    
    # Runtime errors (4300-4399)
    MEMORY_LIMIT_EXCEEDED = "SYSTEM4301"
    TIMEOUT_ERROR = "SYSTEM4302"
    PROCESSING_FAILED = "SYSTEM4303"
    
    # ═══════════════════════════════════════════════════════════════
    # EXTERNAL SERVICE ERRORS (5000-5999)
    # ═══════════════════════════════════════════════════════════════
    
    RTSP_CONNECTION_FAILED = "EXTERNAL5001"
    STREAM_UNAVAILABLE = "EXTERNAL5002"
    MEDIAMTX_ERROR = "EXTERNAL5003"
    NETWORK_ERROR = "EXTERNAL5004"
    THIRD_PARTY_API_ERROR = "EXTERNAL5005"


class ErrorRegistry:
    """
    Registry of predefined error responses with user-friendly messages,
    suggestions, and recovery actions.
    """
    
    @staticmethod
    def get_error_template(error_code: str) -> Dict:
        """Get predefined error template for a given error code."""
        
        templates = {
            # ══════════════════ VALIDATION ERRORS ══════════════════
            ErrorCodes.DUPLICATE_VERTICAL_NAME: {
                "category": ErrorCategory.VALIDATION,
                "title": "Vertical Name Already Exists",
                "message": "A vertical with this name already exists in the system.",
                "suggestions": [
                    "Choose a different name (e.g., add '-2' or current date)",
                    "Update the existing vertical instead of creating a new one",
                    "Delete the existing vertical first (requires delete_vertical permission)"
                ],
                "recovery_actions": [
                    RecoveryAction(
                        label="View Existing Verticals",
                        action="navigate",
                        url="/multi-vertical-management",
                        icon="🔍"
                    ),
                    RecoveryAction(
                        label="Try Different Name",
                        action="retry",
                        icon="📝"
                    )
                ],
                "documentation_url": "/docs/verticals/naming-conventions"
            },
            
            ErrorCodes.INVALID_CHAIN_NAME: {
                "category": ErrorCategory.VALIDATION,
                "title": "Chain Name Required",
                "message": "A chain name must be provided when creating a vertical.",
                "suggestions": [
                    "Provide a valid chain name (e.g., 'Banking', 'Retail', 'Healthcare')",
                    "Check the list of available chain types",
                    "Contact administrator if you need a new chain type created"
                ],
                "recovery_actions": [
                    RecoveryAction(
                        label="View Chain Types",
                        action="navigate", 
                        url="/multi-vertical-management",
                        icon="🏢"
                    )
                ]
            },
            
            ErrorCodes.INVALID_CSV_FORMAT: {
                "category": ErrorCategory.VALIDATION,
                "title": "Invalid CSV File Format",
                "message": "The uploaded CSV file format is not valid or contains errors.",
                "suggestions": [
                    "Check that the CSV has the required columns",
                    "Ensure all rows have the same number of columns",
                    "Remove any special characters or formatting",
                    "Use UTF-8 encoding for the file"
                ],
                "recovery_actions": [
                    RecoveryAction(
                        label="Download Template",
                        action="navigate",
                        url="/api/catalog/template",
                        icon="📥"
                    ),
                    RecoveryAction(
                        label="View CSV Requirements",
                        action="navigate",
                        url="/docs/catalog/csv-format",
                        icon="📖"
                    )
                ]
            },
            
            # ══════════════════ PERMISSION ERRORS ══════════════════
            ErrorCodes.INSUFFICIENT_PERMISSIONS: {
                "category": ErrorCategory.PERMISSION,
                "title": "Permission Required",
                "message": "You don't have the required permission to perform this action.",
                "suggestions": [
                    "Contact your administrator to request the necessary permission",
                    "Check if you're using the correct user account",
                    "Verify your profile has the required role"
                ],
                "recovery_actions": [
                    RecoveryAction(
                        label="View My Permissions",
                        action="navigate",
                        url="/profile/permissions",
                        icon="🔑"
                    ),
                    RecoveryAction(
                        label="Contact Administrator",
                        action="contact",
                        icon="📧"
                    )
                ],
                "contact_support": True
            },
            
            ErrorCodes.SESSION_EXPIRED: {
                "category": ErrorCategory.PERMISSION,
                "title": "Session Expired",
                "message": "Your session has expired. Please log in again to continue.",
                "suggestions": [
                    "Log in again with your credentials",
                    "Your work may have been automatically saved"
                ],
                "recovery_actions": [
                    RecoveryAction(
                        label="Log In Again",
                        action="navigate",
                        url="/auth/login",
                        icon="🔐"
                    )
                ]
            },
            
            # ══════════════════ RESOURCE ERRORS ══════════════════
            ErrorCodes.VERTICAL_NOT_FOUND: {
                "category": ErrorCategory.RESOURCE,
                "title": "Vertical Not Found",
                "message": "The requested vertical could not be found.",
                "suggestions": [
                    "Check that the vertical name is spelled correctly",
                    "Verify the vertical hasn't been deleted",
                    "Refresh the page to see updated vertical list"
                ],
                "recovery_actions": [
                    RecoveryAction(
                        label="View All Verticals",
                        action="navigate",
                        url="/multi-vertical-management",
                        icon="📋"
                    ),
                    RecoveryAction(
                        label="Refresh Page",
                        action="refresh",
                        icon="🔄"
                    )
                ]
            },
            
            ErrorCodes.VIDEO_NOT_FOUND: {
                "category": ErrorCategory.RESOURCE,
                "title": "Video File Not Found",
                "message": "The requested video file could not be located.",
                "suggestions": [
                    "Check if the video file was deleted or moved",
                    "Verify the file path is correct",
                    "Re-upload the video if necessary"
                ],
                "recovery_actions": [
                    RecoveryAction(
                        label="Upload New Video",
                        action="navigate",
                        url="/multi-vertical-management",
                        icon="📹"
                    )
                ]
            },
            
            # ══════════════════ SYSTEM ERRORS ══════════════════
            ErrorCodes.DATABASE_CONNECTION_FAILED: {
                "category": ErrorCategory.SYSTEM,
                "title": "Database Connection Failed",
                "message": "Unable to connect to the database. This is a temporary issue.",
                "suggestions": [
                    "Please try again in a few moments",
                    "Contact support if the problem persists"
                ],
                "recovery_actions": [
                    RecoveryAction(
                        label="Try Again",
                        action="retry",
                        icon="🔄"
                    ),
                    RecoveryAction(
                        label="Contact Support",
                        action="contact",
                        icon="🆘"
                    )
                ],
                "contact_support": True
            },
            
            ErrorCodes.SERVICE_UNAVAILABLE: {
                "category": ErrorCategory.SYSTEM,
                "title": "Service Temporarily Unavailable",
                "message": "The service is temporarily unavailable due to maintenance or high load.",
                "suggestions": [
                    "Please try again in a few minutes",
                    "Check the system status page for updates"
                ],
                "recovery_actions": [
                    RecoveryAction(
                        label="Try Again",
                        action="retry",
                        icon="🔄"
                    ),
                    RecoveryAction(
                        label="System Status",
                        action="navigate",
                        url="/status",
                        icon="📊"
                    )
                ]
            },
            
            # ══════════════════ EXTERNAL SERVICE ERRORS ══════════════════
            ErrorCodes.RTSP_CONNECTION_FAILED: {
                "category": ErrorCategory.EXTERNAL,
                "title": "RTSP Stream Connection Failed",
                "message": "Unable to connect to the RTSP stream. The camera or stream may be offline.",
                "suggestions": [
                    "Check that the camera is powered on and connected",
                    "Verify the RTSP URL is correct",
                    "Check network connectivity to the camera"
                ],
                "recovery_actions": [
                    RecoveryAction(
                        label="Test Connection",
                        action="retry",
                        icon="🔌"
                    ),
                    RecoveryAction(
                        label="View Stream Settings",
                        action="navigate",
                        url="/rtsp-streams",
                        icon="⚙️"
                    )
                ]
            }
        }
        
        # Return default template if specific error code not found
        return templates.get(error_code, {
            "category": ErrorCategory.SYSTEM,
            "title": "Unexpected Error",
            "message": "An unexpected error occurred. Please try again.",
            "suggestions": [
                "Try refreshing the page",
                "Contact support if the problem persists"
            ],
            "recovery_actions": [
                RecoveryAction(
                    label="Refresh Page",
                    action="refresh",
                    icon="🔄"
                ),
                RecoveryAction(
                    label="Contact Support",
                    action="contact",
                    icon="🆘"
                )
            ],
            "contact_support": True
        })