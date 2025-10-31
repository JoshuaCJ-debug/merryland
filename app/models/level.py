from datetime import datetime
from typing import List, Optional, Dict, Any
from .base_model import BaseModel
from database import execute_query, DatabaseError

class Level(BaseModel):
    """Model representing an academic level (e.g., Grade 10, Form 1)."""
    
    TABLE_NAME = 'levels'
    
    def __init__(self, **kwargs):
        self.level_id = kwargs.get('level_id')
        self.name = kwargs.get('name')  # e.g., 'Grade 10', 'Form 1'
        self.code = kwargs.get('code')  # e.g., 'G10', 'F1'
        self.description = kwargs.get('description')
        self.is_active = kwargs.get('is_active', True)
        self.display_order = kwargs.get('display_order', 0)
        self.created_at = kwargs.get('created_at')
        self.updated_at = kwargs.get('updated_at')
    
    @classmethod
    def create_table(cls):
        """Create the database table for levels if it doesn't exist."""
        try:
            execute_query(
                """
                CREATE TABLE IF NOT EXISTS levels (
                    level_id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(50) NOT NULL,
                    code VARCHAR(20) NOT NULL UNIQUE,
                    description TEXT,
                    is_active BOOLEAN DEFAULT TRUE,
                    display_order INT DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP 
                                      ON UPDATE CURRENT_TIMESTAMP,
                    INDEX idx_level_code (code),
                    INDEX idx_level_active (is_active)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
                """
            )
        except DatabaseError as e:
            raise DatabaseError(f"Error creating {cls.TABLE_NAME} table: {str(e)}")
    
    def save(self):
        """Save the level to the database."""
        if self.level_id is None:
            # Insert new level
            query = """
                INSERT INTO levels (name, code, description, is_active, display_order)
                VALUES (%s, %s, %s, %s, %s)
            """
            params = (
                self.name, self.code, self.description, 
                self.is_active, self.display_order
            )
            
            try:
                self.level_id = execute_query(query, params, return_lastrowid=True)
            except DatabaseError as e:
                if 'duplicate' in str(e).lower() and 'code' in str(e).lower():
                    raise ValueError(f"A level with code '{self.code}' already exists.")
                raise DatabaseError(f"Error saving level: {str(e)}")
        else:
            # Update existing level
            query = """
                UPDATE levels 
                SET name = %s, code = %s, description = %s, 
                    is_active = %s, display_order = %s, 
                    updated_at = CURRENT_TIMESTAMP
                WHERE level_id = %s
            """
            params = (
                self.name, self.code, self.description, 
                self.is_active, self.display_order, self.level_id
            )
            
            try:
                execute_query(query, params)
            except DatabaseError as e:
                if 'duplicate' in str(e).lower() and 'code' in str(e).lower():
                    raise ValueError(f"A level with code '{self.code}' already exists.")
                raise DatabaseError(f"Error updating level: {str(e)}")
        
        return self
    
    def delete(self):
        """Delete the level from the database."""
        if self.level_id is None:
            return False
            
        # Check if there are any classes assigned to this level
        if self.classes.count() > 0:
            raise ValueError("Cannot delete level that has classes assigned to it.")
            
        try:
            execute_query(
                "DELETE FROM levels WHERE level_id = %s",
                (self.level_id,)
            )
            return True
        except DatabaseError as e:
            raise DatabaseError(f"Error deleting level: {str(e)}")
    
    @classmethod
    def get_by_id(cls, level_id: int) -> Optional['Level']:
        """Get a level by its ID."""
        try:
            rows = execute_query(
                f"SELECT * FROM {cls.TABLE_NAME} WHERE level_id = %s",
                (level_id,),
                fetch=True
            )
            return cls._row_to_model(rows[0]) if rows else None
        except DatabaseError as e:
            raise DatabaseError(f"Error getting level by ID: {str(e)}")
    
    @classmethod
    def get_by_code(cls, code: str) -> Optional['Level']:
        """Get a level by its code."""
        try:
            rows = execute_query(
                f"SELECT * FROM {cls.TABLE_NAME} WHERE code = %s",
                (code,),
                fetch=True
            )
            return cls._row_to_model(rows[0]) if rows else None
        except DatabaseError as e:
            raise DatabaseError(f"Error getting level by code: {str(e)}")
    
    @classmethod
    def get_all(cls, is_active: bool = None) -> List['Level']:
        """Get all levels, optionally filtered by active status."""
        query = f"SELECT * FROM {cls.TABLE_NAME}"
        params = ()
        
        if is_active is not None:
            query += " WHERE is_active = %s"
            params = (is_active,)
            
        query += " ORDER BY display_order, name"
        
        try:
            rows = execute_query(query, params, fetch=True)
            return [cls._row_to_model(row) for row in rows]
        except DatabaseError as e:
            raise DatabaseError(f"Error getting levels: {str(e)}")
    
    @classmethod
    def _row_to_model(cls, row: Dict[str, Any]) -> 'Level':
        """Convert a database row to a Level model instance."""
        return cls(**row)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert the level to a dictionary."""
        return {
            'level_id': self.level_id,
            'name': self.name,
            'code': self.code,
            'description': self.description,
            'is_active': self.is_active,
            'display_order': self.display_order,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def get_classes(self) -> List['Class']:
        """Get all classes in this level."""
        from .class_model import Class  # Import here to avoid circular imports
        try:
            rows = execute_query(
                """
                SELECT c.* FROM classes c
                WHERE c.level_id = %s
                ORDER BY c.name
                """,
                (self.level_id,),
                fetch=True
            )
            return [Class._row_to_model(row) for row in rows]
        except DatabaseError as e:
            raise DatabaseError(f"Error getting classes for level: {str(e)}")
    
    @property
    def classes(self):
        """Property to access the classes in this level."""
        return self.get_classes()
    
    def get_subjects(self) -> List['Subject']:
        """Get all subjects associated with this level."""
        try:
            rows = execute_query(
                """
                SELECT s.* FROM subjects s
                WHERE s.level_id = %s
                ORDER BY s.subject_name
                """,
                (self.level_id,),
                fetch=True
            )
            return [Subject._row_to_model(row) for row in rows]
        except DatabaseError as e:
            raise DatabaseError(f"Error getting subjects for level: {str(e)}")
    
    def to_dict(self) -> dict:
        """Convert the model to a dictionary"""
        return {
            'level_id': self.level_id,
            'level_name': self.level_name,
            'description': self.description,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
