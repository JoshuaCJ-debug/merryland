"""
Authentication and authorization module.
Handles JWT token generation, validation, and user permissions.
"""
from functools import wraps
from flask import request, jsonify, current_app
from flask_jwt_extended import (
    JWTManager, create_access_token, create_refresh_token,
    get_jwt_identity, get_jwt, jwt_required, verify_jwt_in_request
)
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import uuid

# Initialize JWT Manager
jwt = JWTManager()

# JWT claims loader for adding custom claims to tokens
@jwt.user_identity_loader
def user_identity_lookup(user):
    return user['id']

@jwt.user_lookup_loader
def user_lookup_callback(_jwt_header, jwt_data):
    from ..models.user import User
    identity = jwt_data["sub"]
    return User.get_by_id(identity)

# JWT token blocklist
blacklist = set()

@jwt.token_in_blocklist_loader
def check_if_token_in_blacklist(jwt_header, jwt_payload):
    jti = jwt_payload["jti"]
    return jti in blacklist

def revoke_token(jti):
    """Add a token to the blacklist"""
    blacklist.add(jti)

def create_tokens(user, additional_claims=None):
    """Create access and refresh tokens for a user
    
    Args:
        user: The User model instance
        additional_claims: Optional dictionary of additional claims to include in the token
        
    Returns:
        dict: Dictionary containing access_token, refresh_token, and user info
    """
    if additional_claims is None:
        additional_claims = {}
    
    # Create user data dictionary with only the fields we want to expose
    user_data = {
        'user_id': user.user_id,
        'username': user.username,
        'email': user.email,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'role': user.role,
        'is_active': user.is_active
    }
    
    # Add standard claims for the JWT token
    claims = {
        'user_id': user.user_id,
        'email': user.email,
        'role': user.role,
        'first_name': user.first_name,
        'last_name': user.last_name,
        **additional_claims
    }
    
    # Create tokens with the claims
    access_token = create_access_token(
        identity=user.user_id,  # Store only user_id as identity
        additional_claims=claims
    )
    
    refresh_token = create_refresh_token(
        identity=user.user_id,  # Store only user_id as identity
        additional_claims=claims
    )
    
    return {
        'access_token': access_token,
        'refresh_token': refresh_token,
        'token_type': 'bearer',
        'expires_in': current_app.config['JWT_ACCESS_TOKEN_EXPIRES'].total_seconds(),
        'user': user_data  # Use the serializable user_data instead of the User object
    }

__all__ = [
    'jwt', 'create_tokens', 'revoke_token',
    'hash_password', 'verify_password', 'register_jwt_handlers',
    'admin_required', 'teacher_required', 'student_required', 'role_required'
]

def admin_required(f=None):
    """Decorator that requires the user to have the 'admin' role.
    
    Can be used with or without parentheses.
    """
    def decorator(func):
        return role_required('admin')(func)
    
    if f is None:
        return decorator
    return decorator(f)


def teacher_required(f=None):
    """Decorator that requires the user to have the 'teacher' role.
    
    Can be used with or without parentheses.
    """
    def decorator(func):
        return role_required('teacher')(func)
    
    if f is None:
        return decorator
    return decorator(f)


def student_required(f=None):
    """Decorator that requires the user to have the 'student' role.
    
    Can be used with or without parentheses.
    """
    def decorator(func):
        return role_required('student')(func)
    
    if f is None:
        return decorator
    return decorator(f)


def role_required(roles):
    """
    Decorator to require specific user roles for a route.
    
    Args:
        roles: Single role (str) or list of roles that are allowed
    """
    def decorator(f):
        @wraps(f)
        @jwt_required()
        def decorated_function(*args, **kwargs):
            current_user = get_jwt_identity()
            
            # Handle case where roles might be in the JWT claims
            if hasattr(current_user, 'get'):
                user_roles = current_user.get('roles', [])
            else:
                # If current_user is not a dict, try to get roles from JWT claims
                jwt_data = get_jwt()
                user_roles = jwt_data.get('roles', [])
                if not isinstance(user_roles, list):
                    user_roles = [user_roles] if user_roles else []
            
            # Convert single role to list for consistent handling
            required_roles = [roles] if isinstance(roles, str) else roles
            
            # Check if any of the user's roles match the required roles
            if not any(role in required_roles for role in user_roles):
                return {
                    'message': 'You do not have permission to access this resource.',
                    'error': 'forbidden',
                    'status_code': 403
                }, 403
                
            return f(*args, **kwargs)
        return decorated_function
    return decorator
    return decorator

# Custom error handlers for JWT
def register_jwt_handlers(jwt):
    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({
            'status': 'error',
            'message': 'Token has expired',
            'code': 'token_expired'
        }), 401

    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        return jsonify({
            'status': 'error',
            'message': 'Invalid token',
            'code': 'invalid_token'
        }), 401

    @jwt.unauthorized_loader
    def missing_token_callback(error):
        return jsonify({
            'status': 'error',
            'message': 'Missing authorization token',
            'code': 'authorization_required'
        }), 401

    @jwt.needs_fresh_token_loader
    def token_not_fresh_callback(jwt_header, jwt_payload):
        return jsonify({
            'status': 'error',
            'message': 'Fresh token required',
            'code': 'fresh_token_required'
        }), 401

    @jwt.revoked_token_loader
    def revoked_token_callback(jwt_header, jwt_payload):
        return jsonify({
            'status': 'error',
            'message': 'Token has been revoked',
            'code': 'token_revoked'
        }), 401

    @jwt.token_verification_failed_loader
    def token_verification_failed_callback(jwt_header, jwt_payload):
        return jsonify({
            'status': 'error',
            'message': 'Token verification failed',
            'code': 'token_verification_failed'
        }), 401

# Rate limiting
def get_remote_address():
    """Get the IP address of the client"""
    # Check for forwarded IP first (behind proxy)
    if request.headers.getlist("X-Forwarded-For"):
        return request.headers.getlist("X-Forwarded-For")[0]
    return request.remote_addr

def get_user_agent():
    """Get the user agent string"""
    return request.headers.get('User-Agent', 'unknown')

# Password utilities
def hash_password(password):
    """Hash a password for storing"""
    return generate_password_hash(password)

def verify_password(stored_password, provided_password):
    """Verify a stored password against one provided by user"""
    return check_password_hash(stored_password, provided_password)
