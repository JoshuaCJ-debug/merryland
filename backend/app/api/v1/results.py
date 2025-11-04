"""
Results API endpoints.
"""
from flask import request, jsonify
from flask_restx import Namespace, Resource, fields
from flask_jwt_extended import jwt_required
from ...services.result_service import ResultService
from ...auth import role_required

api = Namespace('results', description='Result related operations')

# Define models for Swagger documentation
result_model = api.model('Result', {
    'result_id': fields.Integer(readOnly=True, description='The result identifier'),
    'student_id': fields.Integer(required=True, description='The student ID'),
    'subject_id': fields.Integer(required=True, description='The subject ID'),
    'term': fields.String(required=True, description='The term (e.g., Term 1)'),
    'year': fields.Integer(required=True, description='The academic year'),
    'score': fields.Float(required=True, description='The score obtained (0-100)'),
    'created_at': fields.DateTime(readOnly=True, description='Creation timestamp'),
    'updated_at': fields.DateTime(readOnly=True, description='Last update timestamp')
})

@api.route('')
@api.route('/')
class ResultList(Resource):
    """List all results or create a new result."""
    @api.doc('list_results')
    @jwt_required()
    def get(self):
        """List all results with optional filtering.
        
        Query Parameters:
            student_id: Filter by student ID
            subject_id: Filter by subject ID
            term: Filter by term (e.g., 'Term 1')
            year: Filter by academic year
        """
        student_id = request.args.get('student_id', type=int)
        subject_id = request.args.get('subject_id', type=int)
        term = request.args.get('term')
        year = request.args.get('year', type=int)
        
        # Build query with filters
        query = "SELECT * FROM results WHERE 1=1"
        params = []
        
        if student_id:
            query += " AND student_id = %s"
            params.append(student_id)
        if subject_id:
            query += " AND subject_id = %s"
            params.append(subject_id)
        if term:
            query += " AND term = %s"
            params.append(term)
        if year:
            query += " AND year = %s"
            params.append(year)
            
        results = ResultService.get_student_results(student_id, year, term) if student_id else \
                 ResultService.get_subject_results(subject_id, year, term) if subject_id else \
                 []
        
        return jsonify(results)

    @api.doc('create_result')
    @api.expect(result_model)
    @role_required(['teacher', 'admin'])
    def post(self):
        """
        Create a new result
        
        Only teachers and admins can create results.
        """
        data = request.get_json()
        
        try:
            result = ResultService.create_result(
                student_id=data['student_id'],
                subject_id=data['subject_id'],
                term=data['term'],
                year=data['year'],
                score=data['score']
            )
            return result.to_dict(), 201
        except ValueError as e:
            return {'message': str(e)}, 400
        except KeyError as e:
            return {'message': f'Missing required field: {str(e)}'}, 400
        except Exception as e:
            return {'message': 'An error occurred while creating the result'}, 500

@api.route('/<int:result_id>')
@api.param('result_id', 'The result identifier')
@api.response(404, 'Result not found')
class ResultResource(Resource):
    """
    Get, update, or delete a specific result
    """
    @api.doc('get_result')
    @jwt_required()
    def get(self, result_id):
        """
        Get a result by ID
        """
        from ...models.result import Result
        result = Result.get_by_id(result_id)
        if not result:
            api.abort(404, 'Result not found')
        return jsonify(result.to_dict(include_related=True))

    @api.doc('update_result')
    @api.expect(result_model)
    @role_required(['teacher', 'admin'])
    def put(self, result_id):
        """
        Update a result
        
        Only teachers and admins can update results.
        """
        data = request.get_json()
        
        try:
            result = ResultService.update_result(result_id, **data)
            if not result:
                api.abort(404, 'Result not found')
            return result.to_dict()
        except ValueError as e:
            return {'message': str(e)}, 400
        except Exception as e:
            return {'message': 'An error occurred while updating the result'}, 500

    @api.doc('delete_result')
    @role_required('admin')
    def delete(self, result_id):
        """
        Delete a result
        
        Only admins can delete results.
        """
        success = ResultService.delete_result(result_id)
        if not success:
            api.abort(404, 'Result not found')
        return '', 204

@api.route('/student/<int:student_id>')
@api.param('student_id', 'The student identifier')
class StudentResults(Resource):
    """
    Get results for a specific student
    """
    @api.doc('get_student_results')
    @jwt_required()
    def get(self, student_id):
        """
        Get all results for a specific student
        
        Query Parameters:
            year: Filter by academic year
            term: Filter by term (e.g., 'Term 1')
        """
        year = request.args.get('year', type=int)
        term = request.args.get('term')
        
        try:
            results = ResultService.get_student_results(student_id, year, term)
            return jsonify({
                'student_id': student_id,
                'year': year,
                'term': term,
                'count': len(results),
                'results': results
            })
        except Exception as e:
            return {'message': 'An error occurred while fetching results'}, 500

@api.route('/subject/<int:subject_id>')
@api.param('subject_id', 'The subject identifier')
class SubjectResults(Resource):
    """
    Get results for a specific subject
    """
    @api.doc('get_subject_results')
    @jwt_required()
    def get(self, subject_id):
        """
        Get all results for a specific subject
        
        Query Parameters:
            year: Filter by academic year
            term: Filter by term (e.g., 'Term 1')
        """
        year = request.args.get('year', type=int)
        term = request.args.get('term')
        
        try:
            results = ResultService.get_subject_results(subject_id, year, term)
            return jsonify({
                'subject_id': subject_id,
                'year': year,
                'term': term,
                'count': len(results),
                'results': results
            })
        except Exception as e:
            return {'message': 'An error occurred while fetching results'}, 500

@api.route('/report-card/<int:student_id>')
@api.param('student_id', 'The student identifier')
class StudentReportCard(Resource):
    """
    Generate a report card for a student
    """
    @api.doc('get_student_report_card')
    @jwt_required()
    def get(self, student_id):
        """
        Generate a report card for a student
        
        Query Parameters:
            year: Academic year (required)
            term: Term (e.g., 'Term 1') (required)
        """
        year = request.args.get('year', type=int)
        term = request.args.get('term')
        
        if not year or not term:
            return {'message': 'Both year and term parameters are required'}, 400
            
        try:
            report_card = ResultService.get_student_report_card(student_id, year, term)
            return jsonify(report_card)
        except ValueError as e:
            return {'message': str(e)}, 404
        except Exception as e:
            return {'message': 'An error occurred while generating the report card'}, 500
