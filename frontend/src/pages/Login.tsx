import React, { useState, useEffect } from "react";
import api from "../api";
import { saveAuth } from "../auth";
import { useNavigate } from "react-router-dom";

export default function Login() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const navigate = useNavigate();

  // Clear form fields when component mounts
  useEffect(() => {
    setEmail("");
    setPassword("");
  }, []);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    try {
      console.log("Attempting login with:", { email });
      const res = await api.post("/auth/login", {
        email,
        password
      });
      console.log("Login response:", res.data);
      const data = res.data;
      // expecting access_token and user as in docs
      saveAuth(data.access_token, data.user);
      navigate("/");
    } catch (err: any) {
      console.error("Login error:", err);
      console.error("Error response:", err?.response);
      console.error("Error data:", err?.response?.data);
      console.error("Error status:", err?.response?.status);
      setError(err?.response?.data?.message || err?.message || "Login failed");
    }
  }

  return (
    <div style={{ maxWidth: 420, margin: "0 auto" }}>
      <h2>Login</h2>
      <form onSubmit={handleSubmit}>
        <label>
          Email
          <input
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
            type="email"
            autoComplete="new-email"
            autoFocus
          />
        </label>
        <label>
          Password
          <input
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
            type="password"
            autoComplete="new-password"
          />
        </label>
        <button type="submit">Sign in</button>
      </form>
      {error && <div className="error">{error}</div>}
      <div style={{ marginTop: 20, textAlign: "center" }}>
        <small>
          Don't have an account?{" "}
          <a href="/register" style={{ color: "#007bff", textDecoration: "none" }}>
            Sign up here
          </a>
        </small>
      </div>
    </div>
  );
}