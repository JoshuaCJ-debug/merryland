"""API endpoints for managing levels."""
from flask import request, jsonify
from flask_restx import Namespace, Resource, fields
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.services.level_service import LevelService
from app.schemas.level import (
    level_create_schema, level_update_schema,
    level_response_schema, levels_response_schema
)
from app.auth import role_required

# Create namespace
api = Namespace('levels', description='Level related operations')

# Request models
level_model = api.model('Level', {
    'name': fields.String(required=True, description='Name of the level'),
    'code': fields.String(required=True, description='Short code for the level'),
    'description': fields.String(description='Optional description'),
    'is_active': fields.Boolean(default=True, description='Whether the level is active'),
    'display_order': fields.Integer(description='Display order')
})

level_update_model = api.model('LevelUpdate', {
    'name': fields.String(description='Name of the level'),
    'code': fields.String(description='Short code for the level'),
    'description': fields.String(description='Optional description'),
    'is_active': fields.Boolean(description='Whether the level is active'),
    'display_order': fields.Integer(description='Display order')
})

# Initialize service
level_service = LevelService()

@api.route('')
class LevelList(Resource):
    """Resource for managing a collection of levels."""
    
    @api.doc('list_levels', security='jwt')
    @api.response(200, 'Success')
    @api.param('is_active', 'Filter by active status')
    @jwt_required()
    @verify_token
    def get(self):
        """List all levels with optional filtering."""
        try:
            is_active = request.args.get('is_active', type=str)
            
            if is_active is not None:
                is_active = is_active.lower() == 'true'
                levels = level_service.get_all(is_active=is_active)
            else:
                levels = level_service.get_all()
                
            return levels_response_schema.dump(levels), 200
            
        except Exception as e:
            return {'message': str(e)}, 500
    
    @api.doc('create_level', security='jwt')
    @api.expect(level_model, validate=True)
    @api.response(201, 'Level created')
    @api.response(400, 'Invalid input')
    @jwt_required()
    @verify_token
    def post(self):
        """Create a new level."""
        try:
            # Validate and deserialize input
            data = level_create_schema.load(request.get_json())
            
            # Create level
            level = level_service.create_level(data)
            
            return level_response_schema.dump(level), 201
            
        except Exception as e:
            if hasattr(e, 'status_code'):
                return {'message': str(e)}, e.status_code
            return {'message': str(e)}, 400

@api.route('/<int:level_id>')
@api.param('level_id', 'The level identifier')
@api.response(404, 'Level not found')
class LevelResource(Resource):
    """Resource for managing a single level."""
    
    @api.doc('get_level', security='jwt')
    @api.response(200, 'Success')
    @jwt_required()
    @verify_token
    def get(self, level_id):
        """Get a level by ID."""
        try:
            level = level_service.get_by_id(level_id)
            if not level:
                return {'message': 'Level not found'}, 404
                
            return level_response_schema.dump(level), 200
            
        except Exception as e:
            return {'message': str(e)}, 500
    
    @api.doc('update_level', security='jwt')
    @api.expect(level_update_model, validate=True)
    @api.response(200, 'Level updated')
    @api.response(400, 'Invalid input')
    @jwt_required()
    @verify_token
    def put(self, level_id):
        """Update a level."""
        try:
            # Check if level exists
            level = level_service.get_by_id(level_id)
            if not level:
                return {'message': 'Level not found'}, 404
            
            # Validate and deserialize input
            data = level_update_schema.load(request.get_json())
            
            # Update level
            level = level_service.update_level(level_id, data)
            if not level:
                return {'message': 'Level not found'}, 404
                
            return level_response_schema.dump(level), 200
            
        except Exception as e:
            if hasattr(e, 'status_code'):
                return {'message': str(e)}, e.status_code
            return {'message': str(e)}, 400
    
    @api.doc('delete_level', security='jwt')
    @api.response(204, 'Level deleted')
    @jwt_required()
    @verify_token
    def delete(self, level_id):
        """Delete a level."""
        try:
            # Check if level exists and can be deleted
            level = level_service.get_by_id(level_id)
            if not level:
                return {'message': 'Level not found'}, 404
                
            # Check if level is in use
            if level.classes.count() > 0:
                return {
                    'message': 'Cannot delete level that is assigned to classes. '
                              'Please reassign or delete the classes first.'
                }, 400
            
            # Delete level
            success = level_service.delete(level_id)
            if not success:
                return {'message': 'Level not found'}, 404
                
            return '', 204
            
        except Exception as e:
            return {'message': str(e)}, 500

@api.route('/active')
class ActiveLevels(Resource):
    """Resource for getting active levels."""
    
    @api.doc('list_active_levels', security='jwt')
    @api.response(200, 'Success')
    @jwt_required()
    @verify_token
    def get(self):
        """Get all active levels, ordered by display_order."""
        try:
            levels = level_service.get_active_levels()
            return levels_response_schema.dump(levels), 200
            
        except Exception as e:
            return {'message': str(e)}, 500
