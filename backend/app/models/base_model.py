from typing import Any, Dict, List, Optional, Type, TypeVar, Union, Generator, ContextManager, cast, Tuple
from contextlib import contextmanager
from datetime import datetime
from mysql.connector.connection import MySQLConnection
from database import execute_query, DatabaseError, transaction as db_transaction

T = TypeVar('T', bound='BaseModel')

class BaseModel:
    """Base model class that provides common database operations"""
    
    TABLE_NAME = ''  # Must be overridden by subclasses
    PRIMARY_KEY = 'id'  # Default primary key column name
    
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
        try:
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
        except DatabaseError as e:
            # If no result set is expected (e.g., for UPDATE/INSERT/DELETE), ignore the error
            if 'No result set to fetch from' in str(e):
                return None
            raise
        except Exception as e:
            # Re-raise other exceptions
            raise DatabaseError(f"Error executing query: {str(e)}")
    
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
            pk_attr = getattr(cls, 'PRIMARY_KEY', 'id')
            rows = cls._execute_in_transaction(
                f"SELECT * FROM {cls.TABLE_NAME} WHERE {pk_attr} = %s",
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
        # Get the primary key attribute name (default to 'id' if not specified)
        pk_attr = getattr(self.__class__, 'PRIMARY_KEY', 'id')
        
        # Check if the primary key exists and has a value
        if hasattr(self, pk_attr) and getattr(self, pk_attr):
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
            
        # Get the primary key attribute name
        pk_attr = getattr(self.__class__, 'PRIMARY_KEY', 'id')
        
        # Remove the primary key from data if it's None or empty
        if pk_attr in data and not data[pk_attr]:
            del data[pk_attr]
            
        columns = ', '.join(data.keys())
        placeholders = ', '.join(['%s'] * len(data))
        
        query = f"""
            INSERT INTO {self.TABLE_NAME} ({columns})
            VALUES ({placeholders})
        """
        
        try:
            # Get the primary key column name
            pk_column = getattr(self.__class__, 'PRIMARY_KEY', 'id')
            
            # Execute the query and get the last inserted ID
            last_id = self._execute_in_transaction(
                query,
                tuple(data.values()),
                lastrowid=True,
                conn=conn
            )
            
            # Set the primary key attribute with the last inserted ID
            setattr(self, pk_attr, last_id)
            
            # For backward compatibility, also set 'id' if the primary key is different
            if pk_attr != 'id':
                self.id = last_id
        except DatabaseError as e:
            raise DatabaseError(f"Error creating {self.__class__.__name__}: {str(e)}")
    
    def _update(self, conn: Optional[MySQLConnection] = None) -> None:
        """Update an existing record in the database
        
        Args:
            conn: Optional database connection for transaction support
        """
        # Get the primary key attribute name
        pk_attr = getattr(self.__class__, 'PRIMARY_KEY', 'id')
        
        # Get the primary key value
        pk_value = getattr(self, pk_attr, None)
        
        if not pk_value:
            raise DatabaseError(f"Cannot update: missing {pk_attr}")
        
        # Get all non-private attributes
        data = self._get_attributes()
        if not data:
            return  # Nothing to update
        
        # Remove the primary key from the data to update
        data.pop(pk_attr, None)
        
        # Remove the 'id' field if it exists and is different from the primary key
        if pk_attr != 'id' and 'id' in data:
            data.pop('id')
        
        # Don't update created_at on update
        data.pop('created_at', None)
        
        # Add updated_at timestamp if the column exists in the table
        if hasattr(self, 'updated_at'):
            self.updated_at = datetime.utcnow()
            data['updated_at'] = self.updated_at
        
        if not data:
            return  # Nothing to update after filtering
        
        set_clause = ', '.join([f"{k} = %s" for k in data.keys()])
        
        query = f"""
            UPDATE {self.TABLE_NAME}
            SET {set_clause}
            WHERE {pk_attr} = %s
        """
        
        try:
            self._execute_in_transaction(
                query,
                tuple(data.values()) + (pk_value,),
                conn=conn
            )
        except Exception as e:
            raise DatabaseError(f"Error updating {self.__class__.__name__}: {str(e)}")
    
    def delete(self) -> None:
        """Delete the current record from the database
        
        Returns:
            None
            
        Raises:
            DatabaseError: If there's an error deleting the record or if primary key is not set
        """
        # Get the primary key attribute name and value
        pk_attr = getattr(self.__class__, 'PRIMARY_KEY', 'id')
        pk_value = getattr(self, pk_attr, None)
        
        if not pk_value:
            raise DatabaseError(f"Cannot delete: missing {pk_attr}")
            
        query = f"""
            DELETE FROM {self.TABLE_NAME}
            WHERE {pk_attr} = %s
        """
        
        try:
            self._execute_in_transaction(query, (pk_value,))
        except DatabaseError as e:
            raise DatabaseError(f"Error deleting {self.__class__.__name__}: {str(e)}")
            
        # Clear the ID to prevent accidental reuse
        self.id = None
