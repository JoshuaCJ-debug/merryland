import React, { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import api from "../api";

export default function TeacherDetails() {
  const { id } = useParams();
  const [teacher, setTeacher] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!id) return;
    setLoading(true);
    api.get(`/teachers/${id}`)
      .then((res) => setTeacher(res.data.data ?? res.data))
      .catch((err) => setError(err?.response?.data?.message || "Could not load"))
      .finally(() => setLoading(false));
  }, [id]);

  if (loading) return <div>Loading…</div>;
  if (error) return <div className="error">{error}</div>;
  if (!teacher) return <div>No teacher found</div>;

  return (
    <div>
      <h2>{teacher.first_name} {teacher.last_name}</h2>
      <p><strong>Email:</strong> {teacher.email}</p>
      <p><strong>Phone:</strong> {teacher.phone}</p>
      <p><strong>Active:</strong> {teacher.is_active ? "Yes" : "No"}</p>
    </div>
  );
}