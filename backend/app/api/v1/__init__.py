"""
API v1 package
"""
from flask import Blueprint
from flask_restx import Api
from flask_jwt_extended import JWTManager

# Import namespaces
from .auth import api as auth_ns
from .users import api as users_ns
from .students import api as students_ns
from .teachers import api as teachers_ns
from .classes import api as classes_ns
from .subjects import api as subjects_ns
from .results import api as results_ns
from .attendance import api as attendance_ns
from .teacher_subjects import api as teacher_subjects_ns
from .health import api as health_ns

# Create API blueprint
api_bp = Blueprint('api', __name__, url_prefix='/api/v1')

# Initialize API
authorizations = {
    'Bearer Auth': {
        'type': 'apiKey',
        'in': 'header',
        'name': 'Authorization',
        'description': 'Type in the value with the token: Bearer {your token}'
    }
}

# Initialize API with Swagger UI enabled by default
# The doc URL will be updated in the create_app function when the app is created
api = Api(
    api_bp,
    version='1.0',
    title='School Management System API',
    description='REST API for School Management System',
    doc='/docs',  # Default value, will be updated in create_app
    authorizations=authorizations,
    security='Bearer Auth',
    # Configure URL handling
    url_scheme='',  # Prevent Flask-RESTX from adding trailing slashes
    catch_all_404s=True  # Handle 404s consistently
)

def update_swagger_ui_config(app):
    """Update Swagger UI configuration based on app config.
    This should be called from create_app after the app is created."""
    if app.config.get('RESTX_MASK_SWAGGER', False):
        # Disable Swagger UI
        api._doc = False
        # Remove the Swagger UI routes if they exist
        if hasattr(api, 'default_namespace'):
            for ns in api.namespaces:
                if ns.name == 'swagger':
                    api.namespaces.remove(ns)
                    break

# No need for trailing slash handling - Flask-RESTX handles this internally
# All routes are defined without trailing slashes for consistency

# Add namespaces
api.add_namespace(auth_ns, path='/auth')
api.add_namespace(users_ns, path='/users')
api.add_namespace(students_ns, path='/students')
api.add_namespace(teachers_ns, path='/teachers')
api.add_namespace(classes_ns, path='/classes')
api.add_namespace(subjects_ns, path='/subjects')
api.add_namespace(results_ns, path='/results')
api.add_namespace(attendance_ns, path='/attendance')
api.add_namespace(teacher_subjects_ns, path='/teacher-subjects')
api.add_namespace(health_ns, path='/health')

# Error handlers - commented out to avoid Flask-RESTX Python 3.13 compatibility issue
# These are handled by Flask's native error handlers in app/__init__.py
# def bad_request(error):
#     """Handle 400 errors"""
#     return {'status': 'error', 'message': 'Bad request', 'code': 'bad_request'}, 400

# def unauthorized(error):
#     """Handle 401 errors"""
#     return {'status': 'error', 'message': 'Unauthorized', 'code': 'unauthorized'}, 401

# def forbidden(error):
#     """Handle 403 errors"""
#     return {'status': 'error', 'message': 'Forbidden', 'code': 'forbidden'}, 403

# def not_found(error):
#     """Handle 404 errors"""
#     return {'status': 'error', 'message': 'Not found', 'code': 'not_found'}, 404

# def internal_error(error):
#     """Handle 500 errors"""
#     return {'status': 'error', 'message': 'Internal server error', 'code': 'internal_error'}, 500

# Register error handlers - commented out due to Flask-RESTX bug with Python 3.13
# api.error_handlers[400] = bad_request
# api.error_handlers[401] = unauthorized
# api.error_handlers[403] = forbidden
# api.error_handlers[404] = not_found
# api.error_handlers[500] = internal_error

# JWT configuration
def init_jwt(jwt):
    """Initialize JWT with custom settings"""
    from app.auth import register_jwt_handlers
    register_jwt_handlers(jwt)
