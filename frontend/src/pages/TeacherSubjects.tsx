import React, { useEffect, useState } from "react";
import api from "../api";

type Assignment = {
  id: number;
  teacher_id: number;
  subject_id: number;
  class_id?: number;
  is_class_teacher?: boolean;
};

export default function TeacherSubjects() {
  const [items, setItems] = useState<Assignment[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [form, setForm] = useState({ teacher_id: "", subject_id: "", class_id: "", is_class_teacher: false });

  useEffect(() => {
    load();
  }, []);

  function load() {
    setLoading(true);
    api.get("/teacher-subjects")
      .then((res) => setItems(res.data.data ?? res.data))
      .catch((err) => setError(err?.response?.data?.message || "Could not load"))
      .finally(() => setLoading(false));
  }

  function handleCreate(e: React.FormEvent) {
    e.preventDefault();
    api.post("/teacher-subjects", {
      teacher_id: Number(form.teacher_id),
      subject_id: Number(form.subject_id),
      class_id: form.class_id ? Number(form.class_id) : undefined,
      is_class_teacher: form.is_class_teacher
    })
      .then(() => {
        setForm({ teacher_id: "", subject_id: "", class_id: "", is_class_teacher: false });
        load();
      })
      .catch((err) => setError(err?.response?.data?.message || "Create failed"));
  }

  function handleDelete(id: number) {
    if (!confirm("Remove assignment?")) return;
    api.delete(`/teacher-subjects/${id}`).then(() => load()).catch((err) => setError(err?.response?.data?.message || "Delete failed"));
  }

  return (
    <div>
      <h2>Teacher Subjects</h2>
      <form onSubmit={handleCreate} style={{ marginBottom: 12 }}>
        <input placeholder="Teacher id" value={form.teacher_id} onChange={(e) => setForm({ ...form, teacher_id: e.target.value })} required />
        <input placeholder="Subject id" value={form.subject_id} onChange={(e) => setForm({ ...form, subject_id: e.target.value })} required />
        <input placeholder="Class id (optional)" value={form.class_id} onChange={(e) => setForm({ ...form, class_id: e.target.value })} />
        <label><input type="checkbox" checked={form.is_class_teacher} onChange={(e) => setForm({ ...form, is_class_teacher: e.target.checked })} /> Is class teacher</label>
        <button type="submit">Assign</button>
      </form>

      {loading && <div>Loading…</div>}
      {error && <div className="error">{error}</div>}
      <table className="table">
        <thead><tr><th>Teacher</th><th>Subject</th><th>Class</th><th>Class teacher</th><th/></tr></thead>
        <tbody>
          {items.map((a) => (
            <tr key={a.id}>
              <td>{a.teacher_id}</td>
              <td>{a.subject_id}</td>
              <td>{a.class_id}</td>
              <td>{a.is_class_teacher ? "Yes" : "No"}</td>
              <td><button onClick={() => handleDelete(a.id)}>Remove</button></td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}