"""Class schema for request/response validation."""

from marshmallow import fields, validate, validates_schema, ValidationError
from datetime import date, datetime
from .base import BaseSchema, validate_year, validate_capacity

class ClassBaseSchema(BaseSchema):
    """Base schema for class data."""
    
    class_name = fields.Str(
        required=True,
        validate=validate.Length(min=2, max=50),
        metadata={"description": "Name of the class (e.g., 'S1A', 'P5B')"}
    )
    level_id = fields.Int(
        required=True,
        metadata={"description": "ID of the level this class belongs to"}
    )
    academic_year = fields.Str(
        required=True,
        validate=validate_year,
        metadata={"description": "Academic year (e.g., '2023/2024')"}
    )
    class_teacher_id = fields.Int(
        required=False,
        allow_none=True,
        metadata={"description": "ID of the class teacher (optional)"}
    )
    capacity = fields.Int(
        required=False,
        validate=validate_capacity,
        metadata={"description": "Maximum number of students in the class"}
    )

    @validates_schema
    def validate_teacher_exists(self, data, **kwargs):
        """Validate that the class teacher exists if provided."""
        if 'class_teacher_id' in data and data['class_teacher_id'] is not None:
            from app.models.teacher import Teacher
            if not Teacher.get_by_id(data['class_teacher_id']):
                raise ValidationError("Teacher not found", "class_teacher_id")


class ClassCreateSchema(ClassBaseSchema):
    """Schema for creating a new class."""
    pass


class ClassUpdateSchema(ClassBaseSchema):
    """Schema for updating an existing class."""
    class_name = fields.Str(
        required=False,
        validate=validate.Length(min=2, max=50),
        metadata={"description": "Name of the class"}
    )
    level_id = fields.Int(required=False)
    academic_year = fields.Str(
        required=False,
        validate=validate_year,
        metadata={"description": "Academic year (e.g., '2023/2024')"}
    )


class ClassResponseSchema(ClassBaseSchema):
    """Schema for class response (read operations)."""
    class_id = fields.Int(dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)
    
    # Nested fields
    level_name = fields.Str(dump_only=True)
    class_teacher_name = fields.Str(dump_only=True, attribute="class_teacher.full_name")
    student_count = fields.Method("get_student_count", dump_only=True)
    
    def get_student_count(self, obj):
        """Get the number of students in the class."""
        return len(obj.students) if hasattr(obj, 'students') else 0
    
    class Meta:
        """Meta options for the schema."""
        fields = [
            'class_id', 'class_name', 'level_id', 'academic_year', 
            'class_teacher_id', 'capacity', 'created_at', 'updated_at',
            'level_name', 'class_teacher_name', 'student_count'
        ]
        dump_only = [
            'class_id', 'created_at', 'updated_at', 'level_name',
            'class_teacher_name', 'student_count'
        ]


# Schema instances for different operations
class_create_schema = ClassCreateSchema()
class_update_schema = ClassUpdateSchema()
class_response_schema = ClassResponseSchema()
classes_response_schema = ClassResponseSchema(many=True)
