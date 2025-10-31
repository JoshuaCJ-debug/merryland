"""Integration tests for Subject API endpoints."""
import pytest
from unittest.mock import patch, MagicMock
from app import create_app
from app.models import db, Subject, Teacher, Class, TeacherSubject

class TestSubjectAPI:
    """Test cases for Subject API endpoints."""
    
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
            # Create test subject
            test_subject = Subject(
                code='MATH101',
                name='Mathematics',
                description='Basic Mathematics',
                credits=3,
                is_active=True
            )
            db.session.add(test_subject)
            
            # Create test teacher
            test_teacher = Teacher(
                employee_number='T001',
                first_name='John',
                last_name='Doe',
                email='john.doe@example.com',
                phone_number='+1234567890',
                is_active=True
            )
            db.session.add(test_teacher)
            
            # Create test class
            test_class = Class(
                name='Class 10A',
                level='10',
                academic_year='2023-2024',
                is_active=True
            )
            db.session.add(test_class)
            
            db.session.commit()
            
            # Create teacher-subject assignment
            teacher_subject = TeacherSubject(
                teacher_id=test_teacher.teacher_id,
                subject_id=test_subject.subject_id
            )
            db.session.add(teacher_subject)
            db.session.commit()
            
            return {
                'subject_id': test_subject.subject_id,
                'teacher_id': test_teacher.teacher_id,
                'class_id': test_class.class_id,
                'teacher_subject_id': teacher_subject.id
            }
    
    def test_create_subject_success(self, client, auth_headers):
        """Test creating a new subject successfully."""
        subject_data = {
            'code': 'PHYS101',
            'name': 'Physics',
            'description': 'Basic Physics',
            'credits': 4,
            'is_active': True
        }
        
        with patch('app.api.v1.subjects.get_jwt_identity', return_value=1), \
             patch('app.api.v1.subjects.verify_token', return_value=True):
            
            response = client.post(
                '/api/v1/subjects',
                json=subject_data,
                headers=auth_headers
            )
            
            assert response.status_code == 201
            assert 'subject_id' in response.json
            assert response.json['code'] == 'PHYS101'
    
    def test_get_subject_details(self, client, auth_headers, test_data):
        """Test retrieving subject details."""
        with patch('app.api.v1.subjects.get_jwt_identity', return_value=1), \
             patch('app.api.v1.subjects.verify_token', return_value=True):
            
            response = client.get(
                f'/api/v1/subjects/{test_data["subject_id"]}',
                headers=auth_headers
            )
            
            assert response.status_code == 200
            assert response.json['subject_id'] == test_data['subject_id']
            assert 'name' in response.json
    
    def test_assign_teacher_to_subject(self, client, auth_headers, test_data):
        """Test assigning a teacher to a subject."""
        # First, create a new teacher
        new_teacher = Teacher(
            employee_number='T002',
            first_name='Jane',
            last_name='Smith',
            email='jane.smith@example.com',
            is_active=True
        )
        db.session.add(new_teacher)
        db.session.commit()
        
        with patch('app.api.v1.subjects.get_jwt_identity', return_value=1), \
             patch('app.api.v1.subjects.verify_token', return_value=True):
            
            response = client.post(
                f'/api/v1/subjects/{test_data["subject_id"]}/teachers/{new_teacher.teacher_id}',
                headers=auth_headers
            )
            
            assert response.status_code == 200
            assert 'message' in response.json
            assert 'assigned' in response.json['message'].lower()
    
    def test_get_subject_teachers(self, client, auth_headers, test_data):
        """Test retrieving teachers for a subject."""
        with patch('app.api.v1.subjects.get_jwt_identity', return_value=1), \
             patch('app.api.v1.subjects.verify_token', return_value=True):
            
            response = client.get(
                f'/api/v1/subjects/{test_data["subject_id"]}/teachers',
                headers=auth_headers
            )
            
            assert response.status_code == 200
            assert isinstance(response.json, list)
            if response.json:  # If there are teachers
                assert 'teacher_id' in response.json[0]
                assert 'first_name' in response.json[0]
    
    def test_remove_teacher_from_subject(self, client, auth_headers, test_data):
        """Test removing a teacher from a subject."""
        with patch('app.api.v1.subjects.get_jwt_identity', return_value=1), \
             patch('app.api.v1.subjects.verify_token', return_value=True):
            
            response = client.delete(
                f'/api/v1/subjects/{test_data["subject_id"]}/teachers/{test_data["teacher_id"]}',
                headers=auth_headers
            )
            
            assert response.status_code == 200
            assert 'message' in response.json
            assert 'removed' in response.json['message'].lower()
    
    def test_get_subject_classes(self, client, auth_headers, test_data):
        """Test retrieving classes for a subject."""
        with patch('app.api.v1.subjects.get_jwt_identity', return_value=1), \
             patch('app.api.v1.subjects.verify_token', return_value=True):
            
            response = client.get(
                f'/api/v1/subjects/{test_data["subject_id"]}/classes',
                headers=auth_headers
            )
            
            assert response.status_code == 200
            assert isinstance(response.json, list)
            # The response should be a list of classes, but in our test data
            # we didn't explicitly assign the subject to any class, so it might be empty
            # We'll just verify the structure of the response
            if response.json:
                assert 'class_id' in response.json[0]
                assert 'name' in response.json[0]
