from typing import Any, Dict, List, Optional, TypeVar, Type, Generic, cast, ContextManager
from contextlib import contextmanager
from mysql.connector.connection import MySQLConnection
from ..models.base_model import BaseModel
from database import DatabaseError, transaction as db_transaction

T = TypeVar('T', bound=BaseModel)

class BaseService(Generic[T]):
    """Base service class with common CRUD operations and transaction support"""
    
    def __init__(self, model_class: Type[T]):
        self.model_class = model_class
    
    @contextmanager
    def transaction(self) -> ContextManager[MySQLConnection]:
        """Context manager for database transactions.
        
        Example:
            with user_service.transaction() as conn:
                user = user_service.get_by_id(1, conn=conn)
                user.name = "Updated Name"
                user_service.update(user.id, {"name": user.name}, conn=conn)
        """
        with db_transaction() as conn:
            yield conn
    
    def get_by_id(self, id: int, conn: Optional[MySQLConnection] = None) -> Optional[T]:
        """Get a single item by ID
        
        Args:
            id: The ID of the item to retrieve
            conn: Optional database connection for transaction support
            
        Returns:
            The item if found, None otherwise
        """
        try:
            return self.model_class.get_by_id(id, conn=conn)
        except DatabaseError as e:
            raise ServiceError(
                f"Error getting {self.model_class.__name__.lower()}: {str(e)}",
                status_code=500
            )
    
    def get_all(self, conn: Optional[MySQLConnection] = None) -> List[T]:
        """Get all items
        
        Args:
            conn: Optional database connection for transaction support
            
        Returns:
            List of items
        """
        try:
            return self.model_class.get_all(conn=conn)
        except DatabaseError as e:
            raise ServiceError(
                f"Error getting all {self.model_class.__name__.lower()}s: {str(e)}",
                status_code=500
            )
    
    def create(self, data: Dict[str, Any], conn: Optional[MySQLConnection] = None) -> T:
        """Create a new item
        
        Args:
            data: Dictionary of item attributes
            conn: Optional database connection for transaction support
            
        Returns:
            The created item
        """
        try:
            instance = self.model_class(**data)
            instance.save(conn=conn)
            return instance
        except DatabaseError as e:
            raise ServiceError(
                f"Error creating {self.model_class.__name__.lower()}: {str(e)}",
                status_code=400
            )
        except Exception as e:
            raise ServiceError(
                f"Unexpected error creating {self.model_class.__name__.lower()}: {str(e)}",
                status_code=500
            )
    
    def update(self, id: int, data: Dict[str, Any], conn: Optional[MySQLConnection] = None) -> Optional[T]:
        """Update an existing item
        
        Args:
            id: The ID of the item to update
            data: Dictionary of attributes to update
            conn: Optional database connection for transaction support
            
        Returns:
            The updated item if found, None otherwise
        """
        try:
            instance = self.get_by_id(id, conn=conn)
            if instance:
                for key, value in data.items():
                    if hasattr(instance, key):
                        setattr(instance, key, value)
                instance.save(conn=conn)
            return instance
        except ServiceError:
            raise  # Re-raise ServiceError as is
        except DatabaseError as e:
            raise ServiceError(
                f"Error updating {self.model_class.__name__.lower()}: {str(e)}",
                status_code=400
            )
        except Exception as e:
            raise ServiceError(
                f"Unexpected error updating {self.model_class.__name__.lower()}: {str(e)}",
                status_code=500
            )
    
    def delete(self, id: int, conn: Optional[MySQLConnection] = None) -> bool:
        """Delete an item by ID
        
        Args:
            id: The ID of the item to delete
            conn: Optional database connection for transaction support
            
        Returns:
            True if the item was deleted, False otherwise
        """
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
