# Frontend Developer Guide: School Management System Backend

## Table of Contents
1. [Overview](#overview)
2. [Getting Started](#getting-started)
3. [Authentication & Authorization](#authentication--authorization)
4. [API Endpoints](#api-endpoints)
5. [Data Models](#data-models)
6. [Request/Response Examples](#requestresponse-examples)
7. [Error Handling](#error-handling)
8. [Frontend Integration Patterns](#frontend-integration-patterns)
9. [Common Workflows](#common-workflows)
10. [Best Practices](#best-practices)

## Overview

The School Management System is a comprehensive web application built with FastAPI (Python) that provides RESTful API endpoints for managing school operations. The backend handles:

- **User Management**: Students, teachers, administrators
- **Academic Management**: Classes, subjects, levels
- **Attendance Tracking**: Record and monitor student attendance
- **Results Management**: Track student academic performance
- **Authentication**: Secure user authentication and authorization
- **Role-based Access**: Different permissions for different user roles

### Technology Stack
- **Framework**: FastAPI (Python)
- **Database**: SQLite (development), configurable for other databases
- **Authentication**: JWT tokens
- **API Documentation**: Auto-generated OpenAPI/Swagger docs
- **Validation**: Pydantic models

## Getting Started

### Base URL
- **Development**: `http://localhost:5000/api/v1`
- **Production**: Configure based on your deployment

### Content Type
All API requests and responses use `application/json`.

### Authentication
Include JWT token in Authorization header:
```
Authorization: Bearer <your-jwt-token>
```

## Authentication & Authorization

### User Roles
- **admin**: Full system access
- **teacher**: Access to assigned classes and students
- **student**: Limited access to own data
- **headteacher**: Administrative access to teachers and students

### Authentication Flow

#### 1. User Registration
```http
POST /auth/register
Content-Type: application/json

{
  "username": "john.doe",
  "email": "john.doe@example.com",
  "password": "secure_password",
  "role": "student",
  "first_name": "John",
  "last_name": "Doe",
  "teacher_id": 1,  // Optional, for students
  "department": "Mathematics"  // Optional, for teachers
}
```

#### 2. User Login
```http
POST /auth/login
Content-Type: application/json

{
  "username": "john.doe",
  "password": "secure_password"
}
```

#### 3. Token Response
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "username": "john.doe",
    "email": "john.doe@example.com",
    "role": "student",
    "first_name": "John",
    "last_name": "Doe",
    "is_active": true
  }
}
```

## API Endpoints

### Authentication Endpoints

#### POST /auth/register
Register a new user account.

**Request Body:**
- `username` (string, required): Unique username
- `email` (string, required): User email
- `password` (string, required): Secure password
- `role` (string, required): One of "student", "teacher", "headteacher"
- `first_name` (string, required): User's first name
- `last_name` (string, required): User's last name
- `teacher_id` (integer, optional): For students only
- `department` (string, optional): For teachers only

#### POST /auth/login
Authenticate user and get access token.

**Request Body:**
- `username` (string, required): Username or email
- `password` (string, required): User password

### User Management

#### GET /users
Get all users (admin only).

**Response:**
```json
{
  "data": [
    {
      "id": 1,
      "username": "john.doe",
      "email": "john.doe@example.com",
      "role": "student",
      "first_name": "John",
      "last_name": "Doe",
      "is_active": true,
      "related_id": 2
    }
  ],
  "total": 1
}
```

#### GET /users/{user_id}
Get specific user by ID.

#### PUT /users/{user_id}
Update user information.

#### DELETE /users/{user_id}
Delete user account (admin only).

### Students

#### GET /students
Get all students.

**Query Parameters:**
- `teacher_id` (integer, optional): Filter by teacher
- `class_id` (integer, optional): Filter by class

**Response:**
```json
{
  "data": [
    {
      "id": 1,
      "first_name": "John",
      "last_name": "Doe",
      "email": "john.doe@example.com",
      "phone": "+1234567890",
      "date_of_birth": "2005-01-15",
      "address": "123 Main St",
      "parent_contact": "parent@example.com",
      "enrollment_date": "2023-09-01",
      "class_id": 1,
      "teacher_id": 2,
      "is_active": true
    }
  ],
  "total": 1
}
```

#### POST /students
Create new student.

#### GET /students/{student_id}
Get specific student details.

#### PUT /students/{student_id}
Update student information.

#### DELETE /students/{student_id}
Delete student record.

### Teachers

#### GET /teachers
Get all teachers.

**Response:**
```json
{
  "data": [
    {
      "id": 1,
      "first_name": "Jane",
      "last_name": "Smith",
      "email": "jane.smith@example.com",
      "phone": "+1234567891",
      "hire_date": "2020-08-15",
      "department": "Mathematics",
      "qualification": "M.Sc. Mathematics",
      "address": "456 Oak Ave",
      "is_active": true
    }
  ],
  "total": 1
}
```

#### POST /teachers
Create new teacher.

#### GET /teachers/{teacher_id}
Get specific teacher details.

#### PUT /teachers/{teacher_id}
Update teacher information.

#### DELETE /teachers/{teacher_id}
Delete teacher record.

### Classes

#### GET /classes
Get all classes.

**Response:**
```json
{
  "data": [
    {
      "id": 1,
      "name": "Grade 10A",
      "academic_year": "2023-2024",
      "level_id": 1,
      "class_teacher_id": 2,
      "capacity": 30,
      "room_number": "101",
      "schedule": "{\"monday\": [\"Math\", \"English\"], \"tuesday\": [\"Science\", \"History\"]}",
      "is_active": true
    }
  ],
  "total": 1
}
```

#### POST /classes
Create new class.

#### GET /classes/{class_id}
Get specific class details.

#### PUT /classes/{class_id}
Update class information.

#### DELETE /classes/{class_id}
Delete class.

### Subjects

#### GET /subjects
Get all subjects.

**Response:**
```json
{
  "data": [
    {
      "id": 1,
      "name": "Mathematics",
      "code": "MATH101",
      "description": "Basic mathematics curriculum",
      "credit_hours": 3,
      "department": "Mathematics",
      "is_active": true
    }
  ],
  "total": 1
}
```

#### POST /subjects
Create new subject.

#### GET /subjects/{subject_id}
Get specific subject details.

#### PUT /subjects/{subject_id}
Update subject information.

#### DELETE /subjects/{subject_id}
Delete subject.

### Results

#### GET /results
Get all results.

**Query Parameters:**
- `student_id` (integer, optional): Filter by student
- `subject_id` (integer, optional): Filter by subject
- `class_id` (integer, optional): Filter by class

**Response:**
```json
{
  "data": [
    {
      "id": 1,
      "student_id": 1,
      "subject_id": 1,
      "class_id": 1,
      "score": 85,
      "max_score": 100,
      "grade": "B+",
      "semester": "Fall 2023",
      "academic_year": "2023-2024",
      "exam_type": "Midterm",
      "comments": "Good performance",
      "recorded_by": 2,
      "created_at": "2023-11-15T10:30:00Z",
      "updated_at": "2023-11-15T10:30:00Z"
    }
  ],
  "total": 1
}
```

#### POST /results
Create new result record.

#### GET /results/{result_id}
Get specific result details.

#### PUT /results/{result_id}
Update result information.

#### DELETE /results/{result_id}
Delete result record.

### Attendance

#### GET /attendance
Get attendance records.

**Query Parameters:**
- `student_id` (integer, optional): Filter by student
- `class_id` (integer, optional): Filter by class
- `date` (string, optional): Filter by date (YYYY-MM-DD)
- `status` (string, optional): Filter by status ("present", "absent", "late")

**Response:**
```json
{
  "data": [
    {
      "id": 1,
      "student_id": 1,
      "class_id": 1,
      "date": "2023-11-15",
      "status": "present",
      "time_in": "08:00:00",
      "time_out": "15:00:00",
      "notes": "",
      "recorded_by": 2,
      "created_at": "2023-11-15T08:00:00Z"
    }
  ],
  "total": 1
}
```

#### POST /attendance
Record attendance.

#### PUT /attendance/{attendance_id}
Update attendance record.

### Teacher-Subject Assignments

#### GET /teacher-subjects
Get teacher-subject assignments.

**Response:**
```json
{
  "data": [
    {
      "id": 1,
      "teacher_id": 1,
      "subject_id": 1,
      "class_id": 1,
      "is_class_teacher": true,
      "assigned_date": "2023-08-15",
      "is_active": true
    }
  ],
  "total": 1
}
```

#### POST /teacher-subjects
Assign teacher to subject.

#### PUT /teacher-subjects/{assignment_id}
Update assignment.

#### DELETE /teacher-subjects/{assignment_id}
Remove assignment.

### Levels

#### GET /levels
Get all academic levels.

**Response:**
```json
{
  "data": [
    {
      "id": 1,
      "name": "Grade 10",
      "description": "Tenth grade level",
      "order": 10,
      "is_active": true
    }
  ],
  "total": 1
}
```

### Health Check

#### GET /health
Check API health status.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2023-11-15T10:30:00Z",
  "version": "1.0.0"
}
```

## Data Models

### User Model
```python
{
  "id": int,
  "username": str,
  "email": str,
  "role": str,  # "admin", "teacher", "student", "headteacher"
  "first_name": str,
  "last_name": str,
  "is_active": bool,
  "related_id": int  # Links to student/teacher record
}
```

### Student Model
```python
{
  "id": int,
  "first_name": str,
  "last_name": str,
  "email": str,
  "phone": str,
  "date_of_birth": str,  # YYYY-MM-DD
  "address": str,
  "parent_contact": str,
  "enrollment_date": str,  # YYYY-MM-DD
  "class_id": int,
  "teacher_id": int,
  "is_active": bool
}
```

### Teacher Model
```python
{
  "id": int,
  "first_name": str,
  "last_name": str,
  "email": str,
  "phone": str,
  "hire_date": str,  # YYYY-MM-DD
  "department": str,
  "qualification": str,
  "address": str,
  "is_active": bool
}
```

### Class Model
```python
{
  "id": int,
  "name": str,
  "academic_year": str,
  "level_id": int,
  "class_teacher_id": int,
  "capacity": int,
  "room_number": str,
  "schedule": str,  # JSON string
  "is_active": bool
}
```

### Subject Model
```python
{
  "id": int,
  "name": str,
  "code": str,
  "description": str,
  "credit_hours": int,
  "department": str,
  "is_active": bool
}
```

### Result Model
```python
{
  "id": int,
  "student_id": int,
  "subject_id": int,
  "class_id": int,
  "score": float,
  "max_score": float,
  "grade": str,
  "semester": str,
  "academic_year": str,
  "exam_type": str,
  "comments": str,
  "recorded_by": int,  # teacher_id
  "created_at": str,  # ISO format
  "updated_at": str   # ISO format
}
```

### Attendance Model
```python
{
  "id": int,
  "student_id": int,
  "class_id": int,
  "date": str,  # YYYY-MM-DD
  "status": str,  # "present", "absent", "late"
  "time_in": str,  # HH:MM:SS
  "time_out": str,  # HH:MM:SS
  "notes": str,
  "recorded_by": int,  # teacher_id
  "created_at": str   # ISO format
}
```

## Request/Response Examples

### Successful Response
```json
{
  "data": {
    "id": 1,
    "name": "Example Resource",
    "created_at": "2023-11-15T10:30:00Z"
  },
  "message": "Resource created successfully"
}
```

### List Response
```json
{
  "data": [
    {
      "id": 1,
      "name": "Item 1"
    },
    {
      "id": 2,
      "name": "Item 2"
    }
  ],
  "total": 2,
  "page": 1,
  "per_page": 20
}
```

### Error Response
```json
{
  "error": "Validation Error",
  "message": "Invalid input data",
  "details": {
    "field_name": ["This field is required"]
  }
}
```

## Error Handling

### HTTP Status Codes
- `200 OK`: Successful GET, PUT requests
- `201 Created`: Successful POST requests
- `204 No Content`: Successful DELETE requests
- `400 Bad Request`: Invalid request data
- `401 Unauthorized`: Authentication required
- `403 Forbidden`: Insufficient permissions
- `404 Not Found`: Resource not found
- `422 Unprocessable Entity`: Validation errors
- `500 Internal Server Error`: Server error

### Error Response Format
```json
{
  "error": "Error Type",
  "message": "Human readable error message",
  "details": {
    "field": "specific error details"
  }
}
```

### Common Error Scenarios

#### Authentication Errors
- `401 Unauthorized`: Invalid or missing token
- `403 Forbidden`: Insufficient permissions

#### Validation Errors
- `422 Unprocessable Entity`: Invalid input data
- `400 Bad Request`: Malformed request

#### Resource Errors
- `404 Not Found`: Resource doesn't exist
- `409 Conflict`: Resource already exists (for unique constraints)

## Frontend Integration Patterns

### API Client Setup

```javascript
// Example API client setup using vanilla JavaScript
class ApiClient {
  constructor(baseURL, token) {
    this.baseURL = baseURL;
    this.token = token;
  }

  async request(endpoint, options = {}) {
    const url = `${this.baseURL}${endpoint}`;
    const headers = {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${this.token}`,
      ...options.headers
    };

    const response = await fetch(url, {
      ...options,
      headers
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.message || 'API request failed');
    }

    return response.json();
  }

  // Authentication methods
  async login(credentials) {
    const response = await this.request('/auth/login', {
      method: 'POST',
      body: JSON.stringify(credentials)
    });
    
    this.token = response.access_token;
    localStorage.setItem('auth_token', this.token);
    return response;
  }

  // CRUD operations
  async get(endpoint) {
    return this.request(endpoint);
  }

  async post(endpoint, data) {
    return this.request(endpoint, {
      method: 'POST',
      body: JSON.stringify(data)
    });
  }

  async put(endpoint, data) {
    return this.request(endpoint, {
      method: 'PUT',
      body: JSON.stringify(data)
    });
  }

  async delete(endpoint) {
    return this.request(endpoint, {
      method: 'DELETE'
    });
  }
}

// Initialize API client
const apiClient = new ApiClient('http://localhost:5000/api/v1');

// Check for existing token
const token = localStorage.getItem('auth_token');
if (token) {
  apiClient.token = token;
}
```

### Authentication State Management

```javascript
// Simple authentication state management
class AuthManager {
  constructor() {
    this.user = null;
    this.token = localStorage.getItem('auth_token');
    this.apiClient = new ApiClient('http://localhost:5000/api/v1', this.token);
    
    if (this.token) {
      this.loadUserProfile();
    }
  }

  async login(credentials) {
    try {
      const response = await this.apiClient.login(credentials);
      this.token = response.access_token;
      this.user = response.user;
      this.apiClient.token = this.token;
      
      // Store user data if needed
      localStorage.setItem('user_data', JSON.stringify(this.user));
      
      return response;
    } catch (error) {
      console.error('Login failed:', error);
      throw error;
    }
  }

  async loadUserProfile() {
    try {
      // Fetch user profile if needed
      const userData = localStorage.getItem('user_data');
      if (userData) {
        this.user = JSON.parse(userData);
      }
    } catch (error) {
      console.error('Failed to load user profile:', error);
    }
  }

  logout() {
    this.token = null;
    this.user = null;
    localStorage.removeItem('auth_token');
    localStorage.removeItem('user_data');
    this.apiClient.token = null;
    
    // Redirect to login page
    window.location.href = '/login.html';
  }

  isAuthenticated() {
    return !!this.token && !!this.user;
  }

  hasRole(role) {
    return this.user && this.user.role === role;
  }

  hasPermission(permission) {
    // Implement permission checking logic
    return this.user && (
      this.user.role === 'admin' || 
      (this.user.role === 'teacher' && permission.teacher) ||
      (this.user.role === 'student' && permission.student) ||
      (this.user.role === 'headteacher' && permission.headteacher)
    );
  }
}

// Global auth manager instance
const auth = new AuthManager();
```

### DOM Manipulation and Event Handling

```javascript
// Basic DOM manipulation functions
function createElement(tag, className, textContent) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  if (textContent) element.textContent = textContent;
  return element;
}

function clearElement(element) {
  while (element.firstChild) {
    element.removeChild(element.firstChild);
  }
}

function showLoading(container) {
  clearElement(container);
  const loading = createElement('div', 'loading', 'Loading...');
  container.appendChild(loading);
}

function showError(container, message) {
  clearElement(container);
  const error = createElement('div', 'error', message);
  error.style.color = 'red';
  container.appendChild(error);
}

function showSuccess(container, message) {
  clearElement(container);
  const success = createElement('div', 'success', message);
  success.style.color = 'green';
  container.appendChild(success);
}

// Form handling
function handleFormSubmit(form, onSubmit) {
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const formData = new FormData(form);
    const data = Object.fromEntries(formData.entries());
    
    try {
      const button = form.querySelector('button[type="submit"]');
      if (button) {
        button.disabled = true;
        button.textContent = 'Loading...';
      }
      
      await onSubmit(data);
      
    } catch (error) {
      showError(form.parentElement, error.message);
    } finally {
      const button = form.querySelector('button[type="submit"]');
      if (button) {
        button.disabled = false;
        button.textContent = 'Submit';
      }
    }
  });
}

// Data table creation
function createDataTable(data, columns) {
  const table = createElement('table', 'data-table');
  
  // Create header
  const thead = createElement('thead');
  const headerRow = createElement('tr');
  columns.forEach(column => {
    const th = createElement('th', null, column.header);
    headerRow.appendChild(th);
  });
  thead.appendChild(headerRow);
  table.appendChild(thead);
  
  // Create body
  const tbody = createElement('tbody');
  data.forEach(row => {
    const tr = createElement('tr');
    columns.forEach(column => {
      const td = createElement('td');
      td.textContent = row[column.key] || '';
      tr.appendChild(td);
    });
    tbody.appendChild(tr);
  });
  table.appendChild(tbody);
  
  return table;
}
```

### Data Fetching and Display

```javascript
// Basic data fetching with loading and error states
async function loadData(container, endpoint, options = {}) {
  showLoading(container);
  
  try {
    const response = await auth.apiClient.get(endpoint);
    const data = response.data || response;
    
    if (Array.isArray(data)) {
      displayList(container, data, options);
    } else {
      displayDetails(container, data, options);
    }
    
  } catch (error) {
    if (error.message.includes('401')) {
      auth.logout();
    } else {
      showError(container, error.message);
    }
  }
}

// Display list of items
function displayList(container, data, options) {
  clearElement(container);
  
  if (data.length === 0) {
    container.appendChild(createElement('div', 'no-data', 'No data found'));
    return;
  }
  
  if (options.table) {
    const table = createDataTable(data, options.columns);
    container.appendChild(table);
  } else {
    const list = createElement('div', 'data-list');
    data.forEach(item => {
      const itemElement = createElement('div', 'list-item');
      itemElement.textContent = options.displayText ? 
        options.displayText(item) : 
        `${item.first_name || item.name} ${item.last_name || ''}`;
      itemElement.addEventListener('click', () => {
        if (options.onItemClick) options.onItemClick(item);
      });
      list.appendChild(itemElement);
    });
    container.appendChild(list);
  }
}

// Display single item details
function displayDetails(container, data, options) {
  clearElement(container);
  
  const details = createElement('div', 'details');
  
  Object.keys(data).forEach(key => {
    const row = createElement('div', 'detail-row');
    const label = createElement('span', 'detail-label', key.replace('_', ' ').toUpperCase());
    const value = createElement('span', 'detail-value', data[key]);
    row.appendChild(label);
    row.appendChild(value);
    details.appendChild(row);
  });
  
  container.appendChild(details);
}
```

## SOLID & DRY Principles Implementation

### SOLID Principles Applied Throughout the Guide

#### Single Responsibility Principle (SRP)
Each class and function has one clear purpose:
- **ApiClient**: Only handles HTTP requests and API communication
- **AuthManager**: Only manages authentication state and user data
- **StudentManagement**: Only manages student-related operations
- **DOM utilities**: Each function handles one specific DOM operation

**Example - Following SRP:**
```javascript
// ✅ GOOD - Single responsibility
class ApiClient {
  async request(endpoint, options) {
    // Only handles HTTP requests
  }
}

class AuthManager {
  login(credentials) {
    // Only handles authentication logic
  }
}

// ❌ BAD - Multiple responsibilities
class StudentManager {
  login() { /* shouldn't handle auth */ }
  makeHttpRequest() { /* shouldn't handle API calls */ }
  updateUI() { /* shouldn't handle DOM */ }
}
```

#### Open/Closed Principle (OCP)
Classes are open for extension, closed for modification:
- **Extensible API Client**: Can be extended with interceptors, cache layers
- **Composable Workflows**: Can add features without modifying core logic

**Example - Following OCP:**
```javascript
// Base API client is closed for modification
class ApiClient {
  constructor(baseURL, token, interceptors = []) {
    this.baseURL = baseURL;
    this.token = token;
    this.interceptors = interceptors;
  }
  
  // Can extend behavior with interceptors
  addRequestInterceptor(fn) {
    this.interceptors.push({ type: 'request', fn });
  }
}

// Cached API client extends functionality without modifying base
class CachedApiClient extends ApiClient {
  async request(endpoint, options) {
    // Add caching layer
    if (options.method === 'GET') {
      const cached = this.getFromCache(endpoint);
      if (cached && !this.isStale(cached)) {
        return cached;
      }
    }
    
    const response = await super.request(endpoint, options);
    this.cacheResponse(endpoint, response);
    return response;
  }
}
```

#### Liskov Substitution Principle (LSP)
Derived classes can be substituted for their base classes:
- **API Client Variants**: CachedApiClient, AuthenticatedApiClient can replace ApiClient
- **Workflow Base Classes**: Different workflows inherit from base but maintain interface

#### Interface Segregation Principle (ISP)
Clients depend only on methods they use:
- **Minimal API Interface**: Only expose necessary CRUD methods
- **Specialized Auth Methods**: Separate auth-specific methods from general API calls
- **Option Objects**: Use configuration objects instead of long parameter lists

**Example - Following ISP:**
```javascript
// ✅ GOOD - Focused interfaces
class ApiClient {
  get(endpoint) {}
  post(endpoint, data) {}
  put(endpoint, data) {}
  delete(endpoint) {}
  
  // Auth methods are separate interface
  login(credentials) {}
  refreshToken() {}
  logout() {}
}

// ❌ BAD - Polluted interface
class PollutedApiClient {
  get() { /* everyone gets this */ }
  post() { /* everyone gets this */ }
  login() { /* everyone gets this even if not needed */ }
  calculateSomething() { /* unrelated method */ }
  handleFiles() { /* unrelated method */ }
}
```

#### Dependency Inversion Principle (DIP)
Depend on abstractions, not concrete implementations:
- **Fetch Abstraction**: Code depends on fetch API, not specific HTTP client
- **Storage Abstraction**: Use localStorage interface, not specific storage implementation
- **Event System**: Use standard DOM events, not framework-specific events

### DRY (Don't Repeat Yourself) Implementation

#### Eliminate Code Duplication
**Common Pattern Reuse:**
```javascript
// Centralized error handling - DRY implementation
class ErrorHandler {
  static handle(error, context = {}) {
    const defaultActions = {
      '401': () => auth.logout(),
      '403': () => showError(context.container, 'Access denied'),
      '404': () => showError(context.container, 'Resource not found'),
      '500': () => showError(context.container, 'Server error')
    };
    
    const action = defaultActions[error.status] || 
                   (() => showError(context.container, error.message));
    
    console.error(`Error in ${context.operation}:`, error);
    action();
  }
}

// Usage - consistent across all workflows
try {
  await auth.apiClient.get('/students');
} catch (error) {
  ErrorHandler.handle(error, { container: element, operation: 'loadStudents' });
}
```

#### Shared Utilities
```javascript
// Common validation functions - DRY implementation
const Validators = {
  // Email validation (reused across forms)
  isValidEmail(email) {
    return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
  },
  
  // Required field validation (reused across forms)
  isRequired(value) {
    return value !== null && value !== undefined && value.trim() !== '';
  },
  
  // Password strength (reused in registration/login)
  passwordStrength(password) {
    const checks = {
      length: password.length >= 8,
      uppercase: /[A-Z]/.test(password),
      lowercase: /[a-z]/.test(password),
      numbers: /[0-9]/.test(password),
      special: /[!@#$%^&*]/.test(password)
    };
    return Object.values(checks).filter(Boolean).length;
  }
};

// Form validation using shared validators - DRY
function validateForm(formData, rules) {
  const errors = {};
  
  Object.keys(rules).forEach(field => {
    const value = formData[field];
    const rule = rules[field];
    
    if (rule.required && !Validators.isRequired(value)) {
      errors[field] = 'This field is required';
    }
    
    if (rule.email && value && !Validators.isValidEmail(value)) {
      errors[field] = 'Invalid email format';
    }
    
    if (rule.minLength && value && value.length < rule.minLength) {
      errors[field] = `Minimum ${rule.minLength} characters required`;
    }
  });
  
  return errors;
}
```

#### Component Composition
```javascript
// Reusable data loading component - DRY pattern
class DataLoader {
  constructor(container, endpoint, options = {}) {
    this.container = container;
    this.endpoint = endpoint;
    this.options = {
      showLoading: true,
      cache: false,
      onSuccess: () => {},
      onError: (error) => ErrorHandler.handle(error, { container, operation: 'loadData' }),
      ...options
    };
  }
  
  async load(filters = {}) {
    try {
      if (this.options.showLoading) {
        showLoading(this.container);
      }
      
      let url = this.endpoint;
      if (Object.keys(filters).length > 0) {
        const params = new URLSearchParams(filters);
        url += `?${params}`;
      }
      
      const response = await auth.apiClient.get(url);
      const data = response.data || response;
      
      this.options.onSuccess(data, this.container);
      
    } catch (error) {
      this.options.onError(error);
    }
  }
}

// Usage in different contexts - DRY pattern
class StudentWorkflow {
  async loadStudents() {
    const loader = new DataLoader(
      this.container,
      `/students?teacher_id=${auth.user.related_id}`,
      {
        onSuccess: (data) => displayList(this.container, data, {
          table: true,
          columns: this.getStudentColumns()
        })
      }
    );
    await loader.load();
  }
}

class AttendanceWorkflow {
  async loadAttendance() {
    const loader = new DataLoader(
      this.container,
      `/attendance?class_id=${this.classId}`,
      {
        onSuccess: (data) => displayList(this.container, data, {
          table: true,
          columns: this.getAttendanceColumns()
        })
      }
    );
    await loader.load({ date: this.selectedDate.toISOString().split('T')[0] });
  }
}
```

### Speed & Performance Optimization

#### Efficient Data Structures
```javascript
// Use efficient data structures for performance
class StudentRepository {
  constructor() {
    this.cache = new Map(); // O(1) lookups
    this.studentList = [];  // Array for iteration
  }
  
  // Fast lookup by ID
  getStudentById(id) {
    return this.cache.get(id);
  }
  
  // Efficient batch operations
  addStudent(student) {
    this.cache.set(student.id, student);
    this.studentList.push(student);
  }
  
  // Use Set for unique values
  getUniqueDepartments() {
    return [...new Set(this.studentList.map(s => s.department))];
  }
}
```

#### Debouncing and Throttling
```javascript
// Performance optimization for search/input
class InputOptimizer {
  static debounce(fn, delay) {
    let timeoutId;
    return function(...args) {
      clearTimeout(timeoutId);
      timeoutId = setTimeout(() => fn.apply(this, args), delay);
    };
  }
  
  static throttle(fn, limit) {
    let inThrottle;
    return function(...args) {
      if (!inThrottle) {
        fn.apply(this, args);
        inThrottle = true;
        setTimeout(() => inThrottle = false, limit);
      }
    };
  }
}

// Usage in search functionality
class SearchHandler {
  constructor() {
    // Debounce search to avoid excessive API calls
    this.debouncedSearch = InputOptimizer.debounce(
      (query) => this.performSearch(query), 
      300 // Wait 300ms after user stops typing
    );
    
    // Throttle scroll events for performance
    this.throttledScroll = InputOptimizer.throttle(
      () => this.handleScroll(), 
      16 // ~60fps
    );
  }
}
```

#### Virtual Scrolling for Large Datasets
```javascript
// Virtual scrolling for performance with large lists
class VirtualList {
  constructor(container, itemHeight, renderItem) {
    this.container = container;
    this.itemHeight = itemHeight;
    this.renderItem = renderItem;
    this.visibleItems = [];
  }
  
  render(items, scrollTop) {
    const containerHeight = this.container.clientHeight;
    const startIndex = Math.floor(scrollTop / this.itemHeight);
    const endIndex = Math.min(
      startIndex + Math.ceil(containerHeight / this.itemHeight) + 1,
      items.length
    );
    
    // Only render visible items
    this.visibleItems = items.slice(startIndex, endIndex);
    
    this.container.innerHTML = this.visibleItems
      .map((item, index) => this.renderItem(item, startIndex + index))
      .join('');
      
    // Adjust container height for total items
    this.container.style.height = `${items.length * this.itemHeight}px`;
  }
}
```

### Security Best Practices

#### Input Sanitization and Validation
```javascript
// Security-focused input handling
class SecurityManager {
  // Sanitize HTML to prevent XSS
  static sanitizeHTML(str) {
    const temp = document.createElement('div');
    temp.textContent = str;
    return temp.innerHTML;
  }
  
  // Validate and sanitize all user inputs
  static sanitizeInput(input) {
    if (typeof input === 'string') {
      return this.sanitizeHTML(input.trim());
    }
    return input;
  }
  
  // Secure localStorage operations
  static secureStorage {
    set(key, value) {
      try {
        // Encrypt sensitive data before storage
        const encrypted = this.encrypt(JSON.stringify(value));
        localStorage.setItem(key, encrypted);
      } catch (error) {
        console.error('Storage error:', error);
      }
    },
    
    get(key) {
      try {
        const encrypted = localStorage.getItem(key);
        if (!encrypted) return null;
        return JSON.parse(this.decrypt(encrypted));
      } catch (error) {
        console.error('Retrieval error:', error);
        return null;
      }
    }
  }
}
```

#### CSRF Protection
```javascript
// CSRF token management
class CSRFManager {
  static async getToken() {
    const response = await auth.apiClient.get('/csrf-token');
    return response.token;
  }
  
  static async addCSRFToken(options) {
    const token = this.getToken();
    return {
      ...options,
      headers: {
        ...options.headers,
        'X-CSRF-Token': token
      }
    };
  }
}
```

#### Secure API Client
```javascript
// Enhanced security for API client
class SecureApiClient extends ApiClient {
  constructor(baseURL, token) {
    super(baseURL, token);
    this.requestTimeout = 10000; // 10 second timeout
  }
  
  async request(endpoint, options = {}) {
    // Add security headers
    const secureOptions = {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        'X-Requested-With': 'XMLHttpRequest',
        'X-CSRF-Token': await CSRFManager.getToken(),
        ...options.headers
      }
    };
    
    // Add timeout to prevent hanging requests
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), this.requestTimeout);
    
    try {
      const response = await fetch(`${this.baseURL}${endpoint}`, {
        ...secureOptions,
        signal: controller.signal
      });
      
      clearTimeout(timeoutId);
      
      // Validate response before processing
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }
      
      const contentType = response.headers.get('content-type');
      if (contentType && contentType.includes('application/json')) {
        return await response.json();
      }
      
      throw new Error('Invalid response format');
      
    } catch (error) {
      clearTimeout(timeoutId);
      
      if (error.name === 'AbortError') {
        throw new Error('Request timeout');
      }
      
      // Log security-related errors
      if (error.message.includes('401') || error.message.includes('403')) {
        console.warn('Security: Authentication/Authorization failure');
      }
      
      throw error;
    }
  }
}
```

## Common Workflows

### 1. Student Management Workflow

```javascript
// Student management page implementation
class StudentManagement {
  constructor(container) {
    this.container = container;
    this.students = [];
    this.init();
  }

