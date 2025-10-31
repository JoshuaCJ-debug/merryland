"""Attendance schema for request/response validation."""

from marshmallow import fields, validate, validates_schema, ValidationError
from datetime import date, datetime
from .base import BaseSchema

class AttendanceBaseSchema(BaseSchema):
    """Base schema for attendance data."""
    
    student_id = fields.Int(
        required=True,
        metadata={"description": "ID of the student"}
    )
    class_id = fields.Int(
        required=True,
        metadata={"description": "ID of the class"}
    )
    date = fields.Date(
        required=True,
        metadata={"description": "Date of attendance (YYYY-MM-DD)"}
    )
    status = fields.Str(
        required=True,
        validate=validate.OneOf(["present", "absent", "late", "excused"]),
        metadata={"description": "Attendance status (present/absent/late/excused)"}
    )
    remarks = fields.Str(
        required=False,
        validate=validate.Length(max=255),
        metadata={"description": "Optional remarks about the attendance"}
    )
    recorded_by = fields.Int(
        required=True,
        metadata={"description": "ID of the staff member who recorded the attendance"}
    )
    subject_id = fields.Int(
        required=False,
        allow_none=True,
        metadata={"description": "ID of the subject (for subject-specific attendance)"}
    )
    session = fields.Str(
        required=False,
        validate=validate.OneOf(["morning", "afternoon", "full_day"]),
        load_default="full_day",
        metadata={"description": "Session of the day (morning/afternoon/full_day)"}
    )

    @validates_schema
    def validate_date_not_future(self, data, **kwargs):
        """Validate that attendance date is not in the future."""
        if 'date' in data and data['date'] > date.today():
            raise ValidationError("Attendance date cannot be in the future", "date")


class AttendanceCreateSchema(AttendanceBaseSchema):
    """Schema for creating a new attendance record."""
    pass


class AttendanceBulkCreateSchema(BaseSchema):
    """Schema for bulk creating attendance records."""
    
    class_id = fields.Int(required=True)
    date = fields.Date(required=True)
    session = fields.Str(
        required=False,
        validate=validate.OneOf(["morning", "afternoon", "full_day"]),
        load_default="full_day"
    )
    subject_id = fields.Int(required=False, allow_none=True)
    attendance_data = fields.List(
        fields.Dict(
            keys=fields.Str(),
            values=fields.Raw()
        ),
        required=True
    )


class AttendanceUpdateSchema(AttendanceBaseSchema):
    """Schema for updating an existing attendance record."""
    student_id = fields.Int(required=False)
    class_id = fields.Int(required=False)
    date = fields.Date(required=False)
    recorded_by = fields.Int(required=False)


class AttendanceResponseSchema(AttendanceBaseSchema):
    """Schema for attendance response (read operations)."""
    attendance_id = fields.Int(dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)
    student_name = fields.Str(dump_only=True, attribute="student.full_name")
    class_name = fields.Str(dump_only=True, attribute="class_.class_name")
    recorded_by_name = fields.Str(dump_only=True, attribute="recorded_by_user.full_name")
    subject_name = fields.Str(dump_only=True, attribute="subject.subject_name")


# Schema instances for different operations
attendance_create_schema = AttendanceCreateSchema()
attendance_update_schema = AttendanceUpdateSchema()
attendance_response_schema = AttendanceResponseSchema()
attendances_response_schema = AttendanceResponseSchema(many=True)
attendance_bulk_create_schema = AttendanceBulkCreateSchema()
