import React, { useState } from "react";
import api from "../api";
import { saveAuth } from "../auth";
import { useNavigate } from "react-router-dom";

export default function Login() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const navigate = useNavigate();

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    try {
      const res = await api.post("/auth/login", {
        email,
        password
      });
      const data = res.data;
      // expecting access_token and user as in docs
      saveAuth(data.access_token, data.user);
      navigate("/");
    } catch (err: any) {
      setError(err?.response?.data?.message || "Login failed");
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
          />
        </label>
        <label>
          Password
          <input
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
            type="password"
          />
        </label>
        <button type="submit">Sign in</button>
      </form>
      {error && <div className="error">{error}</div>}
      <div style={{ marginTop: 12 }}>
        <small>Use your API credentials to login.</small>
      </div>
    </div>
  );
}