  async init() {
    if (!auth.isAuthenticated()) {
      auth.logout();
      return;
    }

    this.render();
    await this.loadStudents();
  }

  async loadStudents() {
    const endpoint = `/students?teacher_id=${auth.user.related_id}`;
    await loadData(this.container, endpoint, {
      table: true,
      columns: [
        { header: 'ID', key: 'id' },
        { header: 'First Name', key: 'first_name' },
        { header: 'Last Name', key: 'last_name' },
        { header: 'Email', key: 'email' },
        { header: 'Class', key: 'class_id' }
      ],
      onItemClick: (student) => this.showStudentDetails(student)
    });
  }

  showStudentDetails(student) {
    const detailsContainer = document.getElementById('student-details');
    if (detailsContainer) {
      displayDetails(detailsContainer, student);
    }
  }

  async createStudent(studentData) {
    try {
      await auth.apiClient.post('/students', {
        ...studentData,
        teacher_id: auth.user.related_id
      });
      showSuccess(this.container, 'Student created successfully');
      await this.loadStudents(); // Refresh list
    } catch (error) {
      showError(this.container, error.message);
    }
  }

  render() {
    this.container.innerHTML = `
      <div class="student-management">
        <h2>My Students</h2>
        <div id="students-list"></div>
        <div id="student-details"></div>
        <form id="create-student-form">
          <h3>Add New Student</h3>
          <input type="text" name="first_name" placeholder="First Name" required>
          <input type="text" name="last_name" placeholder="Last Name" required>
          <input type="email" name="email" placeholder="Email" required>
          <input type="text" name="phone" placeholder="Phone">
          <input type="date" name="date_of_birth" placeholder="Date of Birth">
          <button type="submit">Create Student</button>
        </form>
      </div>
    `;

    // Handle form submission
    const form = this.container.querySelector('#create-student-form');
    handleFormSubmit(form, (data) => this.createStudent(data));
  }
}

