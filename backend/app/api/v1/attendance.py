"""Attendance API endpoints."""

from flask import request, current_app
from flask_restx import Resource, Namespace, fields, abort
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime, date
from dateutil.parser import parse as parse_date

from app.models.attendance import Attendance
from app.services.attendance_service import AttendanceService
from app.schemas.attendance import (
    attendance_create_schema, attendance_update_schema,
    attendance_response_schema, attendances_response_schema,
    attendance_bulk_create_schema
)

# Create namespace
api = Namespace('attendance', description='Attendance operations')

# Request/Response models
attendance_model = api.model('Attendance', {
    'attendance_id': fields.Integer(readonly=True, description='Attendance record ID'),
    'student_id': fields.Integer(required=True, description='Student ID'),
    'class_id': fields.Integer(required=True, description='Class ID'),
    'subject_id': fields.Integer(description='Subject ID (optional)'),
    'date': fields.Date(required=True, description='Date of attendance (YYYY-MM-DD)'),
    'status': fields.String(
        required=True,
        enum=['present', 'absent', 'late', 'excused'],
        description='Attendance status'
    ),
    'session': fields.String(
        enum=['morning', 'afternoon', 'full_day'],
        default='full_day',
        description='Session of the day'
    ),
    'remarks': fields.String(description='Optional remarks'),
    'recorded_by': fields.Integer(required=True, description='User ID of the staff who recorded the attendance')
})

bulk_attendance_model = api.model('BulkAttendance', {
    'class_id': fields.Integer(required=True, description='Class ID'),
    'date': fields.Date(required=True, description='Date of attendance (YYYY-MM-DD)'),
    'session': fields.String(
        enum=['morning', 'afternoon', 'full_day'],
        default='full_day',
        description='Session of the day'
    ),
    'subject_id': fields.Integer(description='Subject ID (optional)'),
    'recorded_by': fields.Integer(required=True, description='User ID of the staff who recorded the attendance'),
    'attendance_data': fields.List(
        fields.Nested(api.model('AttendanceData', {
            'student_id': fields.Integer(required=True, description='Student ID'),
            'status': fields.String(
                required=True,
                enum=['present', 'absent', 'late', 'excused'],
                description='Attendance status',
                default='absent'
            ),
            'remarks': fields.String(description='Optional remarks')
        })),
        required=True,
        description='List of attendance records'
    )
})

# Initialize service
attendance_service = AttendanceService()

@api.route('/')
class AttendanceList(Resource):
    """Resource for managing a collection of attendance records."""
    
    @api.doc('list_attendance')
    @api.expect(api.parser()
        .add_argument('student_id', type=int, help='Filter by student ID')
        .add_argument('class_id', type=int, help='Filter by class ID')
        .add_argument('subject_id', type=int, help='Filter by subject ID')
        .add_argument('start_date', help='Start date (YYYY-MM-DD)')
        .add_argument('end_date', help='End date (YYYY-MM-DD)')
        .add_argument('session', choices=('morning', 'afternoon', 'full_day'), help='Filter by session')
        .add_argument('status', choices=('present', 'absent', 'late', 'excused'), help='Filter by status')
        .add_argument('page', type=int, default=1, help='Page number')
        .add_argument('per_page', type=int, default=20, help='Items per page'))
    @api.marshal_list_with(attendance_model)
    @jwt_required()
    def get(self):
        """List attendance records with optional filtering and pagination."""
        try:
            # Get query parameters
            student_id = request.args.get('student_id', type=int)
            class_id = request.args.get('class_id', type=int)
            subject_id = request.args.get('subject_id', type=int)
            start_date = request.args.get('start_date')
            end_date = request.args.get('end_date')
            session = request.args.get('session')
            status = request.args.get('status')
            
            # Parse dates
            start_date = parse_date(start_date).date() if start_date else None
            end_date = parse_date(end_date).date() if end_date else None
            
            # Build filters
            filters = {}
            if student_id is not None:
                filters['student_id'] = student_id
            if class_id is not None:
                filters['class_id'] = class_id
            if subject_id is not None:
                filters['subject_id'] = subject_id
            if session is not None:
                filters['session'] = session
            if status is not None:
                filters['status'] = status
            
            # Get pagination parameters
            page = request.args.get('page', 1, type=int)
            per_page = request.args.get('per_page', 20, type=int)
            
            # Get attendance records with pagination
            records = attendance_service.get_paginated(
                filters=filters,
                date_range=(start_date, end_date) if start_date or end_date else None,
                page=page,
                per_page=per_page,
                order_by='-date,student_id'
            )
            
            return attendances_response_schema.dump(records)
            
        except ValueError as e:
            abort(400, str(e))
        except Exception as e:
            current_app.logger.error(f"Error listing attendance: {str(e)}")
            abort(500, 'Failed to retrieve attendance records')
    
    @api.doc('create_attendance')
    @api.expect(attendance_model, validate=True)
    @api.response(201, 'Attendance recorded', attendance_model)
    @api.response(400, 'Invalid input')
    @api.response(404, 'Student or class not found')
    @api.response(409, 'Attendance already recorded for this session')
    @jwt_required()
    def post(self):
        """Create a new attendance record."""
        try:
            # Get current user ID if not provided
            data = request.get_json()
            if 'recorded_by' not in data:
                data['recorded_by'] = get_jwt_identity()
            
            # Validate and deserialize input
            attendance_data = attendance_create_schema.load(data)
            
            # Create attendance record
            attendance = attendance_service.create_attendance(attendance_data)
            
            return attendance_response_schema.dump(attendance), 201
            
        except Exception as e:
            status_code = getattr(e, 'status_code', 500)
            error_message = str(e) or 'Failed to record attendance'
            current_app.logger.error(f"Error creating attendance: {error_message}")
            abort(status_code, error_message)


