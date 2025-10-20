"""
Debug Statistics Middleware
Tracks requests and integrates with logging for warnings/errors
"""

import time
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from app.utils.logger import get_logger

logger = get_logger("debug_middleware")

class DebugStatsMiddleware(BaseHTTPMiddleware):
    """
    Middleware to track requests for debug statistics
    """
    
    async def dispatch(self, request: Request, call_next):
        # Skip static files and health checks to avoid noise
        skip_paths = ['/static/', '/favicon.ico', '/_health', '/robots.txt']
        if any(request.url.path.startswith(path) for path in skip_paths):
            return await call_next(request)
        
        start_time = time.time()
        
        # We no longer track general HTTP requests - only POS transactions
        
        # Process the request
        response = await call_next(request)
        
        # Log slow requests as warnings
        process_time = time.time() - start_time
        if process_time > 2.0:  # Requests slower than 2 seconds
            logger.warning(f"Slow request: {request.method} {request.url.path} took {process_time:.2f}s")
        
        return response