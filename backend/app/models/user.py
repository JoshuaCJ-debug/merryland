from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from .base_model import BaseModel
from database import execute_query, DatabaseError
from werkzeug.security import generate_password_hash, check_password_hash
import secrets

class User(BaseModel):
    """Model representing a user account"""
    
    TABLE_NAME = 'users'
    PRIMARY_KEY = 'user_id'  # Explicitly set the primary key field name
    
    def __init__(self, **kwargs):
        # Map 'id' to 'user_id' if 'id' is provided but 'user_id' is not
        if 'id' in kwargs and 'user_id' not in kwargs:
            kwargs['user_id'] = kwargs.pop('id')
            
        self.user_id = kwargs.get('user_id')
        self.username = kwargs.get('username')
        self.email = kwargs.get('email')
        self.first_name = kwargs.get('first_name')
        self.last_name = kwargs.get('last_name')
        self.password_hash = kwargs.get('password_hash')
        self.role = kwargs.get('role')  # admin, teacher, student, headteacher
        self.related_id = kwargs.get('related_id')  # ID from teachers, students, or headteachers table
        self.department = kwargs.get('department')  # Department for teachers/headteachers
        self.teacher_email = kwargs.get('teacher_email')  # Teacher's email for students
        self.last_login = kwargs.get('last_login')
        self.is_active = kwargs.get('is_active', True)
        self.reset_token = kwargs.get('reset_token')
        self.reset_token_expires = kwargs.get('reset_token_expires')
        self.created_at = kwargs.get('created_at')
        self.updated_at = kwargs.get('updated_at')
        
        # Lazy-loaded relationships
        self._related_entity = None
        
        # For compatibility with BaseModel's id-based operations
        self.id = self.user_id
    
    @property
    def password(self):
        """Password is write-only"""
        raise AttributeError('password is not a readable attribute')
    
    @password.setter
    def password(self, password: str):
        """Set password hash from plain password"""
        self.password_hash = generate_password_hash(password)
    
    def verify_password(self, password: str) -> bool:
        """Verify password against stored hash"""
        return check_password_hash(self.password_hash, password)
    
    def generate_reset_token(self, expires_in: int = 3600) -> str:
        """Generate a password reset token"""
        self.reset_token = secrets.token_urlsafe(32)
        self.reset_token_expires = datetime.utcnow() + timedelta(seconds=expires_in)
        self.save()
        return self.reset_token
    
    @classmethod
    def verify_reset_token(cls, token: str) -> Optional['User']:
        """Verify reset token and return user if valid"""
        try:
            rows = execute_query(
                f"SELECT * FROM {cls.TABLE_NAME} WHERE reset_token = %s AND reset_token_expires > %s",
                (token, datetime.utcnow()),
                fetch=True
            )
            if not rows:
                return None
            return cls._row_to_model(rows[0])
        except DatabaseError as e:
            raise DatabaseError(f"Error verifying reset token: {str(e)}")
    
    def reset_password(self, new_password: str) -> bool:
        """Reset user password and clear reset token"""
        self.password = new_password
        self.reset_token = None
        self.reset_token_expires = None
        return self.save()
    
    def get_related_entity(self):
        """Get the related entity (teacher, student, etc.) based on role"""
        if not self.related_id or not self.role:
            return None
            
        if self._related_entity is None:
            try:
                if self.role == 'teacher':
                    from .teacher import Teacher
                    self._related_entity = Teacher.get_by_id(self.related_id)
                elif self.role == 'student':
                    from .student import Student
                    self._related_entity = Student.get_by_id(self.related_id)
                elif self.role == 'headteacher':
                    from .headteacher import Headteacher
                    self._related_entity = Headteacher.get_by_id(self.related_id) if self.related_id else None
            except Exception as e:
                raise DatabaseError(f"Error getting related entity: {str(e)}")
                
        return self._related_entity
    
    def to_dict(self, include_related: bool = False) -> Dict[str, Any]:
        """Convert the model to a dictionary"""
        result = {
            'id': self.user_id,  # Include 'id' for API compatibility
            'user_id': self.user_id,
            'username': self.username,
            'email': self.email,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'role': self.role,
            'is_active': self.is_active,
            'last_login': self.last_login.isoformat() if self.last_login else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        if include_related and self.related_id:
            related = self.get_related_entity()
            if related:
                result[self.role] = related.to_dict()
        
        return result
    
    @classmethod
    def get_by_username(cls, username: str) -> Optional['User']:
        """Get a user by username"""
        try:
            rows = execute_query(
                f"SELECT * FROM {cls.TABLE_NAME} WHERE username = %s",
                (username,),
                fetch=True
            )
            return cls._row_to_model(rows[0]) if rows else None
        except DatabaseError as e:
            raise DatabaseError(f"Error getting user by username: {str(e)}")
    
    @classmethod
    def get_by_email(cls, email: str) -> Optional['User']:
        """Get a user by email"""
        try:
            rows = execute_query(
                f"SELECT * FROM {cls.TABLE_NAME} WHERE email = %s",
                (email,),
                fetch=True
            )
            return cls._row_to_model(rows[0]) if rows else None
        except DatabaseError as e:
            raise DatabaseError(f"Error getting user by email: {str(e)}")
    
    @classmethod
    def authenticate(cls, email_or_username: str, password: str) -> Optional['User']:
        """Authenticate a user by email or username"""
        # First try to find by email
        user = cls.get_by_email(email_or_username)
        
        # If not found by email, try by username
        if not user:
            user = cls.get_by_username(email_or_username)
            
        if user and user.verify_password(password):
            # Update last login
            user.update_last_login()
            return user
        return None
    
    def update_last_login(self) -> None:
        """Update the last login timestamp for the user"""
        self.last_login = datetime.utcnow()
        self.save()
    
    @classmethod
    def create_user(
        cls,
        username: str,
        password: str,
        email: str,
        role: str,
        related_id: int = None,
        is_active: bool = True
    ) -> 'User':
        """Create a new user with hashed password"""
        user = cls(
            username=username,
            email=email,
            role=role,
            related_id=related_id,
            is_active=is_active
        )
        user.password = password
        user.save()
        return user