// Initialize when page loads
document.addEventListener('DOMContentLoaded', () => {
  if (auth.isAuthenticated() && auth.user.role === 'teacher') {
    new StudentManagement(document.getElementById('main-content'));
  } else {
    window.location.href = '/login.html';
  }
});
```

### 2. Attendance Tracking Workflow

```javascript
// Attendance tracking page implementation
class AttendanceTracker {
  constructor(container, classId) {
    this.container = container;
    this.classId = classId;
    this.selectedDate = new Date();
    this.students = [];
    this.attendance = [];
    this.init();
  }

  async init() {
    this.render();
    await this.loadData();
  }

  async loadData() {
    // Load students for the class
    await loadData(this.container, `/students?class_id=${this.classId}`, {
      table: false,
      displayText: (student) => `${student.first_name} ${student.last_name}`
    });

    // Load attendance for selected date
    const dateString = this.selectedDate.toISOString().split('T')[0];
    const endpoint = `/attendance?class_id=${this.classId}&date=${dateString}`;
    await loadData(document.getElementById('attendance-list'), endpoint, {
      table: true,
      columns: [
        { header: 'Student', key: 'student_id' },
        { header: 'Date', key: 'date' },
        { header: 'Status', key: 'status' },
        { header: 'Time In', key: 'time_in' },
        { header: 'Time Out', key: 'time_out' }
      ]
    });
  }

