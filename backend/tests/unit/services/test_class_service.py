"""Unit tests for the ClassService class."""
import unittest
from unittest.mock import patch, MagicMock
from datetime import date
from app.services.class_service import ClassService
from app.models.class_model import Class
from app.models.teacher import Teacher
from app.services.base_service import ServiceError

class TestClassService(unittest.TestCase):
    """Test cases for ClassService."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.service = ClassService()
        self.test_class_data = {
            'class_name': '10A',
            'level_id': 1,
            'academic_year': '2023-2024',
            'class_teacher_id': 1,
            'capacity': 30,
            'description': 'Grade 10 Section A'
        }
        self.test_class = Class(
            class_id=1,
            **self.test_class_data
        )
    
    @patch('app.services.class_service.execute_query')
    def test_create_class_success(self, mock_execute):
        """Test creating a class successfully."""
        mock_execute.return_value = 1  # Return new class_id
        
        result = self.service.create_class(self.test_class_data)
        
        self.assertIsInstance(result, Class)
        self.assertEqual(result.class_id, 1)
        self.assertEqual(result.class_name, '10A')
        
    @patch('app.services.class_service.execute_query')
    def test_create_class_missing_required_field(self, mock_execute):
        """Test creating a class with missing required fields."""
        invalid_data = self.test_class_data.copy()
        del invalid_data['class_name']
        
        with self.assertRaises(ValueError) as context:
            self.service.create_class(invalid_data)
            
        self.assertIn("Missing required field: 'class_name'", str(context.exception))
    
    @patch('app.services.class_service.execute_query')
    def test_update_class_success(self, mock_execute):
        """Test updating a class successfully."""
        mock_execute.return_value = None
        update_data = {'class_name': '10B', 'description': 'Updated description'}
        
        result = self.service.update(1, update_data)
        
        self.assertTrue(result)
        
    @patch('app.services.class_service.execute_query')
    def test_get_class_teacher(self, mock_execute):
        """Test getting class teacher."""
        mock_teacher = {'teacher_id': 1, 'first_name': 'John', 'last_name': 'Doe'}
        mock_execute.return_value = [mock_teacher]
        
        result = self.service.get_class_teacher(1)
        
        self.assertIsNotNone(result)
        self.assertEqual(result['first_name'], 'John')
        self.assertEqual(result['last_name'], 'Doe')
    
    @patch('app.services.class_service.execute_query')
    def test_get_students_in_class(self, mock_execute):
        """Test getting students in a class."""
        mock_students = [
            {'student_id': 1, 'first_name': 'Alice', 'last_name': 'Smith'},
            {'student_id': 2, 'first_name': 'Bob', 'last_name': 'Johnson'}
        ]
        mock_execute.return_value = mock_students
        
        result = self.service.get_students_in_class(1)
        
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]['first_name'], 'Alice')
        self.assertEqual(result[1]['last_name'], 'Johnson')
    
    @patch('app.services.class_service.execute_query')
    def test_get_class_schedule(self, mock_execute):
        """Test getting class schedule."""
        mock_schedule = [
            {'day_of_week': 1, 'start_time': '09:00:00', 'subject_name': 'Math'},
            {'day_of_week': 2, 'start_time': '10:00:00', 'subject_name': 'Science'}
        ]
        mock_execute.return_value = mock_schedule
        
        result = self.service.get_class_schedule(1)
        
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]['subject_name'], 'Math')
        self.assertEqual(result[1]['day_of_week'], 2)

if __name__ == '__main__':
    unittest.main()
