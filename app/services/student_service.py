from typing import Dict, List, Optional, Any
from datetime import date, datetime
from ..models.student import Student
from .base_service import BaseService, ServiceError

class StudentService(BaseService[Student]):
    """Service for handling student-related business logic"""
    
    def __init__(self):
        super().__init__(Student)
    
    def create_student(self, data: Dict[str, Any]) -> Student:
        """Create a new student with validation"""
        # Validate required fields
        required_fields = ['first_name', 'last_name', 'admission_number', 'class_id']
        for field in required_fields:
            if field not in data or not data[field]:
                raise ServiceError(f"{field.replace('_', ' ').title()} is required", status_code=400)
        
        # Check if admission number already exists
        if self._admission_number_exists(data['admission_number']):
            raise ServiceError("Admission number already exists", status_code=400)
        
        try:
            # Create student
            student = Student(**data)
            student.save()
            return student
        except Exception as e:
            raise ServiceError(f"Error creating student: {str(e)}")
    
    def update_student(self, student_id: int, data: Dict[str, Any]) -> Optional[Student]:
        """Update an existing student with validation"""
        student = self.get_by_id(student_id)
        if not student:
            return None
        
        # If admission number is being updated, check for duplicates
        if 'admission_number' in data and data['admission_number'] != student.admission_number:
            if self._admission_number_exists(data['admission_number']):
                raise ServiceError("Admission number already exists", status_code=400)
        
        try:
            # Update student fields
            for key, value in data.items():
                if hasattr(student, key) and key != 'student_id':
                    setattr(student, key, value)
            
            student.save()
            return student
        except Exception as e:
            raise ServiceError(f"Error updating student: {str(e)}")
    
    def get_students_by_class(self, class_id: int) -> List[Student]:
        """Get all students in a specific class"""
        try:
            return Student.get_by_class(class_id)
        except Exception as e:
            raise ServiceError(f"Error getting students by class: {str(e)}")
    
    def get_student_attendance(
        self, 
        student_id: int, 
        start_date: date = None, 
        end_date: date = None
    ) -> List[Dict[str, Any]]:
        """Get attendance records for a student"""
        try:
            return Student.get_attendance(student_id, start_date, end_date)
        except Exception as e:
            raise ServiceError(f"Error getting student attendance: {str(e)}")
    
    def get_student_results(
        self, 
        student_id: int, 
        exam_id: int = None, 
        subject_id: int = None
    ) -> List[Dict[str, Any]]:
        """Get exam results for a student"""
        try:
            return Student.get_exam_results(student_id, exam_id, subject_id)
        except Exception as e:
            raise ServiceError(f"Error getting student results: {str(e)}")
    
    def get_student_performance(self, student_id: int) -> Dict[str, Any]:
        """Get overall performance metrics for a student"""
        try:
            student = self.get_by_id(student_id)
            if not student:
                raise ServiceError("Student not found", status_code=404)
                
            return student.get_overall_performance()
        except ServiceError:
            raise
        except Exception as e:
            raise ServiceError(f"Error getting student performance: {str(e)}")
    
    def search_students(
        self, 
        query: str, 
        class_id: int = None, 
        is_active: bool = None,
        limit: int = 50
    ) -> List[Student]:
        """Search for students by name or admission number"""
        try:
            search_term = f"%{query}%"
            conditions = ["(", "s.first_name LIKE %s", " OR s.last_name LIKE %s", 
                        " OR s.admission_number LIKE %s", " OR CONCAT(s.first_name, ' ', s.last_name) LIKE %s", ")"]
            params = [search_term, search_term, search_term, search_term]
            
            if class_id is not None:
                conditions.append(" AND s.class_id = %s")
                params.append(class_id)
                
            if is_active is not None:
                conditions.append(" AND s.is_active = %s")
                params.append(is_active)
            
            query = """
                SELECT s.* FROM students s
                WHERE {" AND ".join(conditions)}
                ORDER BY s.first_name, s.last_name
                LIMIT %s
            """
            params.append(limit)
            
            rows = execute_query(query, tuple(params), fetch=True)
            return [Student._row_to_model(row) for row in rows]
            
        except Exception as e:
            raise ServiceError(f"Error searching students: {str(e)}")
    
    def _admission_number_exists(self, admission_number: str) -> bool:
        """Check if an admission number already exists"""
        try:
            rows = execute_query(
                "SELECT student_id FROM students WHERE admission_number = %s",
                (admission_number,),
                fetch=True
            )
            return len(rows) > 0
        except Exception as e:
            raise ServiceError(f"Error checking admission number: {str(e)}")
    
    def get_student_by_admission_number(self, admission_number: str) -> Optional[Student]:
        """Get a student by admission number"""
        try:
            return Student.get_by_admission_number(admission_number)
        except Exception as e:
            raise ServiceError(f"Error getting student by admission number: {str(e)}")
    
    def get_students_summary(self, class_id: int = None) -> Dict[str, Any]:
        """Get summary statistics for students"""
        try:
            # Base query
            query = """
                SELECT 
                    COUNT(*) as total_students,
                    SUM(CASE WHEN gender = 'Male' THEN 1 ELSE 0 END) as male_count,
                    SUM(CASE WHEN gender = 'Female' THEN 1 ELSE 0 END) as female_count,
                    SUM(CASE WHEN is_active = TRUE THEN 1 ELSE 0 END) as active_count
                FROM students
            """
            params = []
            
            if class_id is not None:
                query += " WHERE class_id = %s"
                params.append(class_id)
            
            result = execute_query(query, tuple(params) if params else None, fetch=True)
            
            if not result:
                return {
                    'total_students': 0,
                    'male_count': 0,
                    'female_count': 0,
                    'active_count': 0,
                    'inactive_count': 0,
                    'gender_distribution': {},
                    'active_percentage': 0
                }
            
            stats = result[0]
            total = stats['total_students'] or 0
            active = stats['active_count'] or 0
            
            return {
                'total_students': total,
                'male_count': stats['male_count'] or 0,
                'female_count': stats['female_count'] or 0,
                'active_count': active,
                'inactive_count': total - active,
                'gender_distribution': {
                    'Male': stats['male_count'] or 0,
                    'Female': stats['female_count'] or 0,
                    'Other': total - ((stats['male_count'] or 0) + (stats['female_count'] or 0))
                },
                'active_percentage': round((active / total) * 100, 2) if total > 0 else 0
            }
            
        except Exception as e:
            raise ServiceError(f"Error getting students summary: {str(e)}")
