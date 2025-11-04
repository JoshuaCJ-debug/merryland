"""Result model for student subject results."""
from datetime import datetime
from .base_model import BaseModel
from database import execute_query, DatabaseError

class Result(BaseModel):
    """Model representing a student's result for a subject in a term."""
    
    TABLE_NAME = 'results'
    
    def __init__(self, **kwargs):
        self.result_id = kwargs.get('result_id')
        self.student_id = kwargs.get('student_id')
        self.subject_id = kwargs.get('subject_id')
        self.term = kwargs.get('term')  # e.g., 'Term 1', 'Term 2', 'Term 3'
        self.year = kwargs.get('year')  # Academic year
        self.score = kwargs.get('score')  # DECIMAL(5,2)
        self.created_at = kwargs.get('created_at')
        self.updated_at = kwargs.get('updated_at')
        
        # Lazy-loaded relationships
        self._student = None
        self._subject = None

    @classmethod
    def create_table(cls):
        """Create the results table if it doesn't exist."""
        try:
            execute_query(
                """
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
                    UNIQUE KEY unique_student_subject_term_year (student_id, subject_id, term, year),
                    FOREIGN KEY (student_id) REFERENCES students(student_id) 
                        ON DELETE CASCADE,
                    FOREIGN KEY (subject_id) REFERENCES subjects(subject_id)
                        ON DELETE CASCADE,
                    INDEX idx_student (student_id),
                    INDEX idx_subject (subject_id),
                    INDEX idx_term_year (term, year)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
                """
            )
        except DatabaseError as e:
            raise DatabaseError(f"Error creating {cls.TABLE_NAME} table: {str(e)}")

    def save(self):
        """Save the result to the database."""
        if self.result_id is None:
            # Insert new result
            query = """
                INSERT INTO results 
                (student_id, subject_id, term, year, score)
                VALUES (%s, %s, %s, %s, %s)
            """
            params = (self.student_id, self.subject_id, self.term, self.year, self.score)
            
            try:
                self.result_id = execute_query(query, params, return_lastrowid=True)
            except DatabaseError as e:
                if 'duplicate' in str(e).lower():
                    raise ValueError("A result for this student, subject, and term already exists.")
                raise DatabaseError(f"Error saving result: {str(e)}")
        else:
            # Update existing result
            query = """
                UPDATE results 
                SET student_id = %s, 
                    subject_id = %s, 
                    term = %s,
                    year = %s,
                    score = %s,
                    updated_at = CURRENT_TIMESTAMP
                WHERE result_id = %s
            """
            params = (self.student_id, self.subject_id, self.term, self.year, 
                     self.score, self.result_id)
            
            try:
                execute_query(query, params)
            except DatabaseError as e:
                if 'duplicate' in str(e).lower():
                    raise ValueError("A result for this student, subject, and term already exists.")
                raise DatabaseError(f"Error updating result: {str(e)}")
        
        return self

    def delete(self):
        """Delete the result from the database."""
        if self.result_id is None:
            return False
            
        try:
            execute_query(
                "DELETE FROM results WHERE result_id = %s",
                (self.result_id,)
            )
            return True
        except DatabaseError as e:
            raise DatabaseError(f"Error deleting result: {str(e)}")

    @classmethod
    def get_by_id(cls, result_id):
        """Get a result by ID."""
        rows = execute_query(
            "SELECT * FROM results WHERE result_id = %s",
            (result_id,),
            fetch=True
        )
        return cls(**rows[0]) if rows else None

    @classmethod
    def get_student_results(cls, student_id, year=None, term=None):
        """Get all results for a student, optionally filtered by year and term."""
        query = """
            SELECT r.*, s.subject_name, s.subject_code
            FROM results r
            JOIN subjects s ON r.subject_id = s.subject_id
            WHERE r.student_id = %s
        """
        params = [student_id]
        
        if year:
            query += " AND r.year = %s"
            params.append(year)
        if term:
            query += " AND r.term = %s"
            params.append(term)
            
        query += " ORDER BY r.year DESC, r.term, s.subject_name"
        
        rows = execute_query(query, tuple(params), fetch=True)
        return [cls(**row) for row in rows]

    @classmethod
    def get_subject_results(cls, subject_id, year=None, term=None):
        """Get all results for a subject, optionally filtered by year and term."""
        query = """
            SELECT r.*, st.name as student_name, c.class_name
            FROM results r
            JOIN students st ON r.student_id = st.student_id
            JOIN classes c ON st.class_id = c.class_id
            WHERE r.subject_id = %s
        """
        params = [subject_id]
        
        if year:
            query += " AND r.year = %s"
            params.append(year)
        if term:
            query += " AND r.term = %s"
            params.append(term)
            
        query += " ORDER BY r.year DESC, r.term, st.name"
        
        return execute_query(query, tuple(params), fetch=True)

    def to_dict(self, include_related=False):
        """Convert the model to a dictionary."""
        result = {
            'result_id': self.result_id,
            'student_id': self.student_id,
            'subject_id': self.subject_id,
            'term': self.term,
            'year': self.year,
            'score': float(self.score) if self.score is not None else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        if include_related and hasattr(self, '_student') and self._student:
            result['student'] = self._student.to_dict()
        if include_related and hasattr(self, '_subject') and self._subject:
            result['subject'] = self._subject.to_dict()
            
        return result
