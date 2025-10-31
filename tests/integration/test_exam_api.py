"""Integration tests for Exam API endpoints."""
import pytest
from datetime import datetime, timedelta
from unittest.mock import patch, MagicMock
from app import create_app
from app.models import db, Exam, ExamType, ExamStatus, Student, Class, Subject

class TestExamAPI:
    """Test cases for Exam API endpoints."""
    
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
            
            # Create test subject
            test_subject = Subject(code='MATH101', name='Mathematics', credits=3)
            db.session.add(test_subject)
            
            # Create test student
            test_student = Student(
                admission_number='STD001',
                first_name='John',
                last_name='Doe',
                class_id=1
            )
            db.session.add(test_student)
            
            db.session.commit()
            
            # Create test exam
            test_exam = Exam(
                name='Midterm Exam',
                description='Midterm examination',
                exam_type=ExamType.MIDTERM,
                start_date=datetime.utcnow() + timedelta(days=30),
                end_date=datetime.utcnow() + timedelta(days=31),
                status=ExamStatus.UPCOMING,
                class_id=1,
                subject_id=1
            )
            db.session.add(test_exam)
            db.session.commit()
            
            return {
                'class_id': test_class.class_id,
                'subject_id': test_subject.subject_id,
                'student_id': test_student.student_id,
                'exam_id': test_exam.exam_id
            }
    
    def test_create_exam_success(self, client, auth_headers, test_data):
        """Test creating a new exam successfully."""
        exam_data = {
            'name': 'Final Exam',
            'description': 'End of term examination',
            'exam_type': 'FINAL',
            'start_date': (datetime.utcnow() + timedelta(days=60)).isoformat(),
            'end_date': (datetime.utcnow() + timedelta(days=61)).isoformat(),
            'status': 'UPCOMING',
            'class_id': test_data['class_id'],
            'subject_id': test_data['subject_id']
        }
        
        with patch('app.api.v1.exams.get_jwt_identity', return_value=1), \
             patch('app.api.v1.exams.verify_token', return_value=True):
            
            response = client.post(
                '/api/v1/exams',
                json=exam_data,
                headers=auth_headers
            )
            
            assert response.status_code == 201
            assert 'exam_id' in response.json
            assert response.json['name'] == 'Final Exam'
    
    def test_get_exam_details(self, client, auth_headers, test_data):
        """Test retrieving exam details."""
        with patch('app.api.v1.exams.get_jwt_identity', return_value=1), \
             patch('app.api.v1.exams.verify_token', return_value=True):
            
            response = client.get(
                f'/api/v1/exams/{test_data["exam_id"]}',
                headers=auth_headers
            )
            
            assert response.status_code == 200
            assert response.json['exam_id'] == test_data['exam_id']
            assert 'name' in response.json
    
    def test_record_exam_results(self, client, auth_headers, test_data):
        """Test recording exam results."""
        results_data = {
            'results': [
                {
                    'student_id': test_data['student_id'],
                    'score': 85.5,
                    'grade': 'A',
                    'remarks': 'Excellent performance'
                }
            ]
        }
        
        with patch('app.api.v1.exams.get_jwt_identity', return_value=1), \
             patch('app.api.v1.exams.verify_token', return_value=True):
            
            response = client.post(
                f'/api/v1/exams/{test_data["exam_id"]}/results',
                json=results_data,
                headers=auth_headers
            )
            
            assert response.status_code == 201
            assert len(response.json) == 1
            assert response.json[0]['score'] == 85.5
    
    def test_publish_exam_results(self, client, auth_headers, test_data):
        """Test publishing exam results."""
        with patch('app.api.v1.exams.get_jwt_identity', return_value=1), \
             patch('app.api.v1.exams.verify_token', return_value=True):
            
            # First, record some results
            results_data = {
                'results': [
                    {
                        'student_id': test_data['student_id'],
                        'score': 85.5,
                        'grade': 'A'
                    }
                ]
            }
            client.post(
                f'/api/v1/exams/{test_data["exam_id"]}/results',
                json=results_data,
                headers=auth_headers
            )
            
            # Now publish the results
            response = client.post(
                f'/api/v1/exams/{test_data["exam_id"]}/publish',
                headers=auth_headers
            )
            
            assert response.status_code == 200
            assert response.json['message'] == 'Results published successfully'
            
            # Verify exam status was updated
            exam = Exam.query.get(test_data['exam_id'])
            assert exam.status == ExamStatus.COMPLETED
