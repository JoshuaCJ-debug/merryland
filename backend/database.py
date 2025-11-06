from typing import Any, Dict, List, Optional, Union, Tuple, Literal
from contextlib import contextmanager, ContextDecorator
from flask import current_app

# Import database drivers
try:
    import mysql.connector as mysql_driver
    from mysql.connector import pooling as mysql_pooling, Error as mysql_error, connection as mysql_connection
    MYSQL_AVAILABLE = True
except ImportError:
    MYSQL_AVAILABLE = False

try:
    import psycopg2 as pg_driver
    from psycopg2 import pool as pg_pooling, Error as pg_error, extensions as pg_extensions
    from psycopg2.extras import RealDictCursor
    POSTGRESQL_AVAILABLE = True
except ImportError:
    POSTGRESQL_AVAILABLE = False

# Connection pool cache
_connection_pools = {}

# Database type detection
def get_database_type() -> str:
    """Get the current database type from config."""
    from app.config import Config
    return Config.DATABASE_TYPE

def get_database_config(connection_type: Literal['default', 'root'] = 'default') -> Dict[str, Any]:
    """Get the appropriate database configuration based on DATABASE_TYPE.
    
    Args:
        connection_type: Type of connection ('default' or 'root')
        
    Returns:
        Dict containing database configuration
    """
    from app.config import Config
    
    if connection_type == 'root':
        if Config.DATABASE_TYPE == 'postgres':
            return Config.POSTGRESQL_DB_ROOT_CONFIG
        else:
            return Config.MYSQL_DB_ROOT_CONFIG
    else:
        if Config.DATABASE_TYPE == 'postgres':
            return Config.POSTGRESQL_DB_CONFIG
        else:
            return Config.MYSQL_DB_CONFIG

def get_db_pool(connection_type: Literal['default', 'root'] = 'default'):
    """Get or create a database connection pool.
    
    Args:
        connection_type: Type of connection ('default' or 'root')
        
    Returns:
        Connection pool object
    """
    db_type = get_database_type()
    cache_key = f"{db_type}_{connection_type}"
    
    if cache_key not in _connection_pools:
        # Get the appropriate database configuration
        db_config = get_database_config(connection_type)
            
        if db_type == 'postgres':
            if not POSTGRESQL_AVAILABLE:
                raise ImportError("psycopg2 is not installed. Install with: pip install psycopg2-binary")
            
            # PostgreSQL connection string
            conn_str = (
                f"host={db_config['host']} "
                f"port={db_config['port']} "
                f"dbname={db_config['database']} "
                f"user={db_config['user']} "
                f"password={db_config['password']} "
                f"sslmode={db_config.get('sslmode', 'require')}"
            )
            
            _connection_pools[cache_key] = pg_pooling.ThreadedConnectionPool(
                minconn=1,
                maxconn=10,
                dsn=conn_str  # ✅ Fixed: use 'dsn' instead of 'conninfo'
            )
        else:
            if not MYSQL_AVAILABLE:
                raise ImportError("mysql.connector is not installed. Install with: pip install mysql-connector-python")
            
            # MySQL connection pool
            _connection_pools[cache_key] = mysql_pooling.MySQLConnectionPool(
                pool_name=f"mypool_{connection_type}",
                pool_size=5,
                host=db_config['host'],
                port=db_config['port'],
                user=db_config['user'],
                password=db_config['password'],
                database=db_config['database'],
                autocommit=False
            )
        
    return _connection_pools[cache_key]

class DatabaseError(Exception):
    """Custom exception for database errors"""
    pass

@contextmanager
def get_connection(connection_type: Literal['default', 'root'] = 'default'):
    """Context manager for getting a database connection.
    
    Args:
        connection_type: Type of connection ('default' or 'root')
        
    Yields:
        Database connection object
        
    Raises:
        DatabaseError: If there's an error getting a connection
    """
    db_type = get_database_type()
    conn = None
    
    try:
        pool = get_db_pool(connection_type)
        
        if db_type == 'postgres':
            if not POSTGRESQL_AVAILABLE:
                raise ImportError("psycopg2 is not installed")
            
            conn = pool.getconn()
            # PostgreSQL connections are always valid, just check connection
            try:
                cursor = conn.cursor()
                cursor.execute("SELECT 1")
                cursor.close()
            except Exception:
                # Connection is invalid, get a new one
                pool.putconn(conn)
                conn = pool.getconn()
        else:
            if not MYSQL_AVAILABLE:
                raise ImportError("mysql.connector is not installed")
            
            conn = pool.get_connection()
            if conn.is_connected():
                conn.ping(reconnect=True, attempts=3, delay=5)
        
        yield conn
        
    except Exception as e:
        if db_type == 'postgres':
            if conn:
                try:
                    conn.rollback()
                except:
                    pass
        else:
            if conn and conn.is_connected():
                conn.rollback()
        raise DatabaseError(f"Failed to get {connection_type} database connection: {e}")
    finally:
        if conn:
            if db_type == 'postgres':
                pool.putconn(conn)
            else:
                if conn.is_connected():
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
        
        if get_database_type() == 'postgres':
            conn = pool.getconn()
            conn.autocommit = False
        else:
            conn = pool.get_connection()
            conn.start_transaction()
        
        yield conn
        conn.commit()
        
    except Exception as e:
        if conn:
            try:
                conn.rollback()
            except:
                pass
        raise DatabaseError(f"Transaction failed: {e}")
    finally:
        if conn:
            if get_database_type() == 'postgres':
                pool.putconn(conn)
            else:
                if conn.is_connected():
                    conn.close()

