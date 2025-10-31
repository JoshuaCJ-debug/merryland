"""Exam schema for request/response validation."""

from marshmallow import fields, validate, validates_schema, ValidationError
from datetime import date, datetime
from .base import BaseSchema

class ExamBaseSchema(BaseSchema):
    """Base schema for exam data."""
    
    exam_name = fields.Str(
        required=True,
        validate=validate.Length(min=2, max=100),
        metadata={"description": "Name of the exam"}
    )
    exam_type = fields.Str(
        required=True,
        validate=validate.OneOf(["quiz", "test", "mid_term", "final", "project", "assignment"]),
        metadata={"description": "Type of exam (quiz/test/mid_term/final/project/assignment)"}
    )
    class_id = fields.Int(
        required=True,
        metadata={"description": "ID of the class taking the exam"}
    )
    subject_id = fields.Int(
        required=True,
        metadata={"description": "ID of the subject being examined"}
    )
    exam_date = fields.Date(
        required=True,
        metadata={"description": "Date of the exam (YYYY-MM-DD)"}
    )
    start_time = fields.Time(
        required=False,
        metadata={"description": "Start time of the exam (HH:MM:SS)"}
    )
    end_time = fields.Time(
        required=False,
        metadata={"description": "End time of the exam (HH:MM:SS)"}
    )
    total_marks = fields.Float(
        required=True,
        validate=validate.Range(min=0),
        metadata={"description": "Total marks for the exam"}
    )
    passing_marks = fields.Float(
        required=False,
        validate=validate.Range(min=0),
        metadata={"description": "Passing marks for the exam"}
    )
    description = fields.Str(
        required=False,
        validate=validate.Length(max=500),
        metadata={"description": "Exam description or instructions"}
    )
    is_published = fields.Bool(
        required=False,
        dump_default=False,
        metadata={"description": "Whether the exam results are published"}
    )

    @validates_schema
    def validate_exam_times(self, data, **kwargs):
        """Validate that end time is after start time if both are provided."""
        if 'start_time' in data and 'end_time' in data and data['start_time'] and data['end_time']:
            if data['end_time'] <= data['start_time']:
                raise ValidationError("End time must be after start time", "end_time")
    
    @validates_schema
    def validate_exam_date(self, data, **kwargs):
        """Validate that exam date is not in the past."""
        if 'exam_date' in data and data['exam_date'] < date.today():
            raise ValidationError("Exam date cannot be in the past", "exam_date")


class ExamCreateSchema(ExamBaseSchema):
    """Schema for creating a new exam."""
    pass


class ExamUpdateSchema(ExamBaseSchema):
    """Schema for updating an existing exam."""
    exam_name = fields.Str(required=False, validate=validate.Length(min=2, max=100))
    exam_type = fields.Str(required=False, validate=validate.OneOf(["quiz", "test", "mid_term", "final", "project", "assignment"]))
    class_id = fields.Int(required=False)
    subject_id = fields.Int(required=False)
    exam_date = fields.Date(required=False)
    total_marks = fields.Float(required=False, validate=validate.Range(min=0))


class ExamResponseSchema(ExamBaseSchema):
    """Schema for exam response (read operations)."""
    exam_id = fields.Int(dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)
    class_name = fields.Str(dump_only=True, attribute="class_.class_name")
    subject_name = fields.Str(dump_only=True, attribute="subject.subject_name")
    
    class Meta:
        """Meta options for the schema."""
        # Explicitly list all fields to include from the parent
        fields = [
            'exam_id', 'exam_name', 'exam_type', 'class_id', 'subject_id',
            'exam_date', 'start_time', 'end_time', 'total_marks', 'passing_marks',
            'description', 'is_published', 'created_at', 'updated_at',
            'class_name', 'subject_name'
        ]
        dump_only = [
            'exam_id', 'created_at', 'updated_at', 'class_name', 'subject_name'
        ]


# Schema instances for different operations
exam_create_schema = ExamCreateSchema()
exam_update_schema = ExamUpdateSchema()
exam_response_schema = ExamResponseSchema()
exams_response_schema = ExamResponseSchema(many=True)
