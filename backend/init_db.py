#!/usr/bin/env python3
"""
Database initialization script for Merryland High Schools Entebbe

Creates the database and its tables, then seeds the default levels and the
admin account. Follows DATABASE_TYPE, so it works against PostgreSQL (the
default) and MySQL.

The DDL below is written in MySQL's dialect and converted with to_postgres()
when the target is PostgreSQL. Note that PostgreSQL has no equivalent of
MySQL's ON UPDATE CURRENT_TIMESTAMP, so updated_at is only set on insert
unless the application updates it.
"""
import re
import sys
import os
from datetime import datetime
import mysql.connector
from mysql.connector import Error
from app.config import Config

try:
    import psycopg2
    from psycopg2 import sql as pg_sql
    POSTGRESQL_AVAILABLE = True
except ImportError:
    POSTGRESQL_AVAILABLE = False

# Initialize config
config = Config()
IS_POSTGRES = config.DATABASE_TYPE == 'postgres'

def get_db_connection(use_root=False):
    """Create and return a MySQL database connection

    Args:
        use_root: If True, use root credentials for admin operations
    """
    try:
        if use_root:
            return mysql.connector.connect(
                host=config.DB_ROOT_CONFIG['host'],
                port=config.DB_ROOT_CONFIG['port'],
                user=config.DB_ROOT_CONFIG['user'],
                password=config.DB_ROOT_CONFIG['password'],
                database=config.DB_ROOT_CONFIG.get('database')
            )
        else:
            return mysql.connector.connect(
                host=config.DB_CONFIG['host'],
                port=config.DB_CONFIG['port'],
                user=config.DB_CONFIG['user'],
                password=config.DB_CONFIG['password'],
                database=config.DB_CONFIG['database']
            )
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        sys.exit(1)

def get_postgres_connection(database):
    """Create and return a PostgreSQL connection to the given database."""
    if not POSTGRESQL_AVAILABLE:
        print("psycopg2 is not installed. Install with: pip install psycopg2-binary")
        sys.exit(1)

    db_config = config.DB_CONFIG
    try:
        return psycopg2.connect(
            host=db_config['host'],
            port=db_config['port'],
            user=db_config['user'],
            password=db_config['password'],
            dbname=database,
            sslmode=db_config.get('sslmode', 'prefer'),
            connect_timeout=db_config.get('conn_timeout', 60)
        )
    except psycopg2.Error as e:
        print(f"Error connecting to PostgreSQL: {e}")
        sys.exit(1)

def execute_sql_file(cursor, filename):
    """Execute SQL commands from a file"""
    try:
        with open(filename, 'r') as file:
            sql_commands = file.read().split(';')
            
            for command in sql_commands:
                if command.strip():
                    cursor.execute(command)
                    
    except Error as e:
        print(f"Error executing {filename}: {e}")
        raise

