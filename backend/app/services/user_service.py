from typing import Dict, List, Optional, Any, Union
from datetime import datetime, timedelta
import secrets
from werkzeug.security import generate_password_hash, check_password_hash
from ..models.user import User
from .base_service import BaseService, ServiceError
from database import execute_query, DatabaseError

class UserService(BaseService[User]):
    """Service for handling user-related business logic"""
    
    def __init__(self):
        super().__init__(User)
    
    def get_by_email(self, email: str) -> Optional[User]:
        """Get a user by email address"""
        try:
            return User.find_one({'email': email})
        except DatabaseError as e:
            raise ServiceError(f"Error fetching user by email: {str(e)}")
    
    def get_by_username(self, username: str) -> Optional[User]:
        """Get a user by username"""
        try:
            return User.find_one({'username': username})
        except DatabaseError as e:
            raise ServiceError(f"Error fetching user by username: {str(e)}")
    
    def create_user(self, user_data: Dict[str, Any]) -> User:
        """Create a new user with the provided data"""
        try:
            # Hash password if provided
            if 'password' in user_data:
                user_data['password_hash'] = User.hash_password(user_data.pop('password'))
            
            # Create the user
            user = User(**user_data)
            user.save()
            return user
        except DatabaseError as e:
            raise ServiceError(f"Error creating user: {str(e)}")
    
    def update_user(self, user_id: int, update_data: Dict[str, Any]) -> Optional[User]:
        """Update a user's information"""
        try:
            user = self.get_by_id(user_id)
            if not user:
                return None
                
            # Hash new password if provided
            if 'password' in update_data:
                update_data['password_hash'] = User.hash_password(update_data.pop('password'))
            
            # Update user fields
            for key, value in update_data.items():
                if hasattr(user, key):
                    setattr(user, key, value)
            
            user.save()
            return user
        except DatabaseError as e:
            raise ServiceError(f"Error updating user: {str(e)}")
    
    def authenticate(self, email: str, password: str) -> Optional[User]:
        """Authenticate a user by email and password"""
        user = self.get_by_email(email)
        if user and user.check_password(password):
            return user
        return None
    def register_user(
        self,
        username: str,
        email: str,
        password: str,
        first_name: str,
        last_name: str,
        role: str = 'student',
        related_id: int = None,
        department: str = None,
        teacher_email: str = None,
        is_active: bool = True
    ) -> User:
        """Register a new user with hashed password"""
        # Check if username or email already exists
        if self.get_by_username(username):
            raise ServiceError("Username already exists", status_code=400)
            
        if self.get_by_email(email):
            raise ServiceError("Email already registered", status_code=400)
        
        try:
            # Validate role-specific requirements
            if role == 'student' and teacher_email:
                # If teacher_email is provided, try to find the teacher
                teacher = User.get_by_email(teacher_email)
                if not teacher or teacher.role != 'teacher':
                    raise ServiceError("Invalid teacher email", status_code=400)
                related_id = teacher.user_id
            
            # Create the user with the provided data
            user = User(
                username=username,
                email=email,
                first_name=first_name,
                last_name=last_name,
                password=password,
                role=role,
                related_id=related_id,
                department=department if role in ['teacher', 'headteacher'] else None,
                teacher_email=teacher_email if role == 'student' else None,
                is_active=is_active
            )
            
            # Save the user
            user.save()
            return user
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
        """Get available user roles with descriptions"""
        return [
            {'id': 'admin', 'name': 'Administrator', 'description': 'Full system access'},
            {'id': 'headteacher', 'name': 'Head Teacher', 'description': 'Manages teachers and students'},
            {'id': 'teacher', 'name': 'Teacher', 'description': 'Teaches classes and manages students'},
            {'id': 'student', 'name': 'Student', 'description': 'Access to learning materials and grades'}
        ]
    
    def get_users_by_roles(
        self, 
        roles: List[str],
        page: int = 1, 
        per_page: int = 10,
        include_inactive: bool = False
    ) -> Dict[str, Any]:
        """
        Get users by their roles with pagination
        
        Args:
            roles: List of roles to filter by
            page: Page number (1-based)
            per_page: Number of items per page
            include_inactive: Whether to include inactive users
            
        Returns:
            Dictionary containing:
            - items: List of users
            - total: Total number of users
            - pages: Total number of pages
            - has_next: Whether there's a next page
            - has_prev: Whether there's a previous page
        """
        try:
            # Build the query conditions
            conditions = {}
            if not include_inactive:
                conditions['is_active'] = True
            if roles:
                conditions['role'] = roles  # This will use IN clause in find_all
            
            # Calculate offset for pagination
            offset = (page - 1) * per_page
            
            # Get paginated results
            users = User.find_all(
                conditions=conditions,
                limit=per_page,
                offset=offset
            )
            
            # Get total count
            total = User.count(conditions=conditions)
            total_pages = (total + per_page - 1) // per_page
            
            return {
                'items': users,
                'total': total,
                'pages': total_pages,
                'has_next': page < total_pages,
                'has_prev': page > 1,
                'page': page,
                'per_page': per_page
            }
            
        except Exception as e:
            raise ServiceError(f"Error getting users by roles: {str(e)}")
    
    def get_user_by_id(
        self, 
        user_id: int, 
        allowed_roles: List[str] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Get user by ID with optional role-based filtering
        
        Args:
            user_id: ID of the user to retrieve
            allowed_roles: If provided, only return the user if their role is in this list
            
        Returns:
            User dictionary or None if not found or not authorized
        """
        try:
            user = self.get_by_id(user_id)
            if not user:
                return None
                
            if allowed_roles and user.role not in allowed_roles:
                return None
                
            return self.to_dict(user, include_related=True)
            
        except Exception as e:
            raise ServiceError(f"Error getting user by ID: {str(e)}")
    
    def update_user(
        self, 
        user_id: int, 
        data: Dict[str, Any], 
        is_admin: bool = False
    ) -> Optional[Dict[str, Any]]:
        """
        Update user information with role-based restrictions
        
        Args:
            user_id: ID of the user to update
            data: Dictionary of fields to update
            is_admin: Whether the current user is an admin
            
        Returns:
            Updated user dictionary or None if not found
        """
        try:
            user = self.get_by_id(user_id)
            if not user:
                return None
                
            # Filter out restricted fields for non-admin users
            if not is_admin:
                restricted_fields = ['role', 'is_active', 'related_id']
                data = {k: v for k, v in data.items() if k not in restricted_fields}
            
            # Update user fields
            for key, value in data.items():
                if hasattr(user, key) and key != 'id':
                    setattr(user, key, value)
            
            user.updated_at = datetime.utcnow()
            db.session.commit()
            
            return self.to_dict(user, include_related=True)
            
        except Exception as e:
            db.session.rollback()
            raise ServiceError(f"Error updating user: {str(e)}")
    
    def delete_user(self, user_id: int) -> bool:
        """
        Delete a user
        
        Args:
            user_id: ID of the user to delete
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            user = self.get_by_id(user_id)
            if not user:
                return False
                
            # Soft delete by deactivating the account
            user.is_active = False
            user.updated_at = datetime.utcnow()
            db.session.commit()
            return True
            
        except Exception as e:
            db.session.rollback()
            raise ServiceError(f"Error deleting user: {str(e)}")
    
    def to_dict(self, user: User, include_related: bool = False) -> Dict[str, Any]:
        """
        Convert user object to dictionary with role-specific data
        
        Args:
            user: User object to convert
            include_related: Whether to include related data
            
        Returns:
            Dictionary representation of the user
        """
        if not user:
            return None
            
        result = user.to_dict(include_related=include_related)
        
        # Add role-specific data
        if user.role == 'admin':
            result['permissions'] = {
                'can_manage_system': True,
                'can_manage_users': True,
                'can_manage_all_classes': True,
                'can_view_reports': True
            }
        elif user.role == 'headteacher':
            result['permissions'] = {
                'can_manage_teachers': True,
                'can_manage_students': True,
                'can_view_reports': True,
                'can_manage_own_classes': True
            }
        elif user.role == 'teacher':
            result['permissions'] = {
                'can_manage_own_classes': True,
                'can_record_attendance': True,
                'can_grade_students': True
            }
        elif user.role == 'student':
            result['permissions'] = {
                'can_view_own_grades': True,
                'can_view_own_attendance': True
            }
            
        return result
