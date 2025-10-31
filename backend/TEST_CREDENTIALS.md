# Test Credentials

## Default Admin User

Created by `init_db.py` script:

- **Email**: `admin@merryland.ac.ug`
- **Password**: `admin@123#`
- **Role**: `admin`

## Test Users (from test fixtures)

### Test Admin
- **Email**: `admin@test.com`
- **Password**: `testpass123`
- **Role**: `admin`

## Creating New Users

### Via API (Register Endpoint)

```bash
curl -X POST http://localhost:5000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "John",
    "last_name": "Doe",
    "email": "john@example.com",
    "password": "SecurePass123",
    "role": "teacher"
  }'
```

### Via Database Script

Run the initialization script:

```bash
cd backend
python init_db.py
```

This will create the default admin user if it doesn't exist.

## Password Requirements

- Minimum 8 characters
- At least one letter
- At least one number
- Validated by `UserLoginSchema` in `app/schemas/user.py`

## Testing Login

### Via cURL

```bash
curl -X POST http://localhost:5000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@merryland.ac.ug",
    "password": "admin@123#"
  }'
```

### Expected Response

```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer",
  "expires_in": 86400,
  "user": {
    "user_id": 1,
    "username": "admin",
    "email": "admin@merryland.ac.ug",
    "role": "admin",
    "is_active": true
  }
}
```

## Common Login Errors

### 401 Unauthorized
```json
{
  "status": "error",
  "message": "Invalid email or password",
  "code": "invalid_credentials"
}
```

**Causes**:
- Wrong email or password
- User doesn't exist in database
- Password not hashed correctly

**Solution**: Verify credentials or run `init_db.py` to create default admin

### 403 Forbidden
```json
{
  "status": "error",
  "message": "Account is deactivated",
  "code": "account_inactive"
}
```

**Causes**: User account is marked as inactive (`is_active = FALSE`)

**Solution**: Update user in database: `UPDATE users SET is_active = TRUE WHERE email = 'user@example.com'`

## Checking Database Users

```bash
# Connect to MySQL
mysql -u your_db_user -p school_management

# List all users
SELECT user_id, username, email, role, is_active FROM users;

# Check specific user
SELECT * FROM users WHERE email = 'admin@merryland.ac.ug';
```
