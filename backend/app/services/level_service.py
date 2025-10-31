"""Service for handling level-related business logic."""
from typing import Dict, List, Optional, Any
from ..models.level import Level
from .base_service import BaseService, ServiceError

class LevelService(BaseService[Level]):
    """Service for handling level-related business logic."""
    
    def __init__(self):
        super().__init__(Level)
    
    def create_level(self, data: Dict[str, Any]) -> Level:
        """Create a new level with validation.
        
        Args:
            data: Dictionary containing level data
                - name: Name of the level
                - code: Short code for the level
                - description: Optional description
                - is_active: Whether the level is active (default: True)
                - display_order: Display order (default: 0)
                
        Returns:
            The created Level instance
            
        Raises:
            ServiceError: If validation fails or an error occurs
        """
        # Validate required fields
        required_fields = ['name', 'code']
        for field in required_fields:
            if not data.get(field):
                raise ServiceError(f"{field.replace('_', ' ').title()} is required", status_code=400)
        
        # Check if code already exists
        if self._code_exists(data['code']):
            raise ServiceError("A level with this code already exists", status_code=400)
        
        try:
            # Set default values
            data.setdefault('is_active', True)
            data.setdefault('display_order', 0)
            
            # Create level
            level = Level(**data)
            level.save()
            return level
            
        except Exception as e:
            raise ServiceError(f"Error creating level: {str(e)}")
    
    def update_level(self, level_id: int, data: Dict[str, Any]) -> Optional[Level]:
        """Update an existing level.
        
        Args:
            level_id: ID of the level to update
            data: Dictionary containing fields to update
                
        Returns:
            The updated Level instance, or None if not found
            
        Raises:
            ServiceError: If validation fails or an error occurs
        """
        level = self.get_by_id(level_id)
        if not level:
            return None
        
        try:
            # If code is being updated, check for duplicates
            if 'code' in data and data['code'] != level.code:
                if self._code_exists(data['code']):
                    raise ServiceError("A level with this code already exists", status_code=400)
            
            # Update fields
            for key, value in data.items():
                if hasattr(level, key) and key != 'level_id':
                    setattr(level, key, value)
            
            level.save()
            return level
            
        except Exception as e:
            raise ServiceError(f"Error updating level: {str(e)}")
    
    def get_active_levels(self) -> List[Level]:
        """Get all active levels, ordered by display_order.
        
        Returns:
            List of active Level instances
        """
        try:
            return (
                Level.select()
                .where(Level.is_active == True)  # noqa: E712
                .order_by(Level.display_order, Level.name)
            )
        except Exception as e:
            raise ServiceError(f"Error retrieving active levels: {str(e)}")
    
    def get_levels_by_ids(self, level_ids: List[int]) -> List[Level]:
        """Get multiple levels by their IDs.
        
        Args:
            level_ids: List of level IDs to retrieve
            
        Returns:
            List of Level instances
            
        Raises:
            ServiceError: If an error occurs
        """
        try:
            return list(Level.select().where(Level.level_id.in_(level_ids)))
        except Exception as e:
            raise ServiceError(f"Error retrieving levels: {str(e)}")
    
    def _code_exists(self, code: str, exclude_id: int = None) -> bool:
        """Check if a level with the given code already exists.
        
        Args:
            code: The code to check
            exclude_id: Optional level ID to exclude from the check (for updates)
            
        Returns:
            bool: True if a level with the code exists, False otherwise
        """
        query = Level.select().where(Level.code == code)
        if exclude_id is not None:
            query = query.where(Level.level_id != exclude_id)
        return query.exists()
    
    def get_levels_by_class_ids(self, class_ids: List[int]) -> Dict[int, Level]:
        """Get levels for multiple class IDs.
        
        Args:
            class_ids: List of class IDs
            
        Returns:
            Dictionary mapping class IDs to their corresponding Level objects
            
        Raises:
            ServiceError: If an error occurs
        """
        from ..models.class_model import Class
        
        try:
            query = (
                Level.select(Level, Class)
                .join(Class, on=(Class.level_id == Level.level_id))
                .where(Class.class_id.in_(class_ids))
            )
            
            return {klass.class_id: klass.level for klass in query}
            
        except Exception as e:
            raise ServiceError(f"Error retrieving levels for classes: {str(e)}")
    
    def get_levels_dict(self) -> Dict[int, Level]:
        """Get all levels as a dictionary mapping level_id to Level object.
        
        Returns:
            Dictionary mapping level IDs to Level objects
            
        Raises:
            ServiceError: If an error occurs
        """
        try:
            return {level.level_id: level for level in Level.select()}
        except Exception as e:
            raise ServiceError(f"Error retrieving levels dictionary: {str(e)}")
