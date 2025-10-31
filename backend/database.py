from typing import Any, Dict, List, Optional, Union, Tuple, Literal
from contextlib import contextmanager, ContextDecorator
from mysql.connector import pooling, Error, connection
from mysql.connector.cursor import MySQLCursor
from flask import current_app

# Connection pool cache
_connection_pools = {}

def get_db_pool(connection_type: Literal['default', 'root'] = 'default'):
    """Get or create a database connection pool.
    
    Args:
        connection_type: Type of connection ('default' or 'root')
        
    Returns:
        MySQLConnectionPool: A connection pool
    """
    if connection_type not in _connection_pools:
        config = current_app.config
        
        # Select the appropriate config based on connection type
        if connection_type == 'root':
            db_config = config['DB_ROOT_CONFIG']
        else:
            db_config = config['DB_CONFIG']
            
        # Create a new connection pool
        _connection_pools[connection_type] = pooling.MySQLConnectionPool(
            pool_name=f"mypool_{connection_type}",
            pool_size=5,
            host=db_config['host'],
            port=db_config['port'],
            user=db_config['user'],
            password=db_config['password'],
            database=db_config['database'],
            autocommit=False  # We'll handle commits manually
        )
        
    return _connection_pools[connection_type]

class DatabaseError(Exception):
    """Custom exception for database errors"""
    pass

@contextmanager
def get_connection(connection_type: Literal['default', 'root'] = 'default') -> connection.MySQLConnection:
    """Context manager for getting a database connection.
    
    Args:
        connection_type: Type of connection ('default' or 'root')
        
    Yields:
        MySQLConnection: A database connection
        
    Raises:
        DatabaseError: If there's an error getting a connection
    """
    conn = None
    try:
        pool = get_db_pool(connection_type)
        conn = pool.get_connection()
        yield conn
    except Error as e:
        raise DatabaseError(f"Failed to get {connection_type} database connection: {e}")
    finally:
        if conn and conn.is_connected():
            conn.close()

@contextmanager
def transaction(connection_type: Literal['default', 'root'] = 'default'):
    """Context manager for database transactions.
    
    Example:
        with transaction() as conn:
            execute_query("INSERT INTO users (name) VALUES (%s)", ("John",), conn=conn, commit=False)
            execute_query("UPDATE accounts SET balance = balance - 100 WHERE user_id = %s", (1,), conn=conn, commit=False)
            # The transaction will be committed if no exceptions occur
    """
    conn = None
    try:
        pool = get_db_pool(connection_type)
        conn = pool.get_connection()
        conn.start_transaction()
        yield conn
        conn.commit()
    except Exception as e:
        if conn and conn.is_connected():
            conn.rollback()
        raise DatabaseError(f"Transaction failed: {e}")
    finally:
        if conn and conn.is_connected():
            conn.close()

def execute_query(
    query: str, 
    params: Optional[Union[Dict, Tuple]] = None, 
    *, 
    fetch: bool = True,
    lastrowid: bool = False,
    commit: bool = True,
    connection_type: Literal['default', 'root'] = 'default',
    conn: Optional[connection.MySQLConnection] = None,
    transactional: bool = False
) -> Union[List[Dict[str, Any]], int, None]:
    """Execute a single SQL query.
    
    Args:
        query: SQL query to execute
        params: Parameters for the query
        fetch: Whether to fetch results
        lastrowid: Whether to return the last inserted row ID
        commit: Whether to commit the transaction (only applies when conn is None)
        connection_type: Type of connection ('default' or 'root')
        conn: Existing database connection to use (for transactions)
        transactional: If True, ensures the query is part of a transaction
        
    Returns:
        Union[List[Dict], int, None]: Query results, last inserted ID, or None
        
    Raises:
        DatabaseError: If there's an error executing the query
        
    Note:
        When using transactions, pass the connection object and set commit=False
        for all queries except the last one in the transaction.
    """
    # Handle connection management
    if conn is None:
        if transactional:
            raise DatabaseError("No transaction context provided for transactional query")
        # Get a new connection if none provided
        with get_connection(connection_type) as conn:
            return _execute_with_connection(
                conn, query, params, fetch, lastrowid, commit, connection_type
            )
    else:
        # Use the provided connection
        return _execute_with_connection(
            conn, query, params, fetch, lastrowid, commit, connection_type
        )

def _execute_with_connection(
    conn: connection.MySQLConnection,
    query: str,
    params: Optional[Union[Dict, Tuple]] = None,
    fetch: bool = True,
    lastrowid: bool = False,
    commit: bool = True,
    connection_type: str = 'default'
) -> Union[List[Dict[str, Any]], int, None]:
    """Internal function to execute a query with an existing connection."""
    try:
        # Configure connection
        if conn.is_connected():
            conn.ping(reconnect=True, attempts=3, delay=5)
        else:
            raise DatabaseError("Database connection is not active")
            
        conn.raise_on_warnings = True
        
        # Use buffered cursor to prevent unread results
        with conn.cursor(dictionary=True, buffered=True) as cursor:
            try:
                cursor.execute(query, params or ())
                
                result = None
                if lastrowid:
                    result = cursor.lastrowid
                elif fetch:
                    result = cursor.fetchall()
                
                if commit:
                    conn.commit()
                    
                return result
                    
            except Error as e:
                if conn.is_connected():
                    conn.rollback()
                raise DatabaseError(f"Database error: {e}")
    except Error as e:
        raise DatabaseError(f"Connection error: {e}")

def execute_many(
    query: str, 
    params_list: List[Union[Dict, Tuple]],
    connection_type: Literal['default', 'root'] = 'default',
    conn: Optional[connection.MySQLConnection] = None,
    commit: bool = True
) -> None:
    """Execute the same query with multiple parameter sets as a single transaction.
    
    Note: This function always uses a transaction to ensure all operations
    complete successfully or none at all.
    
    Args:
        query: SQL query to execute
        params_list: List of parameter sets
        connection_type: Type of connection ('default' or 'root')
        conn: Existing database connection to use (for transactions)
        commit: Whether to commit the transaction (only applies when conn is None)
        
    Raises:
        DatabaseError: If there's an error executing any of the queries
    """
    close_conn = False
    if conn is None:
        conn = get_connection(connection_type)
        conn = conn.__enter__()
        close_conn = True
    
    try:
        # Configure connection
        conn.ping(reconnect=True, attempts=3, delay=5)
        conn.raise_on_warnings = True
        
        # Use buffered cursor to prevent unread results
        with conn.cursor(dictionary=True, buffered=True) as cursor:
            try:
                # Execute all queries in a transaction
                cursor.executemany(query, params_list)
                if commit and close_conn:
                    conn.commit()
                
            except Error as e:
                if conn.is_connected():
                    conn.rollback()
                raise DatabaseError(f"Database error in execute_many: {e}")
    finally:
        if close_conn and conn and conn.is_connected():
            conn.close()
