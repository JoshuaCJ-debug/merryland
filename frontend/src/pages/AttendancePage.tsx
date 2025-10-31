import React, { useEffect, useState } from "react";
import api from "../api";

type Student = { id: number; first_name: string; last_name: string; admission_number?: string };

export default function AttendancePage() {
  const [students, setStudents] = useState<Student[]>([]);
  const [classId, setClassId] = useState<string>("");
  const [subjectId, setSubjectId] = useState<string>("");
  const [date, setDate] = useState<string>(new Date().toISOString().slice(0, 10));
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [attendance, setAttendance] = useState<Record<number, { status: string; remarks?: string }>>({});

  useEffect(() => {
    // When classId changes, attempt to load class students
    if (!classId) return;
    setLoading(true);
    api.get("/classes/" + classId + "/students")
      .then((res) => {
        const d = res.data.data ?? res.data;
        setStudents(d);
        // initialize attendance map
        const map: any = {};
        (d || []).forEach((s: any) => (map[s.id] = { status: "present", remarks: "" }));
        setAttendance(map);
      })
      .catch((err) => setError(err?.response?.data?.message || "Could not load"))
      .finally(() => setLoading(false));
  }, [classId]);

  function handleMark() {
    // build payload
    const payload = {
      class_id: Number(classId),
      subject_id: subjectId ? Number(subjectId) : undefined,
      date,
      attendance: Object.entries(attendance).map(([student_id, value]) => ({
        student_id: Number(student_id),
        status: value.status,
        remarks: value.remarks
      }))
    };
    api.post("/attendance", payload)
      .then(() => alert("Attendance marked"))
      .catch((err) => setError(err?.response?.data?.message || "Submit failed"));
  }

  return (
    <div>
      <h2>Attendance</h2>
      <div style={{ marginBottom: 12 }}>
        <input placeholder="Class id" value={classId} onChange={(e) => setClassId(e.target.value)} />
        <input placeholder="Subject id" value={subjectId} onChange={(e) => setSubjectId(e.target.value)} />
        <input type="date" value={date} onChange={(e) => setDate(e.target.value)} />
      </div>

      {loading && <div>Loading students…</div>}
      {error && <div className="error">{error}</div>}

      {!loading && students.length > 0 && (
        <>
          <table className="table">
            <thead><tr><th>Admission</th><th>Name</th><th>Status</th><th>Remarks</th></tr></thead>
            <tbody>
              {students.map((s) => (
                <tr key={s.id}>
                  <td>{s.admission_number}</td>
                  <td>{s.first_name} {s.last_name}</td>
                  <td>
                    <select
                      value={attendance[s.id]?.status || "present"}
                      onChange={(e) => setAttendance({ ...attendance, [s.id]: { ...(attendance[s.id] || {}), status: e.target.value } })}
                    >
                      <option value="present">Present</option>
                      <option value="absent">Absent</option>
                      <option value="late">Late</option>
                    </select>
                  </td>
                  <td>
                    <input
                      value={attendance[s.id]?.remarks || ""}
                      onChange={(e) => setAttendance({ ...attendance, [s.id]: { ...(attendance[s.id] || {}), remarks: e.target.value } })}
                    />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          <button onClick={handleMark}>Submit Attendance</button>
        </>
      )}
    </div>
  );
}