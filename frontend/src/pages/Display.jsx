import { useEffect, useState } from "react";
import client from "../api/client";
import useQueueSocket from "../hooks/useQueueSocket";

function Display() {
  const [serving, setServing] = useState(null);
  const [waiting, setWaiting] = useState([]);
  const [doctors, setDoctors] = useState([]);
  const [departmentId, setDepartmentId] = useState("");
  const [message, setMessage] = useState("");

  useEffect(() => {
    async function loadDoctors() {
      try {
        const response = await client.get("/doctors");
        setDoctors(response.data);
      } catch (err) {
        setMessage("Could not load departments");
      }
    }
    loadDoctors();
  }, []);

  const departments = [];
  doctors.forEach((d) => {
    if (!departments.find((x) => x.id === d.department_id)) {
      departments.push({ id: d.department_id, name: d.department_name });
    }
  });

  async function loadQueue() {
    if (!departmentId) {
      setServing(null);
      setWaiting([]);
      return;
    }
    try {
      const response = await client.get("/queue/waiting", {
        params: { department_id: departmentId },
      });
      const list = response.data;
      setServing(list.find((t) => t.status === "Serving" || t.status === "Called") || null);
      setWaiting(list.filter((t) => t.status === "Waiting"));
      setMessage("");
    } catch (err) {
      setMessage("Could not load the queue");
    }
  }

  useEffect(() => {
    loadQueue();
    const timer = setInterval(loadQueue, 30000);
    return () => clearInterval(timer);
  }, [departmentId]);

  useQueueSocket(loadQueue);

  return (
    <div style={{ maxWidth: 600, margin: "40px auto", padding: 16, textAlign: "center" }}>
      <h2>Waiting Room Display</h2>
      {message && <p style={{ color: "red" }}>{message}</p>}

      <select value={departmentId} onChange={(e) => setDepartmentId(e.target.value)}>
        <option value="">Choose department</option>
        {departments.map((dep) => (
          <option key={dep.id} value={dep.id}>
            {dep.name}
          </option>
        ))}
      </select>

      <h3>Now serving</h3>
      <p style={{ fontSize: 96, margin: 0, fontWeight: 700, color: "#0f766e" }}>
        {serving ? serving.token_number : "-"}
      </p>
      {serving && (
        <p>{serving.status === "Called" ? "Please go to the doctor's room" : "Consultation in progress"}</p>
      )}

      <h3>Next in line</h3>
      <ul>
        {waiting.map((t) => (
          <li key={t.token_id}>
            Token {t.token_number} - {t.patient_name}
          </li>
        ))}
      </ul>
      {waiting.length === 0 && departmentId && <p>No one is waiting</p>}
          </div>
  );
}

export default Display;