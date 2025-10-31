"""Health check endpoints."""
from flask_restx import Namespace, Resource

api = Namespace('health', description='Health check operations')

@api.route('')
class HealthCheck(Resource):
    @api.doc('health_check')
    def get(self):
        """Health check endpoint"""
        return {
            'status': 'ok',
            'message': 'Server is running',
            'version': '1.0.0'
        }, 200