def _format_query_params(query: str, params: Optional[Union[Dict, Tuple]] = None) -> Tuple[str, Optional[Union[Dict, Tuple]]]:
    """Format query parameters for the current database type."""
    db_type = get_database_type()
    
    if params is None:
        return query, None
    
    if db_type == 'postgres':
        # Convert %s to %s (PostgreSQL uses the same format)
        return query, params
    else:
        # MySQL uses %s format (already correct)
        return query, params

def execute_query(
    query: str, 
    params: Optional[Union[Dict, Tuple]] = None, 
    *, 
    fetch: bool = True,
    lastrowid: bool = False,
    commit: bool = True,
    connection_type: Literal['default', 'root'] = 'default',
    conn: Optional[Any] = None,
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
    """
    db_type = get_database_type()
    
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
    conn: Any,
    query: str,
    params: Optional[Union[Dict, Tuple]] = None,
    fetch: bool = True,
    lastrowid: bool = False,
    commit: bool = True,
    connection_type: str = 'default'
) -> Union[List[Dict[str, Any]], int, None]:
    """Internal function to execute a query with an existing connection."""
    db_type = get_database_type()
    formatted_query, formatted_params = _format_query_params(query, params)
    
    try:
        if db_type == 'postgres':
            if not POSTGRESQL_AVAILABLE:
                raise ImportError("psycopg2 is not installed")
            
            # PostgreSQL execution
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(formatted_query, formatted_params or ())
                
                result = None
                if lastrowid:
                    result = cursor.lastrowid
                elif fetch:
                    result = cursor.fetchall()
                
                if commit and not conn.get_autocommit():
                    conn.commit()
                
                return result
                
        else:
            if not MYSQL_AVAILABLE:
                raise ImportError("mysql.connector is not installed")
            
            # MySQL execution
            if conn.is_connected():
                conn.ping(reconnect=True, attempts=3, delay=5)
            else:
                raise DatabaseError("Database connection is not active")
            
            conn.raise_on_warnings = True
            
            # Use buffered cursor to prevent unread results
            with conn.cursor(dictionary=True, buffered=True) as cursor:
                cursor.execute(formatted_query, formatted_params or ())
                
                result = None
                if lastrowid:
                    result = cursor.lastrowid
                elif fetch:
                    result = cursor.fetchall()
                
                if commit:
                    conn.commit()
                
                return result
                    
    except Exception as e:
        if db_type == 'postgres':
            if conn and not conn.get_autocommit():
                try:
                    conn.rollback()
                except:
                    pass
        else:
            if conn and conn.is_connected():
                conn.rollback()
        raise DatabaseError(f"Database error: {e}")

def execute_many(
    query: str, 
    params_list: List[Union[Dict, Tuple]],
    connection_type: Literal['default', 'root'] = 'default',
    conn: Optional[Any] = None,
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
    db_type = get_database_type()
    close_conn = False
    
    if conn is None:
        conn = get_connection(connection_type).__enter__()
        close_conn = True
    
    try:
        if db_type == 'postgres':
            if not POSTGRESQL_AVAILABLE:
                raise ImportError("psycopg2 is not installed")
            
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                for params in params_list:
                    cursor.execute(query, params or ())
        else:
            if not MYSQL_AVAILABLE:
                raise ImportError("mysql.connector is not installed")
            
            conn.ping(reconnect=True, attempts=3, delay=5)
            conn.raise_on_warnings = True
            
            with conn.cursor(dictionary=True, buffered=True) as cursor:
                cursor.executemany(query, params_list)
        
        if commit and close_conn:
            if db_type == 'postgres':
                conn.commit()
            else:
                conn.commit()
                
    except Exception as e:
        if db_type == 'postgres':
            if conn and not conn.get_autocommit():
                try:
                    conn.rollback()
                except:
                    pass
        else:
            if conn and conn.is_connected():
                conn.rollback()
        raise DatabaseError(f"Database error in execute_many: {e}")
    finally:
        if close_conn:
            if db_type == 'postgres':
                # For PostgreSQL, connection context manager handles cleanup
                pass
            else:
                if conn and conn.is_connected():
                    conn.close()

# Connection health check
def ping_connection(connection_type: Literal['default', 'root'] = 'default') -> bool:
    """Ping the database to check connection health.
    
    Args:
        connection_type: Type of connection to check
        
    Returns:
        bool: True if connection is healthy, False otherwise
    """
    try:
        pool = get_db_pool(connection_type)
        if get_database_type() == 'postgres':
            conn = pool.getconn()
            try:
                cursor = conn.cursor()
                cursor.execute("SELECT 1")
                cursor.close()
            except Exception:
                pass
            finally:
                pool.putconn(conn)
        else:
            conn = pool.get_connection()
            if conn.is_connected():
                conn.ping()
                conn.close()
            else:
                return False
        return True
    except Exception:
        return False

# Database info helper
def get_database_info() -> Dict[str, Any]:
    """Get information about the current database connection.
    
    Returns:
        Dict containing database type and connection info
    """
    db_type = get_database_type()
    db_config = get_database_config('default')
    
    return {
        'database_type': db_type,
        'host': db_config.get('host'),
        'port': db_config.get('port'),
        'user': db_config.get('user'),
        'database': db_config.get('database'),
        'available_drivers': {
            'mysql': MYSQL_AVAILABLE,
            'postgresql': POSTGRESQL_AVAILABLE
        }
    }
