"""
Authentication API endpoints
"""
from flask import request, current_app
from datetime import datetime
from flask_restx import Resource, Namespace, fields
from flask_jwt_extended import (
    create_access_token, create_refresh_token, 
    jwt_required, get_jwt_identity, get_jwt
)

from app.auth import (
    create_tokens, hash_password, verify_password,
    revoke_token
)
from app.models.user import User
from app.services.user_service import UserService

# Create namespace
api = Namespace('auth', description='Authentication operations')

# Request models
login_model = api.model('Login', {
    'email': fields.String(required=True, description='User email'),
    'password': fields.String(required=True, description='User password'),
    'remember_me': fields.Boolean(required=False, description='Remember me')
})

register_model = api.model('Register', {
    'first_name': fields.String(required=True, description='First name'),
    'last_name': fields.String(required=True, description='Last name'),
    'email': fields.String(required=True, description='Email address'),
    'password': fields.String(required=True, description='Password'),
    'role': fields.String(required=False, description='User role', default='user')
})

refresh_token_model = api.model('RefreshToken', {
    'refresh_token': fields.String(required=True, description='Refresh token')
})

password_reset_request_model = api.model('PasswordResetRequest', {
    'email': fields.String(required=True, description='User email')
})

password_reset_confirm_model = api.model('PasswordResetConfirm', {
    'token': fields.String(required=True, description='Password reset token'),
    'new_password': fields.String(required=True, description='New password')
})

change_password_model = api.model('ChangePassword', {
    'current_password': fields.String(required=True, description='Current password'),
    'new_password': fields.String(required=True, description='New password')
})

# Response models
token_response = api.model('TokenResponse', {
    'access_token': fields.String(description='Access token'),
    'refresh_token': fields.String(description='Refresh token'),
    'token_type': fields.String(description='Token type (bearer)'),
    'expires_in': fields.Integer(description='Token expiration in seconds'),
    'user': fields.Raw(description='User information')
})

message_response = api.model('MessageResponse', {
    'status': fields.String(description='Status of the operation'),
    'message': fields.String(description='Response message'),
    'code': fields.String(description='Response code')
})

@api.route('/login')
class Login(Resource):
    @api.doc('user_login')
    @api.expect(login_model, validate=True)
    @api.response(200, 'Success', token_response)
    @api.response(400, 'Invalid input')
    @api.response(401, 'Invalid credentials')
    def post(self):
        """User login"""
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')
        
        if not email or not password:
            return {'status': 'error', 'message': 'Email and password are required', 'code': 'missing_credentials'}, 400
        
        # Authenticate user
        user = User.authenticate(email, password)
        if not user:
            return {'status': 'error', 'message': 'Invalid email or password', 'code': 'invalid_credentials'}, 401
        
        # Check if account is active
        if not user.is_active:
            return {'status': 'error', 'message': 'Account is deactivated', 'code': 'account_inactive'}, 403
        
        # Create tokens
        tokens = create_tokens(user)
        
        # Update last login
        user.update_last_login()
        
        return tokens, 200

