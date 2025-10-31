"""Unit tests for TeacherSubjectService class."""
import unittest
from unittest.mock import patch, MagicMock
from datetime import datetime

from app.services.teacher_subject_service import TeacherSubjectService
from app.models.teacher_subject import TeacherSubject
from app.services.base_service import ServiceError


class TestTeacherSubjectService(unittest.TestCase):
    """Test cases for TeacherSubjectService."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.teacher_id = 1
        self.subject_id = 1
        self.teacher_subject_data = {
            'teacher_subject_id': 1,
            'teacher_id': self.teacher_id,
            'subject_id': self.subject_id,
            'is_primary': True,
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
    
    @patch('app.services.teacher_subject_service.TeacherSubject')
    def test_assign_teacher_to_subject_success(self, mock_teacher_subject):
        """Test assigning a teacher to a subject successfully."""
        # Mock the TeacherSubject model
        mock_teacher_subject.get_by_teacher_and_subject.return_value = None
        mock_instance = MagicMock()
        mock_instance.teacher_subject_id = 1
        mock_instance.to_dict.return_value = self.teacher_subject_data
        mock_teacher_subject.return_value = mock_instance
        
        # Call the service method
        result = TeacherSubjectService.assign_teacher_to_subject(
            teacher_id=self.teacher_id,
            subject_id=self.subject_id,
            is_primary=True
        )
        
        # Assertions
        self.assertTrue(result['success'])
        self.assertEqual(result['data']['teacher_subject_id'], 1)
        mock_teacher_subject.get_by_teacher_and_subject.assert_called_once_with(
            self.teacher_id, self.subject_id
        )
        mock_instance.save.assert_called_once()
    
    @patch('app.services.teacher_subject_service.TeacherSubject')
    def test_assign_teacher_to_subject_duplicate(self, mock_teacher_subject):
        """Test assigning a teacher to a subject they're already assigned to."""
        # Mock an existing relationship
        mock_instance = MagicMock()
        mock_instance.to_dict.return_value = self.teacher_subject_data
        mock_teacher_subject.get_by_teacher_and_subject.return_value = mock_instance
        
        # Call the service method
        result = TeacherSubjectService.assign_teacher_to_subject(
            teacher_id=self.teacher_id,
            subject_id=self.subject_id
        )
        
        # Assertions
        self.assertFalse(result['success'])
        self.assertIn('already assigned', result['message'])
    
    @patch('app.services.teacher_subject_service.TeacherSubject')
    def test_remove_teacher_from_subject_success(self, mock_teacher_subject):
        """Test removing a teacher from a subject successfully."""
        # Mock an existing relationship
        mock_instance = MagicMock()
        mock_instance.delete.return_value = True
        mock_teacher_subject.get_by_teacher_and_subject.return_value = mock_instance
        
        # Call the service method
        result = TeacherSubjectService.remove_teacher_from_subject(
            teacher_id=self.teacher_id,
            subject_id=self.subject_id
        )
        
        # Assertions
        self.assertTrue(result)
        mock_instance.delete.assert_called_once()
    
    @patch('app.services.teacher_subject_service.TeacherSubject')
    def test_remove_teacher_from_subject_not_found(self, mock_teacher_subject):
        """Test removing a non-existent teacher-subject relationship."""
        # Mock no existing relationship
        mock_teacher_subject.get_by_teacher_and_subject.return_value = None
        
        # Call the service method
        result = TeacherSubjectService.remove_teacher_from_subject(
            teacher_id=999,
            subject_id=999
        )
        
        # Assertions
        self.assertFalse(result)
    
    @patch('app.services.teacher_subject_service.TeacherSubject')
    def test_update_teacher_subject_relationship(self, mock_teacher_subject):
        """Test updating a teacher-subject relationship."""
        # Mock an existing relationship
        mock_instance = MagicMock()
        mock_instance.to_dict.return_value = self.teacher_subject_data
        mock_teacher_subject.get_by_teacher_and_subject.return_value = mock_instance
        
        # Call the service method
        result = TeacherSubjectService.update_teacher_subject_relationship(
            teacher_id=self.teacher_id,
            subject_id=self.subject_id,
            is_primary=False
        )
        
        # Assertions
        self.assertIsNotNone(result)
        self.assertEqual(result['teacher_id'], self.teacher_id)
        self.assertEqual(result['subject_id'], self.subject_id)
        self.assertFalse(mock_instance.is_primary)
        mock_instance.save.assert_called_once()
    
    @patch('app.services.teacher_subject_service.TeacherSubject')
    def test_get_teacher_subjects(self, mock_teacher_subject):
        """Test getting all subjects for a teacher."""
        # Mock the get_subjects_by_teacher method
        expected_subjects = [
            {'subject_id': 1, 'name': 'Math', 'is_primary': True},
            {'subject_id': 2, 'name': 'Science', 'is_primary': False}
        ]
        mock_teacher_subject.get_subjects_by_teacher.return_value = expected_subjects
        
        # Call the service method
        result = TeacherSubjectService.get_teacher_subjects(self.teacher_id)
        
        # Assertions
        self.assertEqual(result, expected_subjects)
        mock_teacher_subject.get_subjects_by_teacher.assert_called_once_with(self.teacher_id)
    
    @patch('app.services.teacher_subject_service.TeacherSubject')
    def test_get_subject_teachers(self, mock_teacher_subject):
        """Test getting all teachers for a subject."""
        # Mock the get_teachers_by_subject method
        expected_teachers = [
            {'teacher_id': 1, 'first_name': 'John', 'last_name': 'Doe', 'is_primary': True},
            {'teacher_id': 2, 'first_name': 'Jane', 'last_name': 'Smith', 'is_primary': False}
        ]
        mock_teacher_subject.get_teachers_by_subject.return_value = expected_teachers
        
        # Call the service method
        result = TeacherSubjectService.get_subject_teachers(self.subject_id)
        
        # Assertions
        self.assertEqual(result, expected_teachers)
        mock_teacher_subject.get_teachers_by_subject.assert_called_once_with(self.subject_id)
    
    @patch('app.services.teacher_subject_service.TeacherSubject')
    def test_batch_assign_teachers_to_subjects(self, mock_teacher_subject):
        """Test batch assigning teachers to subjects."""
        # Mock the TeacherSubject model
        mock_teacher_subject.get_by_teacher_and_subject.return_value = None
        mock_instance = MagicMock()
        mock_instance.teacher_subject_id = 1
        mock_teacher_subject.return_value = mock_instance
        
        # Test data
        teacher_ids = [1, 2]
        subject_ids = [1, 2]
        
        # Call the service method
        result = TeacherSubjectService.batch_assign_teachers_to_subjects(
            teacher_ids=teacher_ids,
            subject_ids=subject_ids,
            is_primary=True
        )
        
        # Assertions
        self.assertEqual(len(result['success']), 4)  # 2 teachers * 2 subjects
        self.assertEqual(len(result['errors']), 0)
        self.assertEqual(len(result['existing']), 0)
        self.assertEqual(mock_instance.save.call_count, 4)


if __name__ == '__main__':
    unittest.main()
