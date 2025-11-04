import { User, UserRole, routePermissions, defaultRoutes } from './types/auth';

export const TOKEN_KEY = "sms_access_token";
export const USER_KEY = "sms_user";

// Save authentication data to local storage
export function saveAuth(token: string, userData: User): void {
  try {
    localStorage.setItem(TOKEN_KEY, token);
    localStorage.setItem(USER_KEY, JSON.stringify(userData));
  } catch (error) {
    console.error('Error saving auth data:', error);
  }
}

// Get the authentication token
export function getToken(): string | null {
  if (typeof window === 'undefined') return null;
  return localStorage.getItem(TOKEN_KEY);
}

// Get the current user data
export function getUser(): User | null {
  if (typeof window === 'undefined') return null;
  
  try {
    const raw = localStorage.getItem(USER_KEY);
    return raw ? JSON.parse(raw) : null;
  } catch (error) {
    console.error('Error parsing user data:', error);
    return null;
  }
}

// Check if user has any of the required roles
export function hasRole(requiredRoles: UserRole | UserRole[]): boolean {
  const user = getUser();
  if (!user?.role) return false;
  
  const roles = Array.isArray(requiredRoles) ? requiredRoles : [requiredRoles];
  return roles.includes(user.role);
}

// Check if user has permission to access a specific route
export function hasRoutePermission(path: string): boolean {
  const user = getUser();
  if (!user?.role) return false;
  
  // Public routes that don't require specific roles
  const publicRoutes = ['/login', '/register', '/forgot-password', '/unauthorized'];
  if (publicRoutes.includes(path)) return true;
  
  // Allow access if the route doesn't have specific permissions
  if (!routePermissions[path]) return true;
  
  // Check if user's role has permission for this route
  return routePermissions[path].includes(user.role);
}

// Get the default route for the current user
export function getDefaultRoute(): string {
  const user = getUser();
  return user?.role ? defaultRoutes[user.role] : '/login';
}

// Clear authentication data and redirect to login
export function logout(): void {
  try {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(USER_KEY);
    window.location.href = '/login';
  } catch (error) {
    console.error('Error during logout:', error);
  }
}

// Check if user is authenticated
export function isAuthenticated(): boolean {
  return !!getToken();
}

// Get user's display name
export function getUserDisplayName(): string {
  const user = getUser();
  if (!user) return 'Guest';
  
  if (user.first_name && user.last_name) {
    return `${user.first_name} ${user.last_name}`.trim();
  }
  
  return user.username || user.email || 'User';
}