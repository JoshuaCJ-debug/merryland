"""Class API endpoints."""

from flask import request, current_app
from flask_restx import Resource, Namespace, fields, abort
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.models.class_model import Class
from app.services.class_service import ClassService
from app.schemas.class_schema import (
    class_create_schema, class_update_schema,
    class_response_schema, classes_response_schema
)

# Create namespace
api = Namespace('classes', description='Class operations')

# Request/Response models
class_model = api.model('Class', {
    'class_id': fields.Integer(readonly=True, description='Class ID'),
    'class_name': fields.String(required=True, description='Class name (e.g., S1A, P5B)'),
    'level_id': fields.Integer(required=True, description='Level ID'),
    'academic_year': fields.String(required=True, description='Academic year (e.g., 2023/2024)'),
    'class_teacher_id': fields.Integer(description='Class teacher ID'),
    'capacity': fields.Integer(description='Maximum number of students')
})

# Initialize service
class_service = ClassService()

@api.route('/')
class ClassList(Resource):
    """Resource for managing a collection of classes."""
    
    @api.doc('list_classes')
    @api.marshal_list_with(class_model)
    @jwt_required()
    def get(self):
        """List all classes with optional filtering."""
        try:
            # Get query parameters
            level_id = request.args.get('level_id', type=int)
            academic_year = request.args.get('academic_year')
            
            # Build filters
            filters = {}
            if level_id is not None:
                filters['level_id'] = level_id
            if academic_year:
                filters['academic_year'] = academic_year
                
            # Get pagination parameters
            page = request.args.get('page', 1, type=int)
            per_page = request.args.get('per_page', 20, type=int)
            
            # Get classes with pagination
            classes = class_service.get_paginated(
                filters=filters,
                page=page,
                per_page=per_page
            )
            
            return classes_response_schema.dump(classes)
            
        except Exception as e:
            current_app.logger.error(f"Error listing classes: {str(e)}")
            abort(500, 'Failed to retrieve classes')
    
    @api.doc('create_class')
    @api.expect(class_model, validate=True)
    @api.response(201, 'Class created', class_model)
    @api.response(400, 'Invalid input')
    @jwt_required()
    def post(self):
        """Create a new class."""
        try:
            # Validate and deserialize input
            data = class_create_schema.load(request.json)
            
            # Create class
            class_ = class_service.create_class(data)
            
            # Return created class
            return class_response_schema.dump(class_), 201
            
        except Exception as e:
            current_app.logger.error(f"Error creating class: {str(e)}")
            abort(400, str(e))


@api.route('/<int:class_id>')
@api.param('class_id', 'The class identifier')
@api.response(404, 'Class not found')
class ClassResource(Resource):
    """Resource for managing individual classes."""
    
    @api.doc('get_class')
    @api.marshal_with(class_model)
    @jwt_required()
    def get(self, class_id):
        """Get a class by ID."""
        try:
            class_ = class_service.get_by_id(class_id)
            if not class_:
                abort(404, 'Class not found')
                
            return class_response_schema.dump(class_)
            
        except Exception as e:
            current_app.logger.error(f"Error getting class {class_id}: {str(e)}")
            abort(500, 'Failed to retrieve class')
    
    @api.doc('update_class')
    @api.expect(class_model, validate=False)
    @api.response(200, 'Class updated', class_model)
    @api.response(400, 'Invalid input')
    @api.response(404, 'Class not found')
    @jwt_required()
    def put(self, class_id):
        """Update a class."""
        try:
            # Check if class exists
            class_ = class_service.get_by_id(class_id)
            if not class_:
                abort(404, 'Class not found')
            
            # Validate and deserialize input
            data = class_update_schema.load(request.json, partial=True)
            
            # Update class
            updated_class = class_service.update_class(class_id, data)
            
            return class_response_schema.dump(updated_class)
            
        except Exception as e:
            current_app.logger.error(f"Error updating class {class_id}: {str(e)}")
            abort(400, str(e))
    
    @api.doc('delete_class')
    @api.response(204, 'Class deleted')
    @api.response(404, 'Class not found')
    @jwt_required()
    def delete(self, class_id):
        """Delete a class."""
        try:
            # Check if class exists
            class_ = class_service.get_by_id(class_id)
            if not class_:
                abort(404, 'Class not found')
            
            # Delete class
            class_service.delete(class_id)
            
            return '', 204
            
        except Exception as e:
            current_app.logger.error(f"Error deleting class {class_id}: {str(e)}")
            abort(500, 'Failed to delete class')


@api.route('/<int:class_id>/students')
@api.param('class_id', 'The class identifier')
class ClassStudents(Resource):
    """Resource for managing class students."""
    
    @api.doc('get_class_students')
    @jwt_required()
    def get(self, class_id):
        """Get all students in a class."""
        try:
            students = class_service.get_class_students(class_id)
            return {'students': students}
            
        except Exception as e:
            current_app.logger.error(f"Error getting students for class {class_id}: {str(e)}")
            abort(500, 'Failed to retrieve class students')


@api.route('/<int:class_id>/teachers')
@api.param('class_id', 'The class identifier')
class ClassTeachers(Resource):
    """Resource for managing class teachers."""
    
    @api.doc('get_class_teachers')
    @api.param('academic_year', 'Filter by academic year')
    @jwt_required()
    def get(self, class_id):
        """Get all teachers who teach a class."""
        try:
            academic_year = request.args.get('academic_year')
            teachers = class_service.get_class_teachers(class_id, academic_year)
            return {'teachers': teachers}
            
        except Exception as e:
            current_app.logger.error(f"Error getting teachers for class {class_id}: {str(e)}")
            abort(500, 'Failed to retrieve class teachers')


@api.route('/<int:class_id>/schedule')
@api.param('class_id', 'The class identifier')
class ClassSchedule(Resource):
    """Resource for managing class schedule."""
    
    @api.doc('get_class_schedule')
    @api.param('week_start', 'Filter by week start date (YYYY-MM-DD)')
    @jwt_required()
    def get(self, class_id):
        """Get class schedule/timetable."""
        try:
            week_start = request.args.get('week_start')
            schedule = class_service.get_class_schedule(class_id, week_start)
            return {'schedule': schedule}
            
        except Exception as e:
            current_app.logger.error(f"Error getting schedule for class {class_id}: {str(e)}")
            abort(500, 'Failed to retrieve class schedule')
