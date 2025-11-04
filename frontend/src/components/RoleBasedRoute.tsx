import { h, ComponentType } from 'preact';
import { Navigate, useLocation } from 'react-router-dom';
import { UserRole } from '../types/auth';
import { hasRole, isAuthenticated } from '../auth';

// Type declarations for Preact JSX
declare module 'preact' {
  namespace JSX {
    interface IntrinsicElements {
      [elemName: string]: any;
    }
  }
}

interface RoleBasedRouteProps {
  element: ComponentType<any>;
  requiredRoles?: UserRole | UserRole[];
  children?: JSX.Element | JSX.Element[];
}

export const RoleBasedRoute = ({
  element: Element,
  requiredRoles = [],
  children,
  ...rest
}: RoleBasedRouteProps) => {
  const location = useLocation();
  
  // If not authenticated, redirect to login
  if (!isAuthenticated()) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  // If roles are specified, check if user has any of the required roles
  if (Array.isArray(requiredRoles) ? requiredRoles.length > 0 : requiredRoles) {
    if (!hasRole(requiredRoles)) {
      return <Navigate to="/unauthorized" replace />;
    }
  }

  // Render the element with children
  return <Element {...rest}>{children}</Element>;
};

// Helper components for common role-based routes
type RoleBasedRouteComponentProps = Omit<RoleBasedRouteProps, 'requiredRoles'>;

export const AdminRoute = (props: RoleBasedRouteComponentProps) => (
  <RoleBasedRoute requiredRoles="admin" {...props} />
);

export const TeacherRoute = (props: RoleBasedRouteComponentProps) => (
  <RoleBasedRoute requiredRoles={['admin', 'teacher']} {...props} />
);

export const StudentRoute = (props: RoleBasedRouteComponentProps) => (
  <RoleBasedRoute requiredRoles={['admin', 'teacher', 'student']} {...props} />
);

export const HeadteacherRoute = (props: RoleBasedRouteComponentProps) => (
  <RoleBasedRoute requiredRoles={['admin', 'headteacher']} {...props} />
);