@api.route('/bulk', methods=['POST'])
class BulkAttendance(Resource):
    """Resource for bulk attendance operations."""
    
    @api.doc('bulk_create_attendance')
    @api.expect(bulk_attendance_model, validate=True)
    @api.response(201, 'Attendance records created')
    @api.response(400, 'Invalid input')
    @api.response(404, 'Class or subject not found')
    @jwt_required()
    def post(self):
        """Create multiple attendance records at once."""
        try:
            # Get current user ID if not provided
            data = request.get_json()
            if 'recorded_by' not in data:
                data['recorded_by'] = get_jwt_identity()
            
            # Validate input
            attendance_data = attendance_bulk_create_schema.load(data)
            
            # Create attendance records
            success_count, error_count = attendance_service.bulk_create_attendance(attendance_data)
            
            return {
                'message': f'Successfully created {success_count} attendance records',
                'success_count': success_count,
                'error_count': error_count
            }, 201
            
        except Exception as e:
            status_code = getattr(e, 'status_code', 500)
            error_message = str(e) or 'Failed to record attendance'
            current_app.logger.error(f"Error in bulk attendance: {error_message}")
            abort(status_code, error_message)


@api.route('/<int:attendance_id>')
@api.param('attendance_id', 'The attendance record identifier')
@api.response(404, 'Attendance record not found')
class AttendanceResource(Resource):
    """Resource for managing individual attendance records."""
    
    @api.doc('get_attendance')
    @api.marshal_with(attendance_model)
    @jwt_required()
    def get(self, attendance_id):
        """Get an attendance record by ID."""
        try:
            attendance = attendance_service.get_by_id(attendance_id)
            if not attendance:
                abort(404, 'Attendance record not found')
                
            return attendance_response_schema.dump(attendance)
            
        except Exception as e:
            current_app.logger.error(f"Error getting attendance {attendance_id}: {str(e)}")
            abort(500, 'Failed to retrieve attendance record')
    
    @api.doc('update_attendance')
    @api.expect(attendance_model, validate=False)
    @api.response(200, 'Attendance updated', attendance_model)
    @api.response(400, 'Invalid input')
    @api.response(404, 'Attendance record not found')
    @jwt_required()
    def put(self, attendance_id):
        """Update an attendance record."""
        try:
            # Check if attendance record exists
            attendance = attendance_service.get_by_id(attendance_id)
            if not attendance:
                abort(404, 'Attendance record not found')
            
            # Validate and deserialize input
            data = attendance_update_schema.load(request.get_json(), partial=True)
            
            # Update attendance record
            updated_attendance = attendance_service.update(attendance_id, data)
            
            return attendance_response_schema.dump(updated_attendance)
            
        except Exception as e:
            status_code = getattr(e, 'status_code', 500)
            error_message = str(e) or 'Failed to update attendance record'
            current_app.logger.error(f"Error updating attendance {attendance_id}: {error_message}")
            abort(status_code, error_message)
    
    @api.doc('delete_attendance')
    @api.response(204, 'Attendance record deleted')
    @api.response(404, 'Attendance record not found')
    @jwt_required()
    def delete(self, attendance_id):
        """Delete an attendance record."""
        try:
            # Check if attendance record exists
            attendance = attendance_service.get_by_id(attendance_id)
            if not attendance:
                abort(404, 'Attendance record not found')
            
            # Delete attendance record
            attendance_service.delete(attendance_id)
            
            return '', 204
            
        except Exception as e:
            current_app.logger.error(f"Error deleting attendance {attendance_id}: {str(e)}")
            abort(500, 'Failed to delete attendance record')


