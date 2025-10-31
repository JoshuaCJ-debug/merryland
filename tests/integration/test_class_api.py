"""Integration tests for Class API endpoints."""
import pytest
from datetime import datetime
from unittest.mock import patch, MagicMock
from app import create_app
from app.models import db, Class, Teacher, Level

class TestClassAPI:
    """Test cases for Class API endpoints."""
    
    @pytest.fixture(scope='module')
    def app(self):
        """Create and configure a new app instance for testing."""
        # Use the test config from conftest
        from tests.conftest import TEST_CONFIG
        app = create_app(TEST_CONFIG)
        
        # Set up the app context
        app_context = app.app_context()
        app_context.push()
        
        # Initialize the database
        from database import execute_query
        
        try:
            # Create necessary tables if they don't exist
            execute_query("""
                CREATE TABLE IF NOT EXISTS teachers (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    first_name VARCHAR(100) NOT NULL,
                    last_name VARCHAR(100) NOT NULL,
                    email VARCHAR(120) UNIQUE NOT NULL,
                    phone VARCHAR(20),
                    date_of_birth DATE,
                    address TEXT,
                    hire_date DATE,
                    is_active BOOLEAN DEFAULT TRUE
                )
            """, connection_type='root')
            
            execute_query("""
                CREATE TABLE IF NOT EXISTS levels (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(50) UNIQUE NOT NULL,
                    description TEXT
                )
            """, connection_type='root')
            
            execute_query("""
                CREATE TABLE IF NOT EXISTS classes (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(50) NOT NULL,
                    level_id INT,
                    teacher_id INT,
                    academic_year VARCHAR(20),
                    capacity INT,
                    is_active BOOLEAN DEFAULT TRUE,
                    FOREIGN KEY (level_id) REFERENCES levels(id),
                    FOREIGN KEY (teacher_id) REFERENCES teachers(id)
                )
            """, connection_type='root')
            
        except Exception as e:
            print(f"Error setting up test database: {e}")
            raise
            
        yield app
        
        # Clean up after tests
        try:
            execute_query("DROP TABLE IF EXISTS classes", connection_type='root')
            execute_query("DROP TABLE IF EXISTS levels", connection_type='root')
            execute_query("DROP TABLE IF EXISTS teachers", connection_type='root')
        except Exception as e:
            print(f"Error cleaning up test database: {e}")
            
        app_context.pop()
    
    @pytest.fixture
    def client(self, app):
        """A test client for the app."""
        return app.test_client()
    
    @pytest.fixture
    def auth_headers(self):
        """Generate JWT token for authentication."""
        return {'Authorization': 'Bearer test_token'}
    
    @pytest.fixture
    def test_teacher(self, app):
        """Create a test teacher."""
        from database import execute_query
        
        # Insert test teacher directly using execute_query
        result = execute_query(
            """
            INSERT INTO teachers (first_name, last_name, email, phone, date_of_birth, address, hire_date, is_active)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """,
            ('John', 'Doe', 'john.doe@example.com', '1234567890', '1980-01-01', '123 Teacher St', '2020-01-01', True)
        )
        
        # Get the inserted teacher
        teacher = execute_query(
            "SELECT * FROM teachers WHERE email = %s",
            ('john.doe@example.com',)
        )
        
        return teacher[0] if teacher else None
    
    @pytest.fixture
    def test_level(self, app):
        """Create a test level."""
        from database import execute_query
        
        # Insert test level
        execute_query(
            """
            INSERT INTO levels (name, code, description, is_active, display_order)
            VALUES (%s, %s, %s, %s, %s)
            """,
            ('Grade 10', 'G10', 'Tenth Grade', True, 10)
        )
        
        # Get the inserted level
        level = execute_query(
            "SELECT * FROM levels WHERE code = %s",
            ('G10',)
        )
        
        return level[0] if level else None
    
    @pytest.fixture
    def test_class(self, app, test_teacher, test_level):
        """Create a test class."""
        with app.app_context():
            class_ = Class(
                class_name='10A',
                level_id=test_level.level_id,
                academic_year='2023-2024',
                class_teacher_id=test_teacher.teacher_id,
                capacity=30,
                description='Grade 10 Section A'
            )
            db.session.add(class_)
            db.session.commit()
            return class_
    
    def test_create_class_success(self, client, auth_headers, test_teacher, test_level):
        """Test creating a new class successfully."""
        class_data = {
            'class_name': '10B',
            'level_id': test_level.level_id,
            'academic_year': '2023-2024',
            'class_teacher_id': test_teacher.teacher_id,
            'capacity': 30,
            'description': 'Grade 10 Section B'
        }
        
        with patch('app.api.v1.classes.get_jwt_identity', return_value=1):
            response = client.post(
                '/api/v1/classes',
                json=class_data,
                headers=auth_headers
            )
            
        assert response.status_code == 201
        data = response.get_json()
        assert 'data' in data
        assert data['data']['class_name'] == '10B'
        assert data['data']['level_id'] == test_level.level_id
    
    def test_get_class(self, client, auth_headers, test_class):
        """Test retrieving a single class."""
        with patch('app.api.v1.classes.get_jwt_identity', return_value=1):
            response = client.get(
                f'/api/v1/classes/{test_class.class_id}',
                headers=auth_headers
            )
            
        assert response.status_code == 200
        data = response.get_json()
        assert 'data' in data
        assert data['data']['class_id'] == test_class.class_id
        assert data['data']['class_name'] == '10A'
    
    def test_update_class(self, client, auth_headers, test_class):
        """Test updating a class."""
        update_data = {
            'class_name': '10A-Updated',
            'description': 'Updated description'
        }
        
        with patch('app.api.v1.classes.get_jwt_identity', return_value=1):
            response = client.put(
                f'/api/v1/classes/{test_class.class_id}',
                json=update_data,
                headers=auth_headers
            )
            
        assert response.status_code == 200
        data = response.get_json()
        assert 'data' in data
        assert data['data']['class_name'] == '10A-Updated'
        assert data['data']['description'] == 'Updated description'
    
    def test_delete_class(self, client, auth_headers, test_class):
        """Test deleting a class."""
        with patch('app.api.v1.classes.get_jwt_identity', return_value=1):
            response = client.delete(
                f'/api/v1/classes/{test_class.class_id}',
                headers=auth_headers
            )
            
        assert response.status_code == 204
        
        # Verify the class was deleted
        with patch('app.api.v1.classes.get_jwt_identity', return_value=1):
            response = client.get(
                f'/api/v1/classes/{test_class.class_id}',
                headers=auth_headers
            )
            
        assert response.status_code == 404
    
    def test_get_class_teacher(self, client, auth_headers, test_class, test_teacher):
        """Test getting the teacher of a class."""
        with patch('app.api.v1.classes.get_jwt_identity', return_value=1):
            response = client.get(
                f'/api/v1/classes/{test_class.class_id}/teacher',
                headers=auth_headers
            )
            
        assert response.status_code == 200
        data = response.get_json()
        assert 'data' in data
        assert data['data']['teacher_id'] == test_teacher.teacher_id
        assert data['data']['first_name'] == 'John'
    
    def test_get_class_students(self, client, auth_headers, test_class):
        """Test getting students in a class."""
        with patch('app.api.v1.classes.get_jwt_identity', return_value=1), \
             patch('app.services.class_service.execute_query') as mock_execute:
            
            mock_execute.return_value = [
                {'student_id': 1, 'first_name': 'Alice', 'last_name': 'Smith'},
                {'student_id': 2, 'first_name': 'Bob', 'last_name': 'Johnson'}
            ]
            
            response = client.get(
                f'/api/v1/classes/{test_class.class_id}/students',
                headers=auth_headers
            )
            
        assert response.status_code == 200
        data = response.get_json()
        assert 'data' in data
        assert len(data['data']) == 2
        assert data['data'][0]['first_name'] == 'Alice'
        assert data['data'][1]['last_name'] == 'Johnson'
