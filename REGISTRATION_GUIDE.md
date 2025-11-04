# User Registration Guide

## Overview

The registration system allows new users to create accounts with different roles (student, teacher, parent). After successful registration, users are automatically logged in and redirected to the dashboard.

## Frontend Implementation

### Registration Page

**Location**: `/frontend/src/pages/Register.tsx`

**Route**: `http://localhost:5173/register`

### Features

- ✅ Form validation (password matching, length requirements)
- ✅ Role selection (student, teacher, parent)
- ✅ Automatic login after registration
- ✅ Comprehensive error logging
- ✅ Loading states
- ✅ Link to login page for existing users

### Form Fields

| Field | Type | Required | Validation |
|-------|------|----------|------------|
| First Name | text | Yes | - |
| Last Name | text | Yes | - |
| Email | email | Yes | Valid email format |
| Password | password | Yes | Min 8 characters |
| Confirm Password | password | Yes | Must match password |
| Role | select | Yes | student, teacher, or parent |

### Password Requirements

- Minimum 8 characters
- At least one letter
- At least one number
- Validated on both frontend and backend

## Backend API

### Register Endpoint

**URL**: `POST /api/v1/auth/register`

**Request Body**:
```json
{
  "first_name": "John",
  "last_name": "Doe",
  "email": "john.doe@example.com",
  "password": "SecurePass123",
  "role": "teacher"
}
```

**Success Response** (201 Created):
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer",
  "expires_in": 86400,
  "user": {
    "user_id": 123,
    "username": "john.doe",
    "email": "john.doe@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "role": "teacher",
    "is_active": true
  }
}
```

**Error Responses**:

**409 Conflict** - Email already exists:
```json
{
  "status": "error",
  "message": "Email already registered",
  "code": "email_exists"
}
```

**400 Bad Request** - Invalid input:
```json
{
  "status": "error",
  "message": "Validation error",
  "code": "validation_error",
  "errors": {
    "email": ["Not a valid email address"],
    "password": ["Password must be at least 8 characters"]
  }
}
```

**500 Internal Server Error**:
```json
{
  "status": "error",
  "message": "Failed to register user",
  "code": "registration_failed"
}
```

## User Roles

### Available Roles

1. **student**
   - Default role for new registrations
   - Access to student-specific features
   - Can view own grades, attendance, assignments

2. **teacher**
   - Access to class management
   - Can create and grade assignments
   - View student information

3. **parent**
   - View children's information
   - Access to student reports
   - Communication with teachers

4. **admin** (Cannot be self-registered)
   - Full system access
   - User management
   - System configuration
   - Must be created by existing admin or via database

## Security Features

### Frontend Security

1. **Password Validation**
   - Client-side validation before submission
   - Password confirmation matching
   - Minimum length enforcement

2. **Error Handling**
   - Detailed error messages for debugging (console)
   - User-friendly error messages (UI)
   - Network error handling

3. **Automatic Login**
   - JWT token stored in localStorage
   - User data cached
   - Automatic redirect to dashboard

### Backend Security

1. **Password Hashing**
   - Passwords hashed using Werkzeug's `generate_password_hash`
   - Never stored in plain text
   - Secure bcrypt algorithm

2. **Email Uniqueness**
   - Checks for existing email before registration
   - Prevents duplicate accounts
   - Returns 409 Conflict if email exists

3. **Input Validation**
   - Marshmallow schema validation
   - SQL injection prevention
   - XSS protection

4. **Rate Limiting**
   - Prevents brute force registration attempts
   - Configurable limits per IP
   - Default: 200/day, 50/hour, 10/minute

## Testing Registration

### Via Frontend

1. Navigate to `http://localhost:5173/register`
2. Fill in the form:
   - First Name: John
   - Last Name: Doe
   - Email: john.doe@example.com
   - Password: SecurePass123
   - Confirm Password: SecurePass123
   - Role: teacher
3. Click "Sign Up"
4. Check browser console for detailed logs
5. Should redirect to dashboard on success

### Via cURL

