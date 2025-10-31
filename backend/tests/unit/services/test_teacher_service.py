"""Unit tests for the TeacherService class."""

import pytest
from datetime import date
from unittest.mock import patch, MagicMock

from app.models.teacher import Teacher
from app.services.teacher_service import TeacherService, ServiceError
from database import DatabaseError

class TestTeacherService:
    """Test cases for TeacherService."""

    @pytest.fixture(autouse=True)
    def setup(self):
        """Set up test dependencies."""
        self.service = TeacherService()

    def test_create_teacher_success(self, teacher_data):
        """Test creating a teacher successfully."""
        # Act
        teacher = self.service.create_teacher(teacher_data)
        
        # Assert
        assert teacher is not None
        assert teacher.teacher_id is not None
        assert teacher.first_name == teacher_data['first_name']
        assert teacher.last_name == teacher_data['last_name']
        assert teacher.email == teacher_data['email']

    def test_create_teacher_missing_required_field(self, teacher_data):
        """Test creating a teacher with missing required fields."""
        # Arrange
        del teacher_data['first_name']
        
        # Act & Assert
        with pytest.raises(ServiceError) as exc_info:
            self.service.create_teacher(teacher_data)
        
        assert "is required" in str(exc_info.value)
        assert exc_info.value.status_code == 400

    def test_create_teacher_duplicate_email(self, teacher_data, create_teacher):
        """Test creating a teacher with duplicate email."""
        # Arrange
        create_teacher(email="duplicate@test.com")
        teacher_data['email'] = "duplicate@test.com"
        
        # Act & Assert
        with pytest.raises(ServiceError) as exc_info:
            self.service.create_teacher(teacher_data)
        
        assert "Email already exists" in str(exc_info.value)
        assert exc_info.value.status_code == 400

    def test_update_teacher_success(self, teacher_data, create_teacher):
        """Test updating a teacher successfully."""
        # Arrange
        teacher = create_teacher(**teacher_data)
        update_data = {'first_name': 'Jane', 'last_name': 'Smith'}
        
        # Act
        updated_teacher = self.service.update_teacher(teacher.teacher_id, update_data)
        
        # Assert
        assert updated_teacher.first_name == 'Jane'
        assert updated_teacher.last_name == 'Smith'
        assert updated_teacher.email == teacher_data['email']

    def test_delete_teacher_success(self, teacher_data, create_teacher):
        """Test deleting a teacher successfully."""
        # Arrange
        teacher = create_teacher(**teacher_data)
        
        # Act
        self.service.delete_teacher(teacher.teacher_id)
        
        # Assert
        deleted_teacher = self.service.get_by_id(teacher.teacher_id)
        assert deleted_teacher is None

    def test_get_teacher_subjects(self, create_teacher):
        """Test getting subjects taught by a teacher."""
        # Arrange
        teacher = create_teacher()
        
        # Mock the database query
        with patch('app.services.teacher_service.execute_query') as mock_execute:
            mock_execute.return_value = [
                {'subject_id': 1, 'subject_name': 'Mathematics'},
                {'subject_id': 2, 'subject_name': 'Physics'}
            ]
            
            # Act
            subjects = self.service.get_teacher_subjects(teacher.teacher_id)
            
            # Assert
            assert len(subjects) == 2
            assert subjects[0]['subject_name'] == 'Mathematics'
            assert subjects[1]['subject_name'] == 'Physics'

    def test_get_teacher_classes(self, create_teacher):
        """Test getting classes taught by a teacher."""
        # Arrange
        teacher = create_teacher()
        
        # Mock the database query
        with patch('app.services.teacher_service.execute_query') as mock_execute:
            mock_execute.return_value = [
                {'class_id': 1, 'class_name': 'S1'},
                {'class_id': 2, 'class_name': 'S2'}
            ]
            
            # Act
            classes = self.service.get_teacher_classes(teacher.teacher_id)
            
            # Assert
            assert len(classes) == 2
            assert classes[0]['class_name'] == 'S1'
            assert classes[1]['class_name'] == 'S2'

    def test_get_teacher_timetable(self, create_teacher):
        """Test getting teacher's timetable."""
        # Arrange
        teacher = create_teacher()
        
        # Mock the database query
        with patch('app.services.teacher_service.execute_query') as mock_execute:
            mock_execute.return_value = [
                {
                    'day': 'Monday',
                    'start_time': '08:00:00',
                    'end_time': '09:00:00',
                    'subject_name': 'Mathematics',
                    'class_name': 'S1'
                }
            ]
            
            # Act
            timetable = self.service.get_teacher_timetable(teacher.teacher_id)
            
            # Assert
            assert len(timetable) == 1
            assert timetable[0]['day'] == 'Monday'
            assert timetable[0]['subject_name'] == 'Mathematics'
