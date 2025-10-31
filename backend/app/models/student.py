from datetime import datetime, date
from typing import List, Optional, Dict, Any
from .base_model import BaseModel
from database import execute_query, DatabaseError

class Student(BaseModel):
    """Model representing a student in the school"""
    
    TABLE_NAME = 'students'
    
    def __init__(self, **kwargs):
        self.student_id = kwargs.get('student_id')
        self.admission_number = kwargs.get('admission_number')
        self.first_name = kwargs.get('first_name')
        self.last_name = kwargs.get('last_name')
        self.gender = kwargs.get('gender')
        self.date_of_birth = kwargs.get('date_of_birth')
        self.blood_group = kwargs.get('blood_group')
        self.religion = kwargs.get('religion')
        self.email = kwargs.get('email')
        self.phone_number = kwargs.get('phone_number')
        self.address = kwargs.get('address')
        self.city = kwargs.get('city')
        self.state = kwargs.get('state')
        self.country = kwargs.get('country', 'Uganda')
        self.admission_date = kwargs.get('admission_date')
        self.class_id = kwargs.get('class_id')
        self.father_name = kwargs.get('father_name')
        self.mother_name = kwargs.get('mother_name')
        self.father_phone = kwargs.get('father_phone')
        self.mother_phone = kwargs.get('mother_phone')
        self.parent_email = kwargs.get('parent_email')
        self.is_active = kwargs.get('is_active', True)
        self.created_at = kwargs.get('created_at')
        self.updated_at = kwargs.get('updated_at')
        
        # Lazy-loaded relationships
        self._class = None
        self._attendance = {}
        self._exam_results = {}
    
    @property
    def full_name(self) -> str:
        """Get the student's full name"""
        return f"{self.first_name} {self.last_name}"
    
    @property
    def current_class(self) -> 'Class':
        """Get the student's current class"""
        if not self._class and self.class_id:
            from .class_model import Class
            self._class = Class.get_by_id(self.class_id)
        return self._class
    
    def get_attendance(self, start_date: date = None, end_date: date = None) -> List[Dict[str, Any]]:
        """Get attendance records for the student"""
        cache_key = f"{start_date or 'all'}_{end_date or 'all'}"
        
        if cache_key not in self._attendance:
            try:
                query = """
                    SELECT a.*, c.class_name 
                    FROM attendance a
                    JOIN classes c ON a.class_id = c.class_id
                    WHERE a.student_id = %s
                """
                params = [self.student_id]
                
                if start_date and end_date:
                    query += " AND a.date BETWEEN %s AND %s"
                    params.extend([start_date, end_date])
                elif start_date:
                    query += " AND a.date >= %s"
                    params.append(start_date)
                elif end_date:
                    query += " AND a.date <= %s"
                    params.append(end_date)
                
                query += " ORDER BY a.date DESC"
                
                rows = execute_query(query, tuple(params), fetch=True)
                self._attendance[cache_key] = rows
            except DatabaseError as e:
                raise DatabaseError(f"Error getting attendance: {str(e)}")
        
        return self._attendance[cache_key]
    
    def get_exam_results(self, exam_id: int = None, subject_id: int = None) -> List[Dict[str, Any]]:
        """Get exam results for the student"""
        cache_key = f"{exam_id or 'all'}_{subject_id or 'all'}"
        
        if cache_key not in self._exam_results:
            try:
                query = """
                    SELECT er.*, es.exam_id, es.exam_date, es.max_marks, 
                           s.subject_name, e.exam_name
                    FROM exam_results er
                    JOIN exam_schedules es ON er.exam_schedule_id = es.schedule_id
                    JOIN subjects s ON es.subject_id = s.subject_id
                    JOIN exams e ON es.exam_id = e.exam_id
                    WHERE er.student_id = %s
                """
                params = [self.student_id]
                
                if exam_id:
                    query += " AND es.exam_id = %s"
                    params.append(exam_id)
                    
                if subject_id:
                    query += " AND es.subject_id = %s"
                    params.append(subject_id)
                
                query += " ORDER BY es.exam_date DESC"
                
                rows = execute_query(query, tuple(params), fetch=True)
                self._exam_results[cache_key] = rows
            except DatabaseError as e:
                raise DatabaseError(f"Error getting exam results: {str(e)}")
        
        return self._exam_results[cache_key]
    
    def get_overall_performance(self) -> Dict[str, Any]:
        """Get overall performance metrics for the student"""
        try:
            # Get all exam results
            results = self.get_exam_results()
            
            if not results:
                return {
                    'total_exams': 0,
                    'average_score': 0,
                    'highest_score': 0,
                    'lowest_score': 0,
                    'subjects': {}
                }
            
            # Calculate overall statistics
            total_exams = len(results)
            total_score = sum(float(r['marks_obtained']) for r in results)
            average_score = total_score / total_exams
            highest_score = max(float(r['marks_obtained']) for r in results)
            lowest_score = min(float(r['marks_obtained']) for r in results)
            
            # Calculate by subject
            subjects = {}
            for result in results:
                subj_name = result['subject_name']
                if subj_name not in subjects:
                    subjects[subj_name] = {
                        'count': 0,
                        'total': 0,
                        'highest': 0,
                        'lowest': float('inf'),
                        'results': []
                    }
                
                mark = float(result['marks_obtained'])
                subjects[subj_name]['count'] += 1
                subjects[subj_name]['total'] += mark
                subjects[subj_name]['highest'] = max(subjects[subj_name]['highest'], mark)
                subjects[subj_name]['lowest'] = min(subjects[subj_name]['lowest'], mark)
                subjects[subj_name]['results'].append({
                    'exam_name': result['exam_name'],
                    'date': result['exam_date'].isoformat() if result['exam_date'] else None,
                    'marks': mark,
                    'max_marks': result['max_marks'],
                    'grade': result.get('grade')
                })
            
            # Calculate subject averages
            for subj in subjects.values():
                subj['average'] = subj['total'] / subj['count']
            
            return {
                'total_exams': total_exams,
                'average_score': round(average_score, 2),
                'highest_score': round(highest_score, 2),
                'lowest_score': round(lowest_score, 2),
                'subjects': subjects
            }
            
        except Exception as e:
            raise DatabaseError(f"Error calculating performance: {str(e)}")
    
    def to_dict(self, include_relationships: bool = False) -> Dict[str, Any]:
        """Convert the model to a dictionary"""
        result = {
            'student_id': self.student_id,
            'admission_number': self.admission_number,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'full_name': self.full_name,
            'gender': self.gender,
            'date_of_birth': self.date_of_birth.isoformat() if self.date_of_birth else None,
            'blood_group': self.blood_group,
            'religion': self.religion,
            'email': self.email,
            'phone_number': self.phone_number,
            'address': self.address,
            'city': self.city,
            'state': self.state,
            'country': self.country,
            'admission_date': self.admission_date.isoformat() if self.admission_date else None,
            'class_id': self.class_id,
            'father_name': self.father_name,
            'mother_name': self.mother_name,
            'father_phone': self.father_phone,
            'mother_phone': self.mother_phone,
            'parent_email': self.parent_email,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        if include_relationships and self._class:
            result['current_class'] = self._class.to_dict()
            
        return result
    
    @classmethod
    def get_by_admission_number(cls, admission_number: str) -> Optional['Student']:
        """Get a student by admission number"""
        try:
            rows = execute_query(
                f"SELECT * FROM {cls.TABLE_NAME} WHERE admission_number = %s",
                (admission_number,),
                fetch=True
            )
            return cls._row_to_model(rows[0]) if rows else None
        except DatabaseError as e:
            raise DatabaseError(f"Error getting student by admission number: {str(e)}")
    
    @classmethod
    def search(cls, query: str, limit: int = 50) -> List['Student']:
        """Search for students by name or admission number"""
        try:
            search_term = f"%{query}%"
            rows = execute_query(
                """
                SELECT * FROM students 
                WHERE admission_number LIKE %s 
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
            raise DatabaseError(f"Error searching students: {str(e)}")
