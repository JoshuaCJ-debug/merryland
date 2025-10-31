"""Service for handling teacher-subject relationships."""
from typing import List, Dict, Any, Optional
from ..models.teacher_subject import TeacherSubject
from .base_service import BaseService, ServiceError
from database import execute_query, DatabaseError

class TeacherSubjectService(BaseService[TeacherSubject]):
    """Service for handling teacher-subject relationship operations."""
    
    def __init__(self):
        super().__init__(TeacherSubject)
    
    @classmethod
    def assign_teacher_to_subject(
        cls, 
        teacher_id: int, 
        subject_id: int, 
        is_primary: bool = False
    ) -> Dict[str, Any]:
        """
        Assign a teacher to a subject.
        
        Args:
            teacher_id: ID of the teacher
            subject_id: ID of the subject
            is_primary: Whether this is the teacher's primary subject
            
        Returns:
            Dict containing the created relationship
            
        Raises:
            ServiceError: If the assignment fails
        """
        try:
            # Check if the relationship already exists
            existing = TeacherSubject.get_by_teacher_and_subject(teacher_id, subject_id)
            if existing:
                return {
                    'success': False,
                    'message': 'This teacher is already assigned to this subject',
                    'data': existing.to_dict()
                }
            
            # Create new relationship
            teacher_subject = TeacherSubject(
                teacher_id=teacher_id,
                subject_id=subject_id,
                is_primary=is_primary
            )
            teacher_subject.save()
            
            return {
                'success': True,
                'message': 'Teacher assigned to subject successfully',
                'data': teacher_subject.to_dict()
            }
            
        except (ValueError, DatabaseError) as e:
            raise ServiceError(str(e))
    
    @classmethod
    def remove_teacher_from_subject(cls, teacher_id: int, subject_id: int) -> bool:
        """
        Remove a teacher from a subject.
        
        Args:
            teacher_id: ID of the teacher
            subject_id: ID of the subject
            
        Returns:
            bool: True if successful, False otherwise
            
        Raises:
            ServiceError: If the operation fails
        """
        try:
            teacher_subject = TeacherSubject.get_by_teacher_and_subject(teacher_id, subject_id)
            if not teacher_subject:
                return False
                
            return teacher_subject.delete()
            
        except DatabaseError as e:
            raise ServiceError(f"Failed to remove teacher from subject: {str(e)}")
    
    @classmethod
    def update_teacher_subject_relationship(
        cls, 
        teacher_id: int, 
        subject_id: int, 
        is_primary: bool
    ) -> Optional[Dict[str, Any]]:
        """
        Update a teacher-subject relationship.
        
        Args:
            teacher_id: ID of the teacher
            subject_id: ID of the subject
            is_primary: New value for is_primary
            
        Returns:
            Updated relationship data or None if not found
            
        Raises:
            ServiceError: If the update fails
        """
        try:
            teacher_subject = TeacherSubject.get_by_teacher_and_subject(teacher_id, subject_id)
            if not teacher_subject:
                return None
                
            teacher_subject.is_primary = is_primary
            teacher_subject.save()
            
            return teacher_subject.to_dict()
            
        except (ValueError, DatabaseError) as e:
            raise ServiceError(f"Failed to update teacher-subject relationship: {str(e)}")
    
    @classmethod
    def get_teacher_subjects(cls, teacher_id: int) -> List[Dict[str, Any]]:
        """
        Get all subjects assigned to a teacher.
        
        Args:
            teacher_id: ID of the teacher
            
        Returns:
            List of subject assignments with details
            
        Raises:
            ServiceError: If the operation fails
        """
        try:
            return TeacherSubject.get_subjects_by_teacher(teacher_id)
        except DatabaseError as e:
            raise ServiceError(f"Failed to get teacher's subjects: {str(e)}")
    
    @classmethod
    def get_subject_teachers(cls, subject_id: int) -> List[Dict[str, Any]]:
        """
        Get all teachers assigned to a subject.
        
        Args:
            subject_id: ID of the subject
            
        Returns:
            List of teacher assignments with details
            
        Raises:
            ServiceError: If the operation fails
        """
        try:
            return TeacherSubject.get_teachers_by_subject(subject_id)
        except DatabaseError as e:
            raise ServiceError(f"Failed to get subject's teachers: {str(e)}")
    
    @classmethod
    def batch_assign_teachers_to_subjects(
        cls,
        teacher_ids: List[int],
        subject_ids: List[int],
        is_primary: bool = False
    ) -> Dict[str, Any]:
        """
        Batch assign multiple teachers to multiple subjects.
        
        Args:
            teacher_ids: List of teacher IDs
            subject_ids: List of subject IDs
            is_primary: Whether these are primary assignments
            
        Returns:
            Dictionary with results of the operation
            
        Raises:
            ServiceError: If the operation fails
        """
        results = {
            'success': [],
            'errors': [],
            'existing': []
        }
        
        try:
            for teacher_id in teacher_ids:
                for subject_id in subject_ids:
                    try:
                        # Check if the relationship already exists
                        existing = TeacherSubject.get_by_teacher_and_subject(teacher_id, subject_id)
                        if existing:
                            results['existing'].append({
                                'teacher_id': teacher_id,
                                'subject_id': subject_id,
                                'message': 'Relationship already exists'
                            })
                            continue
                        
                        # Create new relationship
                        teacher_subject = TeacherSubject(
                            teacher_id=teacher_id,
                            subject_id=subject_id,
                            is_primary=is_primary
                        )
                        teacher_subject.save()
                        
                        results['success'].append({
                            'teacher_id': teacher_id,
                            'subject_id': subject_id,
                            'teacher_subject_id': teacher_subject.teacher_subject_id
                        })
                        
                    except (ValueError, DatabaseError) as e:
                        results['errors'].append({
                            'teacher_id': teacher_id,
                            'subject_id': subject_id,
                            'error': str(e)
                        })
            
            return results
            
        except Exception as e:
            raise ServiceError(f"Batch assignment failed: {str(e)}")
