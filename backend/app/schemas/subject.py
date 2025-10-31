"""Subject schema for request/response validation."""

from marshmallow import fields, validate, validates_schema, ValidationError
from .base import BaseSchema

class SubjectBaseSchema(BaseSchema):
    """Base schema for subject data."""
    
    subject_code = fields.Str(
        required=True,
        validate=validate.Length(min=2, max=20),
        metadata={"description": "Unique subject code (e.g., 'MATH101', 'ENG202')"}
    )
    subject_name = fields.Str(
        required=True,
        validate=validate.Length(min=2, max=100),
        metadata={"description": "Name of the subject"}
    )
    description = fields.Str(
        required=False,
        validate=validate.Length(max=500),
        metadata={"description": "Subject description"}
    )
    level_id = fields.Int(
        required=False,
        allow_none=True,
        metadata={"description": "ID of the level this subject belongs to (if any)"}
    )
    is_active = fields.Bool(
        required=False,
        dump_default=True,
        metadata={"description": "Whether the subject is currently active"}
    )
    hours_per_week = fields.Int(
        required=False,
        validate=validate.Range(min=1, max=20),
        metadata={"description": "Number of teaching hours per week"}
    )

    @validates_schema
    def validate_subject_code(self, data, **kwargs):
        """Validate subject code format."""
        if 'subject_code' in data:
            if not data['subject_code'].isalnum():
                raise ValidationError("Subject code must contain only letters and numbers", "subject_code")


class SubjectCreateSchema(SubjectBaseSchema):
    """Schema for creating a new subject."""
    pass


class SubjectUpdateSchema(SubjectBaseSchema):
    """Schema for updating an existing subject."""
    subject_code = fields.Str(
        required=False,
        validate=validate.Length(min=2, max=20),
        metadata={"description": "Unique subject code"}
    )
    subject_name = fields.Str(
        required=False,
        validate=validate.Length(min=2, max=100),
        metadata={"description": "Name of the subject"}
    )


class SubjectResponseSchema(SubjectBaseSchema):
    """Schema for subject response (read operations)."""
    subject_id = fields.Int(dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)
    level_name = fields.Str(dump_only=True)
    
    class Meta:
        """Meta options for the schema."""
        # Explicitly list all fields to include from the parent
        fields = [
            'subject_id', 'subject_code', 'subject_name', 'description',
            'level_id', 'is_active', 'hours_per_week', 'created_at',
            'updated_at', 'level_name'
        ]
        dump_only = [
            'subject_id', 'created_at', 'updated_at', 'level_name'
        ]


# Schema instances for different operations
subject_create_schema = SubjectCreateSchema()
subject_update_schema = SubjectUpdateSchema()
subject_response_schema = SubjectResponseSchema()
subjects_response_schema = SubjectResponseSchema(many=True)
