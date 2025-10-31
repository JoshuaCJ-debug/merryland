"""Integration tests for Teacher API endpoints."""

import json
import pytest
from datetime import date

class TestTeacherAPI:
    """Test cases for Teacher API endpoints."""

    def test_create_teacher(self, client, auth_headers, teacher_data):
        """Test creating a new teacher via API."""
        # Act
        response = client.post(
            '/api/v1/teachers/',
            data=json.dumps(teacher_data),
            content_type='application/json',
            headers=auth_headers
        )
        
        # Assert
        assert response.status_code == 201
        data = json.loads(response.data)
        assert 'teacher_id' in data
        assert data['first_name'] == teacher_data['first_name']
        assert data['last_name'] == teacher_data['last_name']
        assert data['email'] == teacher_data['email']

    def test_get_teacher(self, client, auth_headers, create_teacher, teacher_data):
        """Test retrieving a teacher by ID."""
        # Arrange
        teacher = create_teacher(**teacher_data)
        
        # Act
        response = client.get(
            f'/api/v1/teachers/{teacher.teacher_id}',
            headers=auth_headers
        )
        
        # Assert
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['teacher_id'] == teacher.teacher_id
        assert data['email'] == teacher_data['email']

    def test_update_teacher(self, client, auth_headers, create_teacher, teacher_data):
        """Test updating a teacher."""
        # Arrange
        teacher = create_teacher(**teacher_data)
        update_data = {'first_name': 'Jane', 'last_name': 'Smith'}
        
        # Act
        response = client.put(
            f'/api/v1/teachers/{teacher.teacher_id}',
            data=json.dumps(update_data),
            content_type='application/json',
            headers=auth_headers
        )
        
        # Assert
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['first_name'] == 'Jane'
        assert data['last_name'] == 'Smith'

    def test_delete_teacher(self, client, auth_headers, create_teacher, teacher_data):
        """Test deleting a teacher."""
        # Arrange
        teacher = create_teacher(**teacher_data)
        
        # Act
        response = client.delete(
            f'/api/v1/teachers/{teacher.teacher_id}',
            headers=auth_headers
        )
        
        # Assert
        assert response.status_code == 204
        
        # Verify teacher is deleted
        response = client.get(
            f'/api/v1/teachers/{teacher.teacher_id}',
            headers=auth_headers
        )
        assert response.status_code == 404

    def test_get_teacher_subjects(self, client, auth_headers, create_teacher, teacher_data):
        """Test getting subjects taught by a teacher."""
        # Arrange
        teacher = create_teacher(**teacher_data)
        
        # Mock the service method
        with patch('app.api.v1.teachers.teacher_service.get_teacher_subjects') as mock_service:
            mock_service.return_value = [
                {'subject_id': 1, 'subject_name': 'Mathematics'},
                {'subject_id': 2, 'subject_name': 'Physics'}
            ]
            
            # Act
            response = client.get(
                f'/api/v1/teachers/{teacher.teacher_id}/subjects',
                headers=auth_headers
            )
            
            # Assert
            assert response.status_code == 200
            data = json.loads(response.data)
            assert len(data) == 2
            assert data[0]['subject_name'] == 'Mathematics'
            assert data[1]['subject_name'] == 'Physics'

    def test_get_teacher_classes(self, client, auth_headers, create_teacher, teacher_data):
        """Test getting classes taught by a teacher."""
        # Arrange
        teacher = create_teacher(**teacher_data)
        
        # Mock the service method
        with patch('app.api.v1.teachers.teacher_service.get_teacher_classes') as mock_service:
            mock_service.return_value = [
                {'class_id': 1, 'class_name': 'S1'},
                {'class_id': 2, 'class_name': 'S2'}
            ]
            
            # Act
            response = client.get(
                f'/api/v1/teachers/{teacher.teacher_id}/classes',
                headers=auth_headers
            )
            
            # Assert
            assert response.status_code == 200
            data = json.loads(response.data)
            assert len(data) == 2
            assert data[0]['class_name'] == 'S1'
            assert data[1]['class_name'] == 'S2'

    def test_unauthorized_access(self, client, create_teacher, teacher_data):
        """Test that unauthorized access is rejected."""
        # Arrange
        teacher = create_teacher(**teacher_data)
        
        # Act - Try to access endpoint without auth header
        response = client.get(f'/api/v1/teachers/{teacher.teacher_id}')
        
        # Assert
        assert response.status_code == 401  # Unauthorized
