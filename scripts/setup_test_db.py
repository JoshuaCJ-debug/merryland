#!/usr/bin/env python3
"""
Script to set up the test database.
Run this before running tests to ensure the test database exists and has the correct permissions.
"""
import os
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

# Import after path is set
from app.config import Config
from database import get_connection, DatabaseError

def create_test_database():
    """Create the test database and user with proper permissions."""
    # Initialize config with test settings
    config = Config()
    
    # Get test database configuration
    test_config = {
        'host': config.TEST_DB_CONFIG['host'],
        'port': config.TEST_DB_CONFIG['port'],
        'database': config.TEST_DB_CONFIG['database'],
        'user': config.TEST_DB_CONFIG['user'],
        'password': config.TEST_DB_CONFIG['password']
    }
    
    try:
        # Use root connection for setup
        with get_connection(connection_type='root') as conn:
            cursor = conn.cursor()
            
            # Create test database if it doesn't exist
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{test_config['database']}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
            
            # Create test user if it doesn't exist
            cursor.execute(
                "CREATE USER IF NOT EXISTS %s@'%%' IDENTIFIED BY %s",
                (test_config['user'], test_config['password'])
            )
        
            # Grant privileges
            cursor.execute(
                f"GRANT ALL PRIVILEGES ON `{test_config['database']}`.* TO %s@'%%'",
                (test_config['user'],)
            )
            cursor.execute("FLUSH PRIVILEGES")
            
            print(f"Test database '{test_config['database']}' and user '{test_config['user']}' created/updated successfully.")
            
    except DatabaseError as err:
        print(f"Error setting up test database: {err}")
        sys.exit(1)
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

if __name__ == "__main__":
    create_test_database()