  async markAttendance(studentId, status) {
    try {
      await auth.apiClient.post('/attendance', {
        student_id: studentId,
        class_id: this.classId,
        date: this.selectedDate.toISOString().split('T')[0],
        status
      });
      await this.loadData(); // Refresh attendance data
    } catch (error) {
      showError(this.container, error.message);
    }
  }

  onDateChange(event) {
    this.selectedDate = new Date(event.target.value);
    this.loadData();
  }

  render() {
    this.container.innerHTML = `
      <div class="attendance-tracker">
        <h2>Attendance Tracking</h2>
        <div class="date-selector">
          <label>Select Date:</label>
          <input type="date" id="attendance-date" 
                 value="${this.selectedDate.toISOString().split('T')[0]}">
        </div>
        <div id="students-list"></div>
        <div id="attendance-list"></div>
      </div>
    `;

    // Handle date change
    const dateInput = this.container.querySelector('#attendance-date');
    dateInput.addEventListener('change', (e) => this.onDateChange(e));
  }
}

// Initialize attendance tracker
document.addEventListener('DOMContentLoaded', () => {
  if (auth.isAuthenticated() && auth.user.role === 'teacher') {
    const classId = new URLSearchParams(window.location.search).get('class_id');
    if (classId) {
      new AttendanceTracker(document.getElementById('main-content'), classId);
    }
  }
});
```

### 3. Results Management Workflow

```javascript
// Results management page implementation
class ResultsManagement {
  constructor(container) {
    this.container = container;
    this.filters = {
      subject_id: '',
      class_id: '',
      semester: ''
    };
    this.init();
  }

