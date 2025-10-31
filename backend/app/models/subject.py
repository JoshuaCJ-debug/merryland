from datetime import datetime
from typing import List, Optional, Dict, Any
from .base_model import BaseModel
from database import execute_query, DatabaseError

class Subject(BaseModel):
    """Model representing a subject in the school"""
    
    TABLE_NAME = 'subjects'
    
    def __init__(self, **kwargs):
        self.subject_id = kwargs.get('subject_id')
        self.subject_name = kwargs.get('subject_name')
        self.subject_code = kwargs.get('subject_code')
        self.level_id = kwargs.get('level_id')
        self.is_core = kwargs.get('is_core', True)
        self.created_at = kwargs.get('created_at')
        self.updated_at = kwargs.get('updated_at')
        
        # Lazy-loaded relationships
        self._level = None
        self._teachers = None
    
    @property
    def level(self) -> 'Level':
        """Get the level this subject belongs to"""
        if not self._level and self.level_id:
            from .level import Level
            self._level = Level.get_by_id(self.level_id)
        return self._level
    
    def get_teachers(self, academic_year: str = None) -> List[Dict[str, Any]]:
        """Get all teachers who teach this subject"""
        if self._teachers is None:
            try:
                query = """
                    SELECT t.*, ts.academic_year
                    FROM teachers t
                    JOIN teacher_subjects ts ON t.teacher_id = ts.teacher_id
                    WHERE ts.subject_id = %s
                """
                params = [self.subject_id]
                
                if academic_year:
                    query += " AND ts.academic_year = %s"
                    params.append(academic_year)
                
                query += " ORDER BY t.first_name, t.last_name"
                
                rows = execute_query(query, tuple(params), fetch=True)
                self._teachers = rows
            except DatabaseError as e:
                raise DatabaseError(f"Error getting subject teachers: {str(e)}")
        return self._teachers
    
    def get_classes(self, academic_year: str = None) -> List[Dict[str, Any]]:
        """Get all classes that have this subject"""
        try:
            query = """
                SELECT c.*, l.level_name
                FROM classes c
                JOIN levels l ON c.level_id = l.level_id
                WHERE c.level_id = %s
            """
            params = [self.level_id]
            
            if academic_year:
                query += " AND c.academic_year = %s"
                params.append(academic_year)
            
            query += " ORDER BY c.class_name"
            
            rows = execute_query(query, tuple(params), fetch=True)
            return rows
        except DatabaseError as e:
            raise DatabaseError(f"Error getting subject classes: {str(e)}")
    
    def to_dict(self, include_relationships: bool = False) -> Dict[str, Any]:
        """Convert the model to a dictionary"""
        result = {
            'subject_id': self.subject_id,
            'subject_name': self.subject_name,
            'subject_code': self.subject_code,
            'level_id': self.level_id,
            'is_core': self.is_core,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        if include_relationships:
            if self._level:
                result['level'] = self._level.to_dict()
            result['teachers'] = self.get_teachers()
            
        return result
    
    @classmethod
    def get_by_code(cls, code: str) -> Optional['Subject']:
        """Get a subject by its code"""
        try:
            rows = execute_query(
                f"SELECT * FROM {cls.TABLE_NAME} WHERE subject_code = %s",
                (code,),
                fetch=True
            )
            return cls._row_to_model(rows[0]) if rows else None
        except DatabaseError as e:
            raise DatabaseError(f"Error getting subject by code: {str(e)}")
    
    @classmethod
    def search(cls, query: str, level_id: int = None, limit: int = 50) -> List['Subject']:
        """Search for subjects by name or code"""
        try:
            search_term = f"%{query}%"
            sql = f"""
                SELECT * FROM {cls.TABLE_NAME} 
                WHERE (subject_name LIKE %s OR subject_code LIKE %s)
            """
            params = [search_term, search_term]
            
            if level_id:
                sql += " AND level_id = %s"
                params.append(level_id)
            
            sql += " ORDER BY subject_name LIMIT %s"
            params.append(limit)
            
            rows = execute_query(sql, tuple(params), fetch=True)
            return [cls._row_to_model(row) for row in rows]
        except DatabaseError as e:
            raise DatabaseError(f"Error searching subjects: {str(e)}")
    
    @classmethod
    def get_core_subjects(cls, level_id: int = None) -> List['Subject']:
        """Get all core subjects, optionally filtered by level"""
        try:
            query = f"SELECT * FROM {cls.TABLE_NAME} WHERE is_core = TRUE"
            params = []
            
            if level_id:
                query += " AND level_id = %s"
                params.append(level_id)
            
            query += " ORDER BY subject_name"
            
            rows = execute_query(query, tuple(params), fetch=True)
            return [cls._row_to_model(row) for row in rows]
        except DatabaseError as e:
            raise DatabaseError(f"Error getting core subjects: {str(e)}")
