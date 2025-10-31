from typing import Any, Dict, List, Optional, Type, TypeVar, Union
from datetime import datetime
from database import execute_query, DatabaseError

T = TypeVar('T', bound='BaseModel')

class BaseModel:
    """Base model class that provides common database operations"""
    
    TABLE_NAME = ''  # To be overridden by subclasses
    
    @classmethod
    def _row_to_model(cls, row: Dict[str, Any]) -> 'BaseModel':
        """Convert a database row to a model instance"""
        if not row:
            return None
        return cls(**row)
    
    @classmethod
    def _rows_to_models(cls, rows: List[Dict[str, Any]]) -> List['BaseModel']:
        """Convert multiple database rows to model instances"""
        return [cls._row_to_model(row) for row in rows] if rows else []
    
    @classmethod
    def get_by_id(cls: Type[T], id: int) -> Optional[T]:
        """Get a single record by ID"""
        try:
            rows = execute_query(
                f"SELECT * FROM {cls.TABLE_NAME} WHERE id = %s",
                (id,),
                fetch=True
            )
            return cls._row_to_model(rows[0]) if rows else None
        except DatabaseError as e:
            raise DatabaseError(f"Error getting {cls.__name__}: {str(e)}")
    
    @classmethod
    def get_all(cls: Type[T]) -> List[T]:
        """Get all records"""
        try:
            rows = execute_query(
                f"SELECT * FROM {cls.TABLE_NAME}",
                fetch=True
            )
            return cls._rows_to_models(rows)
        except DatabaseError as e:
            raise DatabaseError(f"Error getting all {cls.__name__}s: {str(e)}")
    
    def save(self) -> None:
        """Save the current instance to the database"""
        if hasattr(self, 'id') and self.id:
            self.update()
        else:
            self.create()
    
    def create(self) -> None:
        """Create a new record in the database
        
        Returns:
            None
            
        Raises:
            DatabaseError: If there's an error creating the record
        """
        if not hasattr(self, 'created_at'):
            self.created_at = datetime.utcnow()
        
        fields = []
        placeholders = []
        values = []
        
        for field, value in self.__dict__.items():
            if not field.startswith('_') and field != 'id' and value is not None:
                fields.append(field)
                placeholders.append('%s')
                values.append(value)
        
        query = f"""
            INSERT INTO {self.TABLE_NAME} ({', '.join(fields)})
            VALUES ({', '.join(placeholders)})
        """
        
        try:
            self.id = execute_query(
                query,
                tuple(values),
                lastrowid=True,
                transactional=True
            )
        except Exception as e:
            raise DatabaseError(f"Error creating {self.__class__.__name__}: {str(e)}")
    
    def update(self) -> None:
        """Update an existing record in the database
        
        Returns:
            None
            
        Raises:
            DatabaseError: If there's an error updating the record or if ID is not set
        """
        if not hasattr(self, 'id') or not self.id:
            raise DatabaseError("Cannot update: ID not set")
        
        set_clause = []
        values = []
        
        for field, value in self.__dict__.items():
            if not field.startswith('_') and field != 'id' and value is not None:
                set_clause.append(f"{field} = %s")
                values.append(value)
        
        if not set_clause:
            return  # Nothing to update
            
        query = f"""
            UPDATE {self.TABLE_NAME}
            SET {', '.join(set_clause)}
            WHERE id = %s
        """
        
        try:
            execute_query(
                query,
                tuple(values + [self.id]),
                transactional=True
            )
        except Exception as e:
            raise DatabaseError(f"Error updating {self.__class__.__name__}: {str(e)}")
    
    def delete(self) -> None:
        """Delete the current record from the database
        
        Returns:
            None
            
        Raises:
            DatabaseError: If there's an error deleting the record or if ID is not set
        """
        if not hasattr(self, 'id') or not self.id:
            raise DatabaseError("Cannot delete: ID not set")
            
        query = f"DELETE FROM {self.TABLE_NAME} WHERE id = %s"
        
        try:
            execute_query(
                query,
                (self.id,),
                transactional=True
            )
        except Exception as e:
            raise DatabaseError(f"Error deleting {self.__class__.__name__}: {str(e)}")
            
        # Clear the ID to prevent accidental reuse
        self.id = None
