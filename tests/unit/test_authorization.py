"""Unit tests for the authorization module."""
import pytest
from flask import Flask, jsonify, request
from flask_jwt_extended import (
    JWTManager, 
    create_access_token, 
    get_jwt_identity, 
    get_jwt,
    verify_jwt_in_request,
    create_access_token,
    get_current_user
)
from unittest.mock import patch, MagicMock, ANY
import pytest

from app.auth import admin_required, teacher_required, student_required, role_required
from app.auth.exceptions import UnauthorizedError
from app.authorization.policies import AuthorizationPolicy

# Test user class for mocking
class MockUser:
    def __init__(self, id, roles=None):
        self.id = id
        self.roles = roles or []
        self.email = 'test@example.com'
        
    def get(self, key, default=None):
        return getattr(self, key, default)

# Mock the JWT required decorator
def mock_jwt_required(fn):
    def wrapper(*args, **kwargs):
        # Skip JWT verification in tests
        return fn(*args, **kwargs)
    return wrapper

# Mock the JWT functions
def mock_get_jwt():
    # This will be overridden in each test
    return {'roles': [], 'sub': 1, 'jti': 'test_jti'}

def mock_get_jwt_identity():
    # Return a test user ID
    return 1

def mock_verify_jwt_in_request(optional=False, fresh=False, refresh=False, locations=None):
    # Skip JWT verification in tests
    pass

# Mock the JWT user lookup
def mock_user_lookup_callback(_jwt_header, jwt_data):
    return MockUser(jwt_data['sub'], jwt_data.get('roles', []))

# Mock Talisman to prevent it from being initialized
class MockTalisman:
    def __init__(self, *args, **kwargs):
        pass

# Apply the mocks before importing the app
with patch('flask_jwt_extended.jwt_required', mock_jwt_required), \
     patch('flask_jwt_extended.get_jwt', mock_get_jwt), \
     patch('flask_jwt_extended.get_jwt_identity', mock_get_jwt_identity), \
     patch('flask_jwt_extended.verify_jwt_in_request', mock_verify_jwt_in_request), \
     patch('flask_jwt_extended.get_current_user', lambda: mock_user_lookup_callback(None, {'sub': 1, 'roles': []})), \
     patch('flask_talisman.Talisman', MockTalisman):
    
    # Now import the app after patching
    from app import create_app

# Test function to be decorated
def test_function():
    return {'status': 'success'}

# Test function with role parameter
def test_role_function(role):
    return {'status': 'success', 'role': role}

@pytest.fixture
def app():
    """Create a test Flask app with JWT configured."""
    # Create a minimal Flask app for testing
    app = Flask(__name__)
    app.config['TESTING'] = True
    app.config['JWT_SECRET_KEY'] = 'test-secret'
    app.config['JWT_HEADER_TYPE'] = 'Bearer'
    app.config['JWT_HEADER_NAME'] = 'Authorization'
    
    # Initialize JWT
    jwt = JWTManager(app)
    
    # Register the user lookup callback
    @jwt.user_lookup_loader
    def user_lookup_callback(_jwt_header, jwt_data):
        return MockUser(jwt_data['sub'], jwt_data.get('roles', []))
    
    return app

@pytest.fixture
def client(app):
    """Create a test client for the app."""
    with app.test_client() as client:
        with app.app_context():
            yield client

def test_authorization_policy():
    """Test the AuthorizationPolicy class."""
    # Test with single role
    policy = AuthorizationPolicy('admin')
    assert policy.is_authorized(['admin']) is True
    assert policy.is_authorized(['teacher']) is False
    
    # Test with multiple roles
    policy = AuthorizationPolicy(['admin', 'teacher'])
    assert policy.is_authorized(['admin']) is True
    assert policy.is_authorized(['teacher']) is True
    assert policy.is_authorized(['student']) is False

def test_role_required_decorator(app):
    """Test the role_required decorator."""
    # Test with admin role (should pass)
    with patch('flask_jwt_extended.get_jwt') as mock_get_jwt, \
         patch('flask_jwt_extended.get_current_user') as mock_get_user:
        
        mock_get_jwt.return_value = {'roles': ['admin'], 'sub': 1, 'jti': 'test_jti'}
        mock_get_user.return_value = MockUser(1, ['admin'])
        
        # Apply the decorator to our test function
        decorated = role_required('admin')(test_function)
        result = decorated()
        assert result == {'status': 'success'}
    
    # Test with incorrect role (should raise UnauthorizedError)
    with patch('flask_jwt_extended.get_jwt') as mock_get_jwt, \
         patch('flask_jwt_extended.get_current_user') as mock_get_user, \
         pytest.raises(UnauthorizedError):
        
        mock_get_jwt.return_value = {'roles': ['user'], 'sub': 1, 'jti': 'test_jti'}
        mock_get_user.return_value = MockUser(1, ['user'])
        
        decorated = role_required('admin')(test_function)
        decorated()
    
    # Test with no roles (should raise UnauthorizedError)
    with patch('flask_jwt_extended.get_jwt') as mock_get_jwt, \
         patch('flask_jwt_extended.get_current_user') as mock_get_user, \
         pytest.raises(UnauthorizedError):
        
        mock_get_jwt.return_value = {'roles': [], 'sub': 1, 'jti': 'test_jti'}
        mock_get_user.return_value = MockUser(1, [])
        
        decorated = role_required('admin')(test_function)
        decorated()

