export type UserRole = 'admin' | 'teacher' | 'student' | 'headteacher';

export interface User {
  id: number;
  username: string;
  email: string;
  role: UserRole;
  related_id?: number;
  first_name?: string;
  last_name?: string;
  is_active: boolean;
}

// Define route permissions - which roles can access which routes
export const routePermissions: Record<string, UserRole[]> = {
  '/dashboard': ['admin', 'teacher', 'student', 'headteacher'],
  '/students': ['admin', 'teacher'],
  '/teachers': ['admin'],
  '/classes': ['admin', 'teacher'],
  '/subjects': ['admin', 'teacher'],
  '/results': ['admin', 'teacher'],
  '/attendance': ['admin', 'teacher'],
  '/profile': ['admin', 'teacher', 'student', 'headteacher'],
  '/settings': ['admin'],
  '/health': ['admin'],
};

// Default route for each role after login
export const defaultRoutes: Record<UserRole, string> = {
  admin: '/dashboard',
  teacher: '/dashboard',
  student: '/dashboard',
  headteacher: '/dashboard',
};

// Navigation items based on role
export const getNavItems = (role: UserRole) => {
  const commonItems = [
    { path: '/dashboard', label: 'Dashboard' },
    { path: '/profile', label: 'My Profile' },
  ];

  const roleSpecificItems = {
    admin: [
      { path: '/students', label: 'Students' },
      { path: '/teachers', label: 'Teachers' },
      { path: '/classes', label: 'Classes' },
      { path: '/subjects', label: 'Subjects' },
      { path: '/results', label: 'Results' },
      { path: '/attendance', label: 'Attendance' },
      { path: '/settings', label: 'Settings' },
    ],
    teacher: [
      { path: '/students', label: 'My Students' },
      { path: '/classes', label: 'My Classes' },
      { path: '/subjects', label: 'My Subjects' },
      { path: '/attendance', label: 'Record Attendance' },
    ],
    student: [
      { path: '/my-classes', label: 'My Classes' },
      { path: '/my-grades', label: 'My Grades' },
      { path: '/my-attendance', label: 'My Attendance' },
    ],
    headteacher: [
      { path: '/teachers', label: 'Teachers' },
      { path: '/classes', label: 'Classes' },
      { path: '/attendance', label: 'Attendance' },
      { path: '/reports', label: 'Reports' },
    ],
  };

  return [...commonItems, ...(roleSpecificItems[role] || [])];
};
