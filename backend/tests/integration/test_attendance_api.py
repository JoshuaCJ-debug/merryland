"""Integration tests for Attendance API endpoints."""
import pytest
from datetime import date, timedelta
from unittest.mock import patch, MagicMock
from app import create_app
from app.models import db, Attendance, AttendanceStatus, Student, Class

class TestAttendanceAPI:
    """Test cases for Attendance API endpoints."""
    
    @pytest.fixture
    def app(self):
        """Create and configure a new app instance for each test."""
        app = create_app('testing')
        with app.app_context():
            db.create_all()
            yield app
            db.session.remove()
            db.drop_all()
    
    @pytest.fixture
    def client(self, app):
        """A test client for the app."""
        return app.test_client()
    
    @pytest.fixture
    def auth_headers(self):
        """Generate JWT auth headers."""
        return {
            'Authorization': 'Bearer test_token',
            'Content-Type': 'application/json'
        }
    
    @pytest.fixture
    def test_data(self, app):
        """Create test data in the database."""
        with app.app_context():
            # Create test class
            test_class = Class(name='Test Class', level='10', academic_year='2023-2024')
            db.session.add(test_class)
            
            # Create test students
            student1 = Student(
                admission_number='STD001',
                first_name='John',
                last_name='Doe',
                class_id=1
            )
            student2 = Student(
                admission_number='STD002',
                first_name='Jane',
                last_name='Smith',
                class_id=1
            )
            db.session.add_all([student1, student2])
            db.session.commit()
            
            # Create test attendance
            attendance_date = date.today()
            attendance1 = Attendance(
                student_id=student1.student_id,
                class_id=test_class.class_id,
                date=attendance_date,
                status=AttendanceStatus.PRESENT,
                remarks='On time'
            )
            db.session.add(attendance1)
            db.session.commit()
            
            return {
                'class_id': test_class.class_id,
                'student1_id': student1.student_id,
                'student2_id': student2.student_id,
                'attendance_id': attendance1.attendance_id,
                'attendance_date': attendance_date.isoformat()
            }
    
    def test_record_attendance_success(self, client, auth_headers, test_data):
        """Test recording attendance for a student."""
        attendance_data = {
            'student_id': test_data['student1_id'],
            'class_id': test_data['class_id'],
            'date': test_data['attendance_date'],
            'status': 'PRESENT',
            'remarks': 'On time'
        }
        
        with patch('app.api.v1.attendance.get_jwt_identity', return_value=1), \
             patch('app.api.v1.attendance.verify_token', return_value=True):
            
            response = client.post(
                '/api/v1/attendance',
                json=attendance_data,
                headers=auth_headers
            )
            
            assert response.status_code == 201
            assert 'attendance_id' in response.json
            assert response.json['status'] == 'PRESENT'
    
    def test_bulk_record_attendance(self, client, auth_headers, test_data):
        """Test bulk recording attendance for multiple students."""
        bulk_data = {
            'class_id': test_data['class_id'],
            'date': test_data['attendance_date'],
            'attendances': [
                {
                    'student_id': test_data['student1_id'],
                    'status': 'PRESENT',
                    'remarks': 'On time'
                },
                {
                    'student_id': test_data['student2_id'],
                    'status': 'ABSENT',
                    'remarks': 'Sick'
                }
            ]
        }
        
        with patch('app.api.v1.attendance.get_jwt_identity', return_value=1), \
             patch('app.api.v1.attendance.verify_token', return_value=True):
            
            response = client.post(
                '/api/v1/attendance/bulk',
                json=bulk_data,
                headers=auth_headers
            )
            
            assert response.status_code == 201
            assert len(response.json) == 2
            assert response.json[0]['status'] in ['PRESENT', 'ABSENT']
            assert response.json[1]['status'] in ['PRESENT', 'ABSENT']
    
    def test_get_class_attendance(self, client, auth_headers, test_data):
        """Test retrieving attendance for a class."""
        start_date = (date.today() - timedelta(days=7)).isoformat()
        end_date = (date.today() + timedelta(days=7)).isoformat()
        
        with patch('app.api.v1.attendance.get_jwt_identity', return_value=1), \
             patch('app.api.v1.attendance.verify_token', return_value=True):
            
            response = client.get(
                f'/api/v1/attendance/class/{test_data["class_id"]}',
                query_string={
                    'start_date': start_date,
                    'end_date': end_date
                },
                headers=auth_headers
            )
            
            assert response.status_code == 200
            assert isinstance(response.json, list)
            if response.json:  # If there are attendance records
                assert 'student_id' in response.json[0]
                assert 'status' in response.json[0]
    
    def test_get_student_attendance(self, client, auth_headers, test_data):
        """Test retrieving attendance for a specific student."""
        start_date = (date.today() - timedelta(days=30)).isoformat()
        end_date = (date.today() + timedelta(days=1)).isoformat()
        
        with patch('app.api.v1.attendance.get_jwt_identity', return_value=1), \
             patch('app.api.v1.attendance.verify_token', return_value=True):
            
            response = client.get(
                f'/api/v1/attendance/student/{test_data["student1_id"]}',
                query_string={
                    'start_date': start_date,
                    'end_date': end_date
                },
                headers=auth_headers
            )
            
            assert response.status_code == 200
            assert isinstance(response.json, list)
            if response.json:  # If there are attendance records
                assert 'class_name' in response.json[0]
                assert 'date' in response.json[0]
    
    def test_get_attendance_summary(self, client, auth_headers, test_data):
        """Test retrieving attendance summary for a class."""
        start_date = (date.today() - timedelta(days=30)).isoformat()
        end_date = (date.today() + timedelta(days=1)).isoformat()
        
        with patch('app.api.v1.attendance.get_jwt_identity', return_value=1), \
             patch('app.api.v1.attendance.verify_token', return_value=True):
            
            response = client.get(
                f'/api/v1/attendance/summary/{test_data["class_id"]}',
                query_string={
                    'start_date': start_date,
                    'end_date': end_date
                },
                headers=auth_headers
            )
            
            assert response.status_code == 200
            assert 'class_id' in response.json
            assert 'class_name' in response.json
            assert 'summary' in response.json
            assert isinstance(response.json['summary'], list)