@api.route('/class/<int:class_id>')
@api.param('class_id', 'The class identifier')
class ClassAttendance(Resource):
    """Resource for managing class attendance."""
    
    @api.doc('get_class_attendance')
    @api.param('start_date', 'Start date (YYYY-MM-DD)')
    @api.param('end_date', 'End date (YYYY-MM-DD)')
    @api.param('subject_id', 'Filter by subject ID')
    @api.param('session', 'Filter by session', enum=['morning', 'afternoon', 'full_day'])
    @jwt_required()
    def get(self, class_id):
        """Get attendance records for a class."""
        try:
            # Get query parameters
            start_date = request.args.get('start_date')
            end_date = request.args.get('end_date')
            subject_id = request.args.get('subject_id', type=int)
            session = request.args.get('session')
            
            # Parse dates
            start_date = parse_date(start_date).date() if start_date else None
            end_date = parse_date(end_date).date() if end_date else None
            
            # Get attendance records
            records = attendance_service.get_class_attendance(
                class_id=class_id,
                start_date=start_date,
                end_date=end_date,
                subject_id=subject_id,
                session=session
            )
            
            return {'attendance': records}
            
        except ValueError as e:
            abort(400, str(e))
        except Exception as e:
            current_app.logger.error(f"Error getting class {class_id} attendance: {str(e)}")
            abort(500, 'Failed to retrieve class attendance')


@api.route('/student/<int:student_id>')
@api.param('student_id', 'The student identifier')
class StudentAttendance(Resource):
    """Resource for managing student attendance."""
    
    @api.doc('get_student_attendance')
    @api.param('start_date', 'Start date (YYYY-MM-DD)')
    @api.param('end_date', 'End date (YYYY-MM-DD)')
    @api.param('subject_id', 'Filter by subject ID')
    @jwt_required()
    def get(self, student_id):
        """Get attendance records for a student."""
        try:
            # Get query parameters
            start_date = request.args.get('start_date')
            end_date = request.args.get('end_date')
            subject_id = request.args.get('subject_id', type=int)
            
            # Parse dates
            start_date = parse_date(start_date).date() if start_date else None
            end_date = parse_date(end_date).date() if end_date else None
            
            # Get attendance records
            records = attendance_service.get_student_attendance(
                student_id=student_id,
                start_date=start_date,
                end_date=end_date,
                subject_id=subject_id
            )
            
            return {'attendance': records}
            
        except ValueError as e:
            abort(400, str(e))
        except Exception as e:
            current_app.logger.error(f"Error getting student {student_id} attendance: {str(e)}")
            abort(500, 'Failed to retrieve student attendance')


@api.route('/summary/class/<int:class_id>')
@api.param('class_id', 'The class identifier')
class ClassAttendanceSummary(Resource):
    """Resource for class attendance summaries."""
    
    @api.doc('get_class_attendance_summary')
    @api.param('start_date', 'Start date (YYYY-MM-DD)')
    @api.param('end_date', 'End date (YYYY-MM-DD)')
    @api.param('subject_id', 'Filter by subject ID')
    @jwt_required()
    def get(self, class_id):
        """Get attendance summary for a class."""
        try:
            # Get query parameters
            start_date = request.args.get('start_date')
            end_date = request.args.get('end_date')
            subject_id = request.args.get('subject_id', type=int)
            
            # Parse dates
            start_date = parse_date(start_date).date() if start_date else None
            end_date = parse_date(end_date).date() if end_date else None
            
            # Get attendance summary
            summary = attendance_service.get_attendance_summary(
                class_id=class_id,
                start_date=start_date,
                end_date=end_date,
                subject_id=subject_id
            )
            
            return summary
            
        except ValueError as e:
            abort(400, str(e))
        except Exception as e:
            current_app.logger.error(f"Error getting class {class_id} attendance summary: {str(e)}")
            abort(500, 'Failed to generate attendance summary')
