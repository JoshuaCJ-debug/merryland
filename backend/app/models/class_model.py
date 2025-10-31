from datetime import datetime
from typing import List, Optional
from .base_model import BaseModel
from database import execute_query, DatabaseError

class Class(BaseModel):
    """Model representing a class in the school"""
    
    TABLE_NAME = 'classes'
    
    def __init__(self, **kwargs):
        self.class_id = kwargs.get('class_id')
        self.class_name = kwargs.get('class_name')
        self.level_id = kwargs.get('level_id')
        self.academic_year = kwargs.get('academic_year')
        self.class_teacher_id = kwargs.get('class_teacher_id')
        self.capacity = kwargs.get('capacity')
        self.created_at = kwargs.get('created_at')
        self.updated_at = kwargs.get('updated_at')
        
        # Lazy-loaded relationships
        self._level = None
        self._class_teacher = None
        self._students = None
    
    @property
    def level(self) -> 'Level':
        """Get the level this class belongs to"""
        if not self._level and self.level_id:
            from .level import Level
            self._level = Level.get_by_id(self.level_id)
        return self._level
    
    @property
    def class_teacher(self) -> 'Teacher':
        """Get the class teacher"""
        if not self._class_teacher and self.class_teacher_id:
            from .teacher import Teacher
            self._class_teacher = Teacher.get_by_id(self.class_teacher_id)
        return self._class_teacher
    
    def get_students(self) -> List['Student']:
        """Get all students in this class"""
        if self._students is None:
            from .student import Student
            try:
                rows = execute_query(
                    """
                    SELECT * FROM students
                    WHERE class_id = %s AND is_active = TRUE
                    ORDER BY first_name, last_name
                    """,
                    (self.class_id,),
                    fetch=True
                )
                self._students = [Student._row_to_model(row) for row in rows]
            except DatabaseError as e:
                raise DatabaseError(f"Error getting students: {str(e)}")
        return self._students
    
    def get_attendance(self, date: datetime.date) -> List[dict]:
        """Get attendance for this class on a specific date"""
        try:
            rows = execute_query(
                """
                SELECT a.*, s.first_name, s.last_name, s.admission_number
                FROM attendance a
                JOIN students s ON a.student_id = s.student_id
                WHERE a.class_id = %s AND a.date = %s
                ORDER BY s.first_name, s.last_name
                """,
                (self.class_id, date),
                fetch=True
            )
            return rows
        except DatabaseError as e:
            raise DatabaseError(f"Error getting attendance: {str(e)}")
    
    def to_dict(self, include_relationships: bool = False) -> dict:
        """Convert the model to a dictionary"""
        result = {
            'class_id': self.class_id,
            'class_name': self.class_name,
            'level_id': self.level_id,
            'academic_year': self.academic_year,
            'class_teacher_id': self.class_teacher_id,
            'capacity': self.capacity,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        if include_relationships:
            if self._level:
                result['level'] = self._level.to_dict()
            if self._class_teacher:
                result['class_teacher'] = self._class_teacher.to_dict()
        
        return result
    
    @classmethod
    def get_by_teacher(cls, teacher_id: int, academic_year: str = None) -> List['Class']:
        """Get all classes taught by a specific teacher"""
        try:
            query = """
                SELECT DISTINCT c.* FROM classes c
                WHERE c.class_teacher_id = %s
            """
            params = [teacher_id]
            
            if academic_year:
                query += " AND c.academic_year = %s"
                params.append(academic_year)
                
            query += " ORDER BY c.class_name"
            
            rows = execute_query(query, tuple(params), fetch=True)
            return [cls._row_to_model(row) for row in rows]
        except DatabaseError as e:
            raise DatabaseError(f"Error getting classes by teacher: {str(e)}")
