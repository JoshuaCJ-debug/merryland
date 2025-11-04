"""
Models package for the application.

This module exports all model classes for easier imports.
"""
from .base_model import BaseModel
from .user import User
from .student import Student
from .teacher import Teacher
from .class_model import Class
from .level import Level
from .subject import Subject
from .teacher_subject import TeacherSubject
from .attendance import Attendance
from .result import Result

# Clean up namespace
__all__ = [
    'BaseModel',
    'User',
    'Student',
    'Teacher',
    'Class',
    'Level',
    'Subject',
    'TeacherSubject',
    'Attendance',
    'Result',
]
