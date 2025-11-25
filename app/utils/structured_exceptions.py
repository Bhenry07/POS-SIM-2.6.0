"""
Structured HTTP exceptions and error handling middleware.
"""
from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from typing import List, Dict, Optional, Any
import uuid
import datetime
import traceback
from app.models.errors import StructuredErrorResponse, ErrorPageContext, RecoveryAction, ErrorCategory
from app.utils.error_codes import ErrorRegistry
from app.utils.logger import get_logger

logger = get_logger("error_handler")
templates = Jinja2Templates(directory="app/templates")


class StructuredHTTPException(HTTPException):
    """
    Enhanced HTTPException with structured error information,
    user-friendly messages, and recovery actions.
    """
    
    def __init__(
        self,
        status_code: int,
        error_code: str,
        user_message: Optional[str] = None,
        technical_message: Optional[str] = None,
        suggestions: Optional[List[str]] = None,
        recovery_actions: Optional[List[RecoveryAction]] = None,
        resource_type: Optional[str] = None,
        resource_id: Optional[str] = None,
        user_permissions: Optional[List[str]] = None,
        headers: Optional[Dict[str, Any]] = None
    ):
        # Get predefined template for this error code
        error_template = ErrorRegistry.get_error_template(error_code)
        
        # Use provided values or fall back to template defaults
        self.error_code = error_code
        self.category = error_template.get("category", ErrorCategory.SYSTEM)
        self.title = error_template.get("title", "Error")
        self.user_message = user_message or error_template.get("message", "An error occurred")
        self.technical_message = technical_message
        self.suggestions = suggestions or error_template.get("suggestions", [])
        self.recovery_actions = recovery_actions or error_template.get("recovery_actions", [])
        self.resource_type = resource_type
        self.resource_id = resource_id
        self.user_permissions = user_permissions or []
        self.documentation_url = error_template.get("documentation_url")
        self.contact_support = error_template.get("contact_support", False)
        
        # Generate tracking information
        self.request_id = str(uuid.uuid4())[:8]
        self.timestamp = datetime.datetime.utcnow().isoformat()
        
        # Call parent constructor
        super().__init__(status_code=status_code, detail=self.user_message, headers=headers)
    
    def to_response_dict(self, include_technical: bool = False) -> Dict[str, Any]:
        """Convert to dictionary for JSON responses."""
        response = {
            "error_code": self.error_code,
            "category": self.category.value,
            "http_status": self.status_code,
            "title": self.title,
            "message": self.user_message,
            "suggestions": self.suggestions,
            "recovery_actions": [action.dict() for action in self.recovery_actions],
            "request_id": self.request_id,
            "timestamp": self.timestamp,
            "resource_type": self.resource_type,
            "resource_id": self.resource_id,
            "documentation_url": self.documentation_url,
            "contact_support": self.contact_support
        }
        
        # Only include technical details for developers/admins
        if include_technical and self.technical_message:
            response["technical_message"] = self.technical_message
            response["user_permissions"] = self.user_permissions
            
        return response
    
    def to_structured_response(self, include_technical: bool = False) -> StructuredErrorResponse:
        """Convert to structured response model."""
        return StructuredErrorResponse(
            error_code=self.error_code,
            category=self.category,
            http_status=self.status_code,
            title=self.title,
            message=self.user_message,
            suggestions=self.suggestions,
            recovery_actions=self.recovery_actions,
            technical_message=self.technical_message if include_technical else None,
            request_id=self.request_id,
            timestamp=self.timestamp,
            resource_type=self.resource_type,
            resource_id=self.resource_id,
            user_permissions=self.user_permissions if include_technical else None,
            documentation_url=self.documentation_url,
            contact_support=self.contact_support
        )


