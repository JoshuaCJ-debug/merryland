"""Subject API endpoints."""

from flask import request, current_app
from flask_restx import Resource, Namespace, fields, abort
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.models.subject import Subject
from app.services.subject_service import SubjectService
from app.schemas.subject import (
    subject_create_schema, subject_update_schema,
    subject_response_schema, subjects_response_schema
)

# Create namespace
api = Namespace('subjects', description='Subject operations')

# Request/Response models
subject_model = api.model('Subject', {
    'subject_id': fields.Integer(readonly=True, description='Subject ID'),
    'subject_code': fields.String(required=True, description='Subject code (e.g., MATH101)'),
    'subject_name': fields.String(required=True, description='Subject name'),
    'description': fields.String(description='Subject description'),
    'level_id': fields.Integer(description='Level ID'),
    'is_active': fields.Boolean(description='Whether the subject is active'),
    'hours_per_week': fields.Integer(description='Teaching hours per week')
})

# Initialize service
subject_service = SubjectService()

@api.route('/')
class SubjectList(Resource):
    """Resource for managing a collection of subjects."""
    
    @api.doc('list_subjects')
    @api.marshal_list_with(subject_model)
    @jwt_required()
    def get(self):
        """List all subjects with optional filtering."""
        try:
            # Get query parameters
            level_id = request.args.get('level_id', type=int)
            is_active = request.args.get('is_active', default=None, type=lambda v: v.lower() == 'true' if v else None)
            search = request.args.get('search', type=str)
            
            # Build filters
            filters = {}
            if level_id is not None:
                filters['level_id'] = level_id
            if is_active is not None:
                filters['is_active'] = is_active
                
            # Get pagination parameters
            page = request.args.get('page', 1, type=int)
            per_page = request.args.get('per_page', 20, type=int)
            
            # Get subjects with pagination
            subjects = subject_service.get_paginated(
                filters=filters,
                search=search,
                search_fields=['subject_code', 'subject_name'],
                page=page,
                per_page=per_page
            )
            
            return subjects_response_schema.dump(subjects)
            
        except Exception as e:
            current_app.logger.error(f"Error listing subjects: {str(e)}")
            abort(500, 'Failed to retrieve subjects')
    
    @api.doc('create_subject')
    @api.expect(subject_model, validate=True)
    @api.response(201, 'Subject created', subject_model)
    @api.response(400, 'Invalid input')
    @jwt_required()
    def post(self):
        """Create a new subject."""
        try:
            # Validate and deserialize input
            data = subject_create_schema.load(request.json)
            
            # Create subject
            subject = subject_service.create_subject(data)
            
            # Return created subject
            return subject_response_schema.dump(subject), 201
            
        except Exception as e:
            current_app.logger.error(f"Error creating subject: {str(e)}")
            abort(400, str(e))


@api.route('/<int:subject_id>')
@api.param('subject_id', 'The subject identifier')
@api.response(404, 'Subject not found')
class SubjectResource(Resource):
    """Resource for managing individual subjects."""
    
    @api.doc('get_subject')
    @api.marshal_with(subject_model)
    @jwt_required()
    def get(self, subject_id):
        """Get a subject by ID."""
        try:
            subject = subject_service.get_by_id(subject_id)
            if not subject:
                abort(404, 'Subject not found')
                
            return subject_response_schema.dump(subject)
            
        except Exception as e:
            current_app.logger.error(f"Error getting subject {subject_id}: {str(e)}")
            abort(500, 'Failed to retrieve subject')
    
    @api.doc('update_subject')
    @api.expect(subject_model, validate=False)
    @api.response(200, 'Subject updated', subject_model)
    @api.response(400, 'Invalid input')
    @api.response(404, 'Subject not found')
    @jwt_required()
    def put(self, subject_id):
        """Update a subject."""
        try:
            # Check if subject exists
            subject = subject_service.get_by_id(subject_id)
            if not subject:
                abort(404, 'Subject not found')
            
            # Validate and deserialize input
            data = subject_update_schema.load(request.json, partial=True)
            
            # Update subject
            updated_subject = subject_service.update_subject(subject_id, data)
            
            return subject_response_schema.dump(updated_subject)
            
        except Exception as e:
            current_app.logger.error(f"Error updating subject {subject_id}: {str(e)}")
            abort(400, str(e))
    
    @api.doc('delete_subject')
    @api.response(204, 'Subject deleted')
    @api.response(404, 'Subject not found')
    @jwt_required()
    def delete(self, subject_id):
        """Delete a subject."""
        try:
            # Check if subject exists
            subject = subject_service.get_by_id(subject_id)
            if not subject:
                abort(404, 'Subject not found')
            
            # Delete subject
            subject_service.delete(subject_id)
            
            return '', 204
            
        except Exception as e:
            current_app.logger.error(f"Error deleting subject {subject_id}: {str(e)}")
            abort(500, 'Failed to delete subject')


