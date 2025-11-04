import { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../api';

type Teacher = {
  id: number;
  first_name: string;
  last_name: string;
  email: string;
};

type FormData = {
  student_id: string | number;
  subject_id: string | number;
  term: string;
  year: number;
  score: string | number;
};

type Result = {
  result_id: number;
  student_id: number;
  subject_id: number;
  term: string;
  year: number;
  score: number;
  created_at: string;
  updated_at: string;
  student?: {
    id: number;
    name: string;
  };
  subject?: {
    id: number;
    name: string;
  };
};

const Results = (): JSX.Element => {
  const [items, setItems] = useState<Result[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [form, setForm] = useState<FormData>({
    student_id: "",
    subject_id: "",
    term: "",
    year: new Date().getFullYear(),
    score: "",
  });

  const load = useCallback(async () => {
    try {
      setLoading(true);
      const res = await api.get('/api/v1/results');
      setItems(res.data.data ?? res.data);
    } catch (err: any) {
      setError(err?.response?.data?.message || 'Could not load results');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const handleSubmit = async (e: React.FormEvent): Promise<void> => {
    e.preventDefault();
    setError(null);
    
    const resultData = {
      student_id: parseInt(form.student_id as string, 10),
      subject_id: parseInt(form.subject_id as string, 10),
      term: form.term,
      year: form.year,
      score: parseFloat(form.score as string),
    };

    try {
      await api.post('/api/v1/results', resultData);
      await load();
      setForm({
        student_id: "",
        subject_id: "",
        term: "",
        year: new Date().getFullYear(),
        score: "",
      });
    } catch (err: any) {
      setError(err?.response?.data?.message || 'Could not save result');
    }
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>): void => {
    const target = e.target as HTMLInputElement | HTMLSelectElement;
    const { name, value } = target;
    setForm((prev: FormData) => ({
      ...prev,
      [name]: name === 'year' || name === 'score' ? (value ? parseFloat(value) : '') : value,
    }));
  };

  return (
    <div className="container mx-auto p-4">
      <h1 className="text-2xl font-bold mb-4">Results</h1>
      
      {/* Add New Result Form */}
      <div className="bg-white p-4 rounded shadow mb-6">
        <h2 className="text-xl font-semibold mb-3">Add New Result</h2>
        {error && <div className="text-red-500 mb-3">{error}</div>}
        <form onSubmit={handleSubmit} className="space-y-3">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700">Student ID</label>
              <input
                type="number"
                name="student_id"
                value={form.student_id}
                onChange={handleChange}
                className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                required
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700">Subject ID</label>
              <input
                type="number"
                name="subject_id"
                value={form.subject_id}
                onChange={handleChange}
                className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                required
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700">Term</label>
              <select
                name="term"
                value={form.term}
                onChange={handleChange}
                className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                required
              >
                <option value="">Select Term</option>
                <option value="Term 1">Term 1</option>
                <option value="Term 2">Term 2</option>
                <option value="Term 3">Term 3</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700">Year</label>
              <input
                type="number"
                name="year"
                value={form.year}
                onChange={handleChange}
                className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                required
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700">Score (0-100)</label>
              <input
                type="number"
                name="score"
                min="0"
                max="100"
                step="0.01"
                value={form.score}
                onChange={handleChange}
                className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
                required
              />
            </div>
          </div>
          <div className="flex justify-end">
            <button
              type="submit"
              className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2"
              disabled={loading}
            >
              {loading ? 'Saving...' : 'Save Result'}
            </button>
          </div>
        </form>
      </div>

      {/* Results List */}
      <div className="bg-white shadow overflow-hidden sm:rounded-md">
        {loading ? (
          <div className="p-4 text-center">Loading results...</div>
        ) : items.length === 0 ? (
          <div className="p-4 text-center text-gray-500">No results found</div>
        ) : (
          <ul className="divide-y divide-gray-200">
            {items.map((item) => (
              <li key={item.result_id} className="p-4 hover:bg-gray-50">
                <div className="flex items-center justify-between">
                  <div>
                    <h3 className="text-lg font-medium">
                      {item.student?.name || `Student #${item.student_id}`} - {item.subject?.name || `Subject #${item.subject_id}`}
                    </h3>
                    <p className="text-sm text-gray-500">
                      {item.term} {item.year} - Score: {item.score}
                    </p>
                  </div>
                  <div className="flex space-x-2">
                    <Link
                      to={`/results/${item.result_id}`}
                      className="text-blue-600 hover:text-blue-800"
                    >
                      View Details
                    </Link>
                  </div>
                </div>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
};

export default Results;
