"""
Custom middleware to log all requests for debugging
"""
import logging

logger = logging.getLogger(__name__)

class RequestLoggingMiddleware:
    """Log all incoming requests for debugging"""
    
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Log the incoming request
        logger.info(f"Request: {request.method} {request.path} from {request.META.get('REMOTE_ADDR', 'unknown')}")
        logger.info(f"Request headers: {dict(request.headers)}")
        
        try:
            response = self.get_response(request)
            logger.info(f"Response: {response.status_code} for {request.path}")
            return response
        except Exception as e:
            logger.error(f"Error processing request {request.path}: {e}", exc_info=True)
            raise
