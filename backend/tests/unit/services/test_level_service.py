"""Unit tests for the LevelService."""
import pytest
from unittest.mock import patch, MagicMock
from app.services.level_service import LevelService, ServiceError
from app.models.level import Level

class TestLevelService:
    """Test cases for LevelService."""
    
    @pytest.fixture
    def level_service(self):
        """Create a new LevelService instance for each test."""
        return LevelService()
    
    def test_create_level_success(self, level_service):
        """Test creating a new level successfully."""
        # Arrange
        level_data = {
            'name': 'Grade 10',
            'code': 'G10',
            'description': 'Tenth Grade',
            'is_active': True,
            'display_order': 1
        }
        
        with patch('app.services.level_service.Level.create') as mock_create, \
             patch('app.services.level_service.LevelService._code_exists', return_value=False):
            
            # Mock successful creation
            mock_level = MagicMock()
            mock_level.level_id = 1
            mock_create.return_value = mock_level
            
            # Act
            result = level_service.create_level(level_data)
            
            # Assert
            assert result.level_id == 1
            mock_create.assert_called_once()
    
    def test_create_duplicate_code(self, level_service):
        """Test creating a level with a duplicate code."""
        # Arrange
        level_data = {
            'name': 'Grade 10',
            'code': 'G10',
            'description': 'Tenth Grade'
        }
        
        with patch('app.services.level_service.LevelService._code_exists', return_value=True):
            # Act & Assert
            with pytest.raises(ServiceError) as exc_info:
                level_service.create_level(level_data)
            
            assert "already exists" in str(exc_info.value).lower()
    
    def test_update_level_success(self, level_service):
        """Test updating an existing level successfully."""
        # Arrange
        level_id = 1
        update_data = {
            'name': 'Updated Grade 10',
            'description': 'Updated description'
        }
        
        with patch('app.services.level_service.Level.get') as mock_get, \
             patch('app.services.level_service.Level.save') as mock_save, \
             patch('app.services.level_service.LevelService._code_exists', return_value=False):
            
            # Mock existing level
            mock_level = MagicMock()
            mock_level.level_id = level_id
            mock_level.code = 'G10'  # Original code
            mock_get.return_value = mock_level
            
            # Act
            result = level_service.update_level(level_id, update_data)
            
            # Assert
            assert result.level_id == level_id
            mock_get.assert_called_once_with(level_id)
            mock_save.assert_called_once()
            # Verify attributes were updated
            assert mock_level.name == 'Updated Grade 10'
            assert mock_level.description == 'Updated description'
    
    def test_update_duplicate_code(self, level_service):
        """Test updating a level with a duplicate code."""
        # Arrange
        level_id = 1
        update_data = {'code': 'G10'}
        
        with patch('app.services.level_service.Level.get') as mock_get, \
             patch('app.services.level_service.LevelService._code_exists', return_value=True):
            
            # Mock existing level
            mock_level = MagicMock()
            mock_level.level_id = level_id
            mock_level.code = 'G9'  # Different from the update
            mock_get.return_value = mock_level
            
            # Act & Assert
            with pytest.raises(ServiceError) as exc_info:
                level_service.update_level(level_id, update_data)
            
            assert "already exists" in str(exc_info.value).lower()
    
    def test_get_active_levels(self, level_service):
        """Test retrieving active levels."""
        # Arrange
        with patch('app.services.level_service.Level.select') as mock_select:
            # Mock levels
            mock_level1 = MagicMock()
            mock_level1.level_id = 1
            mock_level1.name = 'Grade 10'
            
            mock_level2 = MagicMock()
            mock_level2.level_id = 2
            mock_level2.name = 'Grade 11'
            
            # Set up the mock query
            mock_query = MagicMock()
            mock_query.where.return_value.order_by.return_value = [mock_level1, mock_level2]
            mock_select.return_value = mock_query
            
            # Act
            result = level_service.get_active_levels()
            
            # Assert
            assert len(result) == 2
            assert result[0].name == 'Grade 10'
            assert result[1].name == 'Grade 11'
    
    def test_get_levels_by_ids(self, level_service):
        """Test retrieving multiple levels by their IDs."""
        # Arrange
        level_ids = [1, 2, 3]
        
        with patch('app.services.level_service.Level.select') as mock_select:
            # Mock levels
            mock_level1 = MagicMock()
            mock_level1.level_id = 1
            mock_level2 = MagicMock()
            mock_level2.level_id = 2
            
            # Set up the mock query
            mock_query = MagicMock()
            mock_query.where.return_value = [mock_level1, mock_level2]
            mock_select.return_value = mock_query
            
            # Act
            result = level_service.get_levels_by_ids(level_ids)
            
            # Assert
            assert len(result) == 2
            assert result[0].level_id in [1, 2]
            assert result[1].level_id in [1, 2]
    
    def test_get_levels_by_class_ids(self, level_service):
        """Test retrieving levels for multiple class IDs."""
        # Arrange
        class_ids = [1, 2]
        
        with patch('app.services.level_service.Level.select') as mock_select, \
             patch('app.services.level_service.Class') as mock_class:
            
            # Mock levels and classes
            mock_level1 = MagicMock()
            mock_level1.level_id = 1
            
            mock_level2 = MagicMock()
            mock_level2.level_id = 2
            
            # Set up mock class objects with level attributes
            mock_class1 = MagicMock()
            mock_class1.class_id = 1
            mock_class1.level = mock_level1
            
            mock_class2 = MagicMock()
            mock_class2.class_id = 2
            mock_class2.level = mock_level2
            
            # Set up the mock query
            mock_query = MagicMock()
            mock_query.join.return_value.where.return_value = [mock_class1, mock_class2]
            mock_select.return_value = mock_query
            
            # Act
            result = level_service.get_levels_by_class_ids(class_ids)
            
            # Assert
            assert len(result) == 2
            assert result[1].level_id == 1
            assert result[2].level_id == 2
    
    def test_get_levels_dict(self, level_service):
        """Test retrieving all levels as a dictionary."""
        # Arrange
        with patch('app.services.level_service.Level.select') as mock_select:
            # Mock levels
            mock_level1 = MagicMock()
            mock_level1.level_id = 1
            mock_level1.name = 'Grade 10'
            
            mock_level2 = MagicMock()
            mock_level2.level_id = 2
            mock_level2.name = 'Grade 11'
            
            # Set up the mock query
            mock_select.return_value = [mock_level1, mock_level2]
            
            # Act
            result = level_service.get_levels_dict()
            
            # Assert
            assert len(result) == 2
            assert result[1].name == 'Grade 10'
            assert result[2].name == 'Grade 11'
