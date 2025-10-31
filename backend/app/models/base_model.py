from typing import Any, Dict, List, Optional, Type, TypeVar, Union, Generator, ContextManager, cast, Tuple
from contextlib import contextmanager
from datetime import datetime
from mysql.connector.connection import MySQLConnection
from database import execute_query, DatabaseError, transaction as db_transaction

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
    @contextmanager
    def transaction(cls) -> ContextManager[MySQLConnection]:
        """Context manager for database transactions.
        
        Example:
            with User.transaction() as conn:
                user = User(name='John')
                user.save(conn=conn)
                # Other operations in the same transaction
        """
        with db_transaction() as conn:
            yield conn
    
    @classmethod
    def _execute_in_transaction(
        cls,
        query: str,
        params: Optional[Union[Dict, Tuple]] = None,
        fetch: bool = True,
        lastrowid: bool = False,
        conn: Optional[MySQLConnection] = None
    ) -> Any:
        """Execute a query with optional transaction support"""
        if conn is not None:
            # Use the provided connection (part of an existing transaction)
            return execute_query(
                query, 
                params=params, 
                fetch=fetch, 
                lastrowid=lastrowid, 
                commit=False,
                conn=conn
            )
        else:
            # Execute as a single transaction
            with db_transaction() as conn:
                return execute_query(
                    query,
                    params=params,
                    fetch=fetch,
                    lastrowid=lastrowid,
                    commit=True,
                    conn=conn
                )
    
    @classmethod
    def get_by_id(
        cls: Type[T], 
        id: int, 
        conn: Optional[MySQLConnection] = None
    ) -> Optional[T]:
        """Get a single record by ID
        
        Args:
            id: The ID of the record to retrieve
            conn: Optional database connection for transaction support
            
        Returns:
            The model instance if found, None otherwise
        """
        try:
            rows = cls._execute_in_transaction(
                f"SELECT * FROM {cls.TABLE_NAME} WHERE id = %s",
                (id,),
                fetch=True,
                conn=conn
            )
            return cls._row_to_model(rows[0]) if rows else None
        except DatabaseError as e:
            raise DatabaseError(f"Error getting {cls.__name__}: {str(e)}")
    
    @classmethod
    def get_all(
        cls: Type[T],
        conn: Optional[MySQLConnection] = None
    ) -> List[T]:
        """Get all records
        
        Args:
            conn: Optional database connection for transaction support
            
        Returns:
            List of model instances
        """
        try:
            rows = cls._execute_in_transaction(
                f"SELECT * FROM {cls.TABLE_NAME}",
                fetch=True,
                conn=conn
            )
            return cls._rows_to_models(rows)
        except DatabaseError as e:
            raise DatabaseError(f"Error getting all {cls.__name__}s: {str(e)}")
    
    def save(self, conn: Optional[MySQLConnection] = None) -> None:
        """Save the current instance to the database
        
        Args:
            conn: Optional database connection for transaction support
        """
        if hasattr(self, 'id') and self.id:
            self._update(conn=conn)
        else:
            self._create(conn=conn)
    
    def _get_attributes(self) -> Dict[str, Any]:
        """Get the model's attributes as a dictionary, excluding None values and private attributes"""
        return {
            k: v for k, v in self.__dict__.items()
            if not k.startswith('_') and v is not None
        }
    
    def _create(self, conn: Optional[MySQLConnection] = None) -> None:
        """Create a new record in the database
        
        Args:
            conn: Optional database connection for transaction support
        """
        if not hasattr(self, 'created_at'):
            self.created_at = datetime.utcnow()
            
        data = self._get_attributes()
        if not data:
            raise DatabaseError("No data to save")
            
        columns = ', '.join(data.keys())
        placeholders = ', '.join(['%s'] * len(data))
        
        query = f"""
            INSERT INTO {self.TABLE_NAME} ({columns})
            VALUES ({placeholders})
        """
        
        try:
            self.id = self._execute_in_transaction(
                query,
                tuple(data.values()),
                lastrowid=True,
                conn=conn
            )
        except DatabaseError as e:
            raise DatabaseError(f"Error creating {self.__class__.__name__}: {str(e)}")
    
    def _update(self, conn: Optional[MySQLConnection] = None) -> None:
        """Update an existing record in the database
        
        Args:
            conn: Optional database connection for transaction support
        """
        if not hasattr(self, 'id') or not self.id:
            raise DatabaseError("Cannot update: missing ID")
            
        data = self._get_attributes()
        if not data:
            return  # Nothing to update
            
        set_clause = [f"{k} = %s" for k in data]
        values = list(data.values())
        
        query = f"""
            UPDATE {self.TABLE_NAME}
            SET {', '.join(set_clause)}
            WHERE id = %s
        """
        
        try:
            self._execute_in_transaction(
                query,
                tuple(values + [self.id]),
                fetch=False,
                conn=conn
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
                (self.id,)
            )
        except Exception as e:
            raise DatabaseError(f"Error deleting {self.__class__.__name__}: {str(e)}")
            
        # Clear the ID to prevent accidental reuse
        self.id = None
