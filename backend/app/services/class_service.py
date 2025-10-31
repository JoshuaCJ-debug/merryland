"""Service for handling class-related business logic."""

from typing import Dict, List, Optional, Any
from datetime import date
from ..models.class_model import Class
from ..models.teacher import Teacher
from .base_service import BaseService, ServiceError
from database import execute_query, DatabaseError

class ClassService(BaseService[Class]):
    """Service for handling class-related operations."""
    
    def __init__(self):
        super().__init__(Class)
    
    def create_class(self, data: Dict[str, Any]) -> Class:
        """Create a new class with validation."""
        # Validate required fields
        required_fields = ['class_name', 'level_id', 'academic_year']
        for field in required_fields:
            if field not in data or not data[field]:
                raise ServiceError(f"{field.replace('_', ' ').title()} is required", status_code=400)
        
        # Validate class name format (e.g., 'S1A' or 'P5B')
        if not self._validate_class_name(data['class_name']):
            raise ServiceError(
                "Class name must start with a letter (P for Primary, S for Secondary) "
                "followed by a number and an optional letter (e.g., P1, S2A)"
            )
        
        # Check if class already exists for the same academic year
        if self._class_exists(data['class_name'], data['academic_year']):
            raise ServiceError(
                f"Class {data['class_name']} already exists for academic year {data['academic_year']}",
                status_code=400
            )
        
        # Validate class teacher if provided
        if 'class_teacher_id' in data and data['class_teacher_id']:
            teacher = Teacher.get_by_id(data['class_teacher_id'])
            if not teacher:
                raise ServiceError("Teacher not found", status_code=404)
            
            # Check if teacher is already assigned to another class in the same academic year
            existing_class = self._get_class_by_teacher(data['class_teacher_id'], data['academic_year'])
            if existing_class and existing_class.class_id != data.get('class_id'):
                raise ServiceError(
                    f"Teacher is already assigned to class {existing_class.class_name} "
                    f"for academic year {data['academic_year']}",
                    status_code=400
                )
        
        try:
            return self.create(data)
        except DatabaseError as e:
            raise ServiceError(f"Error creating class: {str(e)}", status_code=500)
    
    def update_class(self, class_id: int, data: Dict[str, Any]) -> Optional[Class]:
        """Update an existing class with validation."""
        # Get existing class
        class_ = self.get_by_id(class_id)
        if not class_:
            return None
        
        # If class name is being updated, validate the new name
        if 'class_name' in data and data['class_name'] != class_.class_name:
            if not self._validate_class_name(data['class_name']):
                raise ServiceError(
                    "Class name must start with a letter (P for Primary, S for Secondary) "
                    "followed by a number and an optional letter (e.g., P1, S2A)"
                )
            
            # Check if new class name already exists for the same academic year
            academic_year = data.get('academic_year', class_.academic_year)
            if self._class_exists(data['class_name'], academic_year, exclude_id=class_id):
                raise ServiceError(
                    f"Class {data['class_name']} already exists for academic year {academic_year}",
                    status_code=400
                )
        
        # Validate class teacher if being updated
        if 'class_teacher_id' in data and data['class_teacher_id'] != class_.class_teacher_id:
            teacher = Teacher.get_by_id(data['class_teacher_id'])
            if not teacher:
                raise ServiceError("Teacher not found", status_code=404)
            
            # Check if teacher is already assigned to another class in the same academic year
            academic_year = data.get('academic_year', class_.academic_year)
            existing_class = self._get_class_by_teacher(data['class_teacher_id'], academic_year)
            if existing_class and existing_class.class_id != class_id:
                raise ServiceError(
                    f"Teacher is already assigned to class {existing_class.class_name} "
                    f"for academic year {academic_year}",
                    status_code=400
                )
        
        try:
            return self.update(class_id, data)
        except DatabaseError as e:
            raise ServiceError(f"Error updating class: {str(e)}", status_code=500)
    
    def get_class_students(self, class_id: int) -> List[Dict[str, Any]]:
        """Get all students in a class."""
        try:
            query = """
                SELECT s.student_id, s.admission_number, s.first_name, s.last_name, 
                       s.gender, s.email, s.phone_number, s.is_active
                FROM students s
                WHERE s.class_id = %s
                ORDER BY s.first_name, s.last_name
            """
            return execute_query(query, (class_id,))
        except DatabaseError as e:
            raise ServiceError(f"Error getting class students: {str(e)}", status_code=500)
    
    def get_class_teachers(self, class_id: int, academic_year: str = None) -> List[Dict[str, Any]]:
        """Get all teachers who teach a class."""
        try:
            query = """
                SELECT DISTINCT t.teacher_id, t.first_name, t.last_name, t.email,
                       t.phone_number, t.qualification, ts.subject_name
                FROM teacher_subjects ts
                JOIN teachers t ON ts.teacher_id = t.teacher_id
                WHERE ts.class_id = %s
            """
            params = [class_id]
            
            if academic_year:
                query += " AND ts.academic_year = %s"
                params.append(academic_year)
            
            query += " ORDER BY t.first_name, t.last_name"
            return execute_query(query, tuple(params))
        except DatabaseError as e:
            raise ServiceError(f"Error getting class teachers: {str(e)}", status_code=500)
    
    def get_class_schedule(self, class_id: int, week_start: str = None) -> List[Dict[str, Any]]:
        """Get class schedule/timetable."""
        try:
            query = """
                SELECT t.day_of_week, t.start_time, t.end_time, 
                       s.subject_name, t.teacher_id, 
                       CONCAT(te.first_name, ' ', te.last_name) as teacher_name
                FROM timetable t
                JOIN subjects s ON t.subject_id = s.subject_id
                JOIN teachers te ON t.teacher_id = te.teacher_id
                WHERE t.class_id = %s
            """
            params = [class_id]
            
            if week_start:
                query += " AND t.week_start = %s"
                params.append(week_start)
            
            query += " ORDER BY t.day_of_week, t.start_time"
            return execute_query(query, tuple(params))
        except DatabaseError as e:
            raise ServiceError(f"Error getting class schedule: {str(e)}", status_code=500)
    
    def _validate_class_name(self, class_name: str) -> bool:
        """Validate class name format (e.g., 'S1A' or 'P5B')."""
        return bool(re.match(r'^[PS][1-7][A-Z]?$', class_name, re.IGNORECASE))
    
    def _class_exists(self, class_name: str, academic_year: str, exclude_id: int = None) -> bool:
        """Check if a class with the same name exists for the given academic year."""
        query = "SELECT 1 FROM classes WHERE class_name = %s AND academic_year = %s"
        params = [class_name, academic_year]
        
        if exclude_id:
            query += " AND class_id != %s"
            params.append(exclude_id)
        
        try:
            result = execute_query(query, tuple(params))
            return len(result) > 0
        except DatabaseError:
            return False
    
    def _get_class_by_teacher(self, teacher_id: int, academic_year: str) -> Optional[Class]:
        """Get class where the teacher is assigned as class teacher for the given academic year."""
        try:
            query = """
                SELECT c.*
                FROM classes c
                WHERE c.class_teacher_id = %s AND c.academic_year = %s
                LIMIT 1
            """
            result = execute_query(query, (teacher_id, academic_year))
            if result:
                return Class(**result[0])
            return None
        except DatabaseError:
            return None