  async init() {
    this.render();
    await this.loadResults();
  }

  async loadResults() {
    const queryParams = new URLSearchParams(this.filters);
    const endpoint = `/results?${queryParams}`;
    await loadData(this.container, endpoint, {
      table: true,
      columns: [
        { header: 'ID', key: 'id' },
        { header: 'Student', key: 'student_id' },
        { header: 'Subject', key: 'subject_id' },
        { header: 'Score', key: 'score' },
        { header: 'Max Score', key: 'max_score' },
        { header: 'Grade', key: 'grade' },
        { header: 'Semester', key: 'semester' }
      ],
      onItemClick: (result) => this.showResultDetails(result)
    });
  }

  showResultDetails(result) {
    const detailsContainer = document.getElementById('result-details');
    if (detailsContainer) {
      displayDetails(detailsContainer, result);
    }
  }

  async addResult(resultData) {
    try {
      await auth.apiClient.post('/results', resultData);
      showSuccess(this.container, 'Result added successfully');
      await this.loadResults(); // Refresh results
    } catch (error) {
      showError(this.container, error.message);
    }
  }

  onFilterChange(event) {
    this.filters[event.target.name] = event.target.value;
    this.loadResults();
  }

  render() {
    this.container.innerHTML = `
      <div class="results-management">
        <h2>Results Management</h2>
        <div class="filters">
          <select name="subject_id" id="filter-subject">
            <option value="">All Subjects</option>
            <option value="1">Mathematics</option>
            <option value="2">Science</option>
            <option value="3">English</option>
          </select>
          <select name="class_id" id="filter-class">
            <option value="">All Classes</option>
            <option value="1">Grade 10A</option>
            <option value="2">Grade 10B</option>
          </select>
          <select name="semester" id="filter-semester">
            <option value="">All Semesters</option>
            <option value="Fall 2023">Fall 2023</option>
            <option value="Spring 2024">Spring 2024</option>
          </select>
        </div>
        <div id="results-list"></div>
        <div id="result-details"></div>
        <form id="add-result-form">
          <h3>Add New Result</h3>
          <select name="student_id" required>
            <option value="">Select Student</option>
            <!-- Populate with students -->
          </select>
          <select name="subject_id" required>
            <option value="">Select Subject</option>
            <!-- Populate with subjects -->
          </select>
          <input type="number" name="score" placeholder="Score" required>
          <input type="number" name="max_score" placeholder="Max Score" required>
          <input type="text" name="grade" placeholder="Grade" required>
          <input type="text" name="semester" placeholder="Semester" required>
          <button type="submit">Add Result</button>
        </form>
      </div>
    `;

    // Handle filter changes
    const filters = this.container.querySelectorAll('.filters select');
    filters.forEach(filter => {
      filter.addEventListener('change', (e) => this.onFilterChange(e));
    });

    // Handle form submission
    const form = this.container.querySelector('#add-result-form');
    handleFormSubmit(form, (data) => this.addResult(data));
  }
}

