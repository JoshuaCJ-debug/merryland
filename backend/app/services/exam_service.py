"""Service for handling exam-related business logic."""

from typing import Dict, List, Optional, Any, Tuple
from datetime import date, datetime, time
from ..models.exam import Exam, ExamResult
from ..models.class_model import Class
from ..models.subject import Subject
from ..models.student import Student
from .base_service import BaseService, ServiceError
from database import execute_query, DatabaseError

class ExamService(BaseService[Exam]):
    """Service for handling exam-related operations."""
    
    def __init__(self):
        super().__init__(Exam)
    
    def create_exam(self, data: Dict[str, Any]) -> Exam:
        """Create a new exam with validation."""
        # Validate required fields
        required_fields = ['exam_name', 'exam_type', 'class_id', 'subject_id', 'exam_date', 'total_marks']
        for field in required_fields:
            if field not in data or data[field] is None:
                raise ServiceError(f"{field.replace('_', ' ').title()} is required", status_code=400)
        
        # Validate class and subject existence
        if not Class.get_by_id(data['class_id']):
            raise ServiceError("Class not found", status_code=404)
        if not Subject.get_by_id(data['subject_id']):
            raise ServiceError("Subject not found", status_code=404)
        
        # Validate passing marks
        if 'passing_marks' in data and data['passing_marks'] is not None:
            if data['passing_marks'] > data['total_marks']:
                raise ServiceError(
                    "Passing marks cannot be greater than total marks",
                    status_code=400
                )
        
        try:
            return self.create(data)
        except DatabaseError as e:
            raise ServiceError(f"Error creating exam: {str(e)}", status_code=500)
    
    def update_exam(self, exam_id: int, data: Dict[str, Any]) -> Optional[Exam]:
        """Update an existing exam with validation."""
        # Get existing exam
        exam = self.get_by_id(exam_id)
        if not exam:
            return None
        
        # If updating total_marks, ensure it's not less than existing results
        if 'total_marks' in data and data['total_marks'] is not None:
            max_marks = self._get_max_marks_for_exam(exam_id)
            if max_marks and data['total_marks'] < max_marks:
                raise ServiceError(
                    f"Total marks cannot be less than the highest score ({max_marks})",
                    status_code=400
                )
            
            # If updating passing marks, ensure it's not greater than total marks
            if 'passing_marks' not in data and exam.passing_marks is not None:
                if data['total_marks'] < exam.passing_marks:
                    data['passing_marks'] = data['total_marks']
        
        # If updating passing marks, ensure it's not greater than total marks
        if 'passing_marks' in data and data['passing_marks'] is not None:
            total_marks = data.get('total_marks', exam.total_marks)
            if data['passing_marks'] > total_marks:
                raise ServiceError(
                    "Passing marks cannot be greater than total marks",
                    status_code=400
                )
        
        try:
            return self.update(exam_id, data)
        except DatabaseError as e:
            raise ServiceError(f"Error updating exam: {str(e)}", status_code=500)
    
    def delete_exam(self, exam_id: int) -> bool:
        """Delete an exam and its results."""
        try:
            # Delete associated results first
            execute_query(
                "DELETE FROM exam_results WHERE exam_id = %s",
                (exam_id,),
                commit=True
            )
            
            # Delete the exam
            return self.delete(exam_id)
        except DatabaseError as e:
            raise ServiceError(f"Error deleting exam: {str(e)}", status_code=500)
    
    def record_exam_result(self, exam_id: int, student_id: int, marks_obtained: float, 
                          remarks: str = None) -> ExamResult:
        """Record or update a student's exam result."""
        # Validate exam exists and is not published
        exam = self.get_by_id(exam_id)
        if not exam:
            raise ServiceError("Exam not found", status_code=404)
        
        if exam.is_published:
            raise ServiceError("Cannot update results for a published exam", status_code=400)
        
        # Validate student exists and is in the class
        if not self._is_student_in_class(student_id, exam.class_id):
            raise ServiceError("Student is not in the class for this exam", status_code=400)
        
        # Validate marks obtained
        if marks_obtained < 0 or marks_obtained > exam.total_marks:
            raise ServiceError(
                f"Marks obtained must be between 0 and {exam.total_marks}",
                status_code=400
            )
        
        try:
            # Check if result already exists
            result = ExamResult.query.filter_by(
                exam_id=exam_id,
                student_id=student_id
            ).first()
            
            if result:
                # Update existing result
                result.marks_obtained = marks_obtained
                result.remarks = remarks
                result.updated_at = datetime.utcnow()
            else:
                # Create new result
                result = ExamResult(
                    exam_id=exam_id,
                    student_id=student_id,
                    marks_obtained=marks_obtained,
                    remarks=remarks
                )
            
            # Calculate grade if grading system is defined
            result = self._calculate_grade(result, exam)
            
            # Save to database
            result.save()
            
            return result
            
        except Exception as e:
            raise ServiceError(f"Error recording exam result: {str(e)}", status_code=500)
    
    def bulk_record_exam_results(self, exam_id: int, results_data: List[Dict[str, Any]]) -> Tuple[int, int]:
        """Record or update multiple exam results at once."""
        # Validate exam exists and is not published
        exam = self.get_by_id(exam_id)
        if not exam:
            raise ServiceError("Exam not found", status_code=404)
        
        if exam.is_published:
            raise ServiceError("Cannot update results for a published exam", status_code=400)
        
        success_count = 0
        error_count = 0
        
        for result_data in results_data:
            try:
                student_id = result_data.get('student_id')
                marks_obtained = result_data.get('marks_obtained')
                remarks = result_data.get('remarks')
                
                if student_id is None or marks_obtained is None:
                    error_count += 1
                    continue
                
                # Validate marks obtained
                if marks_obtained < 0 or marks_obtained > exam.total_marks:
                    error_count += 1
                    continue
                
                # Record the result
                self.record_exam_result(exam_id, student_id, marks_obtained, remarks)
                success_count += 1
                
            except Exception:
                error_count += 1
                continue
        
        return success_count, error_count
    
    def publish_exam_results(self, exam_id: int) -> Exam:
        """Publish exam results, making them visible to students."""
        exam = self.get_by_id(exam_id)
        if not exam:
            raise ServiceError("Exam not found", status_code=404)
        
        if exam.is_published:
            return exam  # Already published
        
        try:
            # Update exam status
            exam.is_published = True
            exam.published_at = datetime.utcnow()
            exam.save()
            
            return exam
            
        except Exception as e:
            raise ServiceError(f"Error publishing exam results: {str(e)}", status_code=500)
    
    def get_exam_results(self, exam_id: int) -> List[Dict[str, Any]]:
        """Get all results for an exam."""
        try:
            query = """
                SELECT er.*, s.first_name, s.last_name, s.admission_number,
                       (er.marks_obtained / e.total_marks * 100) as percentage,
                       CASE
                           WHEN e.passing_marks IS NOT NULL AND er.marks_obtained >= e.passing_marks THEN 'Passed'
                           WHEN e.passing_marks IS NOT NULL THEN 'Failed'
                           ELSE NULL
                       END as result_status
                FROM exam_results er
                JOIN students s ON er.student_id = s.student_id
                JOIN exams e ON er.exam_id = e.exam_id
                WHERE er.exam_id = %s
                ORDER BY er.marks_obtained DESC
            """
            
            return execute_query(query, (exam_id,))
            
        except DatabaseError as e:
            raise ServiceError(f"Error retrieving exam results: {str(e)}", status_code=500)
    
    def get_student_exam_results(self, student_id: int, subject_id: int = None, 
                                class_id: int = None) -> List[Dict[str, Any]]:
        """Get all exam results for a student, optionally filtered by subject and class."""
        try:
            query = """
                SELECT e.*, er.marks_obtained, er.grade, er.remarks, er.created_at as result_date,
                       s.subject_name, c.class_name,
                       (er.marks_obtained / e.total_marks * 100) as percentage,
                       CASE
                           WHEN e.passing_marks IS NOT NULL AND er.marks_obtained >= e.passing_marks THEN 'Passed'
                           WHEN e.passing_marks IS NOT NULL THEN 'Failed'
                           ELSE NULL
                       END as result_status
                FROM exams e
                JOIN exam_results er ON e.exam_id = er.exam_id
                JOIN subjects s ON e.subject_id = s.subject_id
                JOIN classes c ON e.class_id = c.class_id
                WHERE er.student_id = %s
            """
            
            params = [student_id]
            
            # Add filters
            if subject_id:
                query += " AND e.subject_id = %s"
                params.append(subject_id)
                
            if class_id:
                query += " AND e.class_id = %s"
                params.append(class_id)
            
            query += " ORDER BY e.exam_date DESC, e.exam_type"
            
            return execute_query(query, tuple(params))
            
        except DatabaseError as e:
            raise ServiceError(f"Error retrieving student exam results: {str(e)}", status_code=500)
    
    def _calculate_grade(self, result: ExamResult, exam: Exam) -> ExamResult:
        """Calculate grade based on marks obtained and exam's grading system."""
        # This is a basic implementation. You might want to implement a more
        # sophisticated grading system based on your requirements.
        percentage = (result.marks_obtained / exam.total_marks) * 100
        
        if percentage >= 90:
            result.grade = 'A+'
        elif percentage >= 80:
            result.grade = 'A'
        elif percentage >= 70:
            result.grade = 'B+'
        elif percentage >= 60:
            result.grade = 'B'
        elif percentage >= 50:
            result.grade = 'C+'
        elif percentage >= 40:
            result.grade = 'C'
        elif percentage >= 30:
            result.grade = 'D'
        else:
            result.grade = 'F'
        
        return result
    
    def _get_max_marks_for_exam(self, exam_id: int) -> Optional[float]:
        """Get the maximum marks obtained in an exam."""
        try:
            query = """
                SELECT MAX(marks_obtained) as max_marks
                FROM exam_results
                WHERE exam_id = %s
            """
            result = execute_query(query, (exam_id,))
            return result[0]['max_marks'] if result and result[0]['max_marks'] is not None else None
        except DatabaseError:
            return None
    
    def _is_student_in_class(self, student_id: int, class_id: int) -> bool:
        """Check if a student is enrolled in a class."""
        try:
            query = """
                SELECT 1 FROM student_classes 
                WHERE student_id = %s AND class_id = %s
                AND (end_date IS NULL OR end_date >= CURRENT_DATE)
            """
            result = execute_query(query, (student_id, class_id))
            return len(result) > 0
        except DatabaseError:
            return False
