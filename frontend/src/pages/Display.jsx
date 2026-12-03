import { useEffect, useState } from "react";
import client from "../api/client";
import useQueueSocket from "../hooks/useQueueSocket";
import PageHeader from "../components/PageHeader";
import "./Display.css";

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

  let statusText = "Choose a department";
  if (serving) {
    statusText = serving.status === "Called" ? "Please go to the doctor's room" : "Consultation in progress";
  } else if (departmentId) {
    statusText = "Waiting for the next patient";
  }

  return (
    <div style={{ maxWidth: 900, margin: "32px auto", padding: 16 }}>
      <PageHeader title="Waiting Room">
        <select value={departmentId} onChange={(e) => setDepartmentId(e.target.value)}>
          <option value="">Choose department</option>
          {departments.map((dep) => (
            <option key={dep.id} value={dep.id}>
              {dep.name}
            </option>
          ))}
        </select>
      </PageHeader>

      {message && <p className="error">{message}</p>}

      <div className={`display-now ${serving && serving.status === "Called" ? "calling" : ""}`}>
        <div className="now-label light">Now serving</div>
        <div className="display-number">{serving ? serving.token_number : "-"}</div>
        <div className="display-status">{statusText}</div>
      </div>

      <h3>Next in line</h3>
      {waiting.length === 0 ? (
        <p className="hint">{departmentId ? "No one is waiting." : "Select a department to see the queue."}</p>
      ) : (
        <div className="chips">
          {waiting.map((t) => (
            <div key={t.token_id} className={`chip ${t.priority}`}>
              {t.token_number}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default Display;