"""Unit tests for the ExamService."""
import pytest
from datetime import datetime, timedelta
from unittest.mock import patch, MagicMock
from app.services.exam_service import ExamService, ServiceError
from app.models.exam import Exam, ExamType, ExamStatus
from app.models.class_model import Class
from app.models.subject import Subject

def test_create_exam_success():
    """Test creating a new exam successfully."""
    # Arrange
    exam_data = {
        'name': 'Midterm Exam',
        'description': 'Midterm examination for all classes',
        'exam_type': ExamType.MIDTERM.name,
        'start_date': (datetime.utcnow() + timedelta(days=30)).isoformat(),
        'end_date': (datetime.utcnow() + timedelta(days=35)).isoformat(),
        'status': ExamStatus.UPCOMING.name,
        'class_id': 1,
        'subject_id': 1
    }
    
    with patch('app.services.exam_service.Class.get') as mock_class_get, \
         patch('app.services.exam_service.Subject.get') as mock_subject_get, \
         patch('app.services.exam_service.Exam.create') as mock_exam_create:
        
        # Mock class and subject existence
        mock_class_get.return_value = MagicMock()
        mock_subject_get.return_value = MagicMock()
        
        # Mock exam creation
        mock_exam = MagicMock()
        mock_exam.exam_id = 1
        mock_exam_create.return_value = mock_exam
        
        # Act
        service = ExamService()
        result = service.create_exam(exam_data)
        
        # Assert
        assert result.exam_id == 1
        mock_class_get.assert_called_once_with(1)
        mock_subject_get.assert_called_once_with(1)
        mock_exam_create.assert_called_once()

def test_create_exam_invalid_dates():
    """Test creating an exam with invalid dates."""
    # Arrange
    exam_data = {
        'name': 'Invalid Exam',
        'exam_type': ExamType.MIDTERM.name,
        'start_date': '2023-01-01T00:00:00',
        'end_date': '2022-12-31T23:59:59',  # End date before start date
        'class_id': 1,
        'subject_id': 1
    }
    
    # Act & Assert
    service = ExamService()
    with pytest.raises(ServiceError) as exc_info:
        service.create_exam(exam_data)
    
    assert "End date must be after start date" in str(exc_info.value)

def test_record_exam_results_success():
    """Test recording exam results successfully."""
    # Arrange
    exam_id = 1
    results_data = [
        {'student_id': 1, 'score': 85.5, 'grade': 'A'},
        {'student_id': 2, 'score': 72.0, 'grade': 'B'}
    ]
    
    with patch('app.services.exam_service.ExamResult') as mock_exam_result, \
         patch('app.services.exam_service.Exam.get') as mock_exam_get:
        
        # Mock exam existence
        mock_exam = MagicMock()
        mock_exam.status = ExamStatus.IN_PROGRESS
        mock_exam_get.return_value = mock_exam
        
        # Mock result creation
        mock_result = MagicMock()
        mock_result.result_id = 1
        mock_exam_result.return_value = mock_result
        
        # Act
        service = ExamService()
        result = service.record_exam_results(exam_id, results_data)
        
        # Assert
        assert len(result) == 2
        assert all('result_id' in r for r in result)
        assert mock_exam_result.call_count == 2

def test_publish_results_already_published():
    """Test publishing results that are already published."""
    # Arrange
    exam_id = 1
    
    with patch('app.services.exam_service.Exam.get') as mock_exam_get:
        # Mock exam with already published status
        mock_exam = MagicMock()
        mock_exam.status = ExamStatus.COMPLETED
        mock_exam_get.return_value = mock_exam
        
        # Act & Assert
        service = ExamService()
        with pytest.raises(ServiceError) as exc_info:
            service.publish_results(exam_id)
        
        assert "Results have already been published" in str(exc_info.value)

# Add more test cases for other methods as needed
