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
import { AdminRoute, TeacherRoute, StudentRoute } from './components/RoleBasedRoute';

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
const Results = lazyLoad(() => import('./pages/Results'));
const ResultDetails = lazyLoad(() => import('./pages/ResultDetails'));
const StudentDetails = lazyLoad(() => import('./pages/StudentDetails'));
const Teachers = lazyLoad(() => import('./pages/Teachers'));
const TeacherDetails = lazyLoad(() => import('./pages/TeacherDetails'));
const Classes = lazyLoad(() => import('./pages/Classes'));
const ClassDetails = lazyLoad(() => import('./pages/ClassDetails'));
const Subjects = lazyLoad(() => import('./pages/Subjects'));
const SubjectDetails = lazyLoad(() => import('./pages/SubjectDetails'));
const AttendancePage = lazyLoad(() => import('./pages/AttendancePage'));
const TeacherSubjects = lazyLoad(() => import('./pages/TeacherSubjects'));
const Health = lazyLoad(() => import('./pages/Health'));
const TestLoadingPage = lazyLoad(() => import('./pages/TestLoadingPage'));

// Wrapper component for protected routes
const ProtectedRoute = ({ children }: { children: React.ReactNode }) => {
  const location = useLocation();
  
  if (!isAuthenticated()) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  return <>{children}</>;
};

// Wrapper component for public-only routes
const PublicRoute = ({ children }: { children: React.ReactNode }) => {
  const location = useLocation();
  
  if (isAuthenticated()) {
    // If user is already logged in, redirect to dashboard
    return <Navigate to="/dashboard" state={{ from: location }} replace />;
  }

  return <>{children}</>;
};

// Fallback component for unauthorized access
const Unauthorized = () => (
  <div className="flex items-center justify-center min-h-screen bg-gray-100">
    <div className="p-8 bg-white rounded-lg shadow-md text-center">
      <h1 className="text-2xl font-bold text-red-600 mb-4">Unauthorized Access</h1>
      <p className="mb-6">You don't have permission to view this page.</p>
      <button 
        onClick={() => window.history.back()}
        className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 transition-colors"
      >
        Go Back
      </button>
    </div>
  </div>
);

// Create wrapper components for all routes to avoid JSX type issues
const LoginRoute = () => (
  <PublicRoute>
    <Login />
  </PublicRoute>
);

const RegisterRoute = () => (
  <PublicRoute>
    <Register />
  </PublicRoute>
);

const DashboardRoute = () => (
  <ProtectedRoute>
    <Dashboard />
  </ProtectedRoute>
);

const StudentsRoute = () => (
  <ProtectedRoute>
    <TeacherRoute element={Students} />
  </ProtectedRoute>
);

const StudentDetailsRoute = () => (
  <ProtectedRoute>
    <TeacherRoute element={StudentDetails} />
  </ProtectedRoute>
);

const TeachersRoute = () => (
  <ProtectedRoute>
    <AdminRoute element={Teachers} />
  </ProtectedRoute>
);

const TeacherDetailsRoute = () => (
  <ProtectedRoute>
    <AdminRoute element={TeacherDetails} />
  </ProtectedRoute>
);

const ClassesRoute = () => (
  <ProtectedRoute>
    <TeacherRoute element={Classes} />
  </ProtectedRoute>
);

const ClassDetailsRoute = () => (
  <ProtectedRoute>
    <TeacherRoute element={ClassDetails} />
  </ProtectedRoute>
);

const SubjectsRoute = () => (
  <ProtectedRoute>
    <TeacherRoute element={Subjects} />
  </ProtectedRoute>
);

const SubjectDetailsRoute = () => (
  <ProtectedRoute>
    <TeacherRoute element={SubjectDetails} />
  </ProtectedRoute>
);

const ResultsRoute = () => (
  <ProtectedRoute>
    <TeacherRoute element={Results} />
  </ProtectedRoute>
);

const ResultDetailsRoute = () => (
  <ProtectedRoute>
    <TeacherRoute element={ResultDetails} />
  </ProtectedRoute>
);


const AttendanceRoute = () => (
  <ProtectedRoute>
    <TeacherRoute element={AttendancePage} />
  </ProtectedRoute>
);

const TeacherSubjectsRoute = () => (
  <ProtectedRoute>
    <TeacherRoute element={TeacherSubjects} />
  </ProtectedRoute>
);

const HealthRoute = () => (
  <ProtectedRoute>
    <TeacherRoute element={Health} />
  </ProtectedRoute>
);

const TestLoadingRoute = () => (
  <ProtectedRoute>
    <TeacherRoute element={TestLoadingPage} />
  </ProtectedRoute>
);

const App = () => {
  return (
    <div className="min-h-screen bg-gray-50">
      <NavBar />
      <main className="container mx-auto px-4 py-6">
        <Suspense fallback={<Loading />}>
          <Routes>
            {/* Public Routes */}
            <Route path="/login" element={<LoginRoute />} />
            <Route path="/register" element={<RegisterRoute />} />
            <Route path="/unauthorized" element={<Unauthorized />} />

            {/* Protected Routes */}
            <Route path="/" element={<DashboardRoute />} />
            <Route path="/dashboard" element={<DashboardRoute />} />

            {/* Teacher & Admin Routes */}
            <Route path="/students" element={<StudentsRoute />} />
            <Route path="/students/:id" element={<StudentDetailsRoute />} />

            {/* Admin Only Routes */}
            <Route path="/teachers" element={<TeachersRoute />} />
            <Route path="/teachers/:id" element={<TeacherDetailsRoute />} />

            <Route path="/classes" element={<ClassesRoute />} />
            <Route path="/classes/:id" element={<ClassDetailsRoute />} />

            <Route path="/subjects" element={<SubjectsRoute />} />
            <Route path="/subjects/:id" element={<SubjectDetailsRoute />} />

            <Route path="/results" element={<ResultsRoute />} />
            <Route path="/results/:id" element={<ResultDetailsRoute />} />

            <Route path="/attendance" element={<AttendanceRoute />} />
            <Route path="/teacher-subjects" element={<TeacherSubjectsRoute />} />
            <Route path="/health" element={<HealthRoute />} />
            <Route path="/test-loading" element={<TestLoadingRoute />} />

            {/* Fallback route */}
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </Suspense>
      </main>
    </div>
  );
};

export default App;
