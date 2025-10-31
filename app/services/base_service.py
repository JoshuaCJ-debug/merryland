from typing import Any, Dict, List, Optional, TypeVar, Type, Generic
from ..models.base_model import BaseModel
from database import DatabaseError

T = TypeVar('T', bound=BaseModel)

class BaseService(Generic[T]):
    """Base service class with common CRUD operations"""
    
    def __init__(self, model_class: Type[T]):
        self.model_class = model_class
    
    def get_by_id(self, id: int) -> Optional[T]:
        """Get a single item by ID"""
        try:
            return self.model_class.get_by_id(id)
        except DatabaseError as e:
            raise ServiceError(f"Error getting {self.model_class.__name__.lower()}: {str(e)}")
    
    def get_all(self) -> List[T]:
        """Get all items"""
        try:
            return self.model_class.get_all()
        except DatabaseError as e:
            raise ServiceError(f"Error getting all {self.model_class.__name__.lower()}s: {str(e)}")
    
    def create(self, data: Dict[str, Any]) -> T:
        """Create a new item"""
        try:
            instance = self.model_class(**data)
            instance.save()
            return instance
        except Exception as e:
            raise ServiceError(f"Error creating {self.model_class.__name__.lower()}: {str(e)}")
    
    def update(self, id: int, data: Dict[str, Any]) -> Optional[T]:
        """Update an existing item"""
        try:
            instance = self.get_by_id(id)
            if instance:
                for key, value in data.items():
                    if hasattr(instance, key):
                        setattr(instance, key, value)
                instance.save()
            return instance
        except Exception as e:
            raise ServiceError(f"Error updating {self.model_class.__name__.lower()}: {str(e)}")
    
    def delete(self, id: int) -> bool:
        """Delete an item by ID"""
        try:
            instance = self.get_by_id(id)
            if instance:
                instance.delete()
                return True
            return False
        except Exception as e:
            raise ServiceError(f"Error deleting {self.model_class.__name__.lower()}: {str(e)}")


class ServiceError(Exception):
    """Custom exception for service layer errors"""
    def __init__(self, message: str, status_code: int = 400, payload: Any = None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.payload = payload
    
    def to_dict(self) -> Dict[str, Any]:
        rv = dict(self.payload or ())
        rv['message'] = self.message
        rv['status'] = 'error'
        rv['code'] = self.status_code
        return rv
