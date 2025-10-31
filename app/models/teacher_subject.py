"""Model for teacher-subject relationship."""
from datetime import datetime
from .base_model import BaseModel
from database import execute_query, DatabaseError

class TeacherSubject(BaseModel):
    """Model representing the many-to-many relationship between teachers and subjects."""
    
    TABLE_NAME = 'teacher_subjects'
    
    def __init__(self, **kwargs):
        self.teacher_subject_id = kwargs.get('teacher_subject_id')
        self.teacher_id = kwargs.get('teacher_id')
        self.subject_id = kwargs.get('subject_id')
        self.is_primary = kwargs.get('is_primary', False)
        self.created_at = kwargs.get('created_at')
        self.updated_at = kwargs.get('updated_at')
    
    @classmethod
    def create_table(cls):
        """Create the teacher_subjects table if it doesn't exist."""
        try:
            execute_query(
                """
                CREATE TABLE IF NOT EXISTS teacher_subjects (
                    teacher_subject_id INT AUTO_INCREMENT PRIMARY KEY,
                    teacher_id INT NOT NULL,
                    subject_id INT NOT NULL,
                    is_primary BOOLEAN DEFAULT FALSE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP 
                                ON UPDATE CURRENT_TIMESTAMP,
                    UNIQUE KEY unique_teacher_subject (teacher_id, subject_id),
                    FOREIGN KEY (teacher_id) REFERENCES teachers(teacher_id) 
                        ON DELETE CASCADE,
                    FOREIGN KEY (subject_id) REFERENCES subjects(subject_id)
                        ON DELETE CASCADE,
                    INDEX idx_teacher (teacher_id),
                    INDEX idx_subject (subject_id)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
                """
            )
        except DatabaseError as e:
            raise DatabaseError(f"Error creating {cls.TABLE_NAME} table: {str(e)}")
    
    def save(self):
        """Save the teacher-subject relationship to the database."""
        if self.teacher_subject_id is None:
            # Insert new relationship
            query = """
                INSERT INTO teacher_subjects 
                (teacher_id, subject_id, is_primary)
                VALUES (%s, %s, %s)
            """
            params = (self.teacher_id, self.subject_id, self.is_primary)
            
            try:
                self.teacher_subject_id = execute_query(query, params, return_lastrowid=True)
            except DatabaseError as e:
                if 'duplicate' in str(e).lower():
                    raise ValueError("This teacher is already assigned to this subject.")
                raise DatabaseError(f"Error saving teacher-subject relationship: {str(e)}")
        else:
            # Update existing relationship
            query = """
                UPDATE teacher_subjects 
                SET teacher_id = %s, 
                    subject_id = %s, 
                    is_primary = %s,
                    updated_at = CURRENT_TIMESTAMP
                WHERE teacher_subject_id = %s
            """
            params = (self.teacher_id, self.subject_id, self.is_primary, self.teacher_subject_id)
            
            try:
                execute_query(query, params)
            except DatabaseError as e:
                if 'duplicate' in str(e).lower():
                    raise ValueError("This teacher is already assigned to this subject.")
                raise DatabaseError(f"Error updating teacher-subject relationship: {str(e)}")
        
        return self
    
    def delete(self):
        """Delete the teacher-subject relationship from the database."""
        if self.teacher_subject_id is None:
            return False
            
        try:
            execute_query(
                "DELETE FROM teacher_subjects WHERE teacher_subject_id = %s",
                (self.teacher_subject_id,)
            )
            return True
        except DatabaseError as e:
            raise DatabaseError(f"Error deleting teacher-subject relationship: {str(e)}")
    
    @classmethod
    def get_by_id(cls, teacher_subject_id):
        """Get a teacher-subject relationship by ID."""
        try:
            rows = execute_query(
                f"SELECT * FROM {cls.TABLE_NAME} WHERE teacher_subject_id = %s",
                (teacher_subject_id,),
                fetch=True
            )
            return cls._row_to_model(rows[0]) if rows else None
        except DatabaseError as e:
            raise DatabaseError(f"Error getting teacher-subject relationship: {str(e)}")
    
    @classmethod
    def get_by_teacher_and_subject(cls, teacher_id, subject_id):
        """Get a teacher-subject relationship by teacher_id and subject_id."""
        try:
            rows = execute_query(
                f"""
                SELECT * FROM {cls.TABLE_NAME} 
                WHERE teacher_id = %s AND subject_id = %s
                """,
                (teacher_id, subject_id),
                fetch=True
            )
            return cls._row_to_model(rows[0]) if rows else None
        except DatabaseError as e:
            raise DatabaseError(
                f"Error getting teacher-subject relationship: {str(e)}"
            )
    
    @classmethod
    def get_teachers_by_subject(cls, subject_id):
        """Get all teachers assigned to a subject."""
        try:
            rows = execute_query(
                """
                SELECT t.*, ts.is_primary
                FROM teachers t
                JOIN teacher_subjects ts ON t.teacher_id = ts.teacher_id
                WHERE ts.subject_id = %s
                ORDER BY ts.is_primary DESC, t.last_name, t.first_name
                """,
                (subject_id,),
                fetch=True
            )
            return [dict(row) for row in rows] if rows else []
        except DatabaseError as e:
            raise DatabaseError(
                f"Error getting teachers for subject: {str(e)}"
            )
    
    @classmethod
    def get_subjects_by_teacher(cls, teacher_id):
        """Get all subjects assigned to a teacher."""
        try:
            rows = execute_query(
                """
                SELECT s.*, ts.is_primary
                FROM subjects s
                JOIN teacher_subjects ts ON s.subject_id = ts.subject_id
                WHERE ts.teacher_id = %s
                ORDER BY ts.is_primary DESC, s.name
                """,
                (teacher_id,),
                fetch=True
            )
            return [dict(row) for row in rows] if rows else []
        except DatabaseError as e:
            raise DatabaseError(
                f"Error getting subjects for teacher: {str(e)}"
            )
    
    @classmethod
    def _row_to_model(cls, row):
        """Convert a database row to a TeacherSubject model instance."""
        if not row:
            return None
            
        return cls(
            teacher_subject_id=row.get('teacher_subject_id'),
            teacher_id=row.get('teacher_id'),
            subject_id=row.get('subject_id'),
            is_primary=bool(row.get('is_primary')),
            created_at=row.get('created_at'),
            updated_at=row.get('updated_at')
        )
    
    def to_dict(self):
        """Convert the model to a dictionary."""
        return {
            'teacher_subject_id': self.teacher_subject_id,
            'teacher_id': self.teacher_id,
            'subject_id': self.subject_id,
            'is_primary': self.is_primary,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
