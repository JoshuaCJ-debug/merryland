"""
Migration script to create the results table and remove exam-related tables.
"""
import sys
import os
from pathlib import Path

# Add the project root to the Python path
project_root = str(Path(__file__).parent.parent)
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Set up Flask app context
from flask import Flask
from database import execute_query, transaction

def create_app():
    """Create a Flask app for the migration."""
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_mapping(
        DB_CONFIG={
            'host': os.getenv('DB_HOST', 'localhost'),
            'port': int(os.getenv('DB_PORT', 3306)),
            'user': os.getenv('DB_USER', 'root'),
            'password': os.getenv('DB_PASSWORD', ''),
            'database': os.getenv('DB_NAME', 'school_management')
        },
        DB_ROOT_CONFIG={
            'host': os.getenv('DB_HOST', 'localhost'),
            'port': int(os.getenv('DB_PORT', 3306)),
            'user': os.getenv('DB_ROOT_USER', 'root'),
            'password': os.getenv('DB_ROOT_PASSWORD', ''),
            'database': os.getenv('DB_NAME', 'school_management')
        }
    )
    
    return app

def upgrade(app):
    """Run the migration by creating new tables and dropping old ones."""
    with app.app_context():
        with transaction():
            print("Dropping old exam-related tables...")
            # Drop old exam-related tables if they exist
            for table in ['exam_results', 'exam_schedules', 'exams']:
                execute_query(f"DROP TABLE IF EXISTS {table}", commit=False)
            
            print("Creating new results table...")
            # Create the new results table
            create_table_sql = """
            CREATE TABLE IF NOT EXISTS results (
                result_id INT AUTO_INCREMENT PRIMARY KEY,
                student_id INT NOT NULL,
                subject_id INT NOT NULL,
                term VARCHAR(20) NOT NULL,
                year INT NOT NULL,
                score DECIMAL(5,2) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP 
                              ON UPDATE CURRENT_TIMESTAMP,
                UNIQUE KEY unique_student_subject_term_year (
                    student_id, subject_id, term, year
                ),
                FOREIGN KEY (student_id) REFERENCES students(student_id) 
                    ON DELETE CASCADE,
                FOREIGN KEY (subject_id) REFERENCES subjects(subject_id)
                    ON DELETE CASCADE,
                INDEX idx_student (student_id),
                INDEX idx_subject (subject_id),
                INDEX idx_term_year (term, year)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """
            
            execute_query(create_table_sql, commit=False)
            print("✓ Successfully created results table and removed old exam tables")

def downgrade(app):
    """Revert the migration by dropping the results table.
    
    Note: This will not restore the old exam tables. You would need to restore
    them from a backup.
    """
    with app.app_context():
        with transaction():
            print("Dropping results table...")
            execute_query("DROP TABLE IF EXISTS results", commit=False)
            print("✓ Dropped results table.")
            print("Note: Old exam tables need to be restored from backup.")

if __name__ == "__main__":
    app = create_app()
    
    # Check command line arguments
    import argparse
    parser = argparse.ArgumentParser(description='Database migration tool')
    parser.add_argument('--down', action='store_true', help='Run the downgrade migration')
    args = parser.parse_args()
    
    try:
        if args.down:
            print("Running migration: DOWNGRADE")
            downgrade(app)
        else:
            print("Running migration: UPGRADE")
            upgrade(app)
        print("Migration completed successfully!")
    except Exception as e:
        print(f"Migration failed: {str(e)}")
        sys.exit(1)
