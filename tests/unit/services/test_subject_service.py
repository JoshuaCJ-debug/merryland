"""Unit tests for the SubjectService."""
import pytest
from unittest.mock import patch, MagicMock
from app.services.subject_service import SubjectService, ServiceError
from app.models.subject import Subject
from app.models.teacher import Teacher
from app.models.class_model import Class

class TestSubjectService:
    """Test cases for SubjectService."""
    
    @pytest.fixture
    def subject_service(self):
        """Create a new SubjectService instance for each test."""
        return SubjectService()
    
    def test_create_subject_success(self, subject_service):
        """Test creating a new subject successfully."""
        # Arrange
        subject_data = {
            'code': 'MATH101',
            'name': 'Mathematics',
            'description': 'Basic Mathematics',
            'credits': 3,
            'is_active': True
        }
        
        with patch('app.services.subject_service.Subject.create') as mock_create:
            # Mock successful creation
            mock_subject = MagicMock()
            mock_subject.subject_id = 1
            mock_create.return_value = mock_subject
            
            # Act
            result = subject_service.create_subject(subject_data)
            
            # Assert
            assert result.subject_id == 1
            mock_create.assert_called_once()
    
    def test_create_duplicate_subject_code(self, subject_service):
        """Test creating a subject with a duplicate code."""
        # Arrange
        subject_data = {
            'code': 'DUPLICATE',
            'name': 'Duplicate Subject',
            'credits': 3
        }
        
        with patch('app.services.subject_service.Subject.get_or_none') as mock_get:
            # Mock that subject with same code exists
            mock_get.return_value = MagicMock()
            
            # Act & Assert
            with pytest.raises(ServiceError) as exc_info:
                subject_service.create_subject(subject_data)
            
            assert "already exists" in str(exc_info.value).lower()
    
    def test_update_subject_success(self, subject_service):
        """Test updating an existing subject successfully."""
        # Arrange
        subject_id = 1
        update_data = {
            'name': 'Updated Math',
            'description': 'Updated description',
            'credits': 4
        }
        
        with patch('app.services.subject_service.Subject.get') as mock_get, \
             patch('app.services.subject_service.Subject.save') as mock_save:
            
            # Mock existing subject
            mock_subject = MagicMock()
            mock_subject.subject_id = subject_id
            mock_get.return_value = mock_subject
            
            # Act
            result = subject_service.update_subject(subject_id, update_data)
            
            # Assert
            assert result.subject_id == subject_id
            mock_get.assert_called_once_with(subject_id)
            mock_save.assert_called_once()
            # Verify attributes were updated
            assert mock_subject.name == 'Updated Math'
            assert mock_subject.description == 'Updated description'
            assert mock_subject.credits == 4
    
    def test_assign_teacher_success(self, subject_service):
        """Test assigning a teacher to a subject successfully."""
        # Arrange
        subject_id = 1
        teacher_id = 1
        
        with patch('app.services.subject_service.Subject.get') as mock_subject_get, \
             patch('app.services.subject_service.Teacher.get') as mock_teacher_get, \
             patch('app.services.subject_service.TeacherSubject') as mock_teacher_subject, \
             patch('app.services.subject_service.TeacherSubject.get_or_none') as mock_get_or_none, \
             patch('app.services.subject_service.TeacherSubject.save') as mock_save:
            
            # Mock subject and teacher existence
            mock_subject = MagicMock()
            mock_subject.subject_id = subject_id
            mock_subject_get.return_value = mock_subject
            
            mock_teacher = MagicMock()
            mock_teacher.teacher_id = teacher_id
            mock_teacher_get.return_value = mock_teacher
            
            # No existing assignment
            mock_get_or_none.return_value = None
            
            # Mock the new assignment
            mock_assignment = MagicMock()
            mock_teacher_subject.return_value = mock_assignment
            
            # Act
            result = subject_service.assign_teacher(subject_id, teacher_id)
            
            # Assert
            assert result is not None
            mock_subject_get.assert_called_once_with(subject_id)
            mock_teacher_get.assert_called_once_with(teacher_id)
            mock_teacher_subject.assert_called_once()
            mock_save.assert_called_once()
    
    def test_assign_teacher_already_assigned(self, subject_service):
        """Test assigning a teacher who is already assigned to the subject."""
        # Arrange
        subject_id = 1
        teacher_id = 1
        
        with patch('app.services.subject_service.Subject.get') as mock_subject_get, \
             patch('app.services.subject_service.Teacher.get') as mock_teacher_get, \
             patch('app.services.subject_service.TeacherSubject.get_or_none') as mock_get_or_none:
            
            # Mock subject and teacher existence
            mock_subject = MagicMock()
            mock_subject.subject_id = subject_id
            mock_subject_get.return_value = mock_subject
            
            mock_teacher = MagicMock()
            mock_teacher.teacher_id = teacher_id
            mock_teacher_get.return_value = mock_teacher
            
            # Teacher is already assigned
            mock_get_or_none.return_value = MagicMock()
            
            # Act & Assert
            with pytest.raises(ServiceError) as exc_info:
                subject_service.assign_teacher(subject_id, teacher_id)
            
            assert "already assigned" in str(exc_info.value).lower()
    
    def test_get_subject_teachers(self, subject_service):
        """Test retrieving teachers for a subject."""
        # Arrange
        subject_id = 1
        
        with patch('app.services.subject_service.Teacher.select') as mock_select:
            # Mock teachers
            mock_teacher1 = MagicMock()
            mock_teacher1.teacher_id = 1
            mock_teacher1.first_name = 'John'
            mock_teacher1.last_name = 'Doe'
            
            mock_teacher2 = MagicMock()
            mock_teacher2.teacher_id = 2
            mock_teacher2.first_name = 'Jane'
            mock_teacher2.last_name = 'Smith'
            
            # Set up the mock query
            mock_query = MagicMock()
            mock_query.join.return_value.where.return_value = [mock_teacher1, mock_teacher2]
            mock_select.return_value = mock_query
            
            # Act
            result = subject_service.get_subject_teachers(subject_id)
            
            # Assert
            assert len(result) == 2
            assert result[0].first_name == 'John'
            assert result[1].first_name == 'Jane'
    
    def test_get_subject_classes(self, subject_service):
        """Test retrieving classes for a subject."""
        # Arrange
        subject_id = 1
        
        with patch('app.services.subject_service.Class.select') as mock_select:
            # Mock classes
            mock_class1 = MagicMock()
            mock_class1.class_id = 1
            mock_class1.name = 'Class A'
            
            mock_class2 = MagicMock()
            mock_class2.class_id = 2
            mock_class2.name = 'Class B'
            
            # Set up the mock query
            mock_query = MagicMock()
            mock_query.join.return_value.where.return_value = [mock_class1, mock_class2]
            mock_select.return_value = mock_query
            
            # Act
            result = subject_service.get_subject_classes(subject_id)
            
            # Assert
            assert len(result) == 2
            assert result[0].name == 'Class A'
            assert result[1].name == 'Class B'
    
    def test_remove_teacher_assignment(self, subject_service):
        """Test removing a teacher assignment from a subject."""
        # Arrange
        subject_id = 1
        teacher_id = 1
        
        with patch('app.services.subject_service.TeacherSubject.get') as mock_get, \
             patch('app.services.subject_service.TeacherSubject.delete_instance') as mock_delete:
            
            # Mock the assignment
            mock_assignment = MagicMock()
            mock_get.return_value = mock_assignment
            
            # Act
            result = subject_service.remove_teacher_assignment(subject_id, teacher_id)
            
            # Assert
            assert result is True
            mock_get.assert_called_once_with(
                (TeacherSubject.teacher == teacher_id) & 
                (TeacherSubject.subject == subject_id)
            )
            mock_delete.assert_called_once()
    
    def test_remove_nonexistent_teacher_assignment(self, subject_service):
        """Test removing a non-existent teacher assignment."""
        # Arrange
        subject_id = 1
        teacher_id = 1
        
        with patch('app.services.subject_service.TeacherSubject.get') as mock_get:
            # No assignment exists
            mock_get.side_effect = TeacherSubject.DoesNotExist
            
            # Act & Assert
            with pytest.raises(ServiceError) as exc_info:
                subject_service.remove_teacher_assignment(subject_id, teacher_id)
            
            assert "not found" in str(exc_info.value).lower()