// Initialize results management
document.addEventListener('DOMContentLoaded', () => {
  if (auth.isAuthenticated() && (auth.user.role === 'teacher' || auth.user.role === 'admin')) {
    new ResultsManagement(document.getElementById('main-content'));
  }
});
```

### 4. Complete Page Example

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Students Management</title>
  <link rel="stylesheet" href="styles.css">
</head>
<body>
  <div id="header"></div>
  <div id="main-content"></div>
  <div id="footer"></div>
  
  <script src="api-client.js"></script>
  <script src="auth-manager.js"></script>
  <script src="dom-utils.js"></script>
  <script src="student-management.js"></script>
</body>
</html>
```

```css
/* Basic styling for the application */
* {
  box-sizing: border-box;
}

body {
  font-family: Arial, sans-serif;
  margin: 0;
  padding: 0;
  background-color: #f5f5f5;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.header {
  background-color: #2c3e50;
  color: white;
  padding: 1rem;
}

.nav {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.nav a {
  color: white;
  text-decoration: none;
  margin: 0 10px;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
  background: white;
  border-radius: 4px;
  overflow: hidden;
}

.data-table th,
.data-table td {
  padding: 12px;
  text-align: left;
  border-bottom: 1px solid #ddd;
}

.data-table th {
  background-color: #34495e;
  color: white;
}

.form-group {
  margin: 15px 0;
}

.form-group label {
  display: block;
  margin-bottom: 5px;
  font-weight: bold;
}

.form-group input,
.form-group select {
  width: 100%;
  padding: 8px;
  border: 1px solid #ddd;
  border-radius: 4px;
}

button {
  background-color: #3498db;
  color: white;
  padding: 10px 20px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}

button:hover {
  background-color: #2980b9;
}

button:disabled {
  background-color: #bdc3c7;
  cursor: not-allowed;
}

.loading {
  text-align: center;
  padding: 20px;
  color: #666;
}

.error {
  background-color: #e74c3c;
  color: white;
  padding: 10px;
  border-radius: 4px;
  margin: 10px 0;
}

.success {
  background-color: #2ecc71;
  color: white;
  padding: 10px;
  border-radius: 4px;
  margin: 10px 0;
}
```

