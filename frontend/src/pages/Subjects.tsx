import React, { useEffect, useState } from "react";
import api from "../api";
import { Link } from "react-router-dom";

type Subject = {
  id: number;
  name: string;
  code?: string;
  description?: string;
  is_active?: boolean;
};

export default function Subjects() {
  const [items, setItems] = useState<Subject[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [form, setForm] = useState({ name: "", code: "", description: "" });

  useEffect(() => {
    load();
  }, []);

  function load() {
    setLoading(true);
    api.get("/subjects")
      .then((res) => setItems(res.data.data ?? res.data))
      .catch((err) => setError(err?.response?.data?.message || "Could not load"))
      .finally(() => setLoading(false));
  }

  function handleCreate(e: React.FormEvent) {
    e.preventDefault();
    api.post("/subjects", form)
      .then(() => {
        setForm({ name: "", code: "", description: "" });
        load();
      })
      .catch((err) => setError(err?.response?.data?.message || "Create failed"));
  }

  function handleDelete(id: number) {
    if (!confirm("Delete subject?")) return;
    api.delete(`/subjects/${id}`).then(() => load()).catch((err) => setError(err?.response?.data?.message || "Delete failed"));
  }

  return (
    <div>
      <h2>Subjects</h2>
      <form onSubmit={handleCreate} style={{ marginBottom: 12 }}>
        <input placeholder="Name" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} required />
        <input placeholder="Code" value={form.code} onChange={(e) => setForm({ ...form, code: e.target.value })} />
        <input placeholder="Description" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} />
        <button type="submit">Create</button>
      </form>

      {loading && <div>Loading…</div>}
      {error && <div className="error">{error}</div>}
      <table className="table">
        <thead><tr><th>Name</th><th>Code</th><th>Active</th><th/></tr></thead>
        <tbody>
          {items.map((s) => (
            <tr key={s.id}>
              <td><Link to={`/subjects/${s.id}`}>{s.name}</Link></td>
              <td>{s.code}</td>
              <td>{s.is_active ? "Yes" : "No"}</td>
              <td><button onClick={() => handleDelete(s.id)}>Delete</button></td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}