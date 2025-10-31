import React, { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import api from "../api";

export default function StudentDetails() {
  const { id } = useParams();
  const [student, setStudent] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!id) return;
    setLoading(true);
    api
      .get(`/students/${id}`)
      .then((res) => {
        setStudent(res.data.data ?? res.data);
      })
      .catch((err) => setError(err?.response?.data?.message || "Could not load"))
      .finally(() => setLoading(false));
  }, [id]);

  if (loading) return <div>Loading…</div>;
  if (error) return <div className="error">{error}</div>;
  if (!student) return <div>No student found</div>;

  return (
    <div>
      <h2>
        {student.first_name} {student.last_name}
      </h2>
      <p>
        <strong>Admission:</strong> {student.admission_number}
      </p>
      <p>
        <strong>Email:</strong> {student.email}
      </p>
      <p>
        <strong>Active:</strong> {student.is_active ? "Yes" : "No"}
      </p>
      {/* Add tabs or sections for attendance, results, etc. */}
    </div>
  );
}