## Best Practices

### 1. Error Handling
- Always wrap API calls in try-catch blocks
- Display user-friendly error messages
- Handle different error types appropriately
- Implement retry logic for network failures

### 2. Loading States
- Show loading spinners during API calls
- Disable form submissions while loading
- Provide skeleton screens for better UX

### 3. Form Validation
- Validate forms before sending to API
- Use client-side validation for better UX
- Handle server validation errors gracefully

### 4. Caching
- Implement client-side caching for frequently accessed data
- Use appropriate cache invalidation strategies
- Consider using IndexedDB or localStorage for persistent caching
- Use in-memory caching for session data

### 5. Security
- Store authentication tokens securely
- Implement automatic token refresh
- Handle session timeouts gracefully
- Validate all user inputs
- Use HTTPS for all API communications
- Implement CSRF protection for state-changing operations

### 6. Performance
- Implement pagination for large datasets
- Use debouncing for search functionality
- Minimize DOM manipulation
- Use efficient CSS selectors
- Implement virtual scrolling for large lists
- Optimize image loading with lazy loading

### 7. Accessibility
- Ensure proper ARIA labels
- Implement keyboard navigation
- Provide alt text for images
- Use semantic HTML elements

### 8. Responsive Design
- Design for mobile-first approach
- Use responsive grid systems
- Test on various screen sizes
- Optimize touch interactions

## Development Tips

### API Testing
- Use the built-in Swagger documentation at `/docs`
- Test endpoints with Postman or similar tools
- Verify authentication and authorization
- Check error handling scenarios

### Debugging
- Monitor network requests in browser dev tools
- Use proper logging for API calls
- Check CORS settings for development
- Verify JWT token expiration

### Environment Configuration
- Use environment variables for API URLs
- Implement different configurations for dev/prod
- Handle API version compatibility
- Configure proper error reporting

This documentation provides a comprehensive guide for frontend developers to integrate with the School Management System backend. For additional details, refer to the API documentation at `/docs` endpoint when the server is running.
