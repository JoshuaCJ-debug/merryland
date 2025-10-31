#!/usr/bin/env python3
"""
Migration to add first_name and last_name columns to users table
"""
import sys
import os

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import Flask app and database connection
from app import create_app
from database import get_connection, execute_query

def run_migration():
    """Run the migration to add name columns to users table"""
    try:
        # Use the connection as a context manager
        with get_connection() as conn:
            # Get a cursor
            cursor = conn.cursor()
            
            # Check if columns already exist
            cursor.execute("""
                SELECT COLUMN_NAME 
                FROM INFORMATION_SCHEMA.COLUMNS 
                WHERE TABLE_SCHEMA = DATABASE()
                AND TABLE_NAME = 'users' 
                AND COLUMN_NAME IN ('first_name', 'last_name')
            """)
            
            existing_columns = {row[0] for row in cursor.fetchall()}
            
            # Add first_name column if it doesn't exist
            if 'first_name' not in existing_columns:
                print("Adding first_name column to users table...")
                cursor.execute("""
                    ALTER TABLE users 
                    ADD COLUMN first_name VARCHAR(50) AFTER email
                """)
            
            # Add last_name column if it doesn't exist
            if 'last_name' not in existing_columns:
                print("Adding last_name column to users table...")
                cursor.execute("""
                    ALTER TABLE users 
                    ADD COLUMN last_name VARCHAR(50) AFTER first_name
                """)
            
            # Commit the changes
            conn.commit()
            print("Migration completed successfully.")
            
    except Exception as e:
        print(f"Error running migration: {e}")
        if conn and conn.in_transaction:
            conn.rollback()
        raise
    finally:
        if 'cursor' in locals():
            cursor.close()

if __name__ == "__main__":
    # Create and configure the Flask app
    app = create_app()
    
    # Run the migration within the application context
    with app.app_context():
        run_migration()
