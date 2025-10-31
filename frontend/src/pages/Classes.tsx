import React, { useEffect, useState } from "react";
import api from "../api";
import { Link } from "react-router-dom";

type ClassType = {
  id: number;
  name: string;
  level_id?: number;
  teacher_id?: number;
  academic_year?: string;
  is_active?: boolean;
};

export default function Classes() {
  const [items, setItems] = useState<ClassType[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [form, setForm] = useState({ name: "", level_id: "", teacher_id: "", academic_year: "" });

  useEffect(() => {
    load();
  }, []);

  function load() {
    setLoading(true);
    api.get("/classes")
      .then((res) => setItems(res.data.data ?? res.data))
      .catch((err) => setError(err?.response?.data?.message || "Could not load"))
      .finally(() => setLoading(false));
  }

  function handleCreate(e: React.FormEvent) {
    e.preventDefault();
    api.post("/classes", {
      name: form.name,
      level_id: form.level_id ? Number(form.level_id) : undefined,
      teacher_id: form.teacher_id ? Number(form.teacher_id) : undefined,
      academic_year: form.academic_year
    })
      .then(() => {
        setForm({ name: "", level_id: "", teacher_id: "", academic_year: "" });
        load();
      })
      .catch((err) => setError(err?.response?.data?.message || "Create failed"));
  }

  function handleDelete(id: number) {
    if (!confirm("Delete class?")) return;
    api.delete(`/classes/${id}`).then(() => load()).catch((err) => setError(err?.response?.data?.message || "Delete failed"));
  }

  return (
    <div>
      <h2>Classes</h2>
      <form onSubmit={handleCreate} style={{ marginBottom: 12 }}>
        <input placeholder="Name" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} required />
        <input placeholder="Level id" value={form.level_id} onChange={(e) => setForm({ ...form, level_id: e.target.value })} />
        <input placeholder="Teacher id" value={form.teacher_id} onChange={(e) => setForm({ ...form, teacher_id: e.target.value })} />
        <input placeholder="Academic year" value={form.academic_year} onChange={(e) => setForm({ ...form, academic_year: e.target.value })} />
        <button type="submit">Create</button>
      </form>

      {loading && <div>Loading…</div>}
      {error && <div className="error">{error}</div>}
      <table className="table">
        <thead>
          <tr><th>Name</th><th>Year</th><th>Teacher</th><th>Active</th><th/></tr>
        </thead>
        <tbody>
          {items.map((c) => (
            <tr key={c.id}>
              <td><Link to={`/classes/${c.id}`}>{c.name}</Link></td>
              <td>{c.academic_year}</td>
              <td>{c.teacher_id}</td>
              <td>{c.is_active ? "Yes" : "No"}</td>
              <td><button onClick={() => handleDelete(c.id)}>Delete</button></td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}