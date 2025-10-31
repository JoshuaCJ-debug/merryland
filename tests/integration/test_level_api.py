"""Integration tests for Level API endpoints."""
import pytest
from datetime import datetime
from unittest.mock import patch, MagicMock
from app import create_app
from app.models import db, Level

class TestLevelAPI:
    """Test cases for Level API endpoints."""
    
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
            # Create test levels
            level1 = Level(
                name='Grade 10',
                code='G10',
                description='Tenth Grade',
                is_active=True,
                display_order=1
            )
            level2 = Level(
                name='Grade 11',
                code='G11',
                description='Eleventh Grade',
                is_active=True,
                display_order=2
            )
            db.session.add_all([level1, level2])
            db.session.commit()
            
            return {
                'level1_id': level1.level_id,
                'level2_id': level2.level_id
            }
    
    def test_create_level_success(self, client, auth_headers):
        """Test creating a new level successfully."""
        level_data = {
            'name': 'Grade 12',
            'code': 'G12',
            'description': 'Twelfth Grade',
            'is_active': True,
            'display_order': 3
        }
        
        with patch('app.api.v1.levels.get_jwt_identity', return_value=1), \
             patch('app.api.v1.levels.verify_token', return_value=True):
            
            response = client.post(
                '/api/v1/levels',
                json=level_data,
                headers=auth_headers
            )
            
            assert response.status_code == 201
            assert 'level_id' in response.json
            assert response.json['code'] == 'G12'
    
    def test_create_duplicate_code(self, client, auth_headers, test_data):
        """Test creating a level with a duplicate code."""
        level_data = {
            'name': 'Another Grade 10',
            'code': 'G10',  # Duplicate code
            'description': 'Duplicate grade',
            'is_active': True
        }
        
        with patch('app.api.v1.levels.get_jwt_identity', return_value=1), \
             patch('app.api.v1.levels.verify_token', return_value=True):
            
            response = client.post(
                '/api/v1/levels',
                json=level_data,
                headers=auth_headers
            )
            
            assert response.status_code == 400
            assert 'already exists' in response.json['message'].lower()
    
    def test_get_level_details(self, client, auth_headers, test_data):
        """Test retrieving level details."""
        with patch('app.api.v1.levels.get_jwt_identity', return_value=1), \
             patch('app.api.v1.levels.verify_token', return_value=True):
            
            response = client.get(
                f'/api/v1/levels/{test_data["level1_id"]}',
                headers=auth_headers
            )
            
            assert response.status_code == 200
            assert response.json['level_id'] == test_data['level1_id']
            assert 'name' in response.json
            assert 'code' in response.json
    
    def test_update_level(self, client, auth_headers, test_data):
        """Test updating a level."""
        update_data = {
            'name': 'Updated Grade 10',
            'description': 'Updated description',
            'display_order': 10
        }
        
        with patch('app.api.v1.levels.get_jwt_identity', return_value=1), \
             patch('app.api.v1.levels.verify_token', return_value=True):
            
            response = client.put(
                f'/api/v1/levels/{test_data["level1_id"]}',
                json=update_data,
                headers=auth_headers
            )
            
            assert response.status_code == 200
            assert response.json['name'] == 'Updated Grade 10'
            assert response.json['description'] == 'Updated description'
            assert response.json['display_order'] == 10
    
    def test_delete_level(self, client, auth_headers, test_data):
        """Test deleting a level."""
        with patch('app.api.v1.levels.get_jwt_identity', return_value=1), \
             patch('app.api.v1.levels.verify_token', return_value=True):
            
            # First, ensure we can get the level
            response = client.get(
                f'/api/v1/levels/{test_data["level2_id"]}',
                headers=auth_headers
            )
            assert response.status_code == 200
            
            # Now delete it
            response = client.delete(
                f'/api/v1/levels/{test_data["level2_id"]}',
                headers=auth_headers
            )
            
            assert response.status_code == 204
            
            # Verify it's gone
            response = client.get(
                f'/api/v1/levels/{test_data["level2_id"]}',
                headers=auth_headers
            )
            assert response.status_code == 404
    
    def test_get_active_levels(self, client, auth_headers, test_data):
        """Test retrieving active levels."""
        with patch('app.api.v1.levels.get_jwt_identity', return_value=1), \
             patch('app.api.v1.levels.verify_token', return_value=True):
            
            response = client.get(
                '/api/v1/levels/active',
                headers=auth_headers
            )
            
            assert response.status_code == 200
            assert isinstance(response.json, list)
            assert len(response.json) == 2  # Both test levels are active
            assert response.json[0]['code'] in ['G10', 'G11']
    
    def test_filter_levels_by_active_status(self, client, auth_headers, test_data):
        """Test filtering levels by active status."""
        # First, deactivate one level
        with patch('app.api.v1.levels.get_jwt_identity', return_value=1), \
             patch('app.api.v1.levels.verify_token', return_value=True):
            
            # Deactivate level 2
            response = client.put(
                f'/api/v1/levels/{test_data["level2_id"]}',
                json={'is_active': False},
                headers=auth_headers
            )
            assert response.status_code == 200
            
            # Get only active levels
            response = client.get(
                '/api/v1/levels?is_active=true',
                headers=auth_headers
            )
            
            assert response.status_code == 200
            assert len(response.json) == 1  # Only one active level now
            assert response.json[0]['level_id'] == test_data['level1_id']
            
            # Get inactive levels
            response = client.get(
                '/api/v1/levels?is_active=false',
                headers=auth_headers
            )
            
            assert response.status_code == 200
            assert len(response.json) == 1  # One inactive level
            assert response.json[0]['level_id'] == test_data['level2_id']
