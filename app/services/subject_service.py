"""Service for handling subject-related business logic."""

from typing import Dict, List, Optional, Any
from ..models.subject import Subject
from ..models.teacher import Teacher
from ..models.class_model import Class
from .base_service import BaseService, ServiceError
from database import execute_query, DatabaseError

class SubjectService(BaseService[Subject]):
    """Service for handling subject-related operations."""
    
    def __init__(self):
        super().__init__(Subject)
    
    def create_subject(self, data: Dict[str, Any]) -> Subject:
        """Create a new subject with validation."""
        # Validate required fields
        required_fields = ['subject_code', 'subject_name']
        for field in required_fields:
            if field not in data or not data[field]:
                raise ServiceError(f"{field.replace('_', ' ').title()} is required", status_code=400)
        
        # Check if subject code already exists
        if self._subject_code_exists(data['subject_code']):
            raise ServiceError(
                f"Subject with code '{data['subject_code']}' already exists",
                status_code=400
            )
        
        try:
            return self.create(data)
        except DatabaseError as e:
            raise ServiceError(f"Error creating subject: {str(e)}", status_code=500)
    
    def update_subject(self, subject_id: int, data: Dict[str, Any]) -> Optional[Subject]:
        """Update an existing subject with validation."""
        # Get existing subject
        subject = self.get_by_id(subject_id)
        if not subject:
            return None
        
        # If subject code is being updated, check for duplicates
        if 'subject_code' in data and data['subject_code'] != subject.subject_code:
            if self._subject_code_exists(data['subject_code'], exclude_id=subject_id):
                raise ServiceError(
                    f"Subject with code '{data['subject_code']}' already exists",
                    status_code=400
                )
        
        try:
            return self.update(subject_id, data)
        except DatabaseError as e:
            raise ServiceError(f"Error updating subject: {str(e)}", status_code=500)
    
    def get_subject_teachers(self, subject_id: int, academic_year: str = None) -> List[Dict[str, Any]]:
        """Get all teachers who teach a subject."""
        try:
            query = """
                SELECT DISTINCT t.teacher_id, t.first_name, t.last_name, t.email,
                       t.phone_number, t.qualification, ts.class_id,
                       c.class_name, ts.academic_year
                FROM teacher_subjects ts
                JOIN teachers t ON ts.teacher_id = t.teacher_id
                LEFT JOIN classes c ON ts.class_id = c.class_id
                WHERE ts.subject_id = %s
            """
            params = [subject_id]
            
            if academic_year:
                query += " AND ts.academic_year = %s"
                params.append(academic_year)
            
            query += " ORDER BY t.first_name, t.last_name"
            return execute_query(query, tuple(params))
        except DatabaseError as e:
            raise ServiceError(f"Error getting subject teachers: {str(e)}", status_code=500)
    
    def get_subject_classes(self, subject_id: int, academic_year: str = None) -> List[Dict[str, Any]]:
        """Get all classes where a subject is taught."""
        try:
            query = """
                SELECT DISTINCT c.class_id, c.class_name, c.level_id,
                       l.level_name, ts.academic_year,
                       COUNT(DISTINCT ts.teacher_id) as teacher_count
                FROM teacher_subjects ts
                JOIN classes c ON ts.class_id = c.class_id
                JOIN levels l ON c.level_id = l.level_id
                WHERE ts.subject_id = %s
            """
            params = [subject_id]
            
            if academic_year:
                query += " AND ts.academic_year = %s"
                params.append(academic_year)
            
            query += " GROUP BY c.class_id, l.level_name, ts.academic_year"
            query += " ORDER BY c.class_name"
            
            return execute_query(query, tuple(params))
        except DatabaseError as e:
            raise ServiceError(f"Error getting subject classes: {str(e)}", status_code=500)
    
    def assign_teacher(self, subject_id: int, teacher_id: int, class_id: int, 
                      academic_year: str) -> bool:
        """Assign a teacher to teach a subject for a specific class and academic year."""
        try:
            # Check if subject exists
            subject = self.get_by_id(subject_id)
            if not subject:
                raise ServiceError("Subject not found", status_code=404)
            
            # Check if teacher exists
            teacher = Teacher.get_by_id(teacher_id)
            if not teacher:
                raise ServiceError("Teacher not found", status_code=404)
            
            # Check if class exists
            class_ = Class.get_by_id(class_id)
            if not class_:
                raise ServiceError("Class not found", status_code=404)
            
            # Check if assignment already exists
            query = """
                SELECT 1 FROM teacher_subjects
                WHERE teacher_id = %s AND subject_id = %s 
                AND class_id = %s AND academic_year = %s
            """
            existing = execute_query(
                query, 
                (teacher_id, subject_id, class_id, academic_year)
            )
            
            if existing:
                raise ServiceError(
                    "This teacher is already assigned to teach this subject "
                    f"for class {class_.class_name} in {academic_year}",
                    status_code=400
                )
            
            # Create assignment
            query = """
                INSERT INTO teacher_subjects 
                (teacher_id, subject_id, class_id, academic_year)
                VALUES (%s, %s, %s, %s)
            """
            execute_query(
                query,
                (teacher_id, subject_id, class_id, academic_year),
                commit=True
            )
            
            return True
            
        except DatabaseError as e:
            raise ServiceError(
                f"Error assigning teacher to subject: {str(e)}", 
                status_code=500
            )
    
    def _subject_code_exists(self, subject_code: str, exclude_id: int = None) -> bool:
        """Check if a subject with the given code already exists."""
        query = "SELECT 1 FROM subjects WHERE subject_code = %s"
        params = [subject_code.upper()]
        
        if exclude_id is not None:
            query += " AND subject_id != %s"
            params.append(exclude_id)
        
        try:
            result = execute_query(query, tuple(params))
            return len(result) > 0
        except DatabaseError:
            return False