```bash
curl -X POST http://localhost:5000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "John",
    "last_name": "Doe",
    "email": "john.doe@example.com",
    "password": "SecurePass123",
    "role": "teacher"
  }'
```

### Via Postman

1. Create new POST request
2. URL: `http://localhost:5000/api/v1/auth/register`
3. Headers:
   - Content-Type: application/json
4. Body (raw JSON):
   ```json
   {
     "first_name": "John",
     "last_name": "Doe",
     "email": "john.doe@example.com",
     "password": "SecurePass123",
     "role": "teacher"
   }
   ```
5. Send request

## Common Issues & Solutions

### Issue: "Email already registered"

**Cause**: Email already exists in database

**Solution**: 
- Use a different email
- Or login with existing account
- Or delete existing user from database (development only)

### Issue: "Password must be at least 8 characters"

**Cause**: Password too short

**Solution**: Use a password with at least 8 characters

### Issue: "Passwords do not match"

**Cause**: Password and Confirm Password fields don't match

**Solution**: Ensure both password fields have identical values

### Issue: Network error / CORS error

**Cause**: Backend not running or CORS misconfiguration

**Solution**:
1. Ensure backend is running: `python backend/run.py`
2. Check CORS_ORIGINS includes `http://localhost:5173`
3. Check browser console for detailed error

### Issue: 500 Internal Server Error

**Cause**: Database connection issue or server error

**Solution**:
1. Check backend logs
2. Ensure database is running
3. Verify database credentials in `.env`
4. Check `backend/logs/school_app.log`

## User Flow

```
1. User visits /register
   ↓
2. Fills registration form
   ↓
3. Frontend validates input
   ↓
4. POST request to /api/v1/auth/register
   ↓
5. Backend validates data
   ↓
6. Check if email exists
   ↓
7. Hash password
   ↓
8. Create user in database
   ↓
9. Generate JWT tokens
   ↓
10. Return tokens + user data
    ↓
11. Frontend saves tokens
    ↓
12. Redirect to dashboard
```

## Database Schema

### Users Table

```sql
CREATE TABLE users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(50),
    last_name VARCHAR(50),
    role ENUM('admin', 'teacher', 'student', 'headteacher') NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    last_login TIMESTAMP NULL
);
```

## Integration with Existing Features

### After Registration

Users can immediately access:
- ✅ Dashboard
- ✅ Profile management
- ✅ Role-specific features
- ✅ All authenticated endpoints

### Navigation

- Login page has link to Register: "Don't have an account? Sign up here"
- Register page has link to Login: "Already have an account? Sign in here"
- NavBar shows appropriate options based on authentication state

## Production Considerations

### Before Deploying

1. **Disable Self-Registration** (Optional)
   - If you want admin-only user creation
   - Comment out the register route
   - Or add invitation-only system

2. **Email Verification** (Recommended)
   - Add email verification step
   - Send confirmation email
   - Activate account only after verification

3. **CAPTCHA** (Recommended)
   - Add reCAPTCHA to prevent bots
   - Especially important for public-facing apps

4. **Rate Limiting** (Already Implemented)
   - Ensure Redis is configured for production
   - Adjust limits based on expected traffic

5. **Monitoring**
   - Log all registration attempts
   - Alert on suspicious patterns
   - Track registration success/failure rates

## Future Enhancements

### Planned Features

- [ ] Email verification
- [ ] Social login (Google, Microsoft)
- [ ] Invitation-only registration
- [ ] Admin approval workflow
- [ ] Profile picture upload during registration
- [ ] Terms of service acceptance
- [ ] Privacy policy acceptance
- [ ] Multi-step registration wizard
- [ ] SMS verification (optional)

## Related Documentation

- [CORS_FIX_SUMMARY.md](./CORS_FIX_SUMMARY.md) - CORS configuration
- [PRODUCTION_SECURITY_GUIDE.md](./PRODUCTION_SECURITY_GUIDE.md) - Security best practices
- [backend/TEST_CREDENTIALS.md](./backend/TEST_CREDENTIALS.md) - Test user credentials
- [backend/usage.md](./backend/usage.md) - Complete API documentation
