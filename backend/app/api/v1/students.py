"""Student API endpoints."""

from flask import request, current_app
from flask_restx import Resource, Namespace, fields
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.models.student import Student
from app.services.student_service import StudentService
from app.schemas.student import (
    student_create_schema, student_update_schema,
    student_response_schema, students_response_schema
)

# Create namespace
api = Namespace('students', description='Student operations')

# Request/Response models
student_model = api.model('Student', {
    'student_id': fields.Integer(readonly=True, description='Student ID'),
    'admission_number': fields.String(required=True, description='Admission number'),
    'first_name': fields.String(required=True, description='First name'),
    'last_name': fields.String(required=True, description='Last name'),
    'email': fields.String(description='Email address'),
    'class_id': fields.Integer(description='Current class ID'),
    'is_active': fields.Boolean(description='Active status')
})

# Initialize service
student_service = StudentService()

@api.route('/')
class StudentList(Resource):
    """Resource for managing a collection of students."""
    
    @api.doc('list_students')
    @api.marshal_list_with(student_model)
    @jwt_required()
    def get(self):
        """List all students with optional filtering."""
        try:
            # Get query parameters
            class_id = request.args.get('class_id', type=int)
            is_active = request.args.get('is_active', default=None, type=lambda v: v.lower() == 'true' if v else None)
            search = request.args.get('search', type=str)
            
            # Build filters
            filters = {}
            if class_id is not None:
                filters['class_id'] = class_id
            if is_active is not None:
                filters['is_active'] = is_active
                
            # Get pagination parameters
            page = request.args.get('page', 1, type=int)
            per_page = request.args.get('per_page', 20, type=int)
            
            # Get students with pagination
            students = student_service.get_paginated(
                filters=filters,
                search=search,
                page=page,
                per_page=per_page
            )
            
            return students
            
        except Exception as e:
            current_app.logger.error(f"Error listing students: {str(e)}")
            api.abort(500, 'Failed to retrieve students')
    
    @api.doc('create_student')
    @api.expect(student_model, validate=True)
    @api.response(201, 'Student created', student_model)
    @api.response(400, 'Invalid input')
    @api.response(409, 'Student with admission number already exists')
    @jwt_required()
    def post(self):
        """Create a new student."""
        try:
            # Validate and deserialize input
            data = student_create_schema.load(request.json)
            
            # Create student
            student = student_service.create_student(data)
            
            # Return created student
            return student_response_schema.dump(student), 201
            
        except ValueError as e:
            api.abort(400, str(e))
        except Exception as e:
            current_app.logger.error(f"Error creating student: {str(e)}")
            api.abort(500, 'Failed to create student')


@api.route('/<int:student_id>')
@api.param('student_id', 'The student identifier')
@api.response(404, 'Student not found')
class StudentResource(Resource):
    """Resource for managing individual students."""
    
    @api.doc('get_student')
    @api.marshal_with(student_model)
    @jwt_required()
    def get(self, student_id):
        """Get a student by ID."""
        try:
            student = student_service.get_by_id(student_id)
            if not student:
                api.abort(404, 'Student not found')
                
            return student_response_schema.dump(student)
            
        except Exception as e:
            current_app.logger.error(f"Error getting student {student_id}: {str(e)}")
            api.abort(500, 'Failed to retrieve student')
    
    @api.doc('update_student')
    @api.expect(student_model, validate=False)
    @api.response(200, 'Student updated', student_model)
    @api.response(400, 'Invalid input')
    @api.response(404, 'Student not found')
    @jwt_required()
    def put(self, student_id):
        """Update a student."""
        try:
            # Check if student exists
            student = student_service.get_by_id(student_id)
            if not student:
                api.abort(404, 'Student not found')
            
            # Validate and deserialize input
            data = student_update_schema.load(request.json, partial=True)
            
            # Update student
            updated_student = student_service.update_student(student_id, data)
            
            return student_response_schema.dump(updated_student)
            
        except ValueError as e:
            api.abort(400, str(e))
        except Exception as e:
            current_app.logger.error(f"Error updating student {student_id}: {str(e)}")
            api.abort(500, 'Failed to update student')
    
    @api.doc('delete_student')
    @api.response(204, 'Student deleted')
    @api.response(404, 'Student not found')
    @jwt_required()
    def delete(self, student_id):
        """Delete a student."""
        try:
            # Check if student exists
            student = student_service.get_by_id(student_id)
            if not student:
                api.abort(404, 'Student not found')
            
            # Delete student
            student_service.delete_student(student_id)
            
            return '', 204
            
        except Exception as e:
            current_app.logger.error(f"Error deleting student {student_id}: {str(e)}")
            api.abort(500, 'Failed to delete student')


@api.route('/<int:student_id>/attendance')
@api.param('student_id', 'The student identifier')
class StudentAttendance(Resource):
    """Resource for managing student attendance."""
    
    @api.doc('get_student_attendance')
    @api.param('start_date', 'Start date (YYYY-MM-DD)')
    @api.param('end_date', 'End date (YYYY-MM-DD)')
    @jwt_required()
    def get(self, student_id):
        """Get attendance records for a student."""
        try:
            # Get query parameters
            start_date = request.args.get('start_date')
            end_date = request.args.get('end_date')
            
            # Get attendance records
            attendance = student_service.get_student_attendance(
                student_id=student_id,
                start_date=start_date,
                end_date=end_date
            )
            
            return attendance
            
        except Exception as e:
            current_app.logger.error(f"Error getting attendance for student {student_id}: {str(e)}")
            api.abort(500, 'Failed to retrieve attendance records')


@api.route('/<int:student_id>/results')
@api.param('student_id', 'The student identifier')
class StudentResults(Resource):
    """Resource for managing student exam results."""
    
    @api.doc('get_student_results')
    @api.param('exam_id', 'Filter by exam ID')
    @api.param('subject_id', 'Filter by subject ID')
    @jwt_required()
    def get(self, student_id):
        """Get exam results for a student."""
        try:
            # Get query parameters
            exam_id = request.args.get('exam_id', type=int)
            subject_id = request.args.get('subject_id', type=int)
            
            # Get results
            results = student_service.get_student_results(
                student_id=student_id,
                exam_id=exam_id,
                subject_id=subject_id
            )
            
            return results
            
        except Exception as e:
            current_app.logger.error(f"Error getting results for student {student_id}: {str(e)}")
            api.abort(500, 'Failed to retrieve exam results')
