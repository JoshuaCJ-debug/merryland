from functools import wraps
from typing import Callable, Any, Union, List, Optional
from flask import jsonify, current_app, request
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt, verify_jwt_in_request

from .policies import AuthorizationPolicy, RoleHierarchy
from .context import get_user_roles
from app.auth.exceptions import UnauthorizedError, ForbiddenError

# Define role hierarchy
ROLE_HIERARCHY = RoleHierarchy({
    'admin': ['admin'],
    'headteacher': ['headteacher', 'teacher', 'student'],
    'teacher': ['teacher'],
    'student': ['student']
})

def handle_authorization_errors(f: Callable) -> Callable:
    @wraps(f)
    def wrapper(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except UnauthorizedError as e:
            return jsonify({
                'status': 'error',
                'message': e.message,
                'code': 'unauthorized'
            }), e.status_code
    return wrapper

def role_required(roles: Union[str, List[str]], require_all: bool = False) -> Callable:
    """
    Decorator to require specific user roles for a route.
    
    Args:
        roles: Single role (str) or list of roles that are allowed
        require_all: If True, user must have all specified roles. Default: False (any role)
    """
    def decorator(f: Callable) -> Callable:
        @wraps(f)
        @handle_authorization_errors
        @jwt_required()
        def decorated_function(*args, **kwargs) -> Any:
            policy = AuthorizationPolicy(roles, require_all=require_all)
            user_roles = get_user_roles()
            
            if not policy.is_authorized(user_roles):
                current_app.logger.warning(
                    f"Unauthorized access attempt by user {get_jwt_identity()} "
                    f"with roles {user_roles} to {request.path} "
                    f"(required: {roles})"
                )
                raise ForbiddenError(
                    "You do not have permission to access this resource."
                )
                
            # Add user's highest role to the view function kwargs
            if not hasattr(kwargs, 'user_role'):
                kwargs['user_role'] = ROLE_HIERARCHY.get_highest_role(user_roles)
                
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def admin_required(f: Optional[Callable] = None) -> Callable:
    """Require admin role. Can be used with or without parentheses."""
    def decorator(func: Callable) -> Callable:
        return role_required('admin')(func)
    
    if f is None:
        return decorator
    return decorator(f)

def headteacher_required(f: Optional[Callable] = None) -> Callable:
    """Require headteacher or admin role. Can be used with or without parentheses."""
    def decorator(func: Callable) -> Callable:
        return role_required(['admin', 'headteacher'])(func)
    
    if f is None:
        return decorator
    return decorator(f)

def teacher_required(f: Optional[Callable] = None) -> Callable:
    """Require teacher, headteacher, or admin role. Can be used with or without parentheses."""
    def decorator(func: Callable) -> Callable:
        return role_required(['admin', 'headteacher', 'teacher'])(func)
    
    if f is None:
        return decorator
    return decorator(f)

def student_required(f: Optional[Callable] = None) -> Callable:
    """Require student, teacher, headteacher, or admin role. Can be used with or without parentheses."""
    def decorator(func: Callable) -> Callable:
        return role_required(['admin', 'headteacher', 'teacher', 'student'])(func)
    
    if f is None:
        return decorator
    return decorator(f)

def role_required_any(*roles: str) -> Callable:
    """
    Decorator factory that takes a list of roles and allows access if user has any of them.

    Example:
        @role_required_any('teacher', 'headteacher')
        def my_view():
            ...
    """
    def decorator(f: Callable) -> Callable:
        return role_required(list(roles))(f)
    return decorator

def role_required_all(*roles: str) -> Callable:
    """
    Decorator factory that takes a list of roles and requires the user to have all of them.

    Example:
        @role_required_all('teacher', 'department_head')
        def my_view():
            ...
    """
    def decorator(f: Callable) -> Callable:
        return role_required(list(roles), require_all=True)(f)
    return decorator
