"""Test utilities for the application."""
from functools import wraps
from flask_jwt_extended import create_access_token

def get_auth_headers(user_id, role='student', **kwargs):
    """Generate authentication headers for testing.
    
    Args:
        user_id: The user ID for the token
        role: The user role (default: 'student')
        **kwargs: Additional claims to include in the token
        
    Returns:
        dict: Headers with the JWT token
    """
    additional_claims = {'role': role, **kwargs}
    token = create_access_token(identity=user_id, additional_claims=additional_claims)
    return {'Authorization': f'Bearer {token}'}

def with_roles(*roles):
    """Decorator to test a function with different user roles."""
    def decorator(test_func):
        @wraps(test_func)
        def wrapper(*args, **kwargs):
            for role in roles:
                with kwargs['client'].app.app_context():
                    # Create a test user with the specified role
                    from app.models.user import User
                    from werkzeug.security import generate_password_hash
                    
                    user = User(
                        username=f'test_{role}',
                        email=f'{role}@test.com',
                        password_hash=generate_password_hash('testpass123'),
                        role=role,
                        is_active=True
                    )
                    kwargs['db'].session.add(user)
                    kwargs['db'].session.commit()
                    
                    # Generate auth headers
                    auth_headers = get_auth_headers(user.user_id, role=role)
                    
                    # Run test with this role
                    test_func(*args, **kwargs, user=user, auth_headers=auth_headers, role=role)
                    
                    # Clean up
                    kwargs['db'].session.delete(user)
                    kwargs['db'].session.commit()
        return wrapper
    return decorator
