"""Base schema and validators for request/response validation."""

import re
from datetime import datetime, date
from marshmallow import Schema, fields, validate, ValidationError


class BaseSchema(Schema):
    """Base schema with common functionality for all schemas."""

    class Meta:
        """Meta options for the schema."""
        ordered = True
        datetimeformat = '%Y-%m-%dT%H:%M:%S'
        dateformat = '%Y-%m-%d'
    
    def handle_error(self, error, data, **kwargs):
        """Handle validation errors and format them consistently.
        
        Args:
            error: The validation error that occurred
            data: The data that failed validation
            **kwargs: Additional arguments
            
        Raises:
            ValidationError: Formatted validation error
        """
        error_messages = []
        for field_name, field_errors in error.messages.items():
            for error_msg in field_errors:
                error_messages.append(f"{field_name}: {error_msg}")
        
        raise ValidationError(
            status="error",
            message="Validation failed",
            code="validation_error",
            errors=error_messages
        )


def validate_email(email):
    """Validate email format.
    
    Args:
        email: Email address to validate
        
    Returns:
        str: The validated email
        
    Raises:
        ValidationError: If email format is invalid
    """
    if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
        raise ValidationError('Invalid email format')
    return email


def validate_phone(phone):
    """Validate phone number format.
    
    Args:
        phone: Phone number to validate
        
    Returns:
        str: The validated phone number
        
    Raises:
        ValidationError: If phone number format is invalid
    """
    if not re.match(r'^\+?[1-9]\d{9,14}$', phone):
        raise ValidationError('Invalid phone number format')
    return phone


def validate_password(password):
    """Validate password strength.
    
    Args:
        password: Password to validate
        
    Returns:
        str: The validated password
        
    Raises:
        ValidationError: If password doesn't meet strength requirements
    """
    if len(password) < 8:
        raise ValidationError("Password must be at least 8 characters long")
    if not re.search(r"[A-Z]", password):
        raise ValidationError("Password must contain at least one uppercase letter")
    if not re.search(r"[a-z]", password):
        raise ValidationError("Password must contain at least one lowercase letter")
    if not re.search(r"\d", password):
        raise ValidationError("Password must contain at least one number")
    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        raise ValidationError("Password must contain at least one special character")
    return password


def validate_year(year):
    """Validate academic year format (e.g., '2023/2024').
    
    Args:
        year: Academic year to validate
        
    Returns:
        str: The validated academic year
        
    Raises:
        ValidationError: If year format is invalid
    """
    if not re.match(r'^\d{4}/\d{4}$', year):
        raise ValidationError("Academic year must be in the format 'YYYY/YYYY'")
    
    try:
        start_year = int(year.split('/')[0])
        end_year = int(year.split('/')[1])
        
        if end_year != start_year + 1:
            raise ValidationError("End year must be one year after start year")
            
        current_year = date.today().year
        if start_year < current_year - 5 or start_year > current_year + 1:
            raise ValidationError(f"Start year must be between {current_year - 5} and {current_year + 1}")
            
    except (ValueError, IndexError):
        raise ValidationError("Invalid academic year format")
        
    return year


def validate_capacity(capacity):
    """Validate class capacity.
    
    Args:
        capacity: Class capacity to validate
        
    Returns:
        int: The validated capacity
        
    Raises:
        ValidationError: If capacity is invalid
    """
    if not isinstance(capacity, int) or capacity <= 0:
        raise ValidationError("Capacity must be a positive integer")
    if capacity > 100:
        raise ValidationError("Class capacity cannot exceed 100 students")
    return capacity
