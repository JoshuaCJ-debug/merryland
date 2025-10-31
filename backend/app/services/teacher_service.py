from typing import Dict, List, Optional, Any
from datetime import date, datetime
from ..models.teacher import Teacher
from ..models.class_model import Class
from ..models.subject import Subject
from .base_service import BaseService, ServiceError
from database import execute_query

class TeacherService(BaseService[Teacher]):
    """Service for handling teacher-related business logic"""
    
    def __init__(self):
        super().__init__(Teacher)
    
    def create_teacher(self, data: Dict[str, Any]) -> Teacher:
        """Create a new teacher with validation"""
        # Validate required fields
        required_fields = ['first_name', 'last_name', 'email']
        for field in required_fields:
            if field not in data or not data[field]:
                raise ServiceError(f"{field.replace('_', ' ').title()} is required", status_code=400)
        
        # Check if email already exists
        if self._email_exists(data['email']):
            raise ServiceError("Email already exists", status_code=400)
        
        try:
            # Create teacher
            teacher = Teacher(**data)
            teacher.save()
            return teacher
        except Exception as e:
            raise ServiceError(f"Error creating teacher: {str(e)}")
    
    def update_teacher(self, teacher_id: int, data: Dict[str, Any]) -> Optional[Teacher]:
        """Update an existing teacher with validation"""
        teacher = self.get_by_id(teacher_id)
        if not teacher:
            return None
        
        # If email is being updated, check for duplicates
        if 'email' in data and data['email'] != teacher.email:
            if self._email_exists(data['email']):
                raise ServiceError("Email already exists", status_code=400)
        
        try:
            # Update teacher fields
            for key, value in data.items():
                if hasattr(teacher, key) and key != 'teacher_id':
                    setattr(teacher, key, value)
            
            teacher.save()
            return teacher
        except Exception as e:
            raise ServiceError(f"Error updating teacher: {str(e)}")
    
    def get_teacher_classes(self, teacher_id: int, academic_year: str = None) -> List[Dict[str, Any]]:
        """Get all classes taught by a teacher"""
        try:
            teacher = self.get_by_id(teacher_id)
            if not teacher:
                raise ServiceError("Teacher not found", status_code=404)
                
            return teacher.get_classes(academic_year)
        except ServiceError:
            raise
        except Exception as e:
            raise ServiceError(f"Error getting teacher classes: {str(e)}")
    
    def get_teacher_subjects(self, teacher_id: int, academic_year: str = None) -> List[Dict[str, Any]]:
        """Get all subjects taught by a teacher"""
        try:
            teacher = self.get_by_id(teacher_id)
            if not teacher:
                raise ServiceError("Teacher not found", status_code=404)
                
            return teacher.get_subjects(academic_year)
        except ServiceError:
            raise
        except Exception as e:
            raise ServiceError(f"Error getting teacher subjects: {str(e)}")
    
    def get_teacher_timetable(self, teacher_id: int, day_of_week: int = None) -> List[Dict[str, Any]]:
        """Get teacher's timetable"""
        try:
            teacher = self.get_by_id(teacher_id)
            if not teacher:
                raise ServiceError("Teacher not found", status_code=404)
                
            return teacher.get_timetable(day_of_week)
        except ServiceError:
            raise
        except Exception as e:
            raise ServiceError(f"Error getting teacher timetable: {str(e)}")
    
    def get_workload_summary(self, teacher_id: int, academic_year: str = None) -> Dict[str, Any]:
        """Get workload summary for a teacher"""
        try:
            teacher = self.get_by_id(teacher_id)
            if not teacher:
                raise ServiceError("Teacher not found", status_code=404)
                
            return teacher.get_workload_summary(academic_year)
        except ServiceError:
            raise
        except Exception as e:
            raise ServiceError(f"Error getting workload summary: {str(e)}")
    
    def assign_subject_to_teacher(
        self, 
        teacher_id: int, 
        subject_id: int, 
        level_id: int, 
        academic_year: str
    ) -> bool:
        """Assign a subject to a teacher for a specific level and academic year"""
        try:
            # Check if teacher exists
            teacher = self.get_by_id(teacher_id)
            if not teacher:
                raise ServiceError("Teacher not found", status_code=404)
            
            # Check if subject exists
            subject = Subject.get_by_id(subject_id)
            if not subject:
                raise ServiceError("Subject not found", status_code=404)
            
            # Check if assignment already exists
            existing = execute_query(
                """
                SELECT * FROM teacher_subjects 
                WHERE teacher_id = %s AND subject_id = %s 
                AND level_id = %s AND academic_year = %s
                """,
                (teacher_id, subject_id, level_id, academic_year),
                fetch=True
            )
            
            if existing:
                return True  # Already assigned
            
            # Create new assignment
            execute_query(
                """
                INSERT INTO teacher_subjects 
                (teacher_id, subject_id, level_id, academic_year)
                VALUES (%s, %s, %s, %s)
                """,
                (teacher_id, subject_id, level_id, academic_year),
                transactional=True
            )
            
            return True
            
        except ServiceError:
            raise
        except Exception as e:
            raise ServiceError(f"Error assigning subject to teacher: {str(e)}")
    
    def remove_subject_from_teacher(
        self, 
        teacher_id: int, 
        subject_id: int, 
        level_id: int, 
        academic_year: str
    ) -> bool:
        """Remove a subject assignment from a teacher"""
        try:
            execute_query(
                """
                DELETE FROM teacher_subjects 
                WHERE teacher_id = %s AND subject_id = %s 
                AND level_id = %s AND academic_year = %s
                """,
                (teacher_id, subject_id, level_id, academic_year),
                transactional=True
            )
            return True
            
        except Exception as e:
            raise ServiceError(f"Error removing subject from teacher: {str(e)}")
    
    def search_teachers(
        self, 
        query: str = None, 
        is_active: bool = None,
        subject_id: int = None,
        limit: int = 50
    ) -> List[Teacher]:
        """Search for teachers with optional filters"""
        try:
            conditions = ["1=1"]
            params = []
            
            if query:
                search_term = f"%{query}%"
                conditions.append(
                    "(first_name LIKE %s OR last_name LIKE %s OR email LIKE %s OR "
                    "CONCAT(first_name, ' ', last_name) LIKE %s)"
                )
                params.extend([search_term] * 4)
                
            if is_active is not None:
                conditions.append("is_active = %s")
                params.append(is_active)
                
            if subject_id is not None:
                conditions.append(
                    """
                    teacher_id IN (
                        SELECT DISTINCT teacher_id 
                        FROM teacher_subjects 
                        WHERE subject_id = %s
                    )
                    """
                )
                params.append(subject_id)
            
            query = f"""
                SELECT t.* FROM teachers t
                WHERE {" AND ".join(conditions)}
                ORDER BY t.first_name, t.last_name
                LIMIT %s
            """
            params.append(limit)
            
            rows = execute_query(query, tuple(params), fetch=True)
            return [Teacher._row_to_model(row) for row in rows]
            
        except Exception as e:
            raise ServiceError(f"Error searching teachers: {str(e)}")
    
    def get_teachers_summary(self) -> Dict[str, Any]:
        """Get summary statistics for teachers"""
        try:
            # Get basic statistics
            stats = execute_query(
                """
                SELECT 
                    COUNT(*) as total_teachers,
                    SUM(CASE WHEN gender = 'Male' THEN 1 ELSE 0 END) as male_count,
                    SUM(CASE WHEN gender = 'Female' THEN 1 ELSE 0 END) as female_count,
                    SUM(CASE WHEN is_active = TRUE THEN 1 ELSE 0 END) as active_count
                FROM teachers
                """,
                fetch=True
            )[0]  # Get first (and only) row
            
            # Get subjects per teacher
            subjects_per_teacher = execute_query(
                """
                SELECT 
                    t.teacher_id,
                    t.first_name,
                    t.last_name,
                    COUNT(DISTINCT ts.subject_id) as subject_count
                FROM teachers t
                LEFT JOIN teacher_subjects ts ON t.teacher_id = ts.teacher_id
                GROUP BY t.teacher_id, t.first_name, t.last_name
                ORDER BY subject_count DESC
                LIMIT 10
                """,
                fetch=True
            )
            
            # Get class teacher assignments
            class_assignments = execute_query(
                """
                SELECT 
                    COUNT(DISTINCT class_id) as class_count
                FROM classes
                WHERE class_teacher_id IS NOT NULL
                """,
                fetch=True
            )[0]['class_count']
            
            total = stats['total_teachers'] or 0
            active = stats['active_count'] or 0
            
            return {
                'total_teachers': total,
                'male_count': stats['male_count'] or 0,
                'female_count': stats['female_count'] or 0,
                'active_count': active,
                'inactive_count': total - active,
                'class_teacher_assignments': class_assignments,
                'top_teachers_by_subjects': subjects_per_teacher,
                'active_percentage': round((active / total) * 100, 2) if total > 0 else 0,
                'gender_distribution': {
                    'Male': stats['male_count'] or 0,
                    'Female': stats['female_count'] or 0,
                    'Other': total - ((stats['male_count'] or 0) + (stats['female_count'] or 0))
                }
            }
            
        except Exception as e:
            raise ServiceError(f"Error getting teachers summary: {str(e)}")
    
    def _email_exists(self, email: str, exclude_id: int = None) -> bool:
        """Check if an email already exists"""
        try:
            query = "SELECT teacher_id FROM teachers WHERE email = %s"
            params = [email]
            
            if exclude_id is not None:
                query += " AND teacher_id != %s"
                params.append(exclude_id)
            
            rows = execute_query(query, tuple(params), fetch=True)
            return len(rows) > 0
        except Exception as e:
            raise ServiceError(f"Error checking email existence: {str(e)}")