async def structured_error_handler(request: Request, exc: StructuredHTTPException) -> JSONResponse:
    """
    FastAPI exception handler for StructuredHTTPException.
    Returns appropriate JSON or HTML response based on request type.
    """
    
    # Log the error with appropriate level based on status code
    # 401/403 are expected auth failures, not errors
    log_func = logger.info if exc.status_code in [401, 403] else logger.error
    log_func(
        f"Structured error {exc.error_code}: {exc.user_message}",
        extra={
            "error_code": exc.error_code,
            "request_id": exc.request_id,
            "status_code": exc.status_code,
            "resource_type": exc.resource_type,
            "resource_id": exc.resource_id,
            "technical_message": exc.technical_message,
            "path": str(request.url),
            "method": request.method,
            "user_agent": request.headers.get("user-agent", "unknown")
        }
    )
    
    # Determine if user should see technical details (admin/developer role)
    # TODO: Integrate with actual user permission system
    include_technical = False  # request.state.user.is_admin if hasattr(request.state, 'user') else False
    
    # Check if request expects JSON response
    accept_header = request.headers.get("accept", "")
    content_type = request.headers.get("content-type", "")
    
    if ("application/json" in accept_header or 
        "application/json" in content_type or 
        str(request.url.path).startswith("/api/")):
        
        # Return JSON response for API calls
        return JSONResponse(
            status_code=exc.status_code,
            content=exc.to_response_dict(include_technical=include_technical)
        )
    
    else:
        # Return HTML error page for browser requests
        error_context = ErrorPageContext(
            error=exc.to_structured_response(include_technical=include_technical),
            page_title=f"Error {exc.status_code}: {exc.title}",
            show_technical_details=include_technical,
            show_navigation=True,
            user_role="admin" if include_technical else "user"  # TODO: Get actual user role
        )
        
        return HTMLResponse(
            content=templates.get_template("errors/structured_error.html").render(
                request=request,
                error_context=error_context
            ),
            status_code=exc.status_code
        )


async def generic_error_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """
    Handler for generic HTTPException (converts to structured format).
    """
    
    # Convert generic HTTPException to structured format
    structured_exc = StructuredHTTPException(
        status_code=exc.status_code,
        error_code=f"GENERIC{exc.status_code}",
        user_message=str(exc.detail),
        technical_message=f"Generic HTTPException: {exc.detail}"
    )
    
    return await structured_error_handler(request, structured_exc)


async def internal_error_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Handler for unexpected internal server errors.
    """
    
    # Generate safe error message (don't expose internal details to users)
    request_id = str(uuid.uuid4())[:8]
    
    # Log full exception details
    logger.error(
        f"Internal server error [ID: {request_id}]: {str(exc)}",
        extra={
            "request_id": request_id,
            "path": str(request.url),
            "method": request.method,
            "exception_type": type(exc).__name__,
            "traceback": traceback.format_exc()
        }
    )
    
    # Create structured error response
    structured_exc = StructuredHTTPException(
        status_code=500,
        error_code="SYSTEM4999",
        user_message="An unexpected error occurred. Our team has been notified.",
        technical_message=f"Internal error [ID: {request_id}]: {str(exc)}",
        suggestions=[
            "Please try again in a few moments",
            f"If the problem persists, contact support with error ID: {request_id}"
        ],
        recovery_actions=[
            RecoveryAction(
                label="Try Again",
                action="refresh",
                icon="🔄"
            ),
            RecoveryAction(
                label="Contact Support",
                action="contact",
                icon="🆘"
            )
        ]
    )
    
    structured_exc.request_id = request_id  # Override with our generated ID
    
    return await structured_error_handler(request, structured_exc)


# Common error factory functions for easy use
def create_validation_error(
    error_code: str,
    resource_type: str = None,
    resource_id: str = None,
    custom_message: str = None,
    technical_details: str = None
) -> StructuredHTTPException:
    """Factory function for validation errors (400)."""
    return StructuredHTTPException(
        status_code=400,
        error_code=error_code,
        user_message=custom_message,
        technical_message=technical_details,
        resource_type=resource_type,
        resource_id=resource_id
    )


def create_permission_error(
    error_code: str,
    required_permission: str = None,
    user_permissions: List[str] = None,
    resource_type: str = None
) -> StructuredHTTPException:
    """Factory function for permission errors (403)."""
    technical_msg = f"Required permission: {required_permission}" if required_permission else None
    return StructuredHTTPException(
        status_code=403,
        error_code=error_code,
        technical_message=technical_msg,
        user_permissions=user_permissions or [],
        resource_type=resource_type
    )


def create_not_found_error(
    error_code: str,
    resource_type: str,
    resource_id: str,
    custom_message: str = None
) -> StructuredHTTPException:
    """Factory function for not found errors (404)."""
    return StructuredHTTPException(
        status_code=404,
        error_code=error_code,
        user_message=custom_message,
        resource_type=resource_type,
        resource_id=resource_id
    )


def create_system_error(
    error_code: str,
    technical_details: str = None,
    custom_message: str = None
) -> StructuredHTTPException:
    """Factory function for system errors (500)."""
    return StructuredHTTPException(
        status_code=500,
        error_code=error_code,
        user_message=custom_message,
        technical_message=technical_details
    )