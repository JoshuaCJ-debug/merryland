import React, { useState } from "react";
import api from "../api";
import { saveAuth } from "../auth";
import { useNavigate } from "react-router-dom";

export default function Register() {
  const [formData, setFormData] = useState({
    firstName: "",
    lastName: "",
    email: "",
    password: "",
    confirmPassword: "",
    role: "student" // Default role
  });
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  function handleChange(e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setLoading(true);

    // Validation
    if (formData.password !== formData.confirmPassword) {
      setError("Passwords do not match");
      setLoading(false);
      return;
    }

    if (formData.password.length < 8) {
      setError("Password must be at least 8 characters long");
      setLoading(false);
      return;
    }

    try {
      console.log("Attempting registration with:", {
        firstName: formData.firstName,
        lastName: formData.lastName,
        email: formData.email,
        role: formData.role
      });

      const res = await api.post("/auth/register", {
        first_name: formData.firstName,
        last_name: formData.lastName,
        email: formData.email,
        password: formData.password,
        role: formData.role
      });

      console.log("Registration response:", res.data);
      const data = res.data;

      // Save auth token and user data
      saveAuth(data.access_token, data.user);
      
      // Redirect to home page
      navigate("/");
    } catch (err: any) {
      console.error("Registration error:", err);
      console.error("Error response:", err?.response);
      console.error("Error data:", err?.response?.data);
      console.error("Error status:", err?.response?.status);
      
      setError(
        err?.response?.data?.message || 
        err?.message || 
        "Registration failed. Please try again."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div style={{ maxWidth: 420, margin: "0 auto", padding: "20px" }}>
      <h2>Create Account</h2>
      <form onSubmit={handleSubmit}>
        <label>
          First Name
          <input
            name="firstName"
            value={formData.firstName}
            onChange={handleChange}
            required
            type="text"
            placeholder="John"
          />
        </label>

        <label>
          Last Name
          <input
            name="lastName"
            value={formData.lastName}
            onChange={handleChange}
            required
            type="text"
            placeholder="Doe"
          />
        </label>

        <label>
          Email
          <input
            name="email"
            value={formData.email}
            onChange={handleChange}
            required
            type="email"
            placeholder="john.doe@example.com"
          />
        </label>

        <label>
          Password
          <input
            name="password"
            value={formData.password}
            onChange={handleChange}
            required
            type="password"
            placeholder="At least 8 characters"
          />
        </label>

        <label>
          Confirm Password
          <input
            name="confirmPassword"
            value={formData.confirmPassword}
            onChange={handleChange}
            required
            type="password"
            placeholder="Re-enter password"
          />
        </label>

        <label>
          Role
          <select
            name="role"
            value={formData.role}
            onChange={handleChange}
            required
          >
            <option value="student">Student</option>
            <option value="teacher">Teacher</option>
            <option value="parent">Parent</option>
          </select>
        </label>

        <button type="submit" disabled={loading}>
          {loading ? "Creating Account..." : "Sign Up"}
        </button>
      </form>

      {error && <div className="error">{error}</div>}

      <div style={{ marginTop: 20, textAlign: "center" }}>
        <small>
          Already have an account?{" "}
          <a href="/login" style={{ color: "#007bff", textDecoration: "none" }}>
            Sign in here
          </a>
        </small>
      </div>
    </div>
  );
}
