import unittest
from unittest.mock import patch, MagicMock

from app.authorization.policies import RoleHierarchy, AuthorizationPolicy
from app.authorization.decorators import role_required, admin_required, headteacher_required, teacher_required, student_required
from app.auth.exceptions import UnauthorizedError, ForbiddenError

class TestRoleHierarchy(unittest.TestCase):
    def setUp(self):
        self.hierarchy = {
            'admin': [],
            'headteacher': ['teacher', 'student'],
            'teacher': ['student'],
            'student': []
        }
        self.role_hierarchy = RoleHierarchy(self.hierarchy)
    
    def test_get_inherited_roles(self):
        self.assertEqual(
            self.role_hierarchy.get_inherited_roles('headteacher'),
            {'headteacher', 'teacher', 'student'}
        )
        self.assertEqual(
            self.role_hierarchy.get_inherited_roles('teacher'),
            {'teacher', 'student'}
        )
        self.assertEqual(
            self.role_hierarchy.get_inherited_roles('student'),
            {'student'}
        )
    
    def test_has_any_role(self):
        self.assertTrue(
            self.role_hierarchy.has_any_role(
                ['headteacher'], 
                ['teacher']
            )
        )
        self.assertFalse(
            self.role_hierarchy.has_any_role(
                ['student'],
                ['teacher']
            )
        )
    
    def test_has_all_roles(self):
        self.assertTrue(
            self.role_hierarchy.has_all_roles(
                ['headteacher'],
                ['teacher', 'student']
            )
        )
        self.assertFalse(
            self.role_hierarchy.has_all_roles(
                ['teacher'],
                ['headteacher', 'student']
            )
        )
    
    def test_get_highest_role(self):
        self.assertEqual(
            self.role_hierarchy.get_highest_role(['headteacher', 'student']),
            'headteacher'
        )
        self.assertEqual(
            self.role_hierarchy.get_highest_role(['teacher', 'student']),
            'teacher'
        )


class TestAuthorizationPolicy(unittest.TestCase):
    def setUp(self):
        self.hierarchy = {
            'admin': [],
            'headteacher': ['teacher', 'student'],
            'teacher': ['student'],
            'student': []
        }
        self.role_hierarchy = RoleHierarchy(self.hierarchy)
    
    def test_is_authorized_any_role(self):
        policy = AuthorizationPolicy(
            ['teacher', 'admin'],
            require_all=False,
            role_hierarchy=self.role_hierarchy
        )
        
        # Headteacher has teacher role
        self.assertTrue(policy.is_authorized(['headteacher']))
        # Admin has admin role
        self.assertTrue(policy.is_authorized(['admin']))
        # Student doesn't have required roles
        self.assertFalse(policy.is_authorized(['student']))
    
    def test_is_authorized_all_roles(self):
        policy = AuthorizationPolicy(
            ['teacher', 'student'],
            require_all=True,
            role_hierarchy=self.role_hierarchy
        )
        
        # Headteacher has both teacher and student roles
        self.assertTrue(policy.is_authorized(['headteacher']))
        # Teacher has student role through inheritance
        self.assertTrue(policy.is_authorized(['teacher']))
        # Student only has student role
        self.assertFalse(policy.is_authorized(['student']))


class TestRoleDecorators(unittest.TestCase):
    @patch('app.authorization.decorators.get_user_roles')
    def test_admin_required(self, mock_get_user_roles):
        mock_get_user_roles.return_value = ['admin']
        
        @admin_required
        def test_func():
            return "success"
            
        self.assertEqual(test_func(), "success")
    
    @patch('app.authorization.decorators.get_user_roles')
    def test_headteacher_required(self, mock_get_user_roles):
        mock_get_user_roles.return_value = ['headteacher']
        
        @headteacher_required
        def test_func():
            return "success"
            
        self.assertEqual(test_func(), "success")
    
    @patch('app.authorization.decorators.get_user_roles')
    def test_teacher_required(self, mock_get_user_roles):
        mock_get_user_roles.return_value = ['teacher']
        
        @teacher_required
        def test_func():
            return "success"
            
        self.assertEqual(test_func(), "success")
    
    @patch('app.authorization.decorators.get_user_roles')
    def test_student_required(self, mock_get_user_roles):
        mock_get_user_roles.return_value = ['student']
        
        @student_required
        def test_func():
            return "success"
            
        self.assertEqual(test_func(), "success")
    
    @patch('app.authorization.decorators.get_user_roles')
    def test_role_required_unauthorized(self, mock_get_user_roles):
        mock_get_user_roles.return_value = ['student']
        
        @role_required('admin')
        def test_func():
            return "success"
            
        with self.assertRaises(ForbiddenError):
            test_func()


if __name__ == '__main__':
    unittest.main()
