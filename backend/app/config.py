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
    # Database Configuration Switch
    # ======================
    # Set DATABASE_TYPE to 'mysql' or 'postgres' to switch between databases
    DATABASE_TYPE = os.getenv('DATABASE_TYPE', 'postgres').lower()
    
    # ======================
    # MySQL Database Configurations (Keep existing)
    # ======================
    
    # MySQL Production Database (Application User)
    MYSQL_DB_CONFIG = {
        'host': os.getenv('DB_HOST', 'localhost'),
        'port': int(os.getenv('DB_PORT', '3306')),
        'user': os.getenv('DB_USER'),
        'password': os.getenv('DB_PASS'),
        'database': os.getenv('DB_NAME', 'school_management')
    }
    
    # MySQL Root Database Access (For migrations/admin only)
    MYSQL_DB_ROOT_CONFIG = {
        'host': os.getenv('DB_ROOT_HOST', os.getenv('DB_HOST', 'localhost')),
        'port': int(os.getenv('DB_ROOT_PORT', os.getenv('DB_PORT', '3306'))),
        'user': os.getenv('DB_ROOT_USER', 'root'),
        'password': os.getenv('DB_ROOT_PASS'),
        'database': os.getenv('DB_NAME', 'school_management')
    }
    
    # MySQL Test Database
    MYSQL_TEST_DB_CONFIG = {
        'host': os.getenv('TEST_DB_HOST', 'localhost'),
        'port': int(os.getenv('TEST_DB_PORT', '3306')),
        'user': os.getenv('TEST_DB_USER'),
        'password': os.getenv('TEST_DB_PASS'),
        'database': os.getenv('TEST_DB_NAME', 'test_school_system')
    }
    
    # ======================
    # PostgreSQL/Supabase Database Configurations
    # ======================
    
    # PostgreSQL Production Database (Application User)
    POSTGRESQL_DB_CONFIG = {
        'host': os.getenv('postgres_HOST', 'localhost'),
        'port': int(os.getenv('postgres_PORT', '5432')),
        'user': os.getenv('postgres_USER', 'postgres'),
        'password': os.getenv('postgres_PASSWORD'),
        'database': os.getenv('postgres_DATABASE', 'school_management'),
        'sslmode': os.getenv('postgres_SSL_MODE', 'prefer'),
        'conn_timeout': int(os.getenv('postgres_CONN_TIMEOUT', '60'))
    }
    
    # PostgreSQL Root Database Access (For migrations/admin only)
    # In Supabase, usually same as regular connection
    POSTGRESQL_DB_ROOT_CONFIG = {
        'host': os.getenv('postgres_HOST', 'localhost'),
        'port': int(os.getenv('postgres_PORT', '5432')),
        'user': os.getenv('postgres_USER', 'postgres'),
        'password': os.getenv('postgres_PASSWORD'),
        'database': os.getenv('postgres_DATABASE', 'school_management'),
        'sslmode': os.getenv('postgres_SSL_MODE', 'prefer'),
        'conn_timeout': int(os.getenv('postgres_CONN_TIMEOUT', '60'))
    }
    
    # PostgreSQL Test Database
    POSTGRESQL_TEST_DB_CONFIG = {
        'host': os.getenv('TEST_DB_HOST', 'localhost'),
        'port': int(os.getenv('TEST_DB_PORT', '5432')),
        'user': os.getenv('TEST_DB_USER', 'postgres'),
        'password': os.getenv('TEST_DB_PASS'),
        'database': os.getenv('TEST_DB_NAME', 'test_school_system'),
        'sslmode': 'disable',  # For local testing
        'conn_timeout': 10
    }
    
    def __init__(self):
        # Initialize Flask-compatible database config attributes
        if self.DATABASE_TYPE == 'postgres':
            self.DB_CONFIG = self.POSTGRESQL_DB_CONFIG
            self.DB_ROOT_CONFIG = self.POSTGRESQL_DB_ROOT_CONFIG
            self.TEST_DB_CONFIG = self.POSTGRESQL_TEST_DB_CONFIG
        else:
            self.DB_CONFIG = self.MYSQL_DB_CONFIG
            self.DB_ROOT_CONFIG = self.MYSQL_DB_ROOT_CONFIG
            self.TEST_DB_CONFIG = self.MYSQL_TEST_DB_CONFIG
    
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
    RATELIMIT_DEFAULT = os.getenv('RATELIMIT_DEFAULT', '200 per day;50 per hour;10 per minute')
    RATELIMIT_STORAGE_URL = os.getenv('REDIS_URL', 'memory://')
    
    # File upload settings
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max upload size
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'uploads')
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf', 'doc', 'docx'}
    
    # Email settings
    MAIL_SERVER = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
    MAIL_PORT = int(os.getenv('MAIL_PORT', '587'))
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
    ITEMS_PER_PAGE = int(os.getenv('ITEMS_PER_PAGE', '20'))
    
    # Cache
    CACHE_TYPE = os.getenv('CACHE_TYPE', 'simple')
    CACHE_DEFAULT_TIMEOUT = int(os.getenv('CACHE_DEFAULT_TIMEOUT', '300'))  # 5 minutes
    
    # Database Type Info
    @classmethod
    def get_database_info(cls):
        """Get information about the current database configuration"""
        return {
            'database_type': cls.DATABASE_TYPE,
            'host': cls().DB_CONFIG.get('host'),
            'port': cls().DB_CONFIG.get('port'),
            'user': cls().DB_CONFIG.get('user'),
            'database': cls().DB_CONFIG.get('database'),
            'is_testing': hasattr(cls, 'TESTING') and cls.TESTING
        }
    
    @classmethod
    def init_app(cls, app):
        """Initialize configuration for the app"""
        # Log database configuration
        db_info = cls.get_database_info()
        app.logger.info(f"Database configuration: {db_info}")
        
        # Ensure upload folder exists
        os.makedirs(cls.UPLOAD_FOLDER, exist_ok=True)
        
        # Configure logging
        import logging
        from logging.handlers import RotatingFileHandler, QueueHandler, QueueListener
        import queue
        import os
        from datetime import datetime
        
        # Create logs directory if it doesn't exist
        if not os.path.exists('logs'):
            os.mkdir('logs')
        
        # Formatter for all log messages
        formatter = logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
        )
        
        # File handler for persistent logs
        file_handler = RotatingFileHandler(
            'logs/school_app.log',
            maxBytes=10240 * 10,  # 10MB per file
            backupCount=10,
            encoding='utf-8'
        )
        file_handler.setFormatter(formatter)
        file_handler.setLevel(logging.INFO)
        
        # Console handler for development
        console = logging.StreamHandler()
        console.setFormatter(logging.Formatter(
            '[%(asctime)s] %(levelname)s in %(module)s: %(message)s',
            datefmt='%H:%M:%S'
        ))
        console.setLevel(logging.INFO)
        
        # Create a queue for non-blocking logging
        log_queue = queue.Queue()
        queue_handler = QueueHandler(log_queue)
        
        # Set up queue listener with both handlers
        handlers = [file_handler, console]
        queue_listener = QueueListener(log_queue, *handlers, respect_handler_level=True)
        
        # Get the root logger and configure it
        root_logger = logging.getLogger()
        root_logger.setLevel(logging.INFO)
        
        # Remove any existing handlers
        for h in root_logger.handlers[:]:
            root_logger.removeHandler(h)
        
        # Add queue handler to root logger
        root_logger.addHandler(queue_handler)
        
        # Start the listener in a separate thread
        queue_listener.start()
        
        # Add request logging middleware
        @app.before_request
        def log_request_info():
            app.logger.info(f'Request: {request.method} {request.path}')
        
        @app.after_request
        def log_response(response):
            app.logger.info(f'Request: {request.method} {request.path} -> {response.status_code} {response.content_length} bytes')
            return response
        
        # Store the listener on the app for cleanup
        app.queue_listener = queue_listener
        
        # Log startup
        app.logger.info('School Management System startup')
        app.logger.info(f'Environment: {app.env}')
        app.logger.info(f'Debug mode: {app.debug}')
        app.logger.info(f'Database: {db_info["database_type"].upper()}')
        
        # Ensure proper cleanup on app teardown
        @app.teardown_appcontext
        def shutdown_listener(exception=None):
            if hasattr(app, 'queue_listener'):
                app.queue_listener.stop()
                app.logger.info('Logging queue listener stopped')


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    
    def __init__(self):
        super().__init__()
        # In development, update database name if needed
        if self.DATABASE_TYPE == 'postgres':
            self.POSTGRESQL_DB_CONFIG.update({
                'database': os.getenv('DB_NAME', 'school_management_dev')
            })
        else:
            self.MYSQL_DB_CONFIG.update({
                'database': os.getenv('DB_NAME', 'school_management_dev')
            })
        # Re-initialize with updated config
        self.__init__()


class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    DEBUG = True
    WTF_CSRF_ENABLED = False
    WTF_CSRF_CHECK_DEFAULT = False
    CACHE_TYPE = 'simple'
    RATELIMIT_ENABLED = False
    
    def __init__(self):
        super().__init__()
        # Use test database config for both regular and root access
        self.DB_CONFIG.update(self.TEST_DB_CONFIG)
        self.DB_ROOT_CONFIG.update({
            'host': self.TEST_DB_CONFIG.get('host', 'localhost'),
            'port': self.TEST_DB_CONFIG.get('port', 5432 if self.DATABASE_TYPE == 'postgres' else 3306),
            'user': self.TEST_DB_CONFIG.get('user'),
            'password': self.TEST_DB_CONFIG.get('password'),
            'database': self.TEST_DB_CONFIG.get('database')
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