def create_database():
    """Create the database if it doesn't exist"""
    if IS_POSTGRES:
        return create_postgres_database()

    try:
        print("Connecting to database server...")
        # Use root connection for database creation with context manager
        with get_db_connection(use_root=True) as conn:
            cursor = conn.cursor()
            
            # Check if database exists
            cursor.execute("SHOW DATABASES LIKE %s", (config.DB_CONFIG['database'],))
            if cursor.fetchone():
                print(f"Database '{config.DB_CONFIG['database']}' already exists.")
                return
                
            # Create database
            print(f"Creating database '{config.DB_CONFIG['database']}'...")
            cursor.execute(
                f"CREATE DATABASE {config.DB_CONFIG['database']} "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
            
            # Create application user and grant privileges
            print(f"Creating database user '{config.DB_CONFIG['user']}'...")
            cursor.execute(
                "CREATE USER IF NOT EXISTS %s@'%%' IDENTIFIED BY %s",
                (config.DB_CONFIG['user'], config.DB_CONFIG['password'])
            )
            cursor.execute(
                f"GRANT ALL PRIVILEGES ON {config.DB_CONFIG['database']}.* TO %s@'%%'",
                (config.DB_CONFIG['user'],)
            )
            cursor.execute("FLUSH PRIVILEGES")
            
            print("Database setup completed successfully.")
            
    except Error as e:
        print(f"Error setting up database: {e}")
        sys.exit(1)

def create_postgres_database():
    """Create the database on a PostgreSQL server if it doesn't exist.

    Connects to the server's maintenance database first, since the target
    database may not exist yet, and runs CREATE DATABASE outside a transaction.
    """
    target = config.DB_CONFIG['database']
    print(f"Connecting to PostgreSQL at "
          f"{config.DB_CONFIG['host']}:{config.DB_CONFIG['port']}...")

    conn = get_postgres_connection('postgres')
    conn.autocommit = True
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT 1 FROM pg_database WHERE datname = %s", (target,))
            if cursor.fetchone():
                print(f"Database '{target}' already exists.")
                return

            print(f"Creating database '{target}'...")
            cursor.execute(
                pg_sql.SQL("CREATE DATABASE {}").format(pg_sql.Identifier(target))
            )
            print("Database setup completed successfully.")
    except psycopg2.Error as e:
        print(f"Error setting up database: {e}")
        sys.exit(1)
    finally:
        conn.close()

def to_postgres(statement):
    """Rewrite the MySQL dialect used in TABLE_STATEMENTS for PostgreSQL."""
    statement = re.sub(r"INT\s+PRIMARY KEY\s+AUTO_INCREMENT", "SERIAL PRIMARY KEY", statement)
    statement = re.sub(r"\s+ON UPDATE CURRENT_TIMESTAMP", "", statement)
    statement = re.sub(r"ENUM\([^)]*\)", "VARCHAR(20)", statement)
    statement = re.sub(r"\s+COMMENT\s+'[^']*'", "", statement)
    statement = re.sub(r"\bDATETIME\b", "TIMESTAMP", statement)
    statement = re.sub(r"CREATE INDEX\s+(?!IF NOT EXISTS)", "CREATE INDEX IF NOT EXISTS ", statement)
    statement = re.sub(r"SET FOREIGN_KEY_CHECKS\s*=\s*\d+;?", "", statement)
    return statement.strip()

# Schema. Written in MySQL syntax; to_postgres() adapts it for PostgreSQL.
TABLE_STATEMENTS = [
"""
CREATE TABLE IF NOT EXISTS levels (
    level_id INT PRIMARY KEY AUTO_INCREMENT,
    level_name VARCHAR(20) NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
)
""",
"""
CREATE TABLE IF NOT EXISTS classes (
    class_id INT PRIMARY KEY AUTO_INCREMENT,
    class_name VARCHAR(50) NOT NULL,
    level_id INT,
    academic_year VARCHAR(20),
    class_teacher_id INT,
    capacity INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (level_id) REFERENCES levels(level_id) ON DELETE SET NULL
)
""",
"""
CREATE TABLE IF NOT EXISTS subjects (
    subject_id INT PRIMARY KEY AUTO_INCREMENT,
    subject_name VARCHAR(100) NOT NULL,
    subject_code VARCHAR(20) UNIQUE,
    level_id INT,
    is_core BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (level_id) REFERENCES levels(level_id) ON DELETE CASCADE
)
""",
"""
CREATE TABLE IF NOT EXISTS teachers (
    teacher_id INT PRIMARY KEY AUTO_INCREMENT,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    gender ENUM('Male', 'Female', 'Other'),
    date_of_birth DATE,
    email VARCHAR(100) UNIQUE,
    phone_number VARCHAR(20),
    address TEXT,
    qualification TEXT,
    date_joined DATE,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
)
""",
"""
CREATE TABLE IF NOT EXISTS teacher_subjects (
    teacher_id INT,
    subject_id INT,
    level_id INT,
    academic_year VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (teacher_id, subject_id, level_id, academic_year),
    FOREIGN KEY (teacher_id) REFERENCES teachers(teacher_id) ON DELETE CASCADE,
    FOREIGN KEY (subject_id) REFERENCES subjects(subject_id) ON DELETE CASCADE,
    FOREIGN KEY (level_id) REFERENCES levels(level_id) ON DELETE CASCADE
)
""",
"""
CREATE TABLE IF NOT EXISTS students (
    student_id INT PRIMARY KEY AUTO_INCREMENT,
    admission_number VARCHAR(20) UNIQUE,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    gender ENUM('Male', 'Female', 'Other'),
    date_of_birth DATE,
    blood_group VARCHAR(5),
    religion VARCHAR(30),
    email VARCHAR(100) UNIQUE,
    phone_number VARCHAR(20),
    address TEXT,
    city VARCHAR(50),
    state VARCHAR(50),
    country VARCHAR(50) DEFAULT 'Uganda',
    admission_date DATE,
    class_id INT,
    father_name VARCHAR(100),
    mother_name VARCHAR(100),
    father_phone VARCHAR(20),
    mother_phone VARCHAR(20),
    parent_email VARCHAR(100),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (class_id) REFERENCES classes(class_id) ON DELETE SET NULL
)
""",
"""
CREATE TABLE IF NOT EXISTS attendance (
    attendance_id INT PRIMARY KEY AUTO_INCREMENT,
    student_id INT,
    class_id INT,
    date DATE NOT NULL,
    status ENUM('Present', 'Absent', 'Late', 'Excused') NOT NULL,
    remarks TEXT,
    recorded_by INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
    FOREIGN KEY (class_id) REFERENCES classes(class_id) ON DELETE CASCADE,
    FOREIGN KEY (recorded_by) REFERENCES teachers(teacher_id) ON DELETE SET NULL
)
""",
"""
CREATE TABLE IF NOT EXISTS exams (
    exam_id INT PRIMARY KEY AUTO_INCREMENT,
    exam_name VARCHAR(100) NOT NULL,
    description TEXT,
    start_date DATE,
    end_date DATE,
    academic_year VARCHAR(20),
    is_published BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
)
""",
"""
CREATE TABLE IF NOT EXISTS exam_schedules (
    schedule_id INT PRIMARY KEY AUTO_INCREMENT,
    exam_id INT,
    subject_id INT,
    exam_date DATE,
    start_time TIME,
    end_time TIME,
    max_marks INT,
    passing_marks INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (exam_id) REFERENCES exams(exam_id) ON DELETE CASCADE,
    FOREIGN KEY (subject_id) REFERENCES subjects(subject_id) ON DELETE CASCADE
)
""",
"""
CREATE TABLE IF NOT EXISTS exam_results (
    result_id INT PRIMARY KEY AUTO_INCREMENT,
    student_id INT,
    exam_schedule_id INT,
    marks_obtained DECIMAL(5,2),
    grade VARCHAR(5),
    remarks TEXT,
    recorded_by INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
    FOREIGN KEY (exam_schedule_id) REFERENCES exam_schedules(schedule_id) ON DELETE CASCADE,
    FOREIGN KEY (recorded_by) REFERENCES teachers(teacher_id) ON DELETE SET NULL
)
""",
"""
CREATE TABLE IF NOT EXISTS users (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('admin', 'teacher', 'student', 'headteacher') NOT NULL,
    related_id INT COMMENT 'ID from teachers, students, or headteachers table based on role',
    last_login DATETIME,
    is_active BOOLEAN DEFAULT TRUE,
    reset_token VARCHAR(100),
    reset_token_expires DATETIME,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
)
""",
# Add indexes for better performance
"""
CREATE INDEX idx_student_class ON students(class_id);
""",
"""
CREATE INDEX idx_attendance_student_date ON attendance(student_id, date);
""",
"""
CREATE INDEX idx_exam_results_student ON exam_results(student_id);
"""
]

def seed_default_data(cursor):
    """Insert the default levels and admin account when they are missing."""
    # Insert default levels (O-Level and A-Level)
    cursor.execute("SELECT COUNT(*) FROM levels")
    if cursor.fetchone()[0] == 0:
        cursor.execute("""
            INSERT INTO levels (level_name, description) VALUES 
            ('O-Level', 'Ordinary Level (S1-S4)'),
            ('A-Level', 'Advanced Level (S5-S6)')
        """)
    
    # Insert admin user if not exists
    cursor.execute("SELECT COUNT(*) FROM users WHERE username = 'admin'")
    if cursor.fetchone()[0] == 0:
        from werkzeug.security import generate_password_hash
        admin_pass = generate_password_hash('admin@123#')
        cursor.execute("""
            INSERT INTO users (username, email, password_hash, role, is_active)
            VALUES ('admin', 'admin@merryland.ac.ug', %s, 'admin', TRUE)
        """, (admin_pass,))

def create_tables():
    """Create all necessary tables"""
    if IS_POSTGRES:
        return create_postgres_tables()

    print("Creating database tables...")
    
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Enable foreign key checks
        cursor.execute("SET FOREIGN_KEY_CHECKS=1")
        
        print("Creating tables...")
        for table_sql in TABLE_STATEMENTS:
            cursor.execute(table_sql)
        
        # Insert default data
        print("Inserting default data...")
        seed_default_data(cursor)
        
        conn.commit()
        print("Database setup completed successfully!")
        
        # No need to explicitly close cursor or connection when using context manager

def create_postgres_tables():
    """Create every table and the seed rows on PostgreSQL."""
    print("Creating database tables...")

    conn = get_postgres_connection(config.DB_CONFIG['database'])
    try:
        with conn.cursor() as cursor:
            print("Creating tables...")
            for table_sql in TABLE_STATEMENTS:
                statement = to_postgres(table_sql)
                if statement:
                    cursor.execute(statement)

            print("Inserting default data...")
            seed_default_data(cursor)

        conn.commit()
        print("Database setup completed successfully!")
    except psycopg2.Error as e:
        conn.rollback()
        print(f"Error creating tables: {e}")
        sys.exit(1)
    finally:
        conn.close()

if __name__ == "__main__":
    print("Starting database setup...")
    try:
        create_database()
        create_tables()
        print("\nDatabase setup completed successfully!")
    except Exception as e:
        print(f"\nError during database setup: {e}")
        sys.exit(1)
