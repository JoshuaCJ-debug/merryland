import { h, ComponentType } from 'preact';
import { Suspense, lazy } from 'preact/compat';
import { Routes, Route, Navigate, useLocation } from 'react-router-dom';
import type { JSX } from 'preact';

// Type declarations for Preact JSX
declare module 'preact' {
  namespace JSX {
    interface IntrinsicElements {
      [elemName: string]: any;
    }
  }
}

// Type for lazy-loaded components
type LazyComponent = {
  default: ComponentType<any>;
};

// Components
import NavBar from './components/NavBar';
import Loading from './components/Loading';
import { isAuthenticated } from './auth';
import { AdminRoute, TeacherRoute, StudentRoute, ParentRoute } from './components/RoleBasedRoute';

// Lazy load page components with proper typing
const lazyLoad = <T extends ComponentType<any>>(factory: () => Promise<{ default: T }>) => 
  lazy(factory as () => Promise<{ default: ComponentType<any> }>);

// Type for route elements
type RouteElementProps = {
  element: JSX.Element;
  roles?: string | string[];
  isPublic?: boolean;
};

const Login = lazyLoad(() => import('./pages/Login'));
const Register = lazyLoad(() => import('./pages/Register'));
const Dashboard = lazyLoad(() => import('./pages/Dashboard'));
const Students = lazyLoad(() => import('./pages/Students'));
const StudentDetails = lazyLoad(() => import('./pages/StudentDetails'));
const Teachers = lazyLoad(() => import('./pages/Teachers'));
const TeacherDetails = lazyLoad(() => import('./pages/TeacherDetails'));
const Classes = lazyLoad(() => import('./pages/Classes'));
const ClassDetails = lazyLoad(() => import('./pages/ClassDetails'));
const Subjects = lazyLoad(() => import('./pages/Subjects'));
const SubjectDetails = lazyLoad(() => import('./pages/SubjectDetails'));
const Exams = lazyLoad(() => import('./pages/Exams'));
const ExamDetails = lazyLoad(() => import('./pages/ExamDetails'));
const AttendancePage = lazyLoad(() => import('./pages/AttendancePage'));
const TeacherSubjects = lazyLoad(() => import('./pages/TeacherSubjects'));
const Health = lazyLoad(() => import('./pages/Health'));
const TestLoadingPage = lazyLoad(() => import('./pages/TestLoadingPage'));

// Wrapper component for protected routes
const ProtectedRoute = ({ children }: { children: JSX.Element }) => {
  const location = useLocation();
  
  if (!isAuthenticated()) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }
  
  return children;
};

// Wrapper component for public-only routes
const PublicRoute = ({ children }: { children: JSX.Element }): JSX.Element => {
  const location = useLocation();
  
  if (isAuthenticated()) {
    // If user is already logged in, redirect to dashboard
    return <Navigate to="/dashboard" state={{ from: location }} replace />;
  }
  
  return children;
};

// Fallback component for unauthorized access
const Unauthorized = (): JSX.Element => (
  <div className="flex items-center justify-center min-h-screen bg-gray-100">
    <div className="text-center p-8 bg-white rounded-lg shadow-md">
      <h1 className="text-2xl font-bold text-red-600 mb-4">Access Denied</h1>
      <p className="text-gray-700 mb-6">You don't have permission to access this page.</p>
      <button
        onClick={() => window.history.back()}
        className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 transition-colors"
      >
        Go Back
      </button>
    </div>
  </div>
);

const App = (): JSX.Element => {
  return (
    <div className="min-h-screen bg-gray-50">
      <NavBar />
      <main className="container mx-auto px-4 py-6">
        <Suspense fallback={<Loading />}>
          <Routes>
            {/* Public Routes */}
            <Route path="/login" element={
              <PublicRoute>
                <Login />
              </PublicRoute>
            } />
            <Route path="/register" element={
              <PublicRoute>
                <Register />
              </PublicRoute>
            } />
            <Route path="/unauthorized" element={<Unauthorized />} />

            {/* Protected Routes */}
            <Route path="/" element={
              <ProtectedRoute>
                <Dashboard />
              </ProtectedRoute>
            } />

            <Route path="/dashboard" element={
              <ProtectedRoute>
                <Dashboard />
              </ProtectedRoute>
            } />

            {/* Teacher & Admin Routes */}
            <Route path="/students" element={
              <ProtectedRoute>
                <TeacherRoute element={Students} />
              </ProtectedRoute>
            } />

            <Route path="/students/:id" element={
              <ProtectedRoute>
                <TeacherRoute element={StudentDetails} />
              </ProtectedRoute>
            } />

            {/* Admin Only Routes */}
            <Route path="/teachers" element={
              <ProtectedRoute>
                <AdminRoute element={Teachers} />
              </ProtectedRoute>
            } />

            <Route path="/teachers/:id" element={
              <ProtectedRoute>
                <AdminRoute element={TeacherDetails} />
              </ProtectedRoute>
            } />

            <Route path="/classes" element={
              <ProtectedRoute>
                <TeacherRoute element={Classes} />
              </ProtectedRoute>
            } />

            <Route path="/classes/:id" element={
              <ProtectedRoute>
                <TeacherRoute element={ClassDetails} />
              </ProtectedRoute>
            } />

            <Route path="/subjects" element={
              <ProtectedRoute>
                <TeacherRoute element={Subjects} />
              </ProtectedRoute>
            } />

            <Route path="/subjects/:id" element={
              <ProtectedRoute>
                <TeacherRoute element={SubjectDetails} />
              </ProtectedRoute>
            } />

            <Route path="/exams" element={
              <ProtectedRoute>
                <TeacherRoute element={Exams} />
              </ProtectedRoute>
            } />

            <Route path="/exams/:id" element={
              <ProtectedRoute>
                <TeacherRoute element={ExamDetails} />
              </ProtectedRoute>
            } />

            <Route path="/attendance" element={
              <ProtectedRoute>
                <TeacherRoute element={AttendancePage} />
              </ProtectedRoute>
            } />

            <Route path="/teacher-subjects" element={
              <ProtectedRoute>
                <TeacherRoute element={TeacherSubjects} />
              </ProtectedRoute>
            } />

            <Route path="/health" element={
              <ProtectedRoute>
                <AdminRoute element={Health} />
              </ProtectedRoute>
            } />

            {/* Test route for loading component */}
            <Route path="/test-loading" element={
              <TestLoadingPage />
            } />

            {/* 404 Not Found */}
            <Route path="*" element={
              <div className="text-center py-10">
                <h1 className="text-4xl font-bold text-gray-800">404</h1>
                <p className="text-xl text-gray-600 mt-2">Page not found</p>
              </div>
            } />
          </Routes>
        </Suspense>
      </main>
    </div>
  );
};

export default App;