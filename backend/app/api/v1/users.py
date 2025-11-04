"""User API endpoints."""
from flask import request, current_app
from flask_restx import Namespace, Resource, fields, abort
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
from app.authorization.decorators import (
    admin_required, headteacher_required, teacher_required, 
    role_required, role_required_any, role_required_all
)
from app.utils.helpers import validate_and_load
from app.auth.exceptions import ForbiddenError

api = Namespace('users', description='User operations')

# Error handlers
@api.errorhandler(ForbiddenError)
def handle_forbidden_error(error):
    return {'message': str(error)}, 403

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
    """User list and creation."""

    @jwt_required()
    @role_required_any('admin', 'headteacher')
    def get(self):
        """
        List all users with pagination.
        - Admin can see all users
        - Headteachers can see teachers and students
        """
        current_user_roles = get_jwt().get('roles', [])
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        if 'admin' in current_user_roles:
            users = UserService.get_all_users(page=page, per_page=per_page)
        else:  # Headteacher
            users = UserService.get_users_by_roles(
                roles=['teacher', 'student'],
                page=page,
                per_page=per_page
            )
            
        return {
            'items': UserResponseSchema(many=True).dump(users.items),
            'total': users.total,
            'pages': users.pages,
            'current_page': users.page
        }

    @jwt_required()
    @role_required_any('admin', 'headteacher')
    def post(self):
        """
        Create a new user.
        - Admin can create any user
        - Headteachers can only create teachers and students
        """
        current_user_roles = get_jwt().get('roles', [])
        data = validate_and_load(UserCreateSchema, request.get_json())
        
        # Role-based validation
        if 'admin' not in current_user_roles and data.get('role') in ['admin', 'headteacher']:
            raise ForbiddenError('Insufficient permissions to create this user role')
            
        user = UserService.create_user(data)
        return UserResponseSchema().dump(user), 201

@api.route('/<int:user_id>')
@api.param('user_id', 'The user identifier')
@api.response(404, 'User not found')
class UserResource(Resource):
    """Single user operations."""

    @jwt_required()
    def get(self, user_id):
        """
        Get a user by ID.
        - Users can view their own profile
        - Admins can view any profile
        - Headteachers can view teachers and students
        - Teachers can view their students
        """
        current_user_id = get_jwt_identity()
        current_roles = get_jwt().get('roles', [])
        
        # Allow users to view their own profile
        if str(user_id) == str(current_user_id):
            user = UserService.get_user_by_id(user_id)
            if user:
                return UserResponseSchema().dump(user)
            
        # Admin can view any user
        if 'admin' in current_roles:
            user = UserService.get_user_by_id(user_id)
            if user:
                return UserResponseSchema().dump(user)
                
        # Headteacher can view teachers and students
        if 'headteacher' in current_roles:
            user = UserService.get_user_by_id(user_id, allowed_roles=['teacher', 'student'])
            if user:
                return UserResponseSchema().dump(user)
                
        # Teacher can view their students
        if 'teacher' in current_roles:
            # TODO: Add logic to check if the user is a student of this teacher
            user = UserService.get_user_by_id(user_id, allowed_roles=['student'])
            if user:
                return UserResponseSchema().dump(user)
        
        return {'message': 'User not found or access denied'}, 404

    @jwt_required()
    def put(self, user_id):
        """
        Update a user.
        - Users can update their own profile (with restrictions)
        - Admins can update any user
        - Headteachers can update teachers and students
        """
        current_user_id = get_jwt_identity()
        current_roles = get_jwt().get('roles', [])
        data = validate_and_load(UserUpdateSchema, request.get_json(), partial=True)
        
        # Check if user is updating their own profile
        is_self_update = str(user_id) == str(current_user_id)
        
        # Role-based update restrictions
        if not is_self_update:
            if 'admin' not in current_roles:
                # Headteachers can only update teachers and students
                if 'headteacher' in current_roles:
                    user = UserService.get_user_by_id(user_id, allowed_roles=['teacher', 'student'])
                    if not user:
                        raise ForbiddenError('Insufficient permissions to update this user')
                # Teachers can only update their own profile
                elif 'teacher' in current_roles:
                    if str(user_id) != str(current_user_id):
                        raise ForbiddenError('You can only update your own profile')
                else:
                    raise ForbiddenError('Insufficient permissions')
        
        # Prevent role escalation
        if 'role' in data and 'admin' not in current_roles:
            if data['role'] in ['admin', 'headteacher']:
                raise ForbiddenError('Insufficient permissions to assign this role')
        
        user = UserService.update_user(user_id, data, is_admin=('admin' in current_roles))
        return UserResponseSchema().dump(user)

    @jwt_required()
    @role_required_any('admin', 'headteacher')
    def delete(self, user_id):
        """
        Delete a user.
        - Admins can delete any user
        - Headteachers can only delete teachers and students
        """
        current_roles = get_jwt().get('roles', [])
        
        # Headteachers can only delete teachers and students
        if 'admin' not in current_roles:
            user = UserService.get_user_by_id(user_id, allowed_roles=['teacher', 'student'])
            if not user:
                raise ForbiddenError('Insufficient permissions to delete this user')
        
        UserService.delete_user(user_id)
        return {'message': 'User deleted successfully'}

@api.route('/me')
class CurrentUser(Resource):
    """Current user operations."""

    @jwt_required()
    def get(self):
        """
        Get the current authenticated user's profile.
        - Returns the full user profile with role-specific data
        """
        user_id = get_jwt_identity()
        user = UserService.get_user_by_id(user_id)
        if not user:
            return {'message': 'User not found'}, 404
            
        # Add role-specific data
        result = UserResponseSchema().dump(user)
        
        # Add role-specific data
        if 'admin' in user.get('roles', []):
            result['admin_data'] = {
                'can_manage_system': True,
                'can_manage_users': True
            }
        elif 'headteacher' in user.get('roles', []):
            result['headteacher_data'] = {
                'can_manage_teachers': True,
                'can_manage_students': True,
                'can_view_reports': True
            }
        elif 'teacher' in user.get('roles', []):
            result['teacher_data'] = {
                'can_manage_own_classes': True,
                'can_record_attendance': True
            }
            
        return result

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
