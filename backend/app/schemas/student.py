"""Student schema for request/response validation."""

from marshmallow import fields, validate, validates_schema, ValidationError
from datetime import date, datetime
from .base import BaseSchema, validate_email, validate_phone

class StudentBaseSchema(BaseSchema):
    """Base schema for student data."""
    
    admission_number = fields.Str(
        required=True,
        validate=validate.Length(min=3, max=50),
        metadata={"description": "Unique admission number"}
    )
    first_name = fields.Str(
        required=True,
        validate=validate.Length(min=2, max=100),
        metadata={"description": "Student's first name"}
    )
    last_name = fields.Str(
        required=True,
        validate=validate.Length(min=2, max=100),
        metadata={"description": "Student's last name"}
    )
    gender = fields.Str(
        required=False,
        validate=validate.OneOf(['Male', 'Female', 'Other']),
        metadata={"description": "Student's gender"}
    )
    date_of_birth = fields.Date(
        required=False,
        metadata={"description": "Student's date of birth (YYYY-MM-DD)"}
    )
    email = fields.Str(
        required=False,
        validate=validate_email,
        metadata={"description": "Student's email address"}
    )
    phone_number = fields.Str(
        required=False,
        validate=validate_phone,
        metadata={"description": "Student's phone number"}
    )
    address = fields.Str(
        required=False,
        validate=validate.Length(max=255),
        metadata={"description": "Residential address"}
    )
    city = fields.Str(
        required=False,
        validate=validate.Length(max=100),
        metadata={"description": "City of residence"}
    )
    state = fields.Str(
        required=False,
        validate=validate.Length(max=100),
        metadata={"description": "State/Region of residence"}
    )
    country = fields.Str(
        required=False,
        load_default="Uganda",
        metadata={"description": "Country of residence"}
    )
    admission_date = fields.Date(
        required=False,
        metadata={"description": "Date of admission (YYYY-MM-DD)"}
    )
    class_id = fields.Int(
        required=False,
        metadata={"description": "ID of the current class"}
    )
    father_name = fields.Str(
        required=False,
        validate=validate.Length(max=200),
        metadata={"description": "Father's full name"}
    )
    mother_name = fields.Str(
        required=False,
        validate=validate.Length(max=200),
        metadata={"description": "Mother's full name"}
    )
    father_phone = fields.Str(
        required=False,
        validate=validate_phone,
        metadata={"description": "Father's phone number"}
    )
    mother_phone = fields.Str(
        required=False,
        validate=validate_phone,
        metadata={"description": "Mother's phone number"}
    )
    parent_email = fields.Str(
        required=False,
        validate=validate_email,
        metadata={"description": "Parent/Guardian email address"}
    )
    is_active = fields.Bool(
        required=False,
        dump_default=True,
        metadata={"description": "Whether the student is currently active"}
    )

    @validates_schema
    def validate_dates(self, data, **kwargs):
        """Validate date fields."""
        if 'date_of_birth' in data and data['date_of_birth']:
            if data['date_of_birth'] > date.today():
                raise ValidationError("Date of birth cannot be in the future", "date_of_birth")
        
        if 'admission_date' in data and data['admission_date']:
            if data['admission_date'] > date.today():
                raise ValidationError("Admission date cannot be in the future", "admission_date")


class StudentCreateSchema(StudentBaseSchema):
    """Schema for creating a new student."""
    pass


class StudentUpdateSchema(StudentBaseSchema):
    """Schema for updating an existing student."""
    admission_number = fields.Str(
        required=False,  # Make admission_number optional for updates
        validate=validate.Length(min=3, max=50),
        metadata={"description": "Unique admission number"}
    )


class StudentResponseSchema(StudentBaseSchema):
    """Schema for student response (read operations)."""
    student_id = fields.Int(dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)
    full_name = fields.Str(dump_only=True)
    
    class Meta:
        """Meta options for the schema."""
        # Explicitly list all fields to include from the parent
        fields = [
            'student_id', 'admission_number', 'first_name', 'last_name', 'gender',
            'date_of_birth', 'email', 'phone_number', 'address', 'city', 'state',
            'country', 'admission_date', 'class_id', 'father_name', 'mother_name',
            'father_phone', 'mother_phone', 'parent_email', 'is_active',
            'created_at', 'updated_at', 'full_name'
        ]
        dump_only = [
            'student_id', 'created_at', 'updated_at', 'full_name'
        ]


# Schema instances for different operations
student_create_schema = StudentCreateSchema()
student_update_schema = StudentUpdateSchema()
student_response_schema = StudentResponseSchema()
students_response_schema = StudentResponseSchema(many=True)
