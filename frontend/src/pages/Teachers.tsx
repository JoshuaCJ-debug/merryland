import React, { useEffect, useState } from "react";
import api from "../api";
import { Link } from "react-router-dom";

type Teacher = {
  id: number;
  first_name: string;
  last_name: string;
  email?: string;
  phone?: string;
  is_active?: boolean;
};

export default function Teachers() {
  const [teachers, setTeachers] = useState<Teacher[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [form, setForm] = useState({ first_name: "", last_name: "", email: "", phone: "" });

  useEffect(() => {
    load();
  }, []);

  function load() {
    setLoading(true);
    api
      .get("teachers")  // No leading slash for consistency
      .then((res) => {
        const d = res.data.data ?? res.data;
        setTeachers(d);
      })
      .catch((err) => setError(err?.response?.data?.message || "Could not load"))
      .finally(() => setLoading(false));
  }

  function handleCreate(e: React.FormEvent) {
    e.preventDefault();
    api
      .post("teachers", form)  // No leading slash for consistency
      .then(() => {
        setForm({ first_name: "", last_name: "", email: "", phone: "" });
        load();
      })
      .catch((err) => setError(err?.response?.data?.message || "Create failed"));
  }

  function handleDelete(id: number) {
    if (!confirm("Delete teacher?")) return;
    api
      .delete(`teachers/${id}`)  // No leading slash for consistency
      .then(() => load())
      .catch((err) => setError(err?.response?.data?.message || "Delete failed"));
  }

  return (
    <div>
      <h2>Teachers</h2>
      <form onSubmit={handleCreate} style={{ marginBottom: 12 }}>
        <input placeholder="First name" value={form.first_name} onChange={(e) => setForm({ ...form, first_name: e.target.value })} required />
        <input placeholder="Last name" value={form.last_name} onChange={(e) => setForm({ ...form, last_name: e.target.value })} required />
        <input placeholder="Email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
        <input placeholder="Phone" value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} />
        <button type="submit">Create</button>
      </form>
      {loading && <div>Loading…</div>}
      {error && <div className="error">{error}</div>}
      <table className="table">
        <thead>
          <tr>
            <th>Name</th>
            <th>Email</th>
            <th>Phone</th>
            <th>Active</th>
            <th />
          </tr>
        </thead>
        <tbody>
          {teachers.map((t) => (
            <tr key={t.id}>
              <td>
                <Link to={`/teachers/${t.id}`}>{t.first_name} {t.last_name}</Link>
              </td>
              <td>{t.email}</td>
              <td>{t.phone}</td>
              <td>{t.is_active ? "Yes" : "No"}</td>
              <td><button onClick={() => handleDelete(t.id)}>Delete</button></td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}