@api.route('/<int:subject_id>/teachers')
@api.param('subject_id', 'The subject identifier')
class SubjectTeachers(Resource):
    """Resource for managing subject teachers."""
    
    @api.doc('get_subject_teachers')
    @api.param('academic_year', 'Filter by academic year')
    @jwt_required()
    def get(self, subject_id):
        """Get all teachers who teach a subject."""
        try:
            academic_year = request.args.get('academic_year')
            teachers = subject_service.get_subject_teachers(subject_id, academic_year)
            return {'teachers': teachers}
            
        except Exception as e:
            current_app.logger.error(f"Error getting teachers for subject {subject_id}: {str(e)}")
            abort(500, 'Failed to retrieve subject teachers')


@api.route('/<int:subject_id>/classes')
@api.param('subject_id', 'The subject identifier')
class SubjectClasses(Resource):
    """Resource for managing classes where a subject is taught."""
    
    @api.doc('get_subject_classes')
    @api.param('academic_year', 'Filter by academic year')
    @jwt_required()
    def get(self, subject_id):
        """Get all classes where a subject is taught."""
        try:
            academic_year = request.args.get('academic_year')
            classes = subject_service.get_subject_classes(subject_id, academic_year)
            return {'classes': classes}
            
        except Exception as e:
            current_app.logger.error(f"Error getting classes for subject {subject_id}: {str(e)}")
            abort(500, 'Failed to retrieve subject classes')


@api.route('/<int:subject_id>/assign-teacher', methods=['POST'])
@api.param('subject_id', 'The subject identifier')
class AssignTeacher(Resource):
    """Resource for assigning teachers to subjects."""
    
    @api.doc('assign_teacher')
    @api.expect(api.model('TeacherAssignment', {
        'teacher_id': fields.Integer(required=True, description='ID of the teacher to assign'),
        'class_id': fields.Integer(required=True, description='ID of the class'),
        'academic_year': fields.String(required=True, description='Academic year (e.g., 2023/2024)')
    }))
    @api.response(200, 'Teacher assigned successfully')
    @api.response(400, 'Invalid input')
    @api.response(404, 'Subject, teacher, or class not found')
    @jwt_required()
    def post(self, subject_id):
        """Assign a teacher to teach a subject for a specific class and academic year."""
        try:
            data = request.get_json()
            
            # Validate required fields
            required_fields = ['teacher_id', 'class_id', 'academic_year']
            for field in required_fields:
                if field not in data or not data[field]:
                    abort(400, f"{field.replace('_', ' ').title()} is required")
            
            # Assign teacher to subject
            subject_service.assign_teacher(
                subject_id=subject_id,
                teacher_id=data['teacher_id'],
                class_id=data['class_id'],
                academic_year=data['academic_year']
            )
            
            return {'message': 'Teacher assigned successfully'}, 200
            
        except ServiceError as e:
            abort(e.status_code, str(e))
        except Exception as e:
            current_app.logger.error(f"Error assigning teacher to subject {subject_id}: {str(e)}")
            abort(500, 'Failed to assign teacher to subject')
