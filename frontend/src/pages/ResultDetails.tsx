import React, { useEffect, useState } from "react";
import { useParams, useNavigate, Link } from "react-router-dom";
import api from "../api";

type Result = {
  result_id: number;
  student_id: number;
  subject_id: number;
  term: string;
  year: number;
  score: number;
  student?: { name: string };
  subject?: { name: string };
};

export default function ResultDetails() {
  const { id } = useParams<{ id: string }>();
  const [result, setResult] = useState<Result | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadResult();
  }, [id]);

  function loadResult() {
    setLoading(true);
    api
      .get(`/api/v1/results/${id}`)
      .then((res) => setResult(res.data.data || res.data))
      .catch((err) => setError("Failed to load result"))
      .finally(() => setLoading(false));
  }

  if (loading) return <div>Loading...</div>;
  if (error) return <div className="text-red-500">{error}</div>;
  if (!result) return <div>Result not found</div>;

  return (
    <div className="container mx-auto p-4">
      <Link to="/results" className="text-blue-600 hover:underline mb-4 inline-block">
        &larr; Back to Results
      </Link>
      
      <div className="bg-white p-6 rounded shadow">
        <h1 className="text-2xl font-bold mb-4">Result Details</h1>
        <div className="space-y-4">
          <div>
            <h2 className="text-lg font-semibold">Student</h2>
            <p>{result.student?.name || `Student #${result.student_id}`}</p>
          </div>
          <div>
            <h2 className="text-lg font-semibold">Subject</h2>
            <p>{result.subject?.name || `Subject #${result.subject_id}`}</p>
          </div>
          <div>
            <h2 className="text-lg font-semibold">Term</h2>
            <p>{result.term}</p>
          </div>
          <div>
            <h2 className="text-lg font-semibold">Year</h2>
            <p>{result.year}</p>
          </div>
          <div>
            <h2 className="text-lg font-semibold">Score</h2>
            <p>{result.score}%</p>
          </div>
        </div>
      </div>
    </div>
  );
}
