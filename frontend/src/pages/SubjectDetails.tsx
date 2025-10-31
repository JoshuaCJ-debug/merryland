import React, { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import api from "../api";

export default function SubjectDetails() {
  const { id } = useParams();
  const [item, setItem] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!id) return;
    setLoading(true);
    api.get(`/subjects/${id}`)
      .then((res) => setItem(res.data.data ?? res.data))
      .catch((err) => setError(err?.response?.data?.message || "Could not load"))
      .finally(() => setLoading(false));
  }, [id]);

  if (loading) return <div>Loading…</div>;
  if (error) return <div className="error">{error}</div>;
  if (!item) return <div>No subject found</div>;

  return (
    <div>
      <h2>{item.name}</h2>
      <p><strong>Code:</strong> {item.code}</p>
      <p><strong>Description:</strong> {item.description}</p>
      <p><strong>Active:</strong> {item.is_active ? "Yes" : "No"}</p>
    </div>
  );
}