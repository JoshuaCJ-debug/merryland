---
trigger: always_on
---

# Project Architecture and Development Rules

## Authentication & Authorization

1. **Location**: All authentication and authorization logic belongs in `app/auth/__init__.py`
   - JWT token management
   - Role-based access control (RBAC)
   - Password hashing/verification

2. **Role-Based Access Control (RBAC)**:
   - Use the `@role_required(roles=['admin'])` decorator for role checks
   - Predefined roles: 'admin', 'teacher', 'student', 'parent'
   - The `@admin_required` decorator is a shortcut for `@role_required(roles=['admin'])`

## API Structure

1. **Versioning**: All API endpoints are under `/api/v1/`
2. **Endpoints**:
   - Group related endpoints in their own files (e.g., `users.py`, `students.py`)
   - Use Flask-RESTx namespaces for API documentation
   - Keep business logic in service layer (`app/services/`)

## Data Validation

1. **Schemas**:
   - Located in `app/schemas/`
   - Inherit from `BaseSchema` in `app/schemas/base.py`
   - Use Marshmallow for validation
   - Add custom validators in the schema classes

2. **Validation Rules**:
   - Phone numbers: `^\+?[1-9]\d{9,14}$`
   - Email: Standard email format
   - Passwords: Minimum 8 characters, at least one letter and one number

## Error Handling

1. **Authentication Errors**: Return 401 Unauthorized
2. **Authorization Errors**: Return 403 Forbidden
3. **Validation Errors**: Return 400 Bad Request with error details
4. **Not Found**: Return 404 Not Found
5. **Server Errors**: Return 500 Internal Server Error

## Development Principles

### Code Understanding

1. **Understand Before Modifying**:
   - Always review existing implementation before making changes
   - Check for similar functionality that might be reused
   - Look for established patterns in the codebase
   - Use `grep` and `find` to locate related code

2. **Avoid Duplication**:
   - DRY (Don't Repeat Yourself) principle
   - Extract common functionality into shared utilities or base classes
   - Check for existing helper functions before writing new ones

### SOLID Principles

1. **Single Responsibility Principle (SRP)**:
   - Each class/module should have only one reason to change
   - Keep classes focused on a single responsibility
   - Split large classes into smaller, focused ones

2. **Open/Closed Principle (OCP)**:
   - Code should be open for extension but closed for modification
   - Use inheritance and composition to extend functionality
   - Avoid modifying existing, working code when adding new features

3. **Liskov Substitution Principle (LSP)**:
   - Subtypes must be substitutable for their base types
   - Derived classes should maintain the same behavior as their base classes
   - Follow the contract defined by parent classes/interfaces

4. **Interface Segregation Principle (ISP)**:
   - Clients shouldn't be forced to depend on interfaces they don't use
   - Keep interfaces small and focused
   - Split large interfaces into smaller, more specific ones

5. **Dependency Inversion Principle (DIP)**:
   - Depend on abstractions, not concrete implementations
   - Use dependency injection for better testability
   - Program to interfaces, not implementations

## Code Style

1. **Imports**: Group imports in this order:
   ```python
   # Standard library
   from datetime import datetime
   
   # Third-party
   from flask import request
   from marshmallow import fields
   
   # Local application
   from app.models.user import User
   from .base import BaseSchema
   ```

2. **Documentation**:
   - All functions and classes must have docstrings
   - Use Google-style docstrings for consistency
   - Document all parameters, return values, and exceptions

## Dependencies

### Marshmallow (v4.0.1+)
- Use `load_default` instead of `missing` for default values during deserialization
- Use `dump_default` instead of `default` for default values during serialization
- Field validation uses `validate=` parameter with validator functions
- All schemas should inherit from `BaseSchema`
- Use `required=True` for required fields
- Document all fields using `metadata={"description": "..."}`

## Database

1. **Database Access**:
   - Use the custom database module in `database.py`
   - All database access should go through `execute_query` or `execute_many`
   - Use the `get_connection` context manager for transactions

2. **Models**:
   - Located in `app/models/`
   - Must inherit from `BaseModel`
   - Define `TABLE_NAME` class variable
   - Implement `_row_to_model` for custom model instantiation
   - Use `@classmethod` for model-level operations

3. **Queries**:
   - Use parameterized queries to prevent SQL injection
   - Keep SQL queries in model classes when possible
   - Document complex queries with comments
   - Use transactions for operations that modify multiple tables

4. **Error Handling**:
   - Catch `DatabaseError` for database operations
   - Rollback transactions on error
   - Log database errors with relevant context

## Testing

1. **Unit Tests**: Test individual components in isolation
2. **Integration Tests**: Test API endpoints and database interactions
3. **Fixtures**: Store test data in `tests/fixtures/`

## Environment Configuration

1. **Environment Variables**:
   - Store in `.env` file (not version controlled)
   - Create `.env.example` with placeholder values
   - Load using `python-dotenv`

## Security

1. **Secrets**:
   - Never commit secrets to version control
   - Use environment variables for sensitive data
   - Store JWT secret key securely

2. **Input Validation**:
   - Validate all user input
   - Use Marshmallow schemas for request validation
   - Sanitize output to prevent XSS

## Performance

1. **Database Queries**:
   - Use eager loading for related data
   - Add appropriate indexes
   - Limit the number of queries per request

2. **Caching**:
   - Cache frequently accessed data
   - Use Redis for caching (if configured)

## Deployment

1. **Requirements**:
   - Pin all dependencies in `requirements.txt`
   - Specify Python version in `runtime.txt`

2. **Configuration**:
   - Use environment variables for configuration
   - Separate configurations for development, testing, and production
