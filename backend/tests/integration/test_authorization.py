"""Integration tests for the authorization system."""
import pytest
from flask import json
from app import create_app, db
from app.models.user import User
from werkzeug.security import generate_password_hash
from tests.test_utils import with_roles

class TestAuthorization:
    """Test cases for the authorization system."""
    
    @pytest.fixture(autouse=True)
    def setup(self, app, client, db):
        """Set up test data."""
        self.app = app
        self.client = client
        self.db = db
        
        # Create test users with different roles
        self.users = {}
        roles = ['admin', 'teacher', 'student']
        
        with app.app_context():
            for role in roles:
                user = User(
                    username=f'test_{role}',
                    email=f'{role}@test.com',
                    password_hash=generate_password_hash('testpass123'),
                    role=role,
                    is_active=True
                )
                db.session.add(user)
                self.users[role] = user
            db.session.commit()
            
            # Generate tokens for each user
            self.tokens = {}
            for role, user in self.users.items():
                response = self.client.post('/api/v1/auth/login', json={
                    'username': user.username,
                    'password': 'testpass123'
                })
                self.tokens[role] = response.json['access_token']
    
    def get_auth_headers(self, role):
        """Get auth headers for a specific role."""
        return {'Authorization': f'Bearer {self.tokens[role]}'}
    
    @pytest.mark.parametrize('endpoint,method,allowed_roles', [
        ('/api/v1/users', 'GET', ['admin']),
        ('/api/v1/teachers', 'POST', ['admin']),
        ('/api/v1/students', 'GET', ['admin', 'teacher']),
        ('/api/v1/classes', 'GET', ['admin', 'teacher']),
    ])
    def test_role_based_access(self, client, endpoint, method, allowed_roles):
        """Test that endpoints enforce role-based access control."""
        for role in ['admin', 'teacher', 'student']:
            headers = self.get_auth_headers(role)
            
            # Make the request
            if method == 'GET':
                response = client.get(endpoint, headers=headers)
            elif method == 'POST':
                response = client.post(endpoint, headers=headers, json={})
            
            # Check if access should be allowed
            if role in allowed_roles:
                assert response.status_code != 403, f"{role} should have access to {endpoint}"
            else:
                assert response.status_code == 403, f"{role} should not have access to {endpoint}"
    
    def test_admin_only_endpoints(self, client):
        """Test endpoints that should only be accessible by admins."""
        admin_headers = self.get_auth_headers('admin')
        teacher_headers = self.get_auth_headers('teacher')
        
        # Test user creation (admin only)
        user_data = {
            'username': 'new_user',
            'email': 'new@test.com',
            'password': 'Test@1234',
            'role': 'student'
        }
        
        # Admin should be able to create users
        response = client.post('/api/v1/users', headers=admin_headers, json=user_data)
        assert response.status_code == 201
        
        # Teacher should not be able to create users
        response = client.post('/api/v1/users', headers=teacher_headers, json=user_data)
        assert response.status_code == 403
    
    def test_teacher_access(self, client):
        """Test that teachers have appropriate access."""
        teacher_headers = self.get_auth_headers('teacher')
        
        # Teachers should be able to view students
        response = client.get('/api/v1/students', headers=teacher_headers)
        assert response.status_code == 200
        
        # But not create new teachers
        teacher_data = {
            'username': 'new_teacher',
            'email': 'new_teacher@test.com',
            'password': 'Test@1234',
            'role': 'teacher'
        }
        response = client.post('/api/v1/users', headers=teacher_headers, json=teacher_data)
        assert response.status_code == 403
    
    def test_student_restrictions(self, client):
        """Test that students have limited access."""
        student_headers = self.get_auth_headers('student')
        
        # Students should not be able to view other users
        response = client.get('/api/v1/users', headers=student_headers)
        assert response.status_code == 403
        
        # Or create new content
        class_data = {'name': 'Test Class', 'code': 'TC101'}
        response = client.post('/api/v1/classes', headers=student_headers, json=class_data)
        assert response.status_code == 403
