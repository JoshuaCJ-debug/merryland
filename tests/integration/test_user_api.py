"""Integration tests for User API endpoints."""
import pytest
from datetime import datetime, timedelta
from unittest.mock import patch, MagicMock
from app import create_app, db
from app.models.user import User
from werkzeug.security import generate_password_hash

class TestUserAPI:
    """Test cases for User API endpoints."""
    
    @pytest.fixture
    def app(self):
        """Create and configure a new app instance for each test."""
        app = create_app('testing')
        with app.app_context():
            db.create_all()
            yield app
            db.session.remove()
            db.drop_all()
    
    @pytest.fixture
    def client(self, app):
        """A test client for the app."""
        return app.test_client()
    
    @pytest.fixture
    def test_user(self, app):
        """Create a test user."""
        with app.app_context():
            user = User(
                username='testuser',
                email='test@example.com',
                password_hash=generate_password_hash('Test@1234'),
                role='teacher',
                related_id=1,
                is_active=True
            )
            db.session.add(user)
            db.session.commit()
            return user
    
    @pytest.fixture
    def auth_headers(self, test_user):
        """Generate JWT token for authentication."""
        with patch('app.api.v1.auth.UserService.authenticate') as mock_auth:
            mock_auth.return_value = test_user
            response = self.client.post('/api/v1/auth/login', json={
                'username': 'testuser',
                'password': 'Test@1234'
            })
            token = response.json['access_token']
            return {'Authorization': f'Bearer {token}'}
    
    def test_register_user(self, client):
        """Test registering a new user."""
        user_data = {
            'username': 'newuser',
            'email': 'new@example.com',
            'password': 'NewPass123!',
            'role': 'student',
            'related_id': 1
        }
        
        with patch('app.api.v1.users.UserService.create_user') as mock_create:
            mock_user = MagicMock()
            mock_user.user_id = 1
            mock_user.username = 'newuser'
            mock_user.email = 'new@example.com'
            mock_create.return_value = mock_user
            
            response = client.post('/api/v1/users', json=user_data)
            
        assert response.status_code == 201
        assert 'user_id' in response.json
        assert response.json['username'] == 'newuser'
    
    def test_login_success(self, client, test_user):
        """Test successful user login."""
        with patch('app.api.v1.auth.UserService.authenticate') as mock_auth:
            mock_auth.return_value = test_user
            
            response = client.post('/api/v1/auth/login', json={
                'username': 'testuser',
                'password': 'Test@1234'
            })
            
        assert response.status_code == 200
        assert 'access_token' in response.json
        assert 'refresh_token' in response.json
        assert 'user' in response.json
    
    def test_get_current_user(self, client, test_user, auth_headers):
        """Test getting the current authenticated user."""
        with patch('app.api.v1.users.UserService.get_by_id') as mock_get:
            mock_get.return_value = test_user
            
            response = client.get(
                '/api/v1/users/me',
                headers=auth_headers
            )
            
        assert response.status_code == 200
        assert response.json['username'] == 'testuser'
        assert response.json['email'] == 'test@example.com'
    
    def test_change_password(self, client, test_user, auth_headers):
        """Test changing the user's password."""
        with patch('app.api.v1.users.UserService.change_password') as mock_change:
            mock_change.return_value = True
            
            response = client.post(
                '/api/v1/users/change-password',
                json={
                    'current_password': 'OldPass123!',
                    'new_password': 'NewPass123!'
                },
                headers=auth_headers
            )
            
        assert response.status_code == 200
        assert response.json['message'] == 'Password updated successfully'
    
    def test_request_password_reset(self, client):
        """Test requesting a password reset."""
        with patch('app.api.v1.users.UserService.request_password_reset') as mock_reset:
            mock_reset.return_value = True
            
            response = client.post(
                '/api/v1/users/request-password-reset',
                json={'email': 'test@example.com'}
            )
            
        assert response.status_code == 200
        assert 'message' in response.json
    
    def test_reset_password(self, client):
        """Test resetting a password with a valid token."""
        with patch('app.api.v1.users.UserService.reset_password') as mock_reset:
            mock_reset.return_value = True
            
            response = client.post(
                '/api/v1/users/reset-password',
                json={
                    'token': 'valid_token',
                    'new_password': 'NewPass123!'
                }
            )
            
        assert response.status_code == 200
        assert 'message' in response.json
    
    def test_refresh_token(self, client, test_user):
        """Test refreshing an access token."""
        with patch('app.api.v1.auth.UserService.get_by_id') as mock_get:
            mock_get.return_value = test_user
            
            # First, get a refresh token
            with patch('app.api.v1.auth.UserService.authenticate') as mock_auth:
                mock_auth.return_value = test_user
                login_response = client.post('/api/v1/auth/login', json={
                    'username': 'testuser',
                    'password': 'Test@1234'
                })
                refresh_token = login_response.json['refresh_token']
            
            # Now refresh the token
            response = client.post(
                '/api/v1/auth/refresh',
                headers={'Authorization': f'Bearer {refresh_token}'}
            )
            
        assert response.status_code == 200
        assert 'access_token' in response.json
