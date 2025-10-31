
I'll create a comprehensive API documentation for your application. 
# School Management System API Documentation

## Base URL
`localhost:5000/api/v1`

## Authentication
Most endpoints require authentication using JWT tokens. Include the token in the `Authorization` header:
```
Authorization: Bearer <your_token>
```

## Table of Contents
1. [Authentication](#authentication-1)
2. [Users](#users)
3. [Students](#students)
4. [Teachers](#teachers)
5. [Classes](#classes)
6. [Subjects](#subjects)
7. [Exams](#exams)
8. [Attendance](#attendance)
9. [Teacher Subjects](#teacher-subjects)
10. [Health Check](#health-check)

---

## Authentication

### Login
- **URL**: `/auth/login`
- **Method**: `POST`
- **Description**: Authenticate user and get access token
- **Request Body**:
  ```json
  {
    "email": "user@example.com",
    "password": "password123",
    "remember_me": true
  }
  ```
- **Success Response**:
  ```json
  {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "token_type": "bearer",
    "expires_in": 3600,
    "user": {
      "id": 1,
      "email": "user@example.com",
      "first_name": "John",
      "last_name": "Doe",
      "role": "teacher"
    }
  }
  ```

### Register
- **URL**: `/auth/register`
- **Method**: `POST`
- **Description**: Register a new user
- **Request Body**:
  ```json
  {
    "first_name": "John",
    "last_name": "Doe",
    "email": "john.doe@example.com",
    "password": "securepassword123",
    "role": "teacher"
  }
  ```

### Refresh Token
- **URL**: `/auth/refresh`
- **Method**: `POST`
- **Description**: Get a new access token using refresh token

### Logout
- **URL**: `/auth/logout`
- **Method**: `POST`
- **Authentication**: Required
- **Description**: Invalidate the current access token

### Change Password
- **URL**: `/auth/password/change`
- **Method**: `POST`
- **Authentication**: Required
- **Description**: Change user's password
- **Request Body**:
  ```json
  {
    "current_password": "oldpassword",
    "new_password": "newsecurepassword"
  }
  ```

### Request Password Reset
- **URL**: `/auth/password/reset/request`
- **Method**: `POST`
- **Description**: Request password reset email
- **Request Body**:
  ```json
  {
    "email": "user@example.com"
  }
  ```

### Confirm Password Reset
- **URL**: `/auth/password/reset/confirm`
- **Method**: `POST`
- **Description**: Reset password using token from email
- **Request Body**:
  ```json
  {
    "token": "resettoken123",
    "new_password": "newsecurepassword"
  }
  ```

---

## Users

### List Users
- **URL**: `/users`
- **Method**: `GET`
- **Authentication**: Required (Admin only)
- **Query Params**:
  - `page` (optional): Page number (default: 1)
  - `per_page` (optional): Items per page (default: 10)

### Get Current User
- **URL**: `/users/me`
- **Method**: `GET`
- **Authentication**: Required
- **Description**: Get current authenticated user's profile

### Get User by ID
- **URL**: `/users/<int:user_id>`
- **Method**: `GET`
- **Authentication**: Required (Own profile or admin)

### Update User
- **URL**: `/users/<int:user_id>`
- **Method**: `PUT`
- **Authentication**: Required (Own profile or admin)
- **Request Body**: Partial user data to update

### Delete User
- **URL**: `/users/<int:user_id>`
- **Method**: `DELETE`
- **Authentication**: Required (Admin only)

---

## Students

### List Students
- **URL**: `/students`
- **Method**: `GET`
- **Authentication**: Required
- **Query Params**:
  - `class_id` (optional): Filter by class
  - `is_active` (optional): Filter by active status
  - `search` (optional): Search term
  - `page` (optional): Page number
  - `per_page` (optional): Items per page

### Create Student
- **URL**: `/students`
- **Method**: `POST`
- **Authentication**: Required (Admin/Teacher)
- **Request Body**:
  ```json
  {
    "admission_number": "STD2023001",
    "first_name": "Alice",
    "last_name": "Johnson",
    "email": "alice@example.com",
    "class_id": 1,
    "is_active": true
  }
  ```

### Get Student
- **URL**: `/students/<int:student_id>`
- **Method**: `GET`
- **Authentication**: Required

### Update Student
- **URL**: `/students/<int:student_id>`
- **Method**: `PUT`
- **Authentication**: Required (Admin/Teacher)
- **Request Body**: Partial student data to update

### Delete Student
- **URL**: `/students/<int:student_id>`
- **Method**: `DELETE`
- **Authentication**: Required (Admin only)

### Get Student Attendance
- **URL**: `/students/<int:student_id>/attendance`
- **Method**: `GET`
- **Authentication**: Required
- **Query Params**:
  - `start_date`: Start date (YYYY-MM-DD)
  - `end_date`: End date (YYYY-MM-DD)

### Get Student Results
- **URL**: `/students/<int:student_id>/results`
- **Method**: `GET`
- **Authentication**: Required
- **Query Params**:
  - `exam_id` (optional): Filter by exam
  - `subject_id` (optional): Filter by subject

---

## Teachers

### List Teachers
- **URL**: `/teachers`
- **Method**: `GET`
- **Authentication**: Required

### Create Teacher
- **URL**: `/teachers`
- **Method**: `POST`
- **Authentication**: Required (Admin)
- **Request Body**:
  ```json
  {
    "first_name": "John",
    "last_name": "Smith",
    "email": "john.smith@example.com",
    "phone": "+1234567890",
    "is_active": true
  }
  ```

### Get Teacher
- **URL**: `/teachers/<int:teacher_id>`
- **Method**: `GET`
- **Authentication**: Required

### Update Teacher
- **URL**: `/teachers/<int:teacher_id>`
- **Method**: `PUT`
- **Authentication**: Required (Admin)

### Delete Teacher
- **URL**: `/teachers/<int:teacher_id>`
- **Method**: `DELETE`
- **Authentication**: Required (Admin)

### Get Teacher's Classes
- **URL**: `/teachers/<int:teacher_id>/classes`
- **Method**: `GET`
- **Authentication**: Required

### Get Teacher's Subjects
- **URL**: `/teachers/<int:teacher_id>/subjects`
- **Method**: `GET`
- **Authentication**: Required

---

## Classes

### List Classes
- **URL**: `/classes`
- **Method**: `GET`
- **Authentication**: Required

### Create Class
- **URL**: `/classes`
- **Method**: `POST`
- **Authentication**: Required (Admin/Teacher)
- **Request Body**:
  ```json
  {
    "name": "10A",
    "level_id": 1,
    "teacher_id": 1,
    "academic_year": "2023-2024",
    "is_active": true
  }
  ```

### Get Class
- **URL**: `/classes/<int:class_id>`
- **Method**: `GET`
- **Authentication**: Required

### Update Class
- **URL**: `/classes/<int:class_id>`
- **Method**: `PUT`
- **Authentication**: Required (Admin/Teacher)

### Delete Class
- **URL**: `/classes/<int:class_id>`
- **Method**: `DELETE`
- **Authentication**: Required (Admin)

### Get Class Students
- **URL**: `/classes/<int:class_id>/students`
- **Method**: `GET`
- **Authentication**: Required

### Get Class Schedule
- **URL**: `/classes/<int:class_id>/schedule`
- **Method**: `GET`
- **Authentication**: Required

---

## Subjects

### List Subjects
- **URL**: `/subjects`
- **Method**: `GET`
- **Authentication**: Required

### Create Subject
- **URL**: `/subjects`
- **Method**: `POST`
- **Authentication**: Required (Admin)
- **Request Body**:
  ```json
  {
    "name": "Mathematics",
    "code": "MATH101",
    "description": "Basic Mathematics",
    "is_active": true
  }
  ```

### Get Subject
- **URL**: `/subjects/<int:subject_id>`
- **Method**: `GET`
- **Authentication**: Required

### Update Subject
- **URL**: `/subjects/<int:subject_id>`
- **Method**: `PUT`
- **Authentication**: Required (Admin)

### Delete Subject
- **URL**: `/subjects/<int:subject_id>`
- **Method**: `DELETE`
- **Authentication**: Required (Admin)

---

## Exams

### List Exams
- **URL**: `/exams`
- **Method**: `GET`
- **Authentication**: Required

### Create Exam
- **URL**: `/exams`
- **Method**: `POST`
- **Authentication**: Required (Admin/Teacher)
- **Request Body**:
  ```json
  {
    "name": "Midterm 2023",
    "description": "Midterm examination 2023",
    "start_date": "2023-10-15",
    "end_date": "2023-10-20",
    "is_active": true
  }
  ```

### Get Exam
- **URL**: `/exams/<int:exam_id>`
- **Method**: `GET`
- **Authentication**: Required

### Update Exam
- **URL**: `/exams/<int:exam_id>`
- **Method**: `PUT`
- **Authentication**: Required (Admin/Teacher)

### Delete Exam
- **URL**: `/exams/<int:exam_id>`
- **Method**: `DELETE`
- **Authentication**: Required (Admin)

### Get Exam Results
- **URL**: `/exams/<int:exam_id>/results`
- **Method**: `GET`
- **Authentication**: Required

---

## Attendance

### Mark Attendance
- **URL**: `/attendance`
- **Method**: `POST`
- **Authentication**: Required (Teacher)
- **Request Body**:
  ```json
  {
    "class_id": 1,
    "subject_id": 1,
    "date": "2023-10-01",
    "attendance": [
      {
        "student_id": 1,
        "status": "present",
        "remarks": "On time"
      }
    ]
  }
  ```

### Get Class Attendance
- **URL**: `/attendance/class/<int:class_id>`
- **Method**: `GET`
- **Authentication**: Required
- **Query Params**:
  - `date`: Date in YYYY-MM-DD format
  - `subject_id`: Filter by subject

### Get Student Attendance
- **URL**: `/attendance/student/<int:student_id>`
- **Method**: `GET`
- **Authentication**: Required
- **Query Params**:
  - `start_date`: Start date (YYYY-MM-DD)
  - `end_date`: End date (YYYY-MM-DD)
  - `subject_id`: Filter by subject

---

## Teacher Subjects

### List Teacher Subjects
- **URL**: `/teacher-subjects`
- **Method**: `GET`
- **Authentication**: Required
- **Query Params**:
  - `teacher_id`: Filter by teacher
  - `subject_id`: Filter by subject

### Assign Subject to Teacher
- **URL**: `/teacher-subjects`
- **Method**: `POST`
- **Authentication**: Required (Admin)
- **Request Body**:
  ```json
  {
    "teacher_id": 1,
    "subject_id": 1,
    "class_id": 1,
    "is_class_teacher": false
  }
  ```

### Remove Subject from Teacher
- **URL**: `/teacher-subjects/<int:assignment_id>`
- **Method**: `DELETE`
- **Authentication**: Required (Admin)

---

## Health Check

### Health Status
- **URL**: `/health`
- **Method**: `GET`
- **Description**: Check API health status
- **Response**:
  ```json
  {
    "status": "healthy",
    "timestamp": "2023-10-31T12:00:00Z",
    "version": "1.0.0"
  }
  ```

---

## Error Responses

### Common Error Responses

#### 400 Bad Request
```json
{
  "status": "error",
  "message": "Invalid input",
  "code": "invalid_input"
}
```

#### 401 Unauthorized
```json
{
  "status": "error",
  "message": "Authentication required",
  "code": "authentication_required"
}
```

#### 403 Forbidden
```json
{
  "status": "error",
  "message": "Insufficient permissions",
  "code": "insufficient_permissions"
}
```

#### 404 Not Found
```json
{
  "status": "error",
  "message": "Resource not found",
  "code": "not_found"
}
```

#### 500 Internal Server Error
```json
{
  "status": "error",
  "message": "Internal server error",
  "code": "server_error"
}
```

---

## Rate Limiting
- All endpoints are rate limited to 100 requests per minute per IP address.
- Authentication endpoints have stricter rate limiting (5 requests per minute) to prevent brute force attacks.

## Versioning
- Current API version: `v1`
- Include the version in the URL: `/api/v1/...`

## Response Format
All successful responses follow this format:
```json
{
  "status": "success",
  "data": { ... }
}
```

Error responses:
```json
{
  "status": "error",
  "message": "Error description",
  "code": "error_code"
}
```

## Pagination
Endpoints that return lists support pagination using query parameters:
- `page`: Page number (default: 1)
- `per_page`: Items per page (default: 20, max: 100)

Pagination response format:
```json
{
  "status": "success",
  "data": [...],
  "pagination": {
    "total": 100,
    "pages": 5,
    "page": 1,
    "per_page": 20
  }
}
```

## Date/Time Format
- All dates are in ISO 8601 format: `YYYY-MM-DD`
- All times are in UTC and ISO 8601 format: `YYYY-MM-DDTHH:MM:SSZ`

## Authentication
- Use JWT tokens for authentication
- Include the token in the `Authorization` header:
  ```
  Authorization: Bearer <your_token>
  ```
- Tokens expire after 1 hour (configurable)
- Use the refresh token to get a new access token

## WebSocket Support
The following endpoints support WebSocket connections:
- `/ws/notifications` - Real-time notifications
- `/ws/chat` - Real-time chat

## Webhook Events
The following events trigger webhooks:
- `user.created`
- `user.updated`
- `student.registered`
- `exam.scheduled`
- `attendance.marked`

## Deprecation Notice
- Version 1 of the API will be supported until December 31, 2027
- New features will only be added to version 2
- Please migrate to version 2 as soon as possible

## Support
For support, please contact:
- Email: support@xxx.com
- Phone: +xxxxx
- Documentation: https://dxxxxxxxx

---

This documentation provides a comprehensive overview of all available API endpoints. For more detailed information about each endpoint, including request/response examples and error codes, please refer to the interactive API documentation available at `/api/v1/docs` when the Swagger UI is enabled.