import os
from datetime import timedelta
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    # ======================
    # Application Settings
    # ======================
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-key-please-change-in-production')
    HOST = os.getenv('FLASK_HOST', '127.0.0.1')
    PORT = int(os.getenv('FLASK_PORT', '5000'))
    DEBUG = os.getenv('FLASK_DEBUG', 'False').lower() in ('true', '1', 't')
    
    # ======================
    # Database Configurations
    # ======================
    
    # Production Database (Application User)
    DB_CONFIG = {
        'host': os.getenv('DB_HOST', 'localhost'),
        'port': int(os.getenv('DB_PORT', '3306')),
        'user': os.getenv('DB_USER'),
        'password': os.getenv('DB_PASS'),
        'database': os.getenv('DB_NAME', 'school_management')
    }
    
    # Root Database Access (For migrations/admin only)
    DB_ROOT_CONFIG = {
        'host': os.getenv('DB_ROOT_HOST', os.getenv('DB_HOST', 'localhost')),
        'port': int(os.getenv('DB_ROOT_PORT', os.getenv('DB_PORT', '3306'))),
        'user': os.getenv('DB_ROOT_USER', 'root'),
        'password': os.getenv('DB_ROOT_PASS'),
        'database': os.getenv('DB_NAME', 'school_management')
    }
    
    # Test Database
    TEST_DB_CONFIG = {
        'host': os.getenv('TEST_DB_HOST', 'localhost'),
        'port': int(os.getenv('TEST_DB_PORT', '3306')),
        'user': os.getenv('TEST_DB_USER'),
        'password': os.getenv('TEST_DB_PASS'),
        'database': os.getenv('TEST_DB_NAME', 'test_school_system')
    }
    
    # API settings
    API_PREFIX = '/api/v1'
    
    # Swagger UI settings
    RESTX_MASK_SWAGGER = os.getenv('RESTX_MASK_SWAGGER', 'false').lower() in ('true', '1', 't')
    
    # Security
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', '*').split(',')
    SECURE_HEADERS = {
        'default-src': ["'self'"],
        'script-src': ["'self'", "'unsafe-inline'", "'unsafe-eval'"],
        'style-src': ["'self'", "'unsafe-inline'"],
        'img-src': ["'self'", 'data:', 'https:'],
        'font-src': ["'self'", 'data:'],
        'connect-src': ["'self'"],
        'object-src': ["'none'"],
        'frame-ancestors': ["'self'"],
        'form-action': ["'self'"],
        'upgrade-insecure-requests': True
    }
    
    # JWT Settings
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'jwt-secret-key-change-in-production')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(
        minutes=int(os.getenv('JWT_ACCESS_TOKEN_EXPIRES_MINUTES', 60 * 24))  # Default 24 hours
    )
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(
        days=int(os.getenv('JWT_REFRESH_TOKEN_EXPIRES_DAYS', 30))  # Default 30 days
    )
    JWT_BLACKLIST_ENABLED = True
    JWT_BLACKLIST_TOKEN_CHECKS = ['access', 'refresh']
    
    # Rate limiting
    RATELIMIT_DEFAULT = '200 per day;50 per hour;10 per minute'
    RATELIMIT_STORAGE_URL = os.getenv('REDIS_URL', 'memory://')
    
    # File upload settings
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max upload size
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'uploads')
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf', 'doc', 'docx'}
    
    # Email settings
    MAIL_SERVER = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
    MAIL_PORT = int(os.getenv('MAIL_PORT', 587))
    MAIL_USE_TLS = os.getenv('MAIL_USE_TLS', 'True').lower() in ('true', '1', 't')
    MAIL_USE_SSL = os.getenv('MAIL_USE_SSL', 'False').lower() in ('true', '1', 't')
    MAIL_USERNAME = os.getenv('MAIL_USERNAME')
    MAIL_PASSWORD = os.getenv('MAIL_PASSWORD')
    MAIL_DEFAULT_SENDER = os.getenv('MAIL_DEFAULT_SENDER', 'noreply@schoolapp.com')
    
    # Logging
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    
    # Application settings
    DEBUG = os.getenv('FLASK_DEBUG', 'False').lower() in ('true', '1', 't')
    ENVIRONMENT = os.getenv('FLASK_ENV', 'production')
    
    # API Documentation
    SWAGGER = {
        'title': 'School Management System API',
        'uiversion': 3,
        'version': '1.0.0',
        'description': 'API documentation for the School Management System',
        'termsOfService': '',
        'hide_top_bar': True,
        'specs': [{
            'endpoint': 'apispec',
            'route': f'{API_PREFIX}/swagger.json',
            'rule_filter': lambda rule: True,  # all in
            'model_filter': lambda tag: True,  # all in
        }],
        'static_url_path': f'{API_PREFIX}/static',
        'swagger_ui': True,
        'specs_route': f'{API_PREFIX}/docs/'
    }
    
    # Pagination
    ITEMS_PER_PAGE = int(os.getenv('ITEMS_PER_PAGE', 20))
    
    # Cache
    CACHE_TYPE = os.getenv('CACHE_TYPE', 'simple')
    CACHE_DEFAULT_TIMEOUT = int(os.getenv('CACHE_DEFAULT_TIMEOUT', 300))  # 5 minutes
    
    @classmethod
    def init_app(cls, app):
        """Initialize configuration for the app"""
        # Ensure upload folder exists
        os.makedirs(cls.UPLOAD_FOLDER, exist_ok=True)
        
        # Configure logging
        import logging
        from logging.handlers import RotatingFileHandler
        import os
        
        # Create logs directory if it doesn't exist
        if not os.path.exists('logs'):
            os.mkdir('logs')
            
        # Configure file handler
        file_handler = RotatingFileHandler(
            'logs/school_app.log',
            maxBytes=10240,
            backupCount=10
        )
        file_handler.setFormatter(logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s '
            '[in %(pathname)s:%(lineno)d]'
        ))
        file_handler.setLevel(logging.INFO)
        
        # Add handlers to app logger
        app.logger.addHandler(file_handler)
        app.logger.setLevel(logging.INFO)
        app.logger.info('School Management System startup')


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    
    def __init__(self):
        # In development, use the main DB config but with development defaults
        self.DB_CONFIG.update({
            'database': os.getenv('DB_NAME', 'school_management_dev')
        })
        # Update root config to match the development database
        self.DB_ROOT_CONFIG['database'] = self.DB_CONFIG['database']


class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    DEBUG = True
    WTF_CSRF_ENABLED = False
    WTF_CSRF_CHECK_DEFAULT = False
    CACHE_TYPE = 'simple'
    RATELIMIT_ENABLED = False
    
    def __init__(self):
        # Use test database config for both regular and root access
        self.DB_CONFIG.update(self.TEST_DB_CONFIG)
        self.DB_ROOT_CONFIG.update({
            'host': self.TEST_DB_CONFIG['host'],
            'port': self.TEST_DB_CONFIG['port'],
            'user': self.TEST_DB_CONFIG['user'],
            'password': self.TEST_DB_CONFIG['password'],
            'database': self.TEST_DB_CONFIG['database']
        })


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    @classmethod
    def init_app(cls, app):
        """Initialize production app"""
        Config.init_app(app)
        
        # Log to syslog
        import logging
        from logging.handlers import SysLogHandler
        syslog = SysLogHandler(address='/dev/log')
        syslog.setLevel(logging.INFO)
        formatter = logging.Formatter(
            'school_app[%(process)d]: %(levelname)s %(message)s'
        )
        syslog.setFormatter(formatter)
        app.logger.addHandler(syslog)


config = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
