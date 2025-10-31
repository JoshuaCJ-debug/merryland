"""Marshmallow schemas for TeacherSubject model."""
from marshmallow import fields, validate, validates, ValidationError
from .base import BaseSchema

class TeacherSubjectBaseSchema(BaseSchema):
    """Base schema for TeacherSubject model."""
    teacher_id = fields.Int(
        required=True,
        metadata={"description": "ID of the teacher"}
    )
    subject_id = fields.Int(
        required=True,
        metadata={"description": "ID of the subject"}
    )
    is_primary = fields.Bool(
        load_default=False,
        metadata={"description": "Whether this is the teacher's primary subject"}
    )

class TeacherSubjectCreateSchema(TeacherSubjectBaseSchema):
    """Schema for creating a new teacher-subject relationship."""
    pass

class TeacherSubjectUpdateSchema(BaseSchema):
    """Schema for updating a teacher-subject relationship."""
    is_primary = fields.Bool(
        required=False,
        metadata={"description": "Whether this is the teacher's primary subject"}
    )

class TeacherSubjectResponseSchema(TeacherSubjectBaseSchema):
    """Schema for teacher-subject relationship response."""
    teacher_subject_id = fields.Int(dump_only=True)
    created_at = fields.DateTime(format="iso", dump_only=True)
    updated_at = fields.DateTime(format="iso", dump_only=True)
    
    class Meta(TeacherSubjectBaseSchema.Meta):
        """Meta options for the schema."""
        fields = ('teacher_subject_id', 'teacher_id', 'subject_id', 'is_primary', 
                 'created_at', 'updated_at')

# Additional schemas for related data
class TeacherSubjectDetailSchema(TeacherSubjectResponseSchema):
    """Schema for detailed teacher-subject relationship with related data."""
    teacher_name = fields.Str(dump_only=True)
    subject_name = fields.Str(dump_only=True)
    
    class Meta(TeacherSubjectResponseSchema.Meta):
        """Meta options for the schema."""
        fields = TeacherSubjectResponseSchema.Meta.fields + ('teacher_name', 'subject_name')

# Utility schemas for batch operations
class TeacherSubjectBatchCreateSchema(BaseSchema):
    """Schema for batch creating teacher-subject relationships."""
    teacher_ids = fields.List(
        fields.Int(),
        required=True,
        metadata={"description": "List of teacher IDs to associate with the subject"}
    )
    subject_ids = fields.List(
        fields.Int(),
        required=True,
        metadata={"description": "List of subject IDs to associate with the teacher"}
    )
    is_primary = fields.Bool(
        load_default=False,
        metadata={"description": "Whether these are primary assignments"}
    )
    
    @validates('teacher_ids')
    def validate_teacher_ids(self, value):
        """Validate that at least one teacher ID is provided."""
        if not value:
            raise ValidationError("At least one teacher ID is required.")
    
    @validates('subject_ids')
    def validate_subject_ids(self, value):
        """Validate that at least one subject ID is provided."""
        if not value:
            raise ValidationError("At least one subject ID is required.")
