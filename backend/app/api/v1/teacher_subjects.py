"""API endpoints for managing teacher-subject relationships."""
from flask import request
from flask_restx import Namespace, Resource, fields
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt

from app.services.teacher_subject_service import TeacherSubjectService
from app.schemas.teacher_subject import (
    TeacherSubjectCreateSchema,
    TeacherSubjectUpdateSchema,
    TeacherSubjectResponseSchema,
    TeacherSubjectBatchCreateSchema
)
from app.auth import admin_required, teacher_required
from app.utils.helpers import validate_and_load

api = Namespace('teacher-subjects', description='Teacher-subject relationship operations')

# Request models
teacher_subject_create_model = api.model('TeacherSubjectCreate', {
    'teacher_id': fields.Integer(required=True, description='ID of the teacher'),
    'subject_id': fields.Integer(required=True, description='ID of the subject'),
    'is_primary': fields.Boolean(description='Whether this is the primary subject for the teacher')
})

teacher_subject_update_model = api.model('TeacherSubjectUpdate', {
    'is_primary': fields.Boolean(description='Whether this is the primary subject for the teacher')
})

batch_create_model = api.model('BatchTeacherSubjectCreate', {
    'teacher_ids': fields.List(fields.Integer, required=True, description='List of teacher IDs'),
    'subject_ids': fields.List(fields.Integer, required=True, description='List of subject IDs'),
    'is_primary': fields.Boolean(description='Whether these are primary assignments')
})

@api.route('')
class TeacherSubjectList(Resource):
    @api.doc('list_teacher_subjects', security='jwt')
    @api.param('teacher_id', 'Filter by teacher ID')
    @api.param('subject_id', 'Filter by subject ID')
    @api.param('is_primary', 'Filter by primary status')
    @jwt_required()
    def get(self):
        """List all teacher-subject relationships with optional filtering."""
        teacher_id = request.args.get('teacher_id', type=int)
        subject_id = request.args.get('subject_id', type=int)
        is_primary = request.args.get('is_primary', type=lambda x: x.lower() == 'true' if x else None)
        
        if teacher_id and subject_id:
            # Get specific relationship
            result = TeacherSubjectService.get_by_teacher_and_subject(teacher_id, subject_id)
            if not result:
                return {'message': 'Teacher-subject relationship not found'}, 404
            return TeacherSubjectResponseSchema().dump(result), 200
        
        # Get all relationships with optional filtering
        query = """
            SELECT ts.*, t.first_name, t.last_name, s.name as subject_name
            FROM teacher_subjects ts
            JOIN teachers t ON ts.teacher_id = t.teacher_id
            JOIN subjects s ON ts.subject_id = s.subject_id
            WHERE 1=1
        """
        params = []
        
        if teacher_id:
            query += " AND ts.teacher_id = %s"
            params.append(teacher_id)
            
        if subject_id:
            query += " AND ts.subject_id = %s"
            params.append(subject_id)
            
        if is_primary is not None:
            query += " AND ts.is_primary = %s"
            params.append(is_primary)
            
        query += " ORDER BY t.last_name, t.first_name, s.name"
        
        try:
            results = execute_query(query, params, fetch=True) or []
            return [{
                'teacher_subject_id': row['teacher_subject_id'],
                'teacher_id': row['teacher_id'],
                'teacher_name': f"{row['first_name']} {row['last_name']}",
                'subject_id': row['subject_id'],
                'subject_name': row['subject_name'],
                'is_primary': bool(row['is_primary']),
                'created_at': row['created_at'].isoformat() if row['created_at'] else None,
                'updated_at': row['updated_at'].isoformat() if row['updated_at'] else None
            } for row in results], 200
        except Exception as e:
            return {'message': str(e)}, 500
    
    @api.doc('create_teacher_subject', security='jwt')
    @api.expect(teacher_subject_create_model)
    @admin_required
    def post(self):
        """Create a new teacher-subject relationship."""
        data = validate_and_load(TeacherSubjectCreateSchema, request.get_json())
        result = TeacherSubjectService.assign_teacher_to_subject(
            teacher_id=data['teacher_id'],
            subject_id=data['subject_id'],
            is_primary=data.get('is_primary', False)
        )
        
        if not result['success']:
            return {'message': result['message']}, 400
            
        return result['data'], 201

