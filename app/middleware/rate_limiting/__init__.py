"""Rate limiting middleware for the application."""
import logging
from flask import jsonify, request, current_app
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from typing import Any

logger = logging.getLogger(__name__)

def init_rate_limiting(app: Any) -> Any:
    """Initialize rate limiting for the application with in-memory storage."""
    try:
        # Ensure we're using in-memory storage
        storage_uri = 'memory://'
        app.config.setdefault('RATELIMIT_STORAGE_URL', storage_uri)
        
        # Initialize rate limiter
        limiter = Limiter(
            app=app,
            key_func=get_remote_address,
            storage_uri=storage_uri,
            default_limits=[app.config.get('RATELIMIT_DEFAULT', '200 per day;50 per hour;10 per minute')],
            headers_enabled=True,
            storage_options={"socket_connect_timeout": 1},  # Short timeout for in-memory
            strategy="fixed-window"  # More reliable than the default for in-memory
        )
        
        @limiter.request_filter
        def ip_whitelist():
            """Whitelist certain IPs from rate limiting."""
            whitelist = app.config.get('RATELIMIT_WHITELIST', [])
            return request.remote_addr in whitelist
        
        @app.errorhandler(429)
        def ratelimit_handler(e):
            """Handle rate limit exceeded errors."""
            return jsonify({
                'status': 'error',
                'message': 'Rate limit exceeded',
                'error': 'ratelimit_exceeded',
                'retry_after': int(e.retry_after) if hasattr(e, 'retry_after') else 60
            }), 429
            
        logger.info("Rate limiting initialized with in-memory storage")
        return app
        
    except Exception as e:
        logger.error(f"Failed to initialize rate limiting: {str(e)}")
        # If rate limiting fails, return the app without rate limiting
        # This ensures the application continues to work even if rate limiting fails
        return app
