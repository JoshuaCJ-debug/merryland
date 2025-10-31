from datetime import datetime, date
from typing import List, Dict, Any, Optional
from .base_model import BaseModel
from database import execute_query, DatabaseError

class Teacher(BaseModel):
    """Model representing a teacher in the school"""
    
    TABLE_NAME = 'teachers'
    
    def __init__(self, **kwargs):
        self.teacher_id = kwargs.get('teacher_id')
        self.first_name = kwargs.get('first_name')
        self.last_name = kwargs.get('last_name')
        self.gender = kwargs.get('gender')
        self.date_of_birth = kwargs.get('date_of_birth')
        self.email = kwargs.get('email')
        self.phone_number = kwargs.get('phone_number')
        self.address = kwargs.get('address')
        self.qualification = kwargs.get('qualification')
        self.date_joined = kwargs.get('date_joined')
        self.is_active = kwargs.get('is_active', True)
        self.created_at = kwargs.get('created_at')
        self.updated_at = kwargs.get('updated_at')
        
        # Lazy-loaded relationships
        self._subjects = None
        self._classes = None
    
    @property
    def full_name(self) -> str:
        """Get the teacher's full name"""
        return f"{self.first_name} {self.last_name}"
    
    def get_subjects(self, academic_year: str = None) -> List[Dict[str, Any]]:
        """Get all subjects taught by this teacher"""
        if self._subjects is None:
            try:
                query = """
                    SELECT s.*, ts.academic_year, l.level_name
                    FROM teacher_subjects ts
                    JOIN subjects s ON ts.subject_id = s.subject_id
                    LEFT JOIN levels l ON ts.level_id = l.level_id
                    WHERE ts.teacher_id = %s
                """
                params = [self.teacher_id]
                
                if academic_year:
                    query += " AND ts.academic_year = %s"
                    params.append(academic_year)
                
                query += " ORDER BY s.subject_name"
                
                rows = execute_query(query, tuple(params), fetch=True)
                self._subjects = rows
            except DatabaseError as e:
                raise DatabaseError(f"Error getting teacher subjects: {str(e)}")
        return self._subjects
    
    def get_classes(self, academic_year: str = None) -> List[Dict[str, Any]]:
        """Get all classes taught by this teacher"""
        if self._classes is None:
            try:
                # Get classes where teacher is class teacher
                query = """
                    SELECT c.*, 'Class Teacher' as role, l.level_name
                    FROM classes c
                    LEFT JOIN levels l ON c.level_id = l.level_id
                    WHERE c.class_teacher_id = %s
                """
                params = [self.teacher_id]
                
                if academic_year:
                    query += " AND c.academic_year = %s"
                    params.append(academic_year)
                
                # Get classes where teacher teaches subjects
                query += """
                    UNION
                    SELECT DISTINCT c.*, 'Subject Teacher' as role, l.level_name
                    FROM classes c
                    JOIN teacher_subjects ts ON c.level_id = ts.level_id
                    LEFT JOIN levels l ON c.level_id = l.level_id
                    WHERE ts.teacher_id = %s
                """
                params.append(self.teacher_id)
                
                if academic_year:
                    query += " AND ts.academic_year = %s"
                    params.append(academic_year)
                
                query += " ORDER BY level_name, class_name"
                
                rows = execute_query(query, tuple(params), fetch=True)
                self._classes = rows
            except DatabaseError as e:
                raise DatabaseError(f"Error getting teacher classes: {str(e)}")
        return self._classes
    
    def get_timetable(self, day_of_week: int = None) -> List[Dict[str, Any]]:
        """Get the teacher's timetable"""
        try:
            query = """
                SELECT tt.*, s.subject_name, c.class_name, l.level_name,
                       CONCAT(c.class_name, ' (', l.level_name, ')') as class_full_name
                FROM timetable tt
                JOIN subjects s ON tt.subject_id = s.subject_id
                JOIN classes c ON tt.class_id = c.class_id
                LEFT JOIN levels l ON c.level_id = l.level_id
                WHERE tt.teacher_id = %s
            """
            params = [self.teacher_id]
            
            if day_of_week is not None:
                query += " AND tt.day_of_week = %s"
                params.append(day_of_week)
            
            query += " ORDER BY tt.day_of_week, tt.start_time"
            
            rows = execute_query(query, tuple(params), fetch=True)
            return rows
        except DatabaseError as e:
            raise DatabaseError(f"Error getting teacher timetable: {str(e)}")
    
    def get_workload_summary(self, academic_year: str = None) -> Dict[str, Any]:
        """Get a summary of the teacher's workload"""
        try:
            # Get number of subjects taught
            subjects = self.get_subjects(academic_year)
            num_subjects = len(subjects) if subjects else 0
            
            # Get number of classes
            classes = self.get_classes(academic_year)
            num_classes = len(classes) if classes else 0
            
            # Get number of students (approximate, based on class sizes)
            total_students = 0
            if classes:
                class_ids = [c['class_id'] for c in classes]
                placeholders = ', '.join(['%s'] * len(class_ids))
                
                rows = execute_query(
                    f"""
                    SELECT COUNT(*) as student_count
                    FROM students
                    WHERE class_id IN ({placeholders}) AND is_active = TRUE
                    """,
                    tuple(class_ids),
                    fetch=True
                )
                total_students = rows[0]['student_count'] if rows else 0
            
            return {
                'num_subjects': num_subjects,
                'num_classes': num_classes,
                'total_students': total_students,
                'subjects': [s['subject_name'] for s in subjects],
                'classes': [f"{c['class_name']} ({c['level_name']})" for c in classes]
            }
            
        except DatabaseError as e:
            raise DatabaseError(f"Error getting workload summary: {str(e)}")
    
    def to_dict(self, include_relationships: bool = False) -> Dict[str, Any]:
        """Convert the model to a dictionary"""
        result = {
            'teacher_id': self.teacher_id,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'full_name': self.full_name,
            'gender': self.gender,
            'date_of_birth': self.date_of_birth.isoformat() if self.date_of_birth else None,
            'email': self.email,
            'phone_number': self.phone_number,
            'address': self.address,
            'qualification': self.qualification,
            'date_joined': self.date_joined.isoformat() if self.date_joined else None,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        if include_relationships:
            result['subjects'] = self.get_subjects()
            result['classes'] = self.get_classes()
            
        return result
    
    @classmethod
    def get_by_email(cls, email: str) -> Optional['Teacher']:
        """Get a teacher by email"""
        try:
            rows = execute_query(
                f"SELECT * FROM {cls.TABLE_NAME} WHERE email = %s",
                (email,),
                fetch=True
            )
            return cls._row_to_model(rows[0]) if rows else None
        except DatabaseError as e:
            raise DatabaseError(f"Error getting teacher by email: {str(e)}")
    
    @classmethod
    def search(cls, query: str, limit: int = 50) -> List['Teacher']:
        """Search for teachers by name or email"""
        try:
            search_term = f"%{query}%"
            rows = execute_query(
                """
                SELECT * FROM teachers 
                WHERE email LIKE %s 
                   OR first_name LIKE %s 
                   OR last_name LIKE %s
                   OR CONCAT(first_name, ' ', last_name) LIKE %s
                ORDER BY first_name, last_name
                LIMIT %s
                """,
                (search_term, search_term, search_term, search_term, limit),
                fetch=True
            )
            return [cls._row_to_model(row) for row in rows]
        except DatabaseError as e:
            raise DatabaseError(f"Error searching teachers: {str(e)}")
    
    @classmethod
    def get_active_teachers(cls) -> List['Teacher']:
        """Get all active teachers"""
        try:
            rows = execute_query(
                f"SELECT * FROM {cls.TABLE_NAME} WHERE is_active = TRUE ORDER BY first_name, last_name",
                fetch=True
            )
            return [cls._row_to_model(row) for row in rows]
        except DatabaseError as e:
            raise DatabaseError(f"Error getting active teachers: {str(e)}")
