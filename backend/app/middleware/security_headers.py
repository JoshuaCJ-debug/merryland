"""Security headers middleware for the application."""
import logging
from flask import request, current_app
from flask_talisman import Talisman

logger = logging.getLogger(__name__)

def init_security_headers(app):
    """Initialize security headers for the application."""
    is_production = app.config.get('FLASK_ENV', 'development') == 'production'
    secure_headers = app.config.get('SECURE_HEADERS', {})
    
    # Remove any non-CSP directives from the secure_headers
    csp_directives = {
        k: v for k, v in secure_headers.items() 
        if not isinstance(v, bool) and k != 'upgrade-insecure-requests'
    }
    
    # Add upgrade-insecure-requests as a directive if needed
    if secure_headers.get('upgrade-insecure-requests'):
        csp_directives['upgrade-insecure-requests'] = ''
    
    try:
        # Initialize Talisman for security headers
        Talisman(
            app,
            content_security_policy=csp_directives or None,
            force_https=is_production,
            strict_transport_security=is_production,
            session_cookie_secure=is_production,
            session_cookie_http_only=True,
            force_https_permanent=False,
            feature_policy={
                'geolocation': "'none'",
                'camera': "'none'",
                'microphone': "'none'"
            }
        )
        logger.info("Security headers initialized successfully")
        
    except Exception as e:
        logger.error(f"Failed to initialize security headers: {str(e)}")
        # If security headers fail to initialize, the app should still work
        pass
    
    @app.after_request
    def add_security_headers(response):
        """Add security headers to all responses."""
        # Don't add headers for API docs in development
        if request.path.startswith('/api/v1/docs') and app.config.get('DEBUG'):
            return response
            
        # Add security headers from config if they exist
        secure_headers = app.config.get('SECURE_HEADERS', {})
        if not secure_headers:
            return response
            for header, value in secure_headers.items():
                if value is not None:
                    response.headers[header] = value
                
        return response
    
    return app