@api.route('/register')
class Register(Resource):
    @api.doc('user_register')
    @api.expect(register_model, validate=True)
    @api.response(201, 'User created', token_response)
    @api.response(400, 'Invalid input')
    @api.response(409, 'Email already exists')
    def post(self):
        """Register a new user"""
        data = request.get_json()
        
        # Check if email already exists
        if User.get_by_email(data['email']):
            return {'status': 'error', 'message': 'Email already registered', 'code': 'email_exists'}, 409
        
        try:
            # Generate username from email (everything before @)
            username = data.get('username') or data['email'].split('@')[0].lower()
            
            # Create new user instance
            user = User(
                first_name=data['first_name'],
                last_name=data['last_name'],
                username=username,
                email=data['email'],
                role=data.get('role', 'user'),
                is_active=True,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            
            # Set password using the User model's password setter which handles hashing
            user.password = data['password']
            user.save()
            
            # Generate tokens
            tokens = create_tokens(user)
            
            return tokens, 201
            
        except Exception as e:
            current_app.logger.error(f"Error in user registration: {str(e)}")
            return {'status': 'error', 'message': 'Failed to register user', 'code': 'registration_failed'}, 500

@api.route('/refresh')
class RefreshToken(Resource):
    @api.doc('refresh_token')
    @api.expect(refresh_token_model, validate=True)
    @api.response(200, 'Success', token_response)
    @api.response(401, 'Invalid token')
    def post(self):
        """Refresh access token"""
        data = request.get_json()
        refresh_token = data.get('refresh_token')
        
        if not refresh_token:
            return {'status': 'error', 'message': 'Refresh token is required', 'code': 'missing_token'}, 400
        
        try:
            # The actual token refresh is handled by the JWT library
            # This endpoint is just a placeholder as the actual refresh happens in the JWT middleware
            # with the refresh_jwt_required decorator
            return {'status': 'error', 'message': 'Not implemented', 'code': 'not_implemented'}, 501
            
        except Exception as e:
            current_app.logger.error(f"Error refreshing token: {str(e)}")
            return {'status': 'error', 'message': 'Failed to refresh token', 'code': 'token_refresh_failed'}, 500

@api.route('/logout')
class Logout(Resource):
    @api.doc('user_logout')
    @api.response(200, 'Success', message_response)
    @jwt_required()
    def post(self):
        """Logout user by revoking the current token"""
        jti = get_jwt()['jti']
        revoke_token(jti)
        return {'status': 'success', 'message': 'Successfully logged out', 'code': 'logout_success'}, 200

@api.route('/password/reset/request')
class PasswordResetRequest(Resource):
    @api.doc('request_password_reset')
    @api.expect(password_reset_request_model, validate=True)
    @api.response(200, 'If the email exists, a reset link has been sent', message_response)
    def post(self):
        """Request password reset"""
        data = request.get_json()
        email = data.get('email')
        
        if not email:
            return {'status': 'error', 'message': 'Email is required', 'code': 'email_required'}, 400
        
        try:
            user = User.get_by_email(email)
            if user:
                # Generate and send password reset email
                reset_token = user.generate_password_reset_token()
                # In a real app, send email with reset link
                reset_link = f"{request.host_url}password-reset?token={reset_token}"
                current_app.logger.info(f"Password reset link: {reset_link}")
            
            # Always return success to prevent email enumeration
            return {
                'status': 'success', 
                'message': 'If the email exists, a reset link has been sent',
                'code': 'reset_email_sent'
            }, 200
            
        except Exception as e:
            current_app.logger.error(f"Error in password reset request: {str(e)}")
            return {'status': 'error', 'message': 'Failed to process request', 'code': 'reset_request_failed'}, 500

@api.route('/password/reset/confirm', methods=['POST'])
class PasswordResetConfirm(Resource):
    @api.doc('confirm_password_reset')
    @api.expect(password_reset_confirm_model, validate=True)
    @api.response(200, 'Password has been reset', message_response)
    @api.response(400, 'Invalid or expired token')
    def post(self):
        """Confirm password reset with token"""
        data = request.get_json()
        token = data.get('token')
        new_password = data.get('new_password')
        
        if not token or not new_password:
            return {'status': 'error', 'message': 'Token and new password are required', 'code': 'missing_fields'}, 400
        
        try:
            # Verify token and get user
            user = User.verify_password_reset_token(token)
            if not user:
                return {'status': 'error', 'message': 'Invalid or expired token', 'code': 'invalid_token'}, 400
            
            # Update password
            user.password = hash_password(new_password)
            user.reset_token = None
            user.reset_token_expires = None
            user.save()
            
            return {
                'status': 'success', 
                'message': 'Password has been reset successfully',
                'code': 'password_reset_success'
            }, 200
            
        except Exception as e:
            current_app.logger.error(f"Error in password reset confirm: {str(e)}")
            return {'status': 'error', 'message': 'Failed to reset password', 'code': 'reset_failed'}, 500

@api.route('/password/change')
class ChangePassword(Resource):
    @api.doc('change_password')
    @api.expect(change_password_model, validate=True)
    @api.response(200, 'Password changed successfully', message_response)
    @api.response(400, 'Invalid input')
    @api.response(401, 'Unauthorized')
    @jwt_required()
    def post(self):
        """Change user password"""
        current_user_id = get_jwt_identity()
        data = request.get_json()
        
        current_password = data.get('current_password')
        new_password = data.get('new_password')
        
        if not current_password or not new_password:
            return {'status': 'error', 'message': 'Current and new password are required', 'code': 'missing_fields'}, 400
        
        try:
            user = User.get_by_id(current_user_id)
            if not user:
                return {'status': 'error', 'message': 'User not found', 'code': 'user_not_found'}, 404
            
            # Verify current password
            if not verify_password(user.password, current_password):
                return {'status': 'error', 'message': 'Current password is incorrect', 'code': 'invalid_password'}, 400
            
            # Update password
            user.password = hash_password(new_password)
            user.save()
            
            return {
                'status': 'success', 
                'message': 'Password changed successfully',
                'code': 'password_changed'
            }, 200
            
        except Exception as e:
            current_app.logger.error(f"Error changing password: {str(e)}")
            return {'status': 'error', 'message': 'Failed to change password', 'code': 'password_change_failed'}, 500
