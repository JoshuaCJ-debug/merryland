import os
from flask import Flask, jsonify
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
    
    # Initialize Redis
    redis_client.init_app(app)
    
    # Configure CORS
    CORS(
        app,
        resources={
            r"/api/*": {
                "origins": app.config['CORS_ORIGINS'],
                "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
                "allow_headers": ["Content-Type", "Authorization"],
                "supports_credentials": True
            }
        }
    )
    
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
    
    # Initialize database connection pool
    from database import get_db_pool
    
    # Test database connection
    try:
        db_pool = get_db_pool()
        conn = db_pool.get_connection()
        if conn.is_connected():
            app.logger.info("Successfully connected to the database")
    except Exception as e:
        app.logger.error(f"Error connecting to database: {e}")
    finally:
        if 'conn' in locals() and conn.is_connected():
            conn.close()
    
    # Health check endpoint
    @app.route('/health')
    def health_check():
        return jsonify({
            'status': 'ok',
            'environment': app.config['ENV'],
            'debug': app.config['DEBUG']
        })
    
    return app
