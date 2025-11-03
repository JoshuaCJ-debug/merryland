import React, { Suspense, lazy } from "react";
import { Routes, Route, Navigate } from "react-router-dom";
import NavBar from "./components/NavBar";
import { getToken } from "./auth";

// Lazy load page components
const Login = lazy(() => import("./pages/Login"));
const Register = lazy(() => import("./pages/Register"));
const Dashboard = lazy(() => import("./pages/Dashboard"));
const Students = lazy(() => import("./pages/Students"));
const StudentDetails = lazy(() => import("./pages/StudentDetails"));
const Teachers = lazy(() => import("./pages/Teachers"));
const TeacherDetails = lazy(() => import("./pages/TeacherDetails"));
const Classes = lazy(() => import("./pages/Classes"));
const ClassDetails = lazy(() => import("./pages/ClassDetails"));
const Subjects = lazy(() => import("./pages/Subjects"));
const SubjectDetails = lazy(() => import("./pages/SubjectDetails"));
const Exams = lazy(() => import("./pages/Exams"));
const ExamDetails = lazy(() => import("./pages/ExamDetails"));
const AttendancePage = lazy(() => import("./pages/AttendancePage"));
const TeacherSubjects = lazy(() => import("./pages/TeacherSubjects"));
const Health = lazy(() => import("./pages/Health"));

const PrivateRoute: React.FC<{ children: JSX.Element }> = ({ children }) => {
  return getToken() ? children : <Navigate to="/login" replace />;
};

export default function App() {
  return (
    <div>
      <NavBar />
      <main style={{ padding: 20 }}>
        <Suspense fallback={<div>Loading...</div>}>
          <Routes>
            <Route path="/login" element={<Login />} />
            <Route path="/register" element={<Register />} />
            <Route
              path="/"
              element={
                <PrivateRoute>
                  <Dashboard />
                </PrivateRoute>
              }
            />
            <Route
              path="/students"
              element={
                <PrivateRoute>
                  <Students />
                </PrivateRoute>
              }
            />
            <Route
              path="/students/:id"
              element={
                <PrivateRoute>
                  <StudentDetails />
                </PrivateRoute>
              }
            />
            <Route
              path="/teachers"
              element={
                <PrivateRoute>
                  <Teachers />
                </PrivateRoute>
              }
            />
            <Route
              path="/teachers/:id"
              element={
                <PrivateRoute>
                  <TeacherDetails />
                </PrivateRoute>
              }
            />
            <Route
              path="/classes"
              element={
                <PrivateRoute>
                  <Classes />
                </PrivateRoute>
              }
            />
            <Route
              path="/classes/:id"
              element={
                <PrivateRoute>
                  <ClassDetails />
                </PrivateRoute>
              }
            />
            <Route
              path="/subjects"
              element={
                <PrivateRoute>
                  <Subjects />
                </PrivateRoute>
              }
            />
            <Route
              path="/subjects/:id"
              element={
                <PrivateRoute>
                  <SubjectDetails />
                </PrivateRoute>
              }
            />
            <Route
              path="/exams"
              element={
                <PrivateRoute>
                  <Exams />
                </PrivateRoute>
              }
            />
            <Route
              path="/exams/:id"
              element={
                <PrivateRoute>
                  <ExamDetails />
                </PrivateRoute>
              }
            />
            <Route
              path="/attendance"
              element={
                <PrivateRoute>
                  <AttendancePage />
                </PrivateRoute>
              }
            />
            <Route
              path="/teacher-subjects"
              element={
                <PrivateRoute>
                  <TeacherSubjects />
                </PrivateRoute>
              }
            />
            <Route
              path="/health"
              element={
                <PrivateRoute>
                  <Health />
                </PrivateRoute>
              }
            />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </Suspense>
      </main>
    </div>
  );
}