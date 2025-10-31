from datetime import datetime, date
from typing import List, Dict, Any, Optional
from .base_model import BaseModel
from database import execute_query, DatabaseError

class Exam(BaseModel):
    """Model representing an examination"""
    
    TABLE_NAME = 'exams'
    
    def __init__(self, **kwargs):
        self.exam_id = kwargs.get('exam_id')
        self.exam_name = kwargs.get('exam_name')
        self.description = kwargs.get('description')
        self.start_date = kwargs.get('start_date')
        self.end_date = kwargs.get('end_date')
        self.academic_year = kwargs.get('academic_year')
        self.is_published = kwargs.get('is_published', False)
        self.created_at = kwargs.get('created_at')
        self.updated_at = kwargs.get('updated_at')
        
        # Lazy-loaded relationships
        self._schedules = None
        self._results = None
    
    def get_schedules(self) -> List[Dict[str, Any]]:
        """Get all schedules for this exam"""
        if self._schedules is None:
            try:
                from .subject import Subject
                rows = execute_query(
                    """
                    SELECT es.*, s.subject_name, s.subject_code
                    FROM exam_schedules es
                    JOIN subjects s ON es.subject_id = s.subject_id
                    WHERE es.exam_id = %s
                    ORDER BY es.exam_date, es.start_time
                    """,
                    (self.exam_id,),
                    fetch=True
                )
                self._schedules = rows
            except DatabaseError as e:
                raise DatabaseError(f"Error getting exam schedules: {str(e)}")
        return self._schedules
    
    def get_results_summary(self) -> Dict[str, Any]:
        """Get a summary of results for this exam"""
        try:
            # Get basic statistics
            stats = execute_query(
                """
                SELECT 
                    COUNT(DISTINCT er.student_id) as total_students,
                    COUNT(DISTINCT er.exam_schedule_id) as total_subjects,
                    AVG(er.marks_obtained) as average_score,
                    MAX(er.marks_obtained) as highest_score,
                    MIN(er.marks_obtained) as lowest_score
                FROM exam_results er
                JOIN exam_schedules es ON er.exam_schedule_id = es.schedule_id
                WHERE es.exam_id = %s
                """,
                (self.exam_id,),
                fetch=True
            )[0]  # Get first (and only) row
            
            # Get results by subject
            subjects = execute_query(
                """
                SELECT 
                    s.subject_id,
                    s.subject_name,
                    s.subject_code,
                    COUNT(DISTINCT er.student_id) as student_count,
                    AVG(er.marks_obtained) as average_score,
                    MAX(er.marks_obtained) as highest_score,
                    MIN(er.marks_obtained) as lowest_score,
                    es.max_marks
                FROM exam_results er
                JOIN exam_schedules es ON er.exam_schedule_id = es.schedule_id
                JOIN subjects s ON es.subject_id = s.subject_id
                WHERE es.exam_id = %s
                GROUP BY s.subject_id, s.subject_name, s.subject_code, es.max_marks
                ORDER BY s.subject_name
                """,
                (self.exam_id,),
                fetch=True
            )
            
            # Get grade distribution
            grades = execute_query(
                """
                SELECT 
                    er.grade,
                    COUNT(*) as count
                FROM exam_results er
                JOIN exam_schedules es ON er.exam_schedule_id = es.schedule_id
                WHERE es.exam_id = %s
                GROUP BY er.grade
                ORDER BY er.grade
                """,
                (self.exam_id,),
                fetch=True
            )
            
            return {
                'total_students': stats['total_students'] or 0,
                'total_subjects': stats['total_subjects'] or 0,
                'average_score': float(stats['average_score'] or 0),
                'highest_score': float(stats['highest_score'] or 0),
                'lowest_score': float(stats['lowest_score'] or 0),
                'subjects': subjects,
                'grade_distribution': grades
            }
            
        except DatabaseError as e:
            raise DatabaseError(f"Error getting exam summary: {str(e)}")
    
    def publish_results(self) -> bool:
        """Publish the exam results"""
        if self.is_published:
            return True
            
        try:
            execute_query(
                f"UPDATE {self.TABLE_NAME} SET is_published = TRUE WHERE exam_id = %s",
                (self.exam_id,),
                transactional=True
            )
            self.is_published = True
            return True
        except DatabaseError as e:
            raise DatabaseError(f"Error publishing exam results: {str(e)}")
    
    def to_dict(self, include_schedules: bool = False, include_summary: bool = False) -> Dict[str, Any]:
        """Convert the model to a dictionary"""
        result = {
            'exam_id': self.exam_id,
            'exam_name': self.exam_name,
            'description': self.description,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'academic_year': self.academic_year,
            'is_published': self.is_published,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        if include_schedules:
            result['schedules'] = self.get_schedules()
            
        if include_summary:
            result['summary'] = self.get_results_summary()
            
        return result
    
    @classmethod
    def get_upcoming_exams(cls, limit: int = 5) -> List['Exam']:
        """Get upcoming exams"""
        try:
            today = date.today()
            rows = execute_query(
                f"""
                SELECT * FROM {cls.TABLE_NAME}
                WHERE start_date >= %s
                ORDER BY start_date
                LIMIT %s
                """,
                (today, limit),
                fetch=True
            )
            return [cls._row_to_model(row) for row in rows]
        except DatabaseError as e:
            raise DatabaseError(f"Error getting upcoming exams: {str(e)}")
    
    @classmethod
    def get_published_exams(cls, academic_year: str = None) -> List['Exam']:
        """Get all published exams"""
        try:
            query = f"SELECT * FROM {cls.TABLE_NAME} WHERE is_published = TRUE"
            params = []
            
            if academic_year:
                query += " AND academic_year = %s"
                params.append(academic_year)
                
            query += " ORDER BY start_date DESC"
            
            rows = execute_query(query, tuple(params), fetch=True)
            return [cls._row_to_model(row) for row in rows]
        except DatabaseError as e:
            raise DatabaseError(f"Error getting published exams: {str(e)}")


class ExamResult(BaseModel):
    """Model representing an exam result"""
    
    TABLE_NAME = 'exam_results'
    
    def __init__(self, **kwargs):
        self.result_id = kwargs.get('result_id')
        self.exam_schedule_id = kwargs.get('exam_schedule_id')
        self.student_id = kwargs.get('student_id')
        self.marks_obtained = kwargs.get('marks_obtained')
        self.grade = kwargs.get('grade')
        self.remarks = kwargs.get('remarks')
        self.is_published = kwargs.get('is_published', False)
        self.created_at = kwargs.get('created_at')
        self.updated_at = kwargs.get('updated_at')
        
        # Lazy-loaded relationships
        self._exam_schedule = None
        self._student = None
    
    @property
    def exam_schedule(self) -> 'ExamSchedule':
        """Get the exam schedule for this result"""
        if not self._exam_schedule and self.exam_schedule_id:
            self._exam_schedule = ExamSchedule.get_by_id(self.exam_schedule_id)
        return self._exam_schedule
    
    @property
    def student(self) -> 'Student':
        """Get the student for this result"""
        if not self._student and self.student_id:
            from .student import Student
            self._student = Student.get_by_id(self.student_id)
        return self._student
    
    def to_dict(self, include_related: bool = False) -> Dict[str, Any]:
        """Convert the model to a dictionary"""
        result = {
            'result_id': self.result_id,
            'exam_schedule_id': self.exam_schedule_id,
            'student_id': self.student_id,
            'marks_obtained': float(self.marks_tained) if self.marks_obtained is not None else None,
            'grade': self.grade,
            'remarks': self.remarks,
            'is_published': bool(self.is_published),
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        if include_related:
            if self.exam_schedule:
                result['exam_schedule'] = self.exam_schedule.to_dict()
            if self.student:
                result['student'] = self.student.to_dict()
                
        return result
    
    @classmethod
    def get_by_student_and_schedule(cls, student_id: int, exam_schedule_id: int) -> Optional['ExamResult']:
        """Get an exam result by student and schedule"""
        try:
            row = execute_query(
                f"SELECT * FROM {cls.TABLE_NAME} WHERE student_id = %s AND exam_schedule_id = %s",
                (student_id, exam_schedule_id),
                fetch_one=True
            )
            return cls._row_to_model(row) if row else None
        except DatabaseError as e:
            raise DatabaseError(f"Error getting exam result: {str(e)}")
    
    @classmethod
    def get_student_results(cls, student_id: int, academic_year: str = None) -> List[Dict[str, Any]]:
        """Get all exam results for a student"""
        try:
            query = """
                SELECT er.*, es.exam_date, es.max_marks, es.passing_marks,
                       e.exam_name, e.academic_year,
                       s.subject_name, s.subject_code
                FROM exam_results er
                JOIN exam_schedules es ON er.exam_schedule_id = es.schedule_id
                JOIN exams e ON es.exam_id = e.exam_id
                JOIN subjects s ON es.subject_id = s.subject_id
                WHERE er.student_id = %s
            """
            params = [student_id]
            
            if academic_year:
                query += " AND e.academic_year = %s"
                params.append(academic_year)
                
            query += " ORDER BY es.exam_date DESC"
            
            rows = execute_query(query, tuple(params), fetch=True)
            return rows if rows else []
        except DatabaseError as e:
            raise DatabaseError(f"Error getting student results: {str(e)}")
    
    @classmethod
    def _row_to_model(cls, row: Dict[str, Any]) -> 'ExamResult':
        """Convert a database row to an ExamResult instance"""
        if not row:
            return None
            
        return cls(**{
            'result_id': row.get('result_id'),
            'exam_schedule_id': row.get('exam_schedule_id'),
            'student_id': row.get('student_id'),
            'marks_obtained': float(row['marks_obtained']) if row.get('marks_obtained') is not None else None,
            'grade': row.get('grade'),
            'remarks': row.get('remarks'),
            'is_published': bool(row.get('is_published', False)),
            'created_at': row.get('created_at'),
            'updated_at': row.get('updated_at')
        })


class ExamSchedule(BaseModel):
    """Model representing an exam schedule"""
    
    TABLE_NAME = 'exam_schedules'
    
    def __init__(self, **kwargs):
        self.schedule_id = kwargs.get('schedule_id')
        self.exam_id = kwargs.get('exam_id')
        self.subject_id = kwargs.get('subject_id')
        self.exam_date = kwargs.get('exam_date')
        self.start_time = kwargs.get('start_time')
        self.end_time = kwargs.get('end_time')
        self.max_marks = kwargs.get('max_marks', 100)
        self.passing_marks = kwargs.get('passing_marks', 40)
        self.created_at = kwargs.get('created_at')
        self.updated_at = kwargs.get('updated_at')
        
        # Lazy-loaded relationships
        self._exam = None
        self._subject = None
        self._results = None
    
    @property
    def exam(self) -> 'Exam':
        """Get the exam this schedule belongs to"""
        if not self._exam and self.exam_id:
            self._exam = Exam.get_by_id(self.exam_id)
        return self._exam
    
    @property
    def subject(self) -> 'Subject':
        """Get the subject for this schedule"""
        if not self._subject and self.subject_id:
            from .subject import Subject
            self._subject = Subject.get_by_id(self.subject_id)
        return self._subject
    
    def get_results(self) -> List[Dict[str, Any]]:
        """Get all results for this exam schedule"""
        if self._results is None:
            try:
                rows = execute_query(
                    """
                    SELECT er.*, s.first_name, s.last_name, s.admission_number,
                           c.class_name, l.level_name
                    FROM exam_results er
                    JOIN students s ON er.student_id = s.student_id
                    LEFT JOIN classes c ON s.class_id = c.class_id
                    LEFT JOIN levels l ON c.level_id = l.level_id
                    WHERE er.exam_schedule_id = %s
                    ORDER BY s.first_name, s.last_name
                    """,
                    (self.schedule_id,),
                    fetch=True
                )
                self._results = rows
            except DatabaseError as e:
                raise DatabaseError(f"Error getting exam results: {str(e)}")
        return self._results
    
    def get_result_stats(self) -> Dict[str, Any]:
        """Get statistics for this exam schedule"""
        try:
            # Get basic statistics
            stats = execute_query(
                """
                SELECT 
                    COUNT(*) as total_students,
                    AVG(marks_obtained) as average_score,
                    MAX(marks_obtained) as highest_score,
                    MIN(marks_obtained) as lowest_score,
                    SUM(CASE WHEN marks_obtained >= %s THEN 1 ELSE 0 END) as passed,
                    SUM(CASE WHEN marks_obtained < %s THEN 1 ELSE 0 END) as failed
                FROM exam_results
                WHERE exam_schedule_id = %s
                """,
                (self.passing_marks, self.passing_marks, self.schedule_id),
                fetch=True
            )[0]  # Get first (and only) row
            
            # Get grade distribution
            grades = execute_query(
                """
                SELECT 
                    grade,
                    COUNT(*) as count
                FROM exam_results
                WHERE exam_schedule_id = %s
                GROUP BY grade
                ORDER BY grade
                """,
                (self.schedule_id,),
                fetch=True
            )
            
            return {
                'total_students': stats['total_students'] or 0,
                'average_score': float(stats['average_score'] or 0),
                'highest_score': float(stats['highest_score'] or 0),
                'lowest_score': float(stats['lowest_score'] or 0),
                'pass_count': stats['passed'] or 0,
                'fail_count': stats['failed'] or 0,
                'pass_rate': (stats['passed'] or 0) / (stats['total_students'] or 1) * 100,
                'grade_distribution': grades
            }
            
        except DatabaseError as e:
            raise DatabaseError(f"Error getting exam stats: {str(e)}")
    
    def to_dict(self, include_results: bool = False, include_stats: bool = False) -> Dict[str, Any]:
        """Convert the model to a dictionary"""
        result = {
            'schedule_id': self.schedule_id,
            'exam_id': self.exam_id,
            'subject_id': self.subject_id,
            'exam_date': self.exam_date.isoformat() if self.exam_date else None,
            'start_time': str(self.start_time) if self.start_time else None,
            'end_time': str(self.end_time) if self.end_time else None,
            'max_marks': self.max_marks,
            'passing_marks': self.passing_marks,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        if include_results:
            result['results'] = self.get_results()
            
        if include_stats:
            result['stats'] = self.get_result_stats()
            
        if self._subject:
            result['subject'] = self._subject.to_dict()
            
        if self._exam:
            result['exam'] = self._exam.to_dict()
            
        return result