@api.route('/batch')
class TeacherSubjectBatch(Resource):
    @api.doc('batch_create_teacher_subjects', security='jwt')
    @api.expect(batch_create_model)
    @admin_required
    def post(self):
        """Batch create multiple teacher-subject relationships."""
        data = validate_and_load(TeacherSubjectBatchCreateSchema, request.get_json())
        result = TeacherSubjectService.batch_assign_teachers_to_subjects(
            teacher_ids=data['teacher_ids'],
            subject_ids=data['subject_ids'],
            is_primary=data.get('is_primary', False)
        )
        
        return {
            'message': 'Batch assignment completed',
            'results': {
                'successful': len(result['success']),
                'errors': len(result['errors']),
                'existing': len(result['existing'])
            },
            'details': result
        }, 201

@api.route('/<int:teacher_subject_id>')
@api.param('teacher_subject_id', 'The teacher-subject relationship identifier')
@api.response(404, 'Teacher-subject relationship not found')
class TeacherSubjectResource(Resource):
    @api.doc('get_teacher_subject', security='jwt')
    @jwt_required()
    def get(self, teacher_subject_id):
        """Get a teacher-subject relationship by ID."""
        relationship = TeacherSubjectService.get_by_id(teacher_subject_id)
        if not relationship:
            api.abort(404, 'Teacher-subject relationship not found')
            
        return TeacherSubjectResponseSchema().dump(relationship), 200
    
    @api.doc('update_teacher_subject', security='jwt')
    @api.expect(teacher_subject_update_model)
    @admin_required
    def put(self, teacher_subject_id):
        """Update a teacher-subject relationship."""
        relationship = TeacherSubjectService.get_by_id(teacher_subject_id)
        if not relationship:
            api.abort(404, 'Teacher-subject relationship not found')
            
        data = validate_and_load(TeacherSubjectUpdateSchema, request.get_json(), partial=True)
        
        # Only update is_primary for now
        if 'is_primary' in data:
            relationship.is_primary = data['is_primary']
            relationship.save()
            
        return TeacherSubjectResponseSchema().dump(relationship), 200
    
    @api.doc('delete_teacher_subject', security='jwt')
    @api.response(204, 'Teacher-subject relationship deleted')
    @admin_required
    def delete(self, teacher_subject_id):
        """Delete a teacher-subject relationship."""
        relationship = TeacherSubjectService.get_by_id(teacher_subject_id)
        if not relationship:
            api.abort(404, 'Teacher-subject relationship not found')
            
        if relationship.delete():
            return '', 204
        return {'message': 'Failed to delete relationship'}, 500

@api.route('/teacher/<int:teacher_id>/subjects')
@api.param('teacher_id', 'The teacher identifier')
class TeacherSubjects(Resource):
    @api.doc('get_teacher_subjects', security='jwt')
    @jwt_required()
    def get(self, teacher_id):
        """Get all subjects assigned to a teacher."""
        try:
            subjects = TeacherSubjectService.get_teacher_subjects(teacher_id)
            return subjects, 200
        except Exception as e:
            return {'message': str(e)}, 500

@api.route('/subject/<int:subject_id>/teachers')
@api.param('subject_id', 'The subject identifier')
class SubjectTeachers(Resource):
    @api.doc('get_subject_teachers', security='jwt')
    @jwt_required()
    def get(self, subject_id):
        """Get all teachers assigned to a subject."""
        try:
            teachers = TeacherSubjectService.get_subject_teachers(subject_id)
            return teachers, 200
        except Exception as e:
            return {'message': str(e)}, 500

@api.route('/teacher/<int:teacher_id>/subject/<int:subject_id>')
@api.param('teacher_id', 'The teacher identifier')
@api.param('subject_id', 'The subject identifier')
class TeacherSubjectRelationship(Resource):
    @api.doc('get_teacher_subject_relationship', security='jwt')
    @jwt_required()
    def get(self, teacher_id, subject_id):
        """Get a specific teacher-subject relationship."""
        relationship = TeacherSubjectService.get_by_teacher_and_subject(teacher_id, subject_id)
        if not relationship:
            api.abort(404, 'Teacher is not assigned to this subject')
            
        return TeacherSubjectResponseSchema().dump(relationship), 200
    
    @api.doc('remove_teacher_from_subject', security='jwt')
    @api.response(204, 'Teacher removed from subject')
    @admin_required
    def delete(self, teacher_id, subject_id):
        """Remove a teacher from a subject."""
        success = TeacherSubjectService.remove_teacher_from_subject(teacher_id, subject_id)
        if not success:
            api.abort(404, 'Teacher is not assigned to this subject')
            
        return '', 204
