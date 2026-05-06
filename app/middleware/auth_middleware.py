"""
Custom middleware for request/response logging and timing.
Optional middleware for debugging and monitoring.
"""
import time
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Middleware to log all incoming requests and outgoing responses."""
    
    async def dispatch(self, request: Request, call_next) -> Response:
        # Log request
        start_time = time.time()
        
        response = await call_next(request)
        
        # Calculate processing time
        process_time = time.time() - start_time
        
        # Add timing header to response
        response.headers["X-Process-Time"] = str(process_time)
        
        return response
