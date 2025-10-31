import React, { useEffect, useState } from "react";
import api from "../api";

export default function Health() {
  const [status, setStatus] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setLoading(true);
    api.get("/health")
      .then((res) => setStatus(res.data))
      .catch((err) => setError(err?.response?.data?.message || "Could not reach health endpoint"))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div>
      <h2>Health Check</h2>
      {loading && <div>Checking…</div>}
      {error && <div className="error">{error}</div>}
      {status && (
        <pre style={{ background: "#f1f5f9", padding: 12, borderRadius: 6 }}>
          {JSON.stringify(status, null, 2)}
        </pre>
      )}
    </div>
  );
}