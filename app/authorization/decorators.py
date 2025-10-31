from functools import wraps
from typing import Callable, Any, Union, List
from flask import jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt

from .policies import AuthorizationPolicy
from .context import get_user_roles
from app.auth.exceptions import UnauthorizedError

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

def role_required(roles: Union[str, List[str]]) -> Callable:
    def decorator(f: Callable) -> Callable:
        @wraps(f)
        @handle_authorization_errors
        @jwt_required()
        def decorated_function(*args, **kwargs) -> Any:
            policy = AuthorizationPolicy(roles)
            user_roles = get_user_roles()
            
            if not policy.is_authorized(user_roles):
                raise UnauthorizedError(
                    "You do not have permission to access this resource."
                )
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def admin_required(f: Callable) -> Callable:
    return role_required('admin')(f)

def teacher_required(f: Callable) -> Callable:
    return role_required('teacher')(f)

def student_required(f: Callable) -> Callable:
    return role_required('student')(f)
