import React from "react";
import { Link } from "react-router-dom";
import { getUser, logout } from "../auth";

export default function NavBar() {
  const user = getUser();
  return (
    <nav className="nav">
      <div className="nav-left">
        <Link to="/">School Management</Link>
      </div>
      <div className="nav-right">
        {user ? (
          <>
            <Link to="/">Dashboard</Link>
            <Link to="/students">Students</Link>
            <Link to="/teachers">Teachers</Link>
            <Link to="/classes">Classes</Link>
            <Link to="/subjects">Subjects</Link>
            <Link to="/results">Results</Link>
            <Link to="/attendance">Attendance</Link>
            <Link to="/teacher-subjects">Teacher Subjects</Link>
            <Link to="/health">Health</Link>
            <a onClick={() => logout()} style={{ cursor: "pointer" }}>
              Logout
            </a>
          </>
        ) : (
          <Link to="/login">Login</Link>
        )}
      </div>
    </nav>
  );
}
