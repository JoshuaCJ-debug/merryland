# Role-Based Access Control (RBAC) System

This module provides a flexible and hierarchical role-based access control system for the application.

## Core Concepts

### Role Hierarchy

The system implements a hierarchical role model where roles can inherit permissions from other roles:

- `admin`: Has full access to all features
- `headteacher`: Inherits from `teacher` and `student` roles
- `teacher`: Inherits from `student` role
- `student`: Base role with minimal permissions

### Key Components

1. **RoleHierarchy**: Manages the role hierarchy and provides role inheritance logic
2. **AuthorizationPolicy**: Implements the core authorization logic
3. **Decorators**: Easy-to-use decorators for protecting routes

## Usage

### Basic Decorators

```python
from app.authorization.decorators import (
    admin_required,
    headteacher_required,
    teacher_required,
    student_required
)

@admin_required
def admin_only():
    return "Admin only"

@headteacher_required
def headteacher_or_above():
    return "Headteacher or admin only"
```

### Advanced Usage

```python
from app.authorization.decorators import role_required, role_required_any, role_required_all

# Require any of the listed roles
@role_required_any('teacher', 'headteacher')
def teacher_or_headteacher():
    return "Teacher or headteacher"

# Require all listed roles
@role_required_all('teacher', 'department_head')
def teacher_and_department_head():
    return "Teacher who is also a department head"

# Custom role requirements
@role_required(['admin', 'supervisor'], require_all=False)
def admin_or_supervisor():
    return "Admin or supervisor"
```

## Testing

Run the authorization tests with:

```bash
python -m pytest tests/test_authorization.py -v
```

## Best Practices

1. **Use the most specific role decorator** that meets your needs
2. **Prefer role hierarchies** over listing multiple roles
3. **Test thoroughly** when combining multiple role requirements
4. **Log authorization failures** to monitor for potential security issues
5. **Keep the role hierarchy simple** to maintain understandability

## Extending the System

To add new roles or modify the hierarchy, update the `ROLE_HIERARCHY` in `decorators.py` and the corresponding tests in `test_authorization.py`.
