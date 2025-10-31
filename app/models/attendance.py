from datetime import datetime, date
from typing import List, Dict, Any, Optional, Tuple
from .base_model import BaseModel
from database import execute_query, DatabaseError

class Attendance(BaseModel):
    """Model representing student attendance"""
    
    TABLE_NAME = 'attendance'
    
    def __init__(self, **kwargs):
        self.attendance_id = kwargs.get('attendance_id')
        self.student_id = kwargs.get('student_id')
        self.class_id = kwargs.get('class_id')
        self.date = kwargs.get('date')
        self.status = kwargs.get('status')  # Present, Absent, Late, Excused
        self.remarks = kwargs.get('remarks')
        self.recorded_by = kwargs.get('recorded_by')
        self.created_at = kwargs.get('created_at')
        self.updated_at = kwargs.get('updated_at')
        
        # Lazy-loaded relationships
        self._student = None
        self._class = None
        self._recorded_by_teacher = None
    
    @property
    def student(self) -> 'Student':
        """Get the student for this attendance record"""
        if not self._student and self.student_id:
            from .student import Student
            self._student = Student.get_by_id(self.student_id)
        return self._student
    
    @property
    def class_info(self) -> 'Class':
        """Get the class for this attendance record"""
        if not self._class and self.class_id:
            from .class_model import Class
            self._class = Class.get_by_id(self.class_id)
        return self._class
    
    @property
    def recorded_by_teacher(self) -> 'Teacher':
        """Get the teacher who recorded this attendance"""
        if not self._recorded_by_teacher and self.recorded_by:
            from .teacher import Teacher
            self._recorded_by_teacher = Teacher.get_by_id(self.recorded_by)
        return self._recorded_by_teacher
    
    def to_dict(self, include_relationships: bool = False) -> Dict[str, Any]:
        """Convert the model to a dictionary"""
        result = {
            'attendance_id': self.attendance_id,
            'student_id': self.student_id,
            'class_id': self.class_id,
            'date': self.date.isoformat() if self.date else None,
            'status': self.status,
            'remarks': self.remarks,
            'recorded_by': self.recorded_by,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        if include_relationships:
            if self._student:
                result['student'] = self._student.to_dict()
            if self._class:
                result['class_info'] = self._class.to_dict()
            if self._recorded_by_teacher:
                result['recorded_by_teacher'] = self._recorded_by_teacher.to_dict()
                
        return result
    
    @classmethod
    def mark_attendance(
        cls, 
        class_id: int, 
        date: date, 
        attendance_data: List[Dict[str, Any]], 
        recorded_by: int
    ) -> bool:
        """Mark attendance for multiple students in a class
        
        Args:
            class_id: ID of the class
            date: Date of attendance
            attendance_data: List of attendance records
            recorded_by: ID of the user recording the attendance
            
        Returns:
            bool: True if attendance was marked successfully
            
        Raises:
            DatabaseError: If there's an error recording attendance
        """
        try:
            # Delete existing attendance for this class and date
            execute_query(
                """
                DELETE FROM attendance 
                WHERE class_id = %s AND date = %s
                """,
                (class_id, date),
                transactional=True
            )
            
            # Insert new attendance records using execute_many for better performance
            if attendance_data:
                query = """
                    INSERT INTO attendance 
                    (student_id, class_id, date, status, remarks, recorded_by)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """
                values = [
                    (
                        record['student_id'],
                        class_id,
                        date,
                        record['status'],
                        record.get('remarks'),
                        recorded_by
                    )
                    for record in attendance_data
                ]
                
                execute_many(query, values)
                
            return True
            
        except Exception as e:
            raise DatabaseError(f"Error marking attendance: {str(e)}")
    
    @classmethod
    def get_class_attendance(
        cls, 
        class_id: int, 
        start_date: date = None, 
        end_date: date = None
    ) -> List[Dict[str, Any]]:
        """Get attendance for a class within a date range"""
        try:
            query = """
                SELECT a.*, s.first_name, s.last_name, s.admission_number
                FROM attendance a
                JOIN students s ON a.student_id = s.student_id
                WHERE a.class_id = %s
            """
            params = [class_id]
            
            if start_date and end_date:
                query += " AND a.date BETWEEN %s AND %s"
                params.extend([start_date, end_date])
            elif start_date:
                query += " AND a.date >= %s"
                params.append(start_date)
            elif end_date:
                query += " AND a.date <= %s"
                params.append(end_date)
            
            query += " ORDER BY a.date DESC, s.first_name, s.last_name"
            
            return execute_query(query, tuple(params), fetch=True)
            
        except DatabaseError as e:
            raise DatabaseError(f"Error getting class attendance: {str(e)}")
    
    @classmethod
    def get_student_attendance(
        cls, 
        student_id: int, 
        start_date: date = None, 
        end_date: date = None
    ) -> List[Dict[str, Any]]:
        """Get attendance for a student within a date range"""
        try:
            query = """
                SELECT a.*, c.class_name, t.first_name as teacher_first_name, 
                       t.last_name as teacher_last_name
                FROM attendance a
                JOIN classes c ON a.class_id = c.class_id
                LEFT JOIN teachers t ON a.recorded_by = t.teacher_id
                WHERE a.student_id = %s
            """
            params = [student_id]
            
            if start_date and end_date:
                query += " AND a.date BETWEEN %s AND %s"
                params.extend([start_date, end_date])
            elif start_date:
                query += " AND a.date >= %s"
                params.append(start_date)
            elif end_date:
                query += " AND a.date <= %s"
                params.append(end_date)
            
            query += " ORDER BY a.date DESC"
            
            return execute_query(query, tuple(params), fetch=True)
            
        except DatabaseError as e:
            raise DatabaseError(f"Error getting student attendance: {str(e)}")
    
    @classmethod
    def get_attendance_summary(
        cls, 
        class_id: int = None, 
        student_id: int = None,
        start_date: date = None, 
        end_date: date = None
    ) -> Dict[str, Any]:
        """Get attendance summary statistics"""
        try:
            if class_id:
                # Class attendance summary
                query = """
                    SELECT 
                        status,
                        COUNT(*) as count,
                        ROUND(COUNT(*) * 100.0 / (
                            SELECT COUNT(*) 
                            FROM attendance 
                            WHERE class_id = %s
                            AND (%s IS NULL OR date >= %s)
                            AND (%s IS NULL OR date <= %s)
                        ), 2) as percentage
                    FROM attendance
                    WHERE class_id = %s
                """
                params = [class_id, start_date, start_date, end_date, end_date, class_id]
                
                if start_date:
                    query += " AND date >= %s"
                    params.append(start_date)
                if end_date:
                    query += " AND date <= %s"
                    params.append(end_date)
                
                query += " GROUP BY status"
                
                rows = execute_query(query, tuple(params), fetch=True)
                
                # Get total count for percentage calculation
                total_query = """
                    SELECT COUNT(*) as total
                    FROM attendance
                    WHERE class_id = %s
                """
                total_params = [class_id]
                
                if start_date:
                    total_query += " AND date >= %s"
                    total_params.append(start_date)
                if end_date:
                    total_query += " AND date <= %s"
                    total_params.append(end_date)
                
                total_result = execute_query(total_query, tuple(total_params), fetch=True)
                total = total_result[0]['total'] if total_result else 0
                
                # Calculate percentages
                for row in rows:
                    row['percentage'] = round((row['count'] / total) * 100, 2) if total > 0 else 0
                
                return {
                    'total': total,
                    'by_status': rows,
                    'summary': {
                        'present': next((r['count'] for r in rows if r['status'] == 'Present'), 0),
                        'absent': next((r['count'] for r in rows if r['status'] == 'Absent'), 0),
                        'late': next((r['count'] for r in rows if r['status'] == 'Late'), 0),
                        'excused': next((r['count'] for r in rows if r['status'] == 'Excused'), 0)
                    }
                }
                
            elif student_id:
                # Student attendance summary
                query = """
                    SELECT 
                        status,
                        COUNT(*) as count,
                        ROUND(COUNT(*) * 100.0 / (
                            SELECT COUNT(*) 
                            FROM attendance 
                            WHERE student_id = %s
                            AND (%s IS NULL OR date >= %s)
                            AND (%s IS NULL OR date <= %s)
                        ), 2) as percentage
                    FROM attendance
                    WHERE student_id = %s
                """
                params = [student_id, start_date, start_date, end_date, end_date, student_id]
                
                if start_date:
                    query += " AND date >= %s"
                    params.append(start_date)
                if end_date:
                    query += " AND date <= %s"
                    params.append(end_date)
                
                query += " GROUP BY status"
                
                rows = execute_query(query, tuple(params), fetch=True)
                
                # Get total count for percentage calculation
                total_query = """
                    SELECT COUNT(*) as total
                    FROM attendance
                    WHERE student_id = %s
                """
                total_params = [student_id]
                
                if start_date:
                    total_query += " AND date >= %s"
                    total_params.append(start_date)
                if end_date:
                    total_query += " AND date <= %s"
                    total_params.append(end_date)
                
                total_result = execute_query(total_query, tuple(total_params), fetch=True)
                total = total_result[0]['total'] if total_result else 0
                
                # Calculate percentages
                for row in rows:
                    row['percentage'] = round((row['count'] / total) * 100, 2) if total > 0 else 0
                
                return {
                    'total': total,
                    'by_status': rows,
                    'attendance_rate': next(
                        (r['percentage'] for r in rows if r['status'] == 'Present'), 
                        0.0
                    )
                }
                
            else:
                raise ValueError("Either class_id or student_id must be provided")
                
        except DatabaseError as e:
            raise DatabaseError(f"Error getting attendance summary: {str(e)}")
