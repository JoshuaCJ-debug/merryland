"""Unit tests for the AttendanceService."""
import pytest
from datetime import date, timedelta
from unittest.mock import patch, MagicMock
from app.services.attendance_service import AttendanceService, ServiceError
from app.models.attendance import Attendance, AttendanceStatus
from app.models.student import Student
from app.models.class_model import Class

class TestAttendanceService:
    """Test cases for AttendanceService."""
    
    @pytest.fixture
    def attendance_service(self):
        """Create a new AttendanceService instance for each test."""
        return AttendanceService()
    
    def test_record_attendance_success(self, attendance_service):
        """Test recording attendance successfully."""
        # Arrange
        attendance_data = {
            'student_id': 1,
            'class_id': 1,
            'date': date.today().isoformat(),
            'status': AttendanceStatus.PRESENT.name,
            'remarks': 'On time'
        }
        
        with patch('app.services.attendance_service.Student.get') as mock_student_get, \
             patch('app.services.attendance_service.Class.get') as mock_class_get, \
             patch('app.services.attendance_service.Attendance.create') as mock_attendance_create:
            
            # Mock student and class existence
            mock_student = MagicMock()
            mock_student.student_id = 1
            mock_student_get.return_value = mock_student
            
            mock_class = MagicMock()
            mock_class.class_id = 1
            mock_class_get.return_value = mock_class
            
            # Mock attendance creation
            mock_attendance = MagicMock()
            mock_attendance.attendance_id = 1
            mock_attendance_create.return_value = mock_attendance
            
            # Act
            result = attendance_service.record_attendance(attendance_data)
            
            # Assert
            assert result.attendance_id == 1
            mock_student_get.assert_called_once_with(1)
            mock_class_get.assert_called_once_with(1)
            mock_attendance_create.assert_called_once()
    
    def test_bulk_record_attendance_success(self, attendance_service):
        """Test bulk recording attendance successfully."""
        # Arrange
        bulk_data = {
            'class_id': 1,
            'date': date.today().isoformat(),
            'attendances': [
                {'student_id': 1, 'status': 'PRESENT', 'remarks': 'On time'},
                {'student_id': 2, 'status': 'ABSENT', 'remarks': 'Sick'}
            ]
        }
        
        with patch('app.services.attendance_service.Class.get') as mock_class_get, \
             patch('app.services.attendance_service.Student.get') as mock_student_get, \
             patch('app.services.attendance_service.Attendance.create') as mock_attendance_create:
            
            # Mock class existence
            mock_class = MagicMock()
            mock_class.class_id = 1
            mock_class_get.return_value = mock_class
            
            # Mock student existence
            def mock_get_student(student_id):
                mock = MagicMock()
                mock.student_id = student_id
                return mock
                
            mock_student_get.side_effect = mock_get_student
            
            # Mock attendance creation
            def mock_create_attendance(**kwargs):
                mock = MagicMock()
                mock.attendance_id = kwargs.get('student_id')
                return mock
                
            mock_attendance_create.side_effect = mock_create_attendance
            
            # Act
            result = attendance_service.bulk_record_attendance(bulk_data)
            
            # Assert
            assert len(result) == 2
            assert result[0]['attendance_id'] == 1
            assert result[1]['attendance_id'] == 2
            mock_class_get.assert_called_once_with(1)
            assert mock_student_get.call_count == 2
            assert mock_attendance_create.call_count == 2
    
    def test_get_class_attendance(self, attendance_service):
        """Test retrieving attendance for a class."""
        # Arrange
        class_id = 1
        start_date = date(2023, 1, 1)
        end_date = date(2023, 1, 31)
        
        with patch('app.services.attendance_service.Attendance.select') as mock_select:
            # Mock attendance records
            mock_attendance = MagicMock()
            mock_attendance.student_id = 1
            mock_attendance.status = AttendanceStatus.PRESENT.name
            mock_attendance.date = date(2023, 1, 15)
            
            mock_query = MagicMock()
            mock_query.where.return_value = [mock_attendance]
            mock_select.return_value = mock_query
            
            # Act
            result = attendance_service.get_class_attendance(class_id, start_date, end_date)
            
            # Assert
            assert len(result) == 1
            assert result[0]['student_id'] == 1
            assert result[0]['status'] == 'PRESENT'
            mock_select.assert_called_once()
    
    def test_get_student_attendance(self, attendance_service):
        """Test retrieving attendance for a student."""
        # Arrange
        student_id = 1
        start_date = date(2023, 1, 1)
        end_date = date(2023, 1, 31)
        
        with patch('app.services.attendance_service.Attendance.select') as mock_select, \
             patch('app.services.attendance_service.Class.get') as mock_class_get:
            
            # Mock attendance record
            mock_attendance = MagicMock()
            mock_attendance.attendance_id = 1
            mock_attendance.date = date(2023, 1, 15)
            mock_attendance.status = AttendanceStatus.PRESENT.name
            mock_attendance.remarks = 'On time'
            mock_attendance.class_id = 1
            
            # Mock class
            mock_class = MagicMock()
            mock_class.name = 'Mathematics 101'
            mock_class_get.return_value = mock_class
            
            mock_query = MagicMock()
            mock_query.where.return_value = [mock_attendance]
            mock_select.return_value = mock_query
            
            # Act
            result = attendance_service.get_student_attendance(student_id, start_date, end_date)
            
            # Assert
            assert len(result) == 1
            assert result[0]['attendance_id'] == 1
            assert result[0]['class_name'] == 'Mathematics 101'
            mock_select.assert_called_once()
    
    def test_get_attendance_summary(self, attendance_service):
        """Test generating attendance summary."""
        # Arrange
        class_id = 1
        start_date = date(2023, 1, 1)
        end_date = date(2023, 1, 31)
        
        with patch('app.services.attendance_service.Class.get') as mock_class_get, \
             patch('app.services.attendance_service.Student.select') as mock_student_select, \
             patch('app.services.attendance_service.Attendance.select') as mock_attendance_select:
            
            # Mock class
            mock_class = MagicMock()
            mock_class.name = 'Mathematics 101'
            mock_class_get.return_value = mock_class
            
            # Mock students
            mock_student1 = MagicMock()
            mock_student1.student_id = 1
            mock_student1.first_name = 'John'
            mock_student1.last_name = 'Doe'
            
            mock_student2 = MagicMock()
            mock_student2.student_id = 2
            mock_student2.first_name = 'Jane'
            mock_student2.last_name = 'Smith'
            
            mock_student_select.return_value.where.return_value = [mock_student1, mock_student2]
            
            # Mock attendance records
            def mock_attendance_query():
                mock_attendance1 = MagicMock()
                mock_attendance1.student_id = 1
                mock_attendance1.status = AttendanceStatus.PRESENT.name
                
                mock_attendance2 = MagicMock()
                mock_attendance2.student_id = 1
                mock_attendance2.status = AttendanceStatus.ABSENT.name
                
                mock_attendance3 = MagicMock()
                mock_attendance3.student_id = 2
                mock_attendance3.status = AttendanceStatus.PRESENT.name
                
                return [mock_attendance1, mock_attendance2, mock_attendance3]
            
            mock_attendance_select.return_value.where.return_value = mock_attendance_query()
            
            # Act
            result = attendance_service.get_attendance_summary(class_id, start_date, end_date)
            
            # Assert
            assert result['class_id'] == 1
            assert result['class_name'] == 'Mathematics 101'
            assert len(result['summary']) == 2
            
            # Check student 1 summary (1 present, 1 absent)
            student1 = next(s for s in result['summary'] if s['student_id'] == 1)
            assert student1['present_days'] == 1
            assert student1['absent_days'] == 1
            assert student1['attendance_rate'] == 50.0
            
            # Check student 2 summary (1 present, 0 absent)
            student2 = next(s for s in result['summary'] if s['student_id'] == 2)
            assert student2['present_days'] == 1
            assert student2['absent_days'] == 0
            assert student2['attendance_rate'] == 100.0
