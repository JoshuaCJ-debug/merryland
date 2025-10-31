"""Marshmallow schemas for User model."""
from marshmallow import fields, validate, validates, ValidationError
from datetime import datetime, timedelta
from .base import BaseSchema
import re

class UserBaseSchema(BaseSchema):
    """Base schema for User model."""
    username = fields.Str(
        required=True,
        validate=validate.Length(min=3, max=50),
        metadata={"description": "Unique username for login"}
    )
    email = fields.Email(
        required=True,
        metadata={"description": "User's email address"}
    )
    role = fields.Str(
        required=True,
        validate=validate.OneOf(["admin", "teacher", "student", "parent"],
                              error="Role must be one of: admin, teacher, student, parent"),
        metadata={"description": "User role"}
    )
    related_id = fields.Int(
        required=False,
        allow_none=True,
        metadata={"description": "ID from teachers, students, or parents table"}
    )
    is_active = fields.Bool(
        load_default=True,
        metadata={"description": "Whether the user account is active"}
    )
    last_login = fields.DateTime(
        format="iso",
        dump_only=True,
        metadata={"description": "Last login timestamp"}
    )
    created_at = fields.DateTime(
        format="iso",
        dump_only=True,
        metadata={"description": "Creation timestamp"}
    )
    updated_at = fields.DateTime(
        format="iso",
        dump_only=True,
        metadata={"description": "Last update timestamp"}
    )

    @validates('username')
    def validate_username(self, value):
        """Validate username format."""
        if not re.match(r'^[a-zA-Z0-9_.-]+$', value):
            raise ValidationError(
                "Username can only contain letters, numbers, underscores, dots, and hyphens."
            )

class UserCreateSchema(UserBaseSchema):
    """Schema for creating a new user."""
    password = fields.Str(
        required=True,
        validate=validate.Length(min=8),
        load_only=True,
        metadata={"description": "Password (at least 8 characters long)"}
    )

class UserUpdateSchema(BaseSchema):
    """Schema for updating an existing user."""
    email = fields.Email(required=False)
    role = fields.Str(
        required=False,
        validate=validate.OneOf(["admin", "teacher", "student", "parent"])
    )
    related_id = fields.Int(required=False, allow_none=True)
    is_active = fields.Bool(required=False)
    password = fields.Str(
        required=False,
        validate=validate.Length(min=8),
        load_only=True,
        metadata={"description": "New password (if changing)"}
    )

class UserResponseSchema(UserBaseSchema):
    """Schema for user response (excludes sensitive data)."""
    user_id = fields.Int(dump_only=True)
    reset_token = fields.Str(dump_only=True)
    reset_token_expires = fields.DateTime(format="iso", dump_only=True)

class UserLoginSchema(BaseSchema):
    """Schema for user login."""
    username = fields.Str(required=True)
    password = fields.Str(required=True, load_only=True)

class UserChangePasswordSchema(BaseSchema):
    """Schema for changing user password."""
    current_password = fields.Str(required=True, load_only=True)
    new_password = fields.Str(
        required=True,
        validate=validate.Length(min=8),
        load_only=True
    )

class UserResetPasswordRequestSchema(BaseSchema):
    """Schema for requesting password reset."""
    email = fields.Email(required=True)

class UserResetPasswordSchema(BaseSchema):
    """Schema for resetting password with token."""
    token = fields.Str(required=True, load_only=True)
    new_password = fields.Str(
        required=True,
        validate=validate.Length(min=8),
        load_only=True
    )
