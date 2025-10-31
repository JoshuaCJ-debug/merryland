"""Exam API endpoints."""

from flask import request, current_app
from flask_restx import Resource, Namespace, fields, abort
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime, date
from dateutil.parser import parse as parse_date

from app.models.exam import Exam, ExamResult
from app.services.exam_service import ExamService
from app.schemas.exam import (
    exam_create_schema, exam_update_schema,
    exam_response_schema, exams_response_schema
)

# Create namespace and models
api = Namespace('exams', description='Exam operations')

exam_model = api.model('Exam', {
    'exam_id': fields.Integer(readonly=True),
    'exam_name': fields.String(required=True),
    'exam_type': fields.String(required=True, enum=['quiz', 'test', 'mid_term', 'final']),
    'class_id': fields.Integer(required=True),
    'subject_id': fields.Integer(required=True),
    'exam_date': fields.Date(required=True),
    'total_marks': fields.Float(required=True),
    'passing_marks': fields.Float(),
    'is_published': fields.Boolean(default=False)
})

exam_result_model = api.model('ExamResult', {
    'result_id': fields.Integer(readonly=True),
    'exam_id': fields.Integer(required=True),
    'student_id': fields.Integer(required=True),
    'marks_obtained': fields.Float(required=True),
    'grade': fields.String(),
    'remarks': fields.String()
})

# Initialize service
exam_service = ExamService()

@api.route('/')
class ExamList(Resource):
    @api.doc('list_exams')
    @api.marshal_list_with(exam_model)
    @jwt_required()
    def get(self):
        """List all exams with filtering."""
        try:
            filters = {
                'class_id': request.args.get('class_id', type=int),
                'subject_id': request.args.get('subject_id', type=int),
                'exam_type': request.args.get('exam_type'),
                'is_published': request.args.get('is_published', type=lambda v: v.lower() == 'true' if v else None)
            }
            
            # Remove None values
            filters = {k: v for k, v in filters.items() if v is not None}
            
            exams = exam_service.get_paginated(
                filters=filters,
                page=request.args.get('page', 1, type=int),
                per_page=request.args.get('per_page', 20, type=int)
            )
            
            return exams_response_schema.dump(exams)
            
        except Exception as e:
            current_app.logger.error(f"Error listing exams: {str(e)}")
            abort(500, 'Failed to retrieve exams')
    
    @api.doc('create_exam')
    @api.expect(exam_model, validate=True)
    @api.response(201, 'Exam created', exam_model)
    @jwt_required()
    def post(self):
        """Create a new exam."""
        try:
            exam_data = exam_create_schema.load(request.get_json())
            exam = exam_service.create_exam(exam_data)
            return exam_response_schema.dump(exam), 201
        except Exception as e:
            status_code = getattr(e, 'status_code', 500)
            abort(status_code, str(e) or 'Failed to create exam')

@api.route('/<int:exam_id>')
@api.param('exam_id', 'The exam identifier')
class ExamResource(Resource):
    @api.doc('get_exam')
    @api.marshal_with(exam_model)
    @jwt_required()
    def get(self, exam_id):
        """Get an exam by ID."""
        exam = exam_service.get_by_id(exam_id)
        if not exam:
            abort(404, 'Exam not found')
        return exam_response_schema.dump(exam)
    
    @api.doc('update_exam')
    @api.expect(exam_model, validate=False)
    @api.response(200, 'Exam updated', exam_model)
    @jwt_required()
    def put(self, exam_id):
        """Update an exam."""
        try:
            data = exam_update_schema.load(request.get_json(), partial=True)
            updated_exam = exam_service.update_exam(exam_id, data)
            return exam_response_schema.dump(updated_exam)
        except Exception as e:
            status_code = getattr(e, 'status_code', 500)
            abort(status_code, str(e) or 'Failed to update exam')
    
    @api.doc('delete_exam')
    @api.response(204, 'Exam deleted')
    @jwt_required()
    def delete(self, exam_id):
        """Delete an exam."""
        if not exam_service.delete_exam(exam_id):
            abort(404, 'Exam not found')
        return '', 204

@api.route('/<int:exam_id>/results')
class ExamResults(Resource):
    @api.doc('get_exam_results')
    @api.marshal_list_with(exam_result_model)
    @jwt_required()
    def get(self, exam_id):
        """Get all results for an exam."""
        return exam_service.get_exam_results(exam_id)
    
    @api.doc('record_exam_result')
    @api.expect(exam_result_model, validate=True)
    @api.response(201, 'Result recorded', exam_result_model)
    @jwt_required()
    def post(self, exam_id):
        """Record an exam result."""
        try:
            data = request.get_json()
            result = exam_service.record_exam_result(
                exam_id=exam_id,
                student_id=data['student_id'],
                marks_obtained=data['marks_obtained'],
                remarks=data.get('remarks')
            )
            return result, 201
        except Exception as e:
            status_code = getattr(e, 'status_code', 500)
            abort(status_code, str(e) or 'Failed to record exam result')

@api.route('/<int:exam_id>/publish', methods=['POST'])
class PublishExamResults(Resource):
    @api.doc('publish_exam_results')
    @api.response(200, 'Results published', exam_model)
    @jwt_required()
    def post(self, exam_id):
        """Publish exam results."""
        try:
            exam = exam_service.publish_exam_results(exam_id)
            return exam_response_schema.dump(exam)
        except Exception as e:
            status_code = getattr(e, 'status_code', 500)
            abort(status_code, str(e) or 'Failed to publish exam results')
