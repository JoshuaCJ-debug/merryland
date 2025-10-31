"""Integration tests for Teacher-Subject API endpoints."""
import pytest
from datetime import datetime
from unittest.mock import patch, MagicMock
from app import create_app, db
from app.models.teacher import Teacher
from app.models.subject import Subject
from app.models.teacher_subject import TeacherSubject


class TestTeacherSubjectAPI:
    """Test cases for Teacher-Subject API endpoints."""
    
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
    def test_teacher(self, app):
        """Create a test teacher."""
        with app.app_context():
            teacher = Teacher(
                first_name='John',
                last_name='Doe',
                email='john.doe@example.com',
                phone='1234567890',
                date_of_birth='1980-01-01',
                address='123 Teacher St',
                hire_date='2020-01-01',
                is_active=True
            )
            db.session.add(teacher)
            db.session.commit()
            return teacher
    
    @pytest.fixture
    def test_subject(self, app):
        """Create a test subject."""
        with app.app_context():
            subject = Subject(
                name='Mathematics',
                code='MATH101',
                description='Basic Mathematics',
                is_active=True
            )
            db.session.add(subject)
            db.session.commit()
            return subject
    
    @pytest.fixture
    def test_teacher_subject(self, app, test_teacher, test_subject):
        """Create a test teacher-subject relationship."""
        with app.app_context():
            ts = TeacherSubject(
                teacher_id=test_teacher.teacher_id,
                subject_id=test_subject.subject_id,
                is_primary=True
            )
            db.session.add(ts)
            db.session.commit()
            return ts
    
    @pytest.fixture
    def auth_headers(self, client, test_teacher):
        """Generate JWT token for authentication."""
        with patch('app.api.v1.auth.UserService.authenticate') as mock_auth:
            mock_auth.return_value = MagicMock(
                user_id=1,
                username='admin',
                role='admin',
                is_active=True
            )
            response = client.post('/api/v1/auth/login', json={
                'username': 'admin',
                'password': 'password'
            })
            token = response.json['access_token']
            return {'Authorization': f'Bearer {token}'}
    
    def test_create_teacher_subject(self, client, test_teacher, test_subject, auth_headers):
        """Test creating a teacher-subject relationship."""
        data = {
            'teacher_id': test_teacher.teacher_id,
            'subject_id': test_subject.subject_id,
            'is_primary': True
        }
        
        with patch('app.api.v1.teacher_subjects.TeacherSubjectService.assign_teacher_to_subject') as mock_assign:
            mock_assign.return_value = {
                'success': True,
                'message': 'Teacher assigned to subject successfully',
                'data': {
                    'teacher_subject_id': 1,
                    'teacher_id': test_teacher.teacher_id,
                    'subject_id': test_subject.subject_id,
                    'is_primary': True,
                    'created_at': datetime.utcnow().isoformat(),
                    'updated_at': datetime.utcnow().isoformat()
                }
            }
            
            response = client.post(
                '/api/v1/teacher-subjects',
                json=data,
                headers=auth_headers
            )
            
            assert response.status_code == 201
            assert response.json['teacher_id'] == test_teacher.teacher_id
            assert response.json['subject_id'] == test_subject.subject_id
            assert response.json['is_primary'] is True
    
    def test_get_teacher_subject(self, client, test_teacher_subject, auth_headers):
        """Test getting a teacher-subject relationship."""
        with patch('app.api.v1.teacher_subjects.TeacherSubjectService.get_by_id') as mock_get:
            mock_get.return_value = {
                'teacher_subject_id': test_teacher_subject.teacher_subject_id,
                'teacher_id': test_teacher_subject.teacher_id,
                'subject_id': test_teacher_subject.subject_id,
                'is_primary': test_teacher_subject.is_primary,
                'created_at': datetime.utcnow().isoformat(),
                'updated_at': datetime.utcnow().isoformat()
            }
            
            response = client.get(
                f'/api/v1/teacher-subjects/{test_teacher_subject.teacher_subject_id}',
                headers=auth_headers
            )
            
            assert response.status_code == 200
            assert response.json['teacher_subject_id'] == test_teacher_subject.teacher_subject_id
    
    def test_update_teacher_subject(self, client, test_teacher_subject, auth_headers):
        """Test updating a teacher-subject relationship."""
        update_data = {
            'is_primary': False
        }
        
        with patch('app.api.v1.teacher_subjects.TeacherSubjectService.get_by_id') as mock_get, \
             patch('app.api.v1.teacher_subjects.TeacherSubjectService.update_teacher_subject_relationship') as mock_update:
            
            mock_get.return_value = MagicMock(
                teacher_subject_id=test_teacher_subject.teacher_subject_id,
                teacher_id=test_teacher_subject.teacher_id,
                subject_id=test_teacher_subject.subject_id,
                is_primary=False,
                save=MagicMock()
            )
            
            mock_update.return_value = {
                'teacher_subject_id': test_teacher_subject.teacher_subject_id,
                'teacher_id': test_teacher_subject.teacher_id,
                'subject_id': test_teacher_subject.subject_id,
                'is_primary': False,
                'created_at': datetime.utcnow().isoformat(),
                'updated_at': datetime.utcnow().isoformat()
            }
            
            response = client.put(
                f'/api/v1/teacher-subjects/{test_teacher_subject.teacher_subject_id}',
                json=update_data,
                headers=auth_headers
            )
            
            assert response.status_code == 200
            assert response.json['is_primary'] is False
    
    def test_delete_teacher_subject(self, client, test_teacher_subject, auth_headers):
        """Test deleting a teacher-subject relationship."""
        with patch('app.api.v1.teacher_subjects.TeacherSubjectService.get_by_id') as mock_get, \
             patch('app.api.v1.teacher_subjects.TeacherSubjectService.remove_teacher_from_subject') as mock_delete:
            
            mock_get.return_value = MagicMock(
                teacher_subject_id=test_teacher_subject.teacher_subject_id,
                teacher_id=test_teacher_subject.teacher_id,
                subject_id=test_teacher_subject.subject_id,
                delete=MagicMock(return_value=True)
            )
            
            mock_delete.return_value = True
            
            response = client.delete(
                f'/api/v1/teacher-subjects/{test_teacher_subject.teacher_subject_id}',
                headers=auth_headers
            )
            
            assert response.status_code == 204
    
    def test_get_teacher_subjects(self, client, test_teacher, test_teacher_subject, auth_headers):
        """Test getting all subjects for a teacher."""
        with patch('app.api.v1.teacher_subjects.TeacherSubjectService.get_teacher_subjects') as mock_get:
            mock_get.return_value = [
                {
                    'subject_id': test_teacher_subject.subject_id,
                    'name': 'Mathematics',
                    'is_primary': True,
                    'teacher_subject_id': test_teacher_subject.teacher_subject_id
                }
            ]
            
            response = client.get(
                f'/api/v1/teacher-subjects/teacher/{test_teacher.teacher_id}/subjects',
                headers=auth_headers
            )
            
            assert response.status_code == 200
            assert len(response.json) == 1
            assert response.json[0]['subject_id'] == test_teacher_subject.subject_id
    
    def test_get_subject_teachers(self, client, test_subject, test_teacher_subject, auth_headers):
        """Test getting all teachers for a subject."""
        with patch('app.api.v1.teacher_subjects.TeacherSubjectService.get_subject_teachers') as mock_get:
            mock_get.return_value = [
                {
                    'teacher_id': test_teacher_subject.teacher_id,
                    'first_name': 'John',
                    'last_name': 'Doe',
                    'is_primary': True,
                    'teacher_subject_id': test_teacher_subject.teacher_subject_id
                }
            ]
            
            response = client.get(
                f'/api/v1/teacher-subjects/subject/{test_subject.subject_id}/teachers',
                headers=auth_headers
            )
            
            assert response.status_code == 200
            assert len(response.json) == 1
            assert response.json[0]['teacher_id'] == test_teacher_subject.teacher_id
    
    def test_batch_assign_teachers_to_subjects(self, client, test_teacher, test_subject, auth_headers):
        """Test batch assigning teachers to subjects."""
        batch_data = {
            'teacher_ids': [test_teacher.teacher_id],
            'subject_ids': [test_subject.subject_id],
            'is_primary': True
        }
        
        with patch('app.api.v1.teacher_subjects.TeacherSubjectService.batch_assign_teachers_to_subjects') as mock_batch:
            mock_batch.return_value = {
                'success': [{'teacher_id': test_teacher.teacher_id, 'subject_id': test_subject.subject_id}],
                'errors': [],
                'existing': []
            }
            
            response = client.post(
                '/api/v1/teacher-subjects/batch',
                json=batch_data,
                headers=auth_headers
            )
            
            assert response.status_code == 201
            assert response.json['results']['successful'] == 1
            assert response.json['results']['errors'] == 0
            assert response.json['results']['existing'] == 0
