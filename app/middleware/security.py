"""Security middleware for the application."""
from flask import request

from .rate_limiting import init_rate_limiting
from .security_headers import init_security_headers

def init_security(app):
    """Initialize all security middleware components."""
    # Initialize rate limiting
    app = init_rate_limiting(app)
    
    # Initialize security headers
    app = init_security_headers(app)
    
    return app
