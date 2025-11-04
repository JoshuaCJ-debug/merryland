"""
Result service for handling result-related business logic.
"""
from datetime import datetime
from typing import List, Dict, Any, Optional

from database import DatabaseError, execute_query

from ..models.result import Result
from ..models.student import Student
from ..models.subject import Subject

class ResultService:
    """Service class for result-related operations."""
    
    @staticmethod
    def create_result(
        student_id: int, 
        subject_id: int, 
        term: str, 
        year: int, 
        score: float
    ) -> Result:
        """
        Create a new result entry.
        
        Args:
            student_id: ID of the student
            subject_id: ID of the subject
            term: Term (e.g., 'Term 1', 'Term 2')
            year: Academic year
            score: Score obtained (0-100)
            
        Returns:
            Result: The created result object
            
        Raises:
            ValueError: If validation fails
            DatabaseError: If there's a database error
        """
        # Input validation
        if not student_id or student_id <= 0:
            raise ValueError("Invalid student ID")
        if not subject_id or subject_id <= 0:
            raise ValueError("Invalid subject ID")
        if not term or not isinstance(term, str):
            raise ValueError("Term must be a non-empty string")
        if not year or year < 2000 or year > 2100:
            raise ValueError("Year must be between 2000 and 2100")
        if (
            score is None or 
            not isinstance(score, (int, float)) or 
            score < 0 or 
            score > 100
        ):
            raise ValueError("Score must be a number between 0 and 100")
        
        # Check if student exists
        student = Student.get_by_id(student_id)
        if not student:
            raise ValueError("Student not found")
            
        # Check if subject exists
        subject = Subject.get_by_id(subject_id)
        if not subject:
            raise ValueError("Subject not found")
        
        # Create and save the result
        result = Result(
            student_id=student_id,
            subject_id=subject_id,
            term=term,
            year=year,
            score=score
        )
        
        return result.save()
    
    @staticmethod
    def update_result(result_id: int, **updates) -> Optional[Result]:
        """
        Update an existing result.
        
        Args:
            result_id: ID of the result to update
            **updates: Dictionary of fields to update
            
        Returns:
            Optional[Result]: The updated result, or None if not found
            
        Raises:
            ValueError: If validation fails
            DatabaseError: If there's a database error
        """
        result = Result.get_by_id(result_id)
        if not result:
            return None
            
        # Validate updates
        allowed_fields = {'student_id', 'subject_id', 'term', 'year', 'score'}
        for key in updates:
            if key not in allowed_fields:
                raise ValueError(f"Cannot update field: {key}")
                
        if 'score' in updates:
            score = updates['score']
            if not isinstance(score, (int, float)) or score < 0 or score > 100:
                raise ValueError("Score must be a number between 0 and 100")
                
        if 'year' in updates:
            year = updates['year']
            if not isinstance(year, int) or year < 2000 or year > 2100:
                raise ValueError("Year must be between 2000 and 2100")
                
        if 'term' in updates and not updates['term']:
            raise ValueError("Term cannot be empty")
            
        # Apply updates
        for key, value in updates.items():
            if hasattr(result, key):
                setattr(result, key, value)
                
        return result.save()
    
    @staticmethod
    def delete_result(result_id: int) -> bool:
        """
        Delete a result.
        
        Args:
            result_id: ID of the result to delete
            
        Returns:
            bool: True if deleted, False if not found
            
        Raises:
            DatabaseError: If there's a database error
        """
        result = Result.get_by_id(result_id)
        if not result:
            return False
            
        return result.delete()
    
    @staticmethod
    def get_student_results(student_id: int, year: int = None, 
                           term: str = None) -> List[Dict[str, Any]]:
        """
        Get all results for a student with optional filters.
        
        Args:
            student_id: ID of the student
            year: Optional year filter
            term: Optional term filter
            
        Returns:
            List[Dict[str, Any]]: List of result dictionaries
        """
        results = Result.get_student_results(student_id, year, term)
        return [result.to_dict(include_related=True) for result in results]
    
    @staticmethod
    def get_subject_results(subject_id: int, year: int = None, 
                           term: str = None) -> List[Dict[str, Any]]:
        """
        Get all results for a subject with optional filters.
        
        Args:
            subject_id: ID of the subject
            year: Optional year filter
            term: Optional term filter
            
        Returns:
            List[Dict[str, Any]]: List of result dictionaries with student info
        """
        return Result.get_subject_results(subject_id, year, term)
    
    @staticmethod
    def get_student_report_card(student_id: int, year: int, term: str) -> Dict[str, Any]:
        """
        Generate a report card for a student.
        
        Args:
            student_id: ID of the student
            year: Academic year
            term: Term (e.g., 'Term 1')
            
        Returns:
            Dict[str, Any]: Report card data
            
        Raises:
            ValueError: If student not found
        """
        student = Student.get_by_id(student_id)
        if not student:
            raise ValueError("Student not found")
            
        # Get all results for the student in the given term and year
        results = Result.get_student_results(student_id, year, term)
        
        if not results:
            return {
                'student': student.to_dict(),
                'year': year,
                'term': term,
                'results': [],
                'summary': {
                    'total_subjects': 0,
                    'total_score': 0,
                    'average_score': 0,
                    'highest_score': 0,
                    'lowest_score': 0
                },
                'grade': 'N/A',
                'remarks': 'No results available'
            }
        
        # Calculate statistics
        scores = [r.score for r in results if r.score is not None]
        total_score = sum(scores)
        avg_score = total_score / len(scores) if scores else 0
        
        # Calculate grade (simple example - customize as needed)
        def calculate_grade(average):
            if average >= 80: return 'A'
            elif average >= 70: return 'B'
            elif average >= 60: return 'C'
            elif average >= 50: return 'D'
            else: return 'F'
            
        grade = calculate_grade(avg_score)
        
        # Prepare results with subject names
        results_data = []
        for result in results:
            subject = Subject.get_by_id(result.subject_id)
            results_data.append({
                'subject_id': result.subject_id,
                'subject_name': subject.subject_name if subject else 'Unknown',
                'score': result.score,
                'grade': calculate_grade(result.score) if result.score is not None else 'N/A'
            })
        
        return {
            'student': student.to_dict(),
            'year': year,
            'term': term,
            'results': results_data,
            'summary': {
                'total_subjects': len(scores),
                'total_score': total_score,
                'average_score': round(avg_score, 2),
                'highest_score': max(scores) if scores else 0,
                'lowest_score': min(scores) if scores else 0
            },
            'grade': grade,
            'remarks': 'Good performance' if grade in ['A', 'B'] else 'Needs improvement'
        }
