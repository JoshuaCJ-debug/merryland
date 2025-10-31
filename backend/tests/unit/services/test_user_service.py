"""Unit tests for UserService class."""
import unittest
from unittest.mock import patch, MagicMock
from datetime import datetime, timedelta
import secrets
from werkzeug.security import generate_password_hash

from app.services.user_service import UserService
from app.models.user import User
from app.services.base_service import ServiceError

class TestUserService(unittest.TestCase):
    """Test cases for UserService."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.test_user_data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'Test@1234',
            'role': 'teacher',
            'related_id': 1,
            'is_active': True
        }
        self.test_user = User(
            user_id=1,
            username='testuser',
            email='test@example.com',
            password_hash=generate_password_hash('Test@1234'),
            role='teacher',
            related_id=1,
            is_active=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
    
    @patch('app.services.user_service.User')
    def test_create_user_success(self, mock_user_model):
        """Test creating a user successfully."""
        # Mock the user model to return our test user
        mock_user = MagicMock()
        mock_user.user_id = 1
        mock_user_model.return_value = mock_user
        mock_user_model.get_by_username.return_value = None
        mock_user_model.get_by_email.return_value = None
        
        # Call the service method
        result = UserService.create_user(self.test_user_data)
        
        # Assertions
        self.assertEqual(result.user_id, 1)
        mock_user.save.assert_called_once()
    
    @patch('app.services.user_service.User')
    def test_create_user_duplicate_username(self, mock_user_model):
        """Test creating a user with a duplicate username."""
        # Mock the user model to return an existing user with the same username
        mock_user_model.get_by_username.return_value = self.test_user
        
        # Test that it raises a ServiceError
        with self.assertRaises(ServiceError) as context:
            UserService.create_user(self.test_user_data)
            
        self.assertIn('already exists', str(context.exception))
    
    @patch('app.services.user_service.User')
    def test_authenticate_success(self, mock_user_model):
        """Test successful user authentication."""
        # Mock the user model to return our test user
        mock_user_model.get_by_username.return_value = self.test_user
        
        # Mock the verify_password method
        with patch.object(User, 'verify_password', return_value=True):
            result = UserService.authenticate('testuser', 'Test@1234')
            
        self.assertEqual(result, self.test_user)
    
    @patch('app.services.user_service.User')
    def test_authenticate_invalid_credentials(self, mock_user_model):
        """Test authentication with invalid credentials."""
        # Mock the user model to return our test user
        mock_user_model.get_by_username.return_value = self.test_user
        
        # Mock the verify_password method to return False
        with patch.object(User, 'verify_password', return_value=False):
            result = UserService.authenticate('testuser', 'wrongpassword')
            
        self.assertIsNone(result)
    
    @patch('app.services.user_service.User')
    def test_generate_reset_token(self, mock_user_model):
        """Test generating a password reset token."""
        # Mock the user model to return our test user
        mock_user_model.get_by_email.return_value = self.test_user
        
        # Mock the generate_reset_token method
        with patch.object(User, 'generate_reset_token', return_value='test_token'):
            token = UserService.generate_reset_token('test@example.com')
            
        self.assertEqual(token, 'test_token')
    
    @patch('app.services.user_service.User')
    def test_reset_password_success(self, mock_user_model):
        """Test resetting a password with a valid token."""
        # Create a test user with a valid reset token
        test_user = self.test_user
        test_user.reset_token = 'test_token'
        test_user.reset_token_expires = datetime.utcnow() + timedelta(hours=1)
        
        # Mock the user model to return our test user
        mock_user_model.get_by_reset_token.return_value = test_user
        
        # Mock the save method
        test_user.save = MagicMock()
        
        # Call the service method
        result = UserService.reset_password('test_token', 'NewPass123!')
        
        # Assertions
        self.assertTrue(result)
        self.assertIsNone(test_user.reset_token)
        self.assertIsNone(test_user.reset_token_expires)
        test_user.save.assert_called_once()
    
    @patch('app.services.user_service.User')
    def test_reset_password_expired_token(self, mock_user_model):
        """Test resetting a password with an expired token."""
        # Create a test user with an expired reset token
        test_user = self.test_user
        test_user.reset_token = 'expired_token'
        test_user.reset_token_expires = datetime.utcnow() - timedelta(hours=1)
        
        # Mock the user model to return our test user
        mock_user_model.get_by_reset_token.return_value = test_user
        
        # Call the service method
        result = UserService.reset_password('expired_token', 'NewPass123!')
        
        # Assertions
        self.assertFalse(result)
    
    @patch('app.services.user_service.User')
    def test_change_password_success(self, mock_user_model):
        """Test changing a password with the correct current password."""
        # Mock the user model to return our test user
        mock_user_model.get_by_id.return_value = self.test_user
        
        # Mock the verify_password and password setter
        with patch.object(User, 'verify_password', return_value=True), \
             patch.object(User, 'password', create=True):
            
            result = UserService.change_password(
                user_id=1,
                current_password='OldPass123!',
                new_password='NewPass123!'
            )
            
        self.assertTrue(result)
    
    @patch('app.services.user_service.User')
    def test_change_password_wrong_current_password(self, mock_user_model):
        """Test changing a password with an incorrect current password."""
        # Mock the user model to return our test user
        mock_user_model.get_by_id.return_value = self.test_user
        
        # Mock the verify_password to return False
        with patch.object(User, 'verify_password', return_value=False):
            result = UserService.change_password(
                user_id=1,
                current_password='WrongPass123!',
                new_password='NewPass123!'
            )
            
        self.assertFalse(result)

if __name__ == '__main__':
    unittest.main()
