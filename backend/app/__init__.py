import os
from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_redis import FlaskRedis
from flask_jwt_extended import JWTManager
from .config import Config

# Initialize extensions
redis_client = FlaskRedis()
jwt = JWTManager()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Disable strict slashes to prevent redirects
    app.url_map.strict_slashes = False
    
    # Initialize Redis
    redis_client.init_app(app)
    
    # Configure CORS with settings from config
    cors = CORS(
        app,
        resources={
            r"/api/v1/*": {
                "origins": app.config['CORS_ORIGINS'],
                "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
                "allow_headers": ["Content-Type", "Authorization"],
                "expose_headers": ["Content-Type", "Authorization"],
                "supports_credentials": True,
                "max_age": 3600  # Cache preflight for 1 hour
            }
        },
        supports_credentials=True,
        automatic_options=True  # Let Flask handle OPTIONS requests
    )
    
    # Add CORS headers to all responses
    @app.after_request
    def add_cors_headers(response):
        # Only add CORS headers if they're not already set
        if 'Access-Control-Allow-Origin' not in response.headers:
            response.headers.add('Access-Control-Allow-Origin', 
                              request.headers.get('Origin', ''))
        if 'Access-Control-Allow-Credentials' not in response.headers:
            response.headers.add('Access-Control-Allow-Credentials', 'true')
        if 'Access-Control-Allow-Headers' not in response.headers:
            response.headers.add('Access-Control-Allow-Headers', 
                              'Content-Type,Authorization')
        if 'Access-Control-Allow-Methods' not in response.headers:
            response.headers.add('Access-Control-Allow-Methods', 
                              'GET,PUT,POST,DELETE,OPTIONS')
        return response
    
    # Import and register API v1 blueprint
    from .api.v1 import api_bp, update_swagger_ui_config
    app.register_blueprint(api_bp)
    
    # Configure Swagger UI based on settings
    update_swagger_ui_config(app)
    
    # Initialize JWT
    jwt.init_app(app)
    
    # Initialize security middleware
    if not app.config.get('TESTING'):
        from .middleware.security import init_security
        app = init_security(app)
    
    # Register error handlers
    from .auth.exceptions import UnauthorizedError, InvalidTokenError
    
    @app.errorhandler(UnauthorizedError)
    def handle_unauthorized_error(e):
        return jsonify({
            'status': 'error',
            'message': e.message,
            'code': 'unauthorized'
        }), e.status_code
        
    @app.errorhandler(InvalidTokenError)
    def handle_invalid_token_error(e):
        return jsonify({
            'status': 'error',
            'message': e.message,
            'code': 'invalid_token'
        }), e.status_code
    
    # Test database connection using the proper database layer
    from database import get_connection, get_database_type
    
    with app.app_context():
        try:
            # Test connection using the proper database layer function
            with get_connection() as conn:
                if conn:
                    # Log database type and connection success
                    db_type = get_database_type()
                    app.logger.info(f"Database configured with {db_type.upper()}")
        except Exception as e:
            # Log error but don't prevent app startup
            app.logger.error(f"Error connecting to database: {e}")
    
    # Health check endpoint
    @app.route('/health')
    def health_check():
        return jsonify({
            'status': 'ok',
            'environment': app.config['ENV'],
            'debug': app.config['DEBUG'],
            'database_type': get_database_type()
        })
    
    return app
