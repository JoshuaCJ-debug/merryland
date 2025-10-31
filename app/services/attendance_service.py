"""Service for handling attendance-related business logic."""

from typing import Dict, List, Optional, Any, Tuple
from datetime import date, datetime
from ..models.attendance import Attendance
from ..models.student import Student
from ..models.class_model import Class
from ..models.subject import Subject
from ..models.user import User
from .base_service import BaseService, ServiceError
from database import execute_query, DatabaseError

class AttendanceService(BaseService[Attendance]):
    """Service for handling attendance-related operations."""
    
    def __init__(self):
        super().__init__(Attendance)
    
    def create_attendance(self, data: Dict[str, Any]) -> Attendance:
        """Create a new attendance record with validation."""
        # Validate required fields
        required = ['student_id', 'class_id', 'date', 'status', 'recorded_by']
        for field in required:
            if field not in data:
                raise ServiceError(f"{field.replace('_', ' ').title()} is required", 400)
        
        # Validate student and class existence
        if not Student.get_by_id(data['student_id']):
            raise ServiceError("Student not found", 404)
        if not Class.get_by_id(data['class_id']):
            raise ServiceError("Class not found", 404)
        if not self._is_student_in_class(data['student_id'], data['class_id']):
            raise ServiceError("Student is not in this class", 400)
        
        # Check for duplicate attendance
        if self._attendance_exists(data['student_id'], data['class_id'], data['date'], data.get('session', 'full_day')):
            raise ServiceError("Attendance already recorded for this session", 400)
        
        try:
            return self.create(data)
        except DatabaseError as e:
            raise ServiceError(f"Error creating attendance: {str(e)}", 500)
    
    def bulk_create_attendance(self, data: Dict[str, Any]) -> Tuple[int, int]:
        """Create multiple attendance records at once."""
        if 'attendance_data' not in data or not data['attendance_data']:
            raise ServiceError("No attendance data provided", 400)
        
        # Validate class and subject (if provided)
        class_ = Class.get_by_id(data['class_id'])
        if not class_:
            raise ServiceError("Class not found", 404)
            
        subject = None
        if 'subject_id' in data and data['subject_id']:
            subject = Subject.get_by_id(data['subject_id'])
            if not subject:
                raise ServiceError("Subject not found", 404)
        
        success_count = 0
        error_count = 0
        
        for record in data['attendance_data']:
            try:
                attendance_data = {
                    'student_id': record.get('student_id'),
                    'class_id': data['class_id'],
                    'date': data['date'],
                    'status': record.get('status', 'absent'),
                    'session': data.get('session', 'full_day'),
                    'subject_id': data.get('subject_id'),
                    'recorded_by': data.get('recorded_by'),
                    'remarks': record.get('remarks')
                }
                
                # Validate required fields
                if not all(attendance_data[k] is not None for k in ['student_id', 'status']):
                    error_count += 1
                    continue
                
                # Skip if attendance already exists
                if self._attendance_exists(
                    attendance_data['student_id'],
                    attendance_data['class_id'],
                    attendance_data['date'],
                    attendance_data['session']
                ):
                    error_count += 1
                    continue
                
                # Create the attendance record
                self.create(attendance_data)
                success_count += 1
                
            except Exception as e:
                error_count += 1
                continue
        
        return success_count, error_count
    
    def get_class_attendance(
        self,
        class_id: int,
        start_date: date = None,
        end_date: date = None,
        subject_id: int = None,
        session: str = None
    ) -> List[Dict[str, Any]]:
        """Get attendance records for a class with optional date range and filters."""
        try:
            query = """
                SELECT a.*, s.first_name, s.last_name, s.admission_number,
                       u.first_name as recorded_by_first_name, u.last_name as recorded_by_last_name
                FROM attendance a
                JOIN students s ON a.student_id = s.student_id
                LEFT JOIN users u ON a.recorded_by = u.user_id
                WHERE a.class_id = %s
            """
            params = [class_id]
            
            # Add date filters
            if start_date:
                query += " AND a.date >= %s"
                params.append(start_date)
            if end_date:
                query += " AND a.date <= %s"
                params.append(end_date)
            
            # Add subject filter
            if subject_id:
                query += " AND (a.subject_id = %s OR a.subject_id IS NULL)"
                params.append(subject_id)
            
            # Add session filter
            if session:
                query += " AND a.session = %s"
                params.append(session)
            
            query += " ORDER BY a.date DESC, s.last_name, s.first_name"
            
            return execute_query(query, tuple(params))
            
        except DatabaseError as e:
            raise ServiceError(f"Error retrieving attendance: {str(e)}", 500)
    
    def get_student_attendance(
        self,
        student_id: int,
        start_date: date = None,
        end_date: date = None,
        subject_id: int = None
    ) -> List[Dict[str, Any]]:
        """Get attendance records for a student with optional date range and filters."""
        try:
            query = """
                SELECT a.*, c.class_name, s.subject_name,
                       u.first_name as recorded_by_first_name, u.last_name as recorded_by_last_name
                FROM attendance a
                LEFT JOIN classes c ON a.class_id = c.class_id
                LEFT JOIN subjects s ON a.subject_id = s.subject_id
                LEFT JOIN users u ON a.recorded_by = u.user_id
                WHERE a.student_id = %s
            """
            params = [student_id]
            
            # Add date filters
            if start_date:
                query += " AND a.date >= %s"
                params.append(start_date)
            if end_date:
                query += " AND a.date <= %s"
                params.append(end_date)
            
            # Add subject filter
            if subject_id:
                query += " AND a.subject_id = %s"
                params.append(subject_id)
            
            query += " ORDER BY a.date DESC"
            
            return execute_query(query, tuple(params))
            
        except DatabaseError as e:
            raise ServiceError(f"Error retrieving student attendance: {str(e)}", 500)
    
    def get_attendance_summary(
        self,
        class_id: int,
        start_date: date = None,
        end_date: date = None,
        subject_id: int = None
    ) -> Dict[str, Any]:
        """Get attendance summary statistics for a class."""
        try:
            # Get all students in the class
            students = Student.query.filter_by(class_id=class_id).all()
            if not students:
                return {"total_students": 0, "summary": {}}
            
            # Build date range if not provided
            if not start_date or not end_date:
                end_date = date.today()
                start_date = end_date.replace(day=1)  # Current month by default
            
            # Get all attendance records for the class in the date range
            query = """
                SELECT student_id, status, COUNT(*) as count
                FROM attendance
                WHERE class_id = %s AND date BETWEEN %s AND %s
            """
            params = [class_id, start_date, end_date]
            
            if subject_id:
                query += " AND subject_id = %s"
                params.append(subject_id)
            
            query += " GROUP BY student_id, status"
            
            records = execute_query(query, tuple(params))
            
            # Process the data
            summary = {
                "class_id": class_id,
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat(),
                "total_students": len(students),
                "attendance_summary": {},
                "by_status": {},
                "by_student": {}
            }
            
            # Initialize by_status counters
            statuses = ["present", "absent", "late", "excused"]
            for status in statuses:
                summary["by_status"][status] = 0
            
            # Process attendance records
            student_data = {}
            for student in students:
                student_data[student.student_id] = {
                    "student_id": student.student_id,
                    "student_name": f"{student.first_name} {student.last_name}",
                    "present": 0,
                    "absent": 0,
                    "late": 0,
                    "excused": 0,
                    "total_days": 0
                }
            
            for record in records:
                student_id = record['student_id']
                status = record['status']
                count = record['count']
                
                if student_id in student_data and status in statuses:
                    student_data[student_id][status] = count
                    student_data[student_id]['total_days'] += count
                    summary["by_status"][status] += count
            
            # Calculate attendance percentages
            total_days = (end_date - start_date).days + 1
            for student_id, data in student_data.items():
                data['attendance_percentage'] = (
                    (data['present'] + data['excused']) / total_days * 100
                ) if total_days > 0 else 0
                
                summary["by_student"][student_id] = data
            
            # Calculate overall statistics
            total_attendance = sum(summary["by_status"].values())
            summary["overall_attendance"] = {
                "present": summary["by_status"]["present"],
                "absent": summary["by_status"]["absent"],
                "late": summary["by_status"]["late"],
                "excused": summary["by_status"]["excused"],
                "total": total_attendance,
                "attendance_percentage": (
                    (summary["by_status"]["present"] + summary["by_status"]["excused"]) /
                    total_attendance * 100 if total_attendance > 0 else 0
                )
            }
            
            return summary
            
        except Exception as e:
            raise ServiceError(f"Error generating attendance summary: {str(e)}", 500)
    
    def _is_student_in_class(self, student_id: int, class_id: int) -> bool:
        """Check if a student is enrolled in a class."""
        try:
            query = """
                SELECT 1 FROM student_classes 
                WHERE student_id = %s AND class_id = %s
                AND (end_date IS NULL OR end_date >= CURRENT_DATE)
            """
            result = execute_query(query, (student_id, class_id))
            return len(result) > 0
        except DatabaseError:
            return False
    
    def _attendance_exists(
        self, 
        student_id: int, 
        class_id: int, 
        date: date, 
        session: str = 'full_day'
    ) -> bool:
        """Check if an attendance record already exists for the given criteria."""
        try:
            query = """
                SELECT 1 FROM attendance
                WHERE student_id = %s 
                AND class_id = %s 
                AND date = %s 
                AND session = %s
            """
            result = execute_query(
                query, 
                (student_id, class_id, date, session)
            )
            return len(result) > 0
        except DatabaseError:
            return False
