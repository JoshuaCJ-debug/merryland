from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import secrets
from werkzeug.security import generate_password_hash, check_password_hash

from ..models.user import User
from .base_service import BaseService, ServiceError

class UserService(BaseService[User]):
    """Service for handling user-related business logic"""
    
    def __init__(self):
        super().__init__(User)
    
    def register_user(
        self,
        username: str,
        email: str,
        password: str,
        role: str = 'student',
        related_id: int = None,
        is_active: bool = True
    ) -> User:
        """Register a new user with hashed password"""
        # Check if username or email already exists
        if self.get_by_username(username):
            raise ServiceError("Username already exists", status_code=400)
            
        if self.get_by_email(email):
            raise ServiceError("Email already registered", status_code=400)
        
        try:
            return User.create_user(
                username=username,
                password=password,
                email=email,
                role=role,
                related_id=related_id,
                is_active=is_active
            )
        except Exception as e:
            raise ServiceError(f"Error creating user: {str(e)}")
    
    def authenticate(self, username: str, password: str) -> Optional[User]:
        """Authenticate a user"""
        try:
            user = User.get_by_username(username)
            if not user:
                return None
                
            if not user.is_active:
                raise ServiceError("Account is deactivated", status_code=403)
                
            if not check_password_hash(user.password_hash, password):
                return None
                
            # Update last login
            user.last_login = datetime.utcnow()
            user.save()
            
            return user
            
        except ServiceError:
            raise
        except Exception as e:
            raise ServiceError(f"Authentication failed: {str(e)}")
    
    def get_by_username(self, username: str) -> Optional[User]:
        """Get user by username"""
        try:
            return User.get_by_username(username)
        except Exception as e:
            raise ServiceError(f"Error getting user by username: {str(e)}")
    
    def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        try:
            return User.get_by_email(email)
        except Exception as e:
            raise ServiceError(f"Error getting user by email: {str(e)}")
    
    def generate_reset_token(self, email: str) -> str:
        """Generate a password reset token"""
        user = self.get_by_email(email)
        if not user:
            raise ServiceError("No account found with that email", status_code=404)
            
        try:
            return user.generate_reset_token()
        except Exception as e:
            raise ServiceError(f"Error generating reset token: {str(e)}")
    
    def reset_password(self, token: str, new_password: str) -> bool:
        """Reset user password using a valid token"""
        user = User.verify_reset_token(token)
        if not user:
            raise ServiceError("Invalid or expired reset token", status_code=400)
            
        try:
            return user.reset_password(new_password)
        except Exception as e:
            raise ServiceError(f"Error resetting password: {str(e)}")
    
    def update_profile(self, user_id: int, data: Dict[str, Any]) -> Optional[User]:
        """Update user profile information"""
        user = self.get_by_id(user_id)
        if not user:
            return None
            
        # Filter out non-updatable fields
        restricted_fields = ['id', 'password_hash', 'created_at', 'updated_at']
        updates = {k: v for k, v in data.items() 
                  if hasattr(user, k) and k not in restricted_fields}
                  
        if not updates:
            return user
            
        try:
            for key, value in updates.items():
                setattr(user, key, value)
            user.save()
            return user
        except Exception as e:
            raise ServiceError(f"Error updating profile: {str(e)}")
    
    def change_password(
        self, 
        user_id: int, 
        current_password: str, 
        new_password: str
    ) -> bool:
        """Change user password"""
        user = self.get_by_id(user_id)
        if not user:
            raise ServiceError("User not found", status_code=404)
            
        if not check_password_hash(user.password_hash, current_password):
            raise ServiceError("Current password is incorrect", status_code=400)
            
        try:
            user.password = new_password
            user.save()
            return True
        except Exception as e:
            raise ServiceError(f"Error changing password: {str(e)}")
    
    def get_user_roles(self) -> List[Dict[str, str]]:
        """Get available user roles"""
        return [
            {'id': 'admin', 'name': 'Administrator'},
            {'id': 'teacher', 'name': 'Teacher'},
            {'id': 'student', 'name': 'Student'},
            {'id': 'parent', 'name': 'Parent'}
        ]
    
    def to_dict(self, user: User, include_related: bool = False) -> Dict[str, Any]:
        """Convert user object to dictionary"""
        if not user:
            return None
            
        return user.to_dict(include_related=include_related)
