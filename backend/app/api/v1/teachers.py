"""Teacher API endpoints."""

from flask import request, current_app
from flask_restx import Resource, Namespace, fields
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.models.teacher import Teacher
from app.services.teacher_service import TeacherService
from app.schemas.teacher import (
    teacher_create_schema, teacher_update_schema,
    teacher_response_schema, teachers_response_schema
)

# Create namespace
api = Namespace('teachers', description='Teacher operations')

# Request/Response models
teacher_model = api.model('Teacher', {
    'teacher_id': fields.Integer(readonly=True, description='Teacher ID'),
    'first_name': fields.String(required=True, description='First name'),
    'last_name': fields.String(required=True, description='Last name'),
    'email': fields.String(required=True, description='Email address'),
    'is_active': fields.Boolean(description='Active status')
})

# Initialize service
teacher_service = TeacherService()

@api.route('/')
class TeacherList(Resource):
    """Resource for managing a collection of teachers."""
    
    @api.doc('list_teachers')
    @api.marshal_list_with(teacher_model)
    @jwt_required()
    def get(self):
        """List all teachers with optional filtering."""
        try:
            # Get query parameters
            is_active = request.args.get('is_active', default=None, type=lambda v: v.lower() == 'true' if v else None)
            search = request.args.get('search', type=str)
            
            # Build filters
            filters = {}
            if is_active is not None:
                filters['is_active'] = is_active
                
            # Get pagination parameters
            page = request.args.get('page', 1, type=int)
            per_page = request.args.get('per_page', 20, type=int)
            
            # Get teachers with pagination
            teachers = teacher_service.get_paginated(
                filters=filters,
                search=search,
                page=page,
                per_page=per_page
            )
            
            return teachers
            
        except Exception as e:
            current_app.logger.error(f"Error listing teachers: {str(e)}")
            api.abort(500, 'Failed to retrieve teachers')
    
    @api.doc('create_teacher')
    @api.expect(teacher_model, validate=True)
    @api.response(201, 'Teacher created', teacher_model)
    @api.response(400, 'Invalid input')
    @api.response(409, 'Teacher with email already exists')
    @jwt_required()
    def post(self):
        """Create a new teacher."""
        try:
            # Validate and deserialize input
            data = teacher_create_schema.load(request.json)
            
            # Create teacher
            teacher = teacher_service.create_teacher(data)
            
            # Return created teacher
            return teacher_response_schema.dump(teacher), 201
            
        except ValueError as e:
            api.abort(400, str(e))
        except Exception as e:
            current_app.logger.error(f"Error creating teacher: {str(e)}")
            api.abort(500, 'Failed to create teacher')


@api.route('/<int:teacher_id>')
@api.param('teacher_id', 'The teacher identifier')
@api.response(404, 'Teacher not found')
class TeacherResource(Resource):
    """Resource for managing individual teachers."""
    
    @api.doc('get_teacher')
    @api.marshal_with(teacher_model)
    @jwt_required()
    def get(self, teacher_id):
        """Get a teacher by ID."""
        try:
            teacher = teacher_service.get_by_id(teacher_id)
            if not teacher:
                api.abort(404, 'Teacher not found')
                
            return teacher_response_schema.dump(teacher)
            
        except Exception as e:
            current_app.logger.error(f"Error getting teacher {teacher_id}: {str(e)}")
            api.abort(500, 'Failed to retrieve teacher')
    
    @api.doc('update_teacher')
    @api.expect(teacher_model, validate=False)
    @api.response(200, 'Teacher updated', teacher_model)
    @api.response(400, 'Invalid input')
    @api.response(404, 'Teacher not found')
    @jwt_required()
    def put(self, teacher_id):
        """Update a teacher."""
        try:
            # Check if teacher exists
            teacher = teacher_service.get_by_id(teacher_id)
            if not teacher:
                api.abort(404, 'Teacher not found')
            
            # Validate and deserialize input
            data = teacher_update_schema.load(request.json, partial=True)
            
            # Update teacher
            updated_teacher = teacher_service.update_teacher(teacher_id, data)
            
            return teacher_response_schema.dump(updated_teacher)
            
        except ValueError as e:
            api.abort(400, str(e))
        except Exception as e:
            current_app.logger.error(f"Error updating teacher {teacher_id}: {str(e)}")
            api.abort(500, 'Failed to update teacher')
    
    @api.doc('delete_teacher')
    @api.response(204, 'Teacher deleted')
    @api.response(404, 'Teacher not found')
    @jwt_required()
    def delete(self, teacher_id):
        """Delete a teacher."""
        try:
            # Check if teacher exists
            teacher = teacher_service.get_by_id(teacher_id)
            if not teacher:
                api.abort(404, 'Teacher not found')
            
            # Delete teacher
            teacher_service.delete_teacher(teacher_id)
            
            return '', 204
            
        except Exception as e:
            current_app.logger.error(f"Error deleting teacher {teacher_id}: {str(e)}")
            api.abort(500, 'Failed to delete teacher')


@api.route('/<int:teacher_id>/subjects')
@api.param('teacher_id', 'The teacher identifier')
class TeacherSubjects(Resource):
    """Resource for managing teacher's subjects."""
    
    @api.doc('get_teacher_subjects')
    @api.param('academic_year', 'Filter by academic year')
    @jwt_required()
    def get(self, teacher_id):
        """Get subjects taught by a teacher."""
        try:
            # Get query parameters
            academic_year = request.args.get('academic_year')
            
            # Get teacher's subjects
            subjects = teacher_service.get_teacher_subjects(
                teacher_id=teacher_id,
                academic_year=academic_year
            )
            
            return subjects
            
        except Exception as e:
            current_app.logger.error(f"Error getting subjects for teacher {teacher_id}: {str(e)}")
            api.abort(500, 'Failed to retrieve subjects')


@api.route('/<int:teacher_id>/classes')
@api.param('teacher_id', 'The teacher identifier')
class TeacherClasses(Resource):
    """Resource for managing teacher's classes."""
    
    @api.doc('get_teacher_classes')
    @api.param('academic_year', 'Filter by academic year')
    @jwt_required()
    def get(self, teacher_id):
        """Get classes taught by a teacher."""
        try:
            # Get query parameters
            academic_year = request.args.get('academic_year')
            
            # Get teacher's classes
            classes = teacher_service.get_teacher_classes(
                teacher_id=teacher_id,
                academic_year=academic_year
            )
            
            return classes
            
        except Exception as e:
            current_app.logger.error(f"Error getting classes for teacher {teacher_id}: {str(e)}")
            api.abort(500, 'Failed to retrieve classes')


@api.route('/<int:teacher_id>/timetable')
@api.param('teacher_id', 'The teacher identifier')
class TeacherTimetable(Resource):
    """Resource for managing teacher's timetable."""
    
    @api.doc('get_teacher_timetable')
    @api.param('week_start', 'Start date of the week (YYYY-MM-DD)')
    @jwt_required()
    def get(self, teacher_id):
        """Get teacher's timetable."""
        try:
            # Get query parameters
            week_start = request.args.get('week_start')
            
            # Get teacher's timetable
            timetable = teacher_service.get_teacher_timetable(
                teacher_id=teacher_id,
                week_start=week_start
            )
            
            return timetable
            
        except Exception as e:
            current_app.logger.error(f"Error getting timetable for teacher {teacher_id}: {str(e)}")
            api.abort(500, 'Failed to retrieve timetable')
