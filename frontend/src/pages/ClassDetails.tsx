import React, { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import api from "../api";

export default function ClassDetails() {
  const { id } = useParams();
  const [item, setItem] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!id) return;
    setLoading(true);
    api.get(`/classes/${id}`)
      .then((res) => setItem(res.data.data ?? res.data))
      .catch((err) => setError(err?.response?.data?.message || "Could not load"))
      .finally(() => setLoading(false));
  }, [id]);

  if (loading) return <div>Loading…</div>;
  if (error) return <div className="error">{error}</div>;
  if (!item) return <div>No class found</div>;

  return (
    <div>
      <h2>{item.name}</h2>
      <p><strong>Academic year:</strong> {item.academic_year}</p>
      <p><strong>Teacher id:</strong> {item.teacher_id}</p>
      <p><strong>Active:</strong> {item.is_active ? "Yes" : "No"}</p>
    </div>
  );
}