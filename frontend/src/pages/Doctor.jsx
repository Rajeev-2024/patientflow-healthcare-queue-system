import { useEffect, useState } from "react";
import client from "../api/client";
import useQueueSocket from "../hooks/useQueueSocket";
import PageHeader from "../components/PageHeader";
import "./Doctor.css";

function Doctor() {
  const [queue, setQueue] = useState([]);
  const [message, setMessage] = useState("");
  const user = JSON.parse(localStorage.getItem("user") || "{}");

  async function loadQueue() {
    try {
      const response = await client.get("/queue/waiting");
      setQueue(response.data);
    } catch (err) {
      setMessage("Could not load the queue");
    }
  }

  useEffect(() => {
    loadQueue();
  }, []);

  useQueueSocket(loadQueue);

  async function act(url) {
    setMessage("");
    try {
      await client.post(url);
    } catch (err) {
      setMessage(err.response?.data?.detail || "Something went wrong");
    }
    loadQueue();
  }

  const current = queue.find((t) => t.status === "Called" || t.status === "Serving");
  const waiting = queue.filter((t) => t.status === "Waiting");

  return (
    <div style={{ maxWidth: 720, margin: "32px auto", padding: 16 }}>
      <PageHeader title="Doctor Console" subtitle={`Welcome, ${user.full_name}`} />
      <p className="sub">Welcome, {user.full_name}</p>
      {message && <p className="error">{message}</p>}

      <div className="stats">
        <div className="stat">
          <span className="stat-num">{waiting.length}</span>
          <span>Waiting</span>
        </div>
        <div className="stat">
          <span className="stat-num">{current ? current.token_number : "-"}</span>
          <span>Current token</span>
        </div>
      </div>

      {current ? (
        <div className="now-card">
          <div className="now-label">Current patient</div>
          <div className="now-token">{current.token_number}</div>
          <div className="now-name">{current.patient_name}</div>
          <span className={`badge ${current.status}`}>{current.status}</span>
          <div className="now-actions">
            {current.status === "Called" && (
              <>
                <button onClick={() => act(`/queue/${current.token_id}/start`)}>Start consultation</button>
                <button className="secondary" onClick={() => act(`/queue/${current.token_id}/skip`)}>
                  Skip
                </button>
              </>
            )}
            {current.status === "Serving" && (
              <button onClick={() => act(`/queue/${current.token_id}/complete`)}>Complete</button>
            )}
          </div>
        </div>
      ) : (
        <div className="now-card idle">
          <div className="now-name">No patient in the room</div>
          <button className="big" onClick={() => act("/queue/call-next")}>
            Call next patient
          </button>
        </div>
      )}

      <h3>Waiting list</h3>
      {waiting.length === 0 ? (
        <p className="hint">No patients are waiting.</p>
      ) : (
        <table>
          <thead>
            <tr>
              <th>Token</th>
              <th>Patient</th>
              <th>Priority</th>
            </tr>
          </thead>
          <tbody>
            {waiting.map((t) => (
              <tr key={t.token_id}>
                <td>
                  <b>{t.token_number}</b>
                </td>
                <td>{t.patient_name}</td>
                <td>
                  <span className={`badge ${t.priority}`}>{t.priority}</span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}

export default Doctor;