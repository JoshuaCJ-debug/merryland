import React, { useEffect, useState } from "react";
import api from "../api";
import { Link } from "react-router-dom";

type Exam = {
  id: number;
  name: string;
  description?: string;
  start_date?: string;
  end_date?: string;
  is_active?: boolean;
};

export default function Exams() {
  const [items, setItems] = useState<Exam[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [form, setForm] = useState({ name: "", description: "", start_date: "", end_date: "" });

  useEffect(() => {
    load();
  }, []);

  function load() {
    setLoading(true);
    api.get("/exams")
      .then((res) => setItems(res.data.data ?? res.data))
      .catch((err) => setError(err?.response?.data?.message || "Could not load"))
      .finally(() => setLoading(false));
  }

  function handleCreate(e: React.FormEvent) {
    e.preventDefault();
    api.post("/exams", form)
      .then(() => {
        setForm({ name: "", description: "", start_date: "", end_date: "" });
        load();
      })
      .catch((err) => setError(err?.response?.data?.message || "Create failed"));
  }

  function handleDelete(id: number) {
    if (!confirm("Delete exam?")) return;
    api.delete(`/exams/${id}`).then(() => load()).catch((err) => setError(err?.response?.data?.message || "Delete failed"));
  }

  return (
    <div>
      <h2>Exams</h2>
      <form onSubmit={handleCreate} style={{ marginBottom: 12 }}>
        <input placeholder="Name" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} required />
        <input placeholder="Description" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} />
        <input type="date" placeholder="Start" value={form.start_date} onChange={(e) => setForm({ ...form, start_date: e.target.value })} />
        <input type="date" placeholder="End" value={form.end_date} onChange={(e) => setForm({ ...form, end_date: e.target.value })} />
        <button type="submit">Create</button>
      </form>

      {loading && <div>Loading…</div>}
      {error && <div className="error">{error}</div>}

      <table className="table">
        <thead><tr><th>Name</th><th>Period</th><th>Active</th><th/></tr></thead>
        <tbody>
          {items.map((e) => (
            <tr key={e.id}>
              <td><Link to={`/exams/${e.id}`}>{e.name}</Link></td>
              <td>{e.start_date} — {e.end_date}</td>
              <td>{e.is_active ? "Yes" : "No"}</td>
              <td><button onClick={() => handleDelete(e.id)}>Delete</button></td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}