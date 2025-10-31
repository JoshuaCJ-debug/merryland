"""User API endpoints."""
from flask import request, current_app
from flask_restx import Namespace, Resource, fields
from flask_jwt_extended import (
    jwt_required, get_jwt_identity, create_access_token,
    create_refresh_token, get_jwt
)
from app.services.user_service import UserService
from app.schemas.user import (
    UserCreateSchema, UserUpdateSchema, UserResponseSchema,
    UserLoginSchema, UserChangePasswordSchema,
    UserResetPasswordRequestSchema, UserResetPasswordSchema
)
from app.auth import admin_required
from app.utils.helpers import validate_and_load

api = Namespace('users', description='User operations')

# Request models
user_create_model = api.model('UserCreate', {
    'username': fields.String(required=True, description='Username'),
    'email': fields.String(required=True, description='Email address'),
    'password': fields.String(required=True, description='Password'),
    'role': fields.String(required=True, description='User role (admin/teacher/student/parent)'),
    'related_id': fields.Integer(required=False, description='Related entity ID'),
    'is_active': fields.Boolean(default=True, description='Account active status')
})

user_update_model = api.model('UserUpdate', {
    'email': fields.String(description='Email address'),
    'role': fields.String(description='User role (admin/teacher/student/parent)'),
    'related_id': fields.Integer(description='Related entity ID'),
    'is_active': fields.Boolean(description='Account active status'),
    'password': fields.String(description='New password')
})

login_model = api.model('Login', {
    'username': fields.String(required=True, description='Username'),
    'password': fields.String(required=True, description='Password')
})

change_password_model = api.model('ChangePassword', {
    'current_password': fields.String(required=True, description='Current password'),
    'new_password': fields.String(required=True, description='New password')
})

reset_password_request_model = api.model('ResetPasswordRequest', {
    'email': fields.String(required=True, description='User email')
})

reset_password_model = api.model('ResetPassword', {
    'token': fields.String(required=True, description='Password reset token'),
    'new_password': fields.String(required=True, description='New password')
})

@api.route('')
class UserList(Resource):
    @api.doc('list_users', security='jwt')
    @api.param('page', 'Page number')
    @api.param('per_page', 'Items per page')
    @admin_required
    def get(self):
        """List all users with pagination."""
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        users, total = UserService.get_paginated(page=page, per_page=per_page)
        return {
            'data': UserResponseSchema(many=True).dump(users),
            'total': total,
            'page': page,
            'per_page': per_page
        }
    
    @api.doc('create_user', security='jwt')
    @api.expect(user_create_model)
    @admin_required
    def post(self):
        """Create a new user."""
        data = validate_and_load(UserCreateSchema, request.get_json())
        user = UserService.create_user(data)
        return UserResponseSchema().dump(user), 201

@api.route('/<int:user_id>')
@api.param('user_id', 'The user identifier')
@api.response(404, 'User not found')
class UserResource(Resource):
    @api.doc('get_user', security='jwt')
    @jwt_required()
    def get(self, user_id):
        """Get a user by ID."""
        current_user_id = get_jwt_identity()
        # Users can only view their own profile unless they're admins
        if user_id != current_user_id and 'admin' not in get_jwt().get('roles', []):
            return {'message': 'Not authorized to view this user'}, 403
            
        user = UserService.get_by_id(user_id)
        if not user:
            api.abort(404, 'User not found')
        return UserResponseSchema().dump(user)
    
    @api.doc('update_user', security='jwt')
    @api.expect(user_update_model)
    @jwt_required()
    def put(self, user_id):
        """Update a user."""
        current_user_id = get_jwt_identity()
        # Users can only update their own profile unless they're admins
        if user_id != current_user_id and 'admin' not in get_jwt().get('roles', []):
            return {'message': 'Not authorized to update this user'}, 403
            
        data = validate_and_load(UserUpdateSchema, request.get_json(), partial=True)
        user = UserService.update_user(user_id, data)
        return UserResponseSchema().dump(user)
    
    @api.doc('delete_user', security='jwt')
    @api.response(204, 'User deleted')
    @admin_required
    def delete(self, user_id):
        """Delete a user."""
        UserService.delete_user(user_id)
        return '', 204

@api.route('/me')
class CurrentUser(Resource):
    @api.doc('get_current_user', security='jwt')
    @jwt_required()
    def get(self):
        """Get the current authenticated user's profile."""
        user_id = get_jwt_identity()
        user = UserService.get_by_id(user_id)
        return UserResponseSchema().dump(user)

@api.route('/login')
class UserLogin(Resource):
    @api.doc('user_login')
    @api.expect(login_model)
    def post(self):
        """User login and get access token."""
        data = validate_and_load(UserLoginSchema, request.get_json())
        user = UserService.authenticate(data['username'], data['password'])
        
        if not user:
            return {'message': 'Invalid username or password'}, 401
            
        if not user.is_active:
            return {'message': 'Account is deactivated'}, 403
        
        # Create tokens
        access_token = create_access_token(identity=user.user_id, 
                                         additional_claims={"roles": [user.role]})
        refresh_token = create_refresh_token(identity=user.user_id)
        
        # Update last login
        UserService.update_last_login(user.user_id)
        
        return {
            'access_token': access_token,
            'refresh_token': refresh_token,
            'user': UserResponseSchema().dump(user)
        }

@api.route('/refresh')
class TokenRefresh(Resource):
    @api.doc('refresh_token', security='jwt')
    @jwt_required(refresh=True)
    def post(self):
        """Refresh access token."""
        current_user = get_jwt_identity()
        user = UserService.get_by_id(current_user)
        
        if not user or not user.is_active:
            return {'message': 'User not found or inactive'}, 401
            
        new_token = create_access_token(identity=current_user, 
                                      additional_claims={"roles": [user.role]})
        return {'access_token': new_token}

@api.route('/change-password')
class ChangePassword(Resource):
    @api.doc('change_password', security='jwt')
    @api.expect(change_password_model)
    @jwt_required()
    def post(self):
        """Change user password."""
        user_id = get_jwt_identity()
        data = validate_and_load(UserChangePasswordSchema, request.get_json())
        
        if UserService.change_password(
            user_id, 
            data['current_password'], 
            data['new_password']
        ):
            return {'message': 'Password updated successfully'}
        return {'message': 'Current password is incorrect'}, 400

@api.route('/request-password-reset')
class RequestPasswordReset(Resource):
    @api.doc('request_password_reset')
    @api.expect(reset_password_request_model)
    def post(self):
        """Request password reset email."""
        data = validate_and_load(UserResetPasswordRequestSchema, request.get_json())
        UserService.request_password_reset(data['email'])
        # Always return success to prevent email enumeration
        return {'message': 'If the email exists, a password reset link has been sent'}

@api.route('/reset-password')
class ResetPassword(Resource):
    @api.doc('reset_password')
    @api.expect(reset_password_model)
    def post(self):
        """Reset password using token from email."""
        data = validate_and_load(UserResetPasswordSchema, request.get_json())
        if UserService.reset_password(data['token'], data['new_password']):
            return {'message': 'Password has been reset successfully'}
        return {'message': 'Invalid or expired token'}, 400
