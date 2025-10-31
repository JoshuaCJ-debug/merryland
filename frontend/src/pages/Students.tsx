import React, { useEffect, useState } from "react";
import api from "../api";
import { Link } from "react-router-dom";

type Student = {
  id: number;
  admission_number?: string;
  first_name: string;
  last_name: string;
  email?: string;
  class_id?: number;
  is_active?: boolean;
};

export default function Students() {
  const [students, setStudents] = useState<Student[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setLoading(true);
    api
      .get("/students")
      .then((res) => {
        // expects { status: 'success', data: [...] }
        const d = res.data.data ?? res.data;
        setStudents(d);
      })
      .catch((err) => setError(err?.response?.data?.message || "Could not load"))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div>
      <h2>Students</h2>
      {loading && <div>Loading…</div>}
      {error && <div className="error">{error}</div>}
      {!loading && !error && (
        <table className="table">
          <thead>
            <tr>
              <th>Admission</th>
              <th>Name</th>
              <th>Email</th>
              <th>Active</th>
            </tr>
          </thead>
          <tbody>
            {students.map((s) => (
              <tr key={s.id}>
                <td>{s.admission_number}</td>
                <td>
                  <Link to={`/students/${s.id}`}>
                    {s.first_name} {s.last_name}
                  </Link>
                </td>
                <td>{s.email}</td>
                <td>{s.is_active ? "Yes" : "No"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}