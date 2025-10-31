"""Teacher schema for request/response validation."""

from marshmallow import fields, validate, validates_schema, ValidationError
from datetime import date
from .base import BaseSchema, validate_email, validate_phone

class TeacherBaseSchema(BaseSchema):
    """Base schema for teacher data."""
    
    first_name = fields.Str(
        required=True,
        validate=validate.Length(min=2, max=100),
        metadata={"description": "Teacher's first name"}
    )
    last_name = fields.Str(
        required=True,
        validate=validate.Length(min=2, max=100),
        metadata={"description": "Teacher's last name"}
    )
    gender = fields.Str(
        required=False,
        validate=validate.OneOf(['Male', 'Female', 'Other']),
        metadata={"description": "Teacher's gender"}
    )
    date_of_birth = fields.Date(
        required=False,
        metadata={"description": "Teacher's date of birth (YYYY-MM-DD)"}
    )
    email = fields.Str(
        required=True,
        validate=validate_email,
        metadata={"description": "Teacher's email address"}
    )
    phone_number = fields.Str(
        required=False,
        validate=validate_phone,
        metadata={"description": "Teacher's phone number"}
    )
    address = fields.Str(
        required=False,
        validate=validate.Length(max=255),
        metadata={"description": "Residential address"}
    )
    qualification = fields.Str(
        required=False,
        validate=validate.Length(max=255),
        metadata={"description": "Teacher's highest qualification"}
    )
    date_joined = fields.Date(
        required=False,
        metadata={"description": "Date teacher joined the school (YYYY-MM-DD)"}
    )
    is_active = fields.Bool(
        required=False,
        dump_default=True,
        metadata={"description": "Whether the teacher is currently active"}
    )

    @validates_schema
    def validate_dates(self, data, **kwargs):
        """Validate date fields."""
        if 'date_of_birth' in data and data['date_of_birth']:
            if data['date_of_birth'] > date.today():
                raise ValidationError("Date of birth cannot be in the future", "date_of_birth")
        
        if 'date_joined' in data and data['date_joined']:
            if data['date_joined'] > date.today():
                raise ValidationError("Date joined cannot be in the future", "date_joined")


class TeacherCreateSchema(TeacherBaseSchema):
    """Schema for creating a new teacher."""
    pass


class TeacherUpdateSchema(TeacherBaseSchema):
    """Schema for updating an existing teacher."""
    email = fields.Str(
        required=False,  # Make email optional for updates
        validate=validate_email,
        metadata={"description": "Teacher's email address"}
    )


class TeacherResponseSchema(TeacherBaseSchema):
    """Schema for teacher response (read operations)."""
    teacher_id = fields.Int(dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)
    full_name = fields.Str(dump_only=True)
    
    class Meta:
        """Meta options for the schema."""
        # Explicitly list all fields to include from the parent
        fields = [
            'teacher_id', 'first_name', 'last_name', 'gender', 'date_of_birth',
            'email', 'phone_number', 'address', 'qualification', 'date_joined',
            'is_active', 'created_at', 'updated_at', 'full_name'
        ]
        dump_only = [
            'teacher_id', 'created_at', 'updated_at', 'full_name'
        ]


# Schema instances for different operations
teacher_create_schema = TeacherCreateSchema()
teacher_update_schema = TeacherUpdateSchema()
teacher_response_schema = TeacherResponseSchema()
teachers_response_schema = TeacherResponseSchema(many=True)