def test_admin_required_decorator(app):
    """Test the admin_required decorator."""
    # Test with admin role (should pass)
    with patch('flask_jwt_extended.get_jwt') as mock_get_jwt, \
         patch('flask_jwt_extended.get_current_user') as mock_get_user:
        
        mock_get_jwt.return_value = {'roles': ['admin'], 'sub': 1, 'jti': 'test_jti'}
        mock_get_user.return_value = MockUser(1, ['admin'])
        
        # Apply the decorator to our test function
        decorated = admin_required(test_function)
        result = decorated()
        assert result == {'status': 'success'}
    
    # Test with non-admin role (should raise UnauthorizedError)
    with patch('flask_jwt_extended.get_jwt') as mock_get_jwt, \
         patch('flask_jwt_extended.get_current_user') as mock_get_user, \
         pytest.raises(UnauthorizedError):
        
        mock_get_jwt.return_value = {'roles': ['teacher'], 'sub': 1, 'jti': 'test_jti'}
        mock_get_user.return_value = MockUser(1, ['teacher'])
        
        decorated = admin_required(test_function)
        decorated()

def test_teacher_required_decorator(app):
    """Test the teacher_required decorator."""
    # Test with teacher role (should pass)
    with patch('flask_jwt_extended.get_jwt') as mock_get_jwt, \
         patch('flask_jwt_extended.get_current_user') as mock_get_user:
        
        mock_get_jwt.return_value = {'roles': ['teacher'], 'sub': 1, 'jti': 'test_jti'}
        mock_get_user.return_value = MockUser(1, ['teacher'])
        
        # Apply the decorator to our test function
        decorated = teacher_required(test_function)
        result = decorated()
        assert result == {'status': 'success'}
    
    # Test with non-teacher role (should raise UnauthorizedError)
    with patch('flask_jwt_extended.get_jwt') as mock_get_jwt, \
         patch('flask_jwt_extended.get_current_user') as mock_get_user, \
         pytest.raises(UnauthorizedError):
        
        mock_get_jwt.return_value = {'roles': ['student'], 'sub': 1, 'jti': 'test_jti'}
        mock_get_user.return_value = MockUser(1, ['student'])
        
        decorated = teacher_required(test_function)
        decorated()

def test_student_required_decorator(app):
    """Test the student_required decorator."""
    # Test with student role (should pass)
    with patch('flask_jwt_extended.get_jwt') as mock_get_jwt, \
         patch('flask_jwt_extended.get_current_user') as mock_get_user:
        
        mock_get_jwt.return_value = {'roles': ['student'], 'sub': 1, 'jti': 'test_jti'}
        mock_get_user.return_value = MockUser(1, ['student'])
        
        # Apply the decorator to our test function
        decorated = student_required(test_function)
        result = decorated()
        assert result == {'status': 'success'}
    
    # Test with non-student role (should raise UnauthorizedError)
    with patch('flask_jwt_extended.get_jwt') as mock_get_jwt, \
         patch('flask_jwt_extended.get_current_user') as mock_get_user, \
         pytest.raises(UnauthorizedError):
        
        mock_get_jwt.return_value = {'roles': ['user'], 'sub': 1, 'jti': 'test_jti'}
        mock_get_user.return_value = MockUser(1, ['user'])
        
        decorated = student_required(test_function)
        decorated()
    
    # Test with teacher role (should also pass as teacher has student permissions)
    with patch('flask_jwt_extended.get_jwt') as mock_get_jwt, \
         patch('flask_jwt_extended.get_current_user') as mock_get_user:
        
        mock_get_jwt.return_value = {'roles': ['teacher'], 'sub': 1, 'jti': 'test_jti'}
        mock_get_user.return_value = MockUser(1, ['teacher'])
        
        decorated = student_required(test_function)
        result = decorated()
        assert result == {'status': 'success'}
