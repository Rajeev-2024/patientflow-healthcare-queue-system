import { useEffect, useState } from "react";
import client from "../api/client";
import useQueueSocket from "../hooks/useQueueSocket";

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
    <div style={{ maxWidth: 600, margin: "40px auto", padding: 16 }}>
      <h2>Doctor Screen</h2>
      <p>Logged in as {user.full_name}</p>
      {message && <p style={{ color: "red" }}>{message}</p>}

      {current ? (
        <div style={{ border: "1px solid #888", padding: 12, marginBottom: 16 }}>
          <h3>
            Token {current.token_number} - {current.patient_name}
          </h3>
          <p>Status: {current.status}</p>
          {current.status === "Called" && (
            <>
              <button onClick={() => act(`/queue/${current.token_id}/start`)}>Start</button>{" "}
              <button onClick={() => act(`/queue/${current.token_id}/skip`)}>Skip</button>
            </>
          )}
          {current.status === "Serving" && (
            <button onClick={() => act(`/queue/${current.token_id}/complete`)}>Complete</button>
          )}
        </div>
      ) : (
        <button onClick={() => act("/queue/call-next")} style={{ padding: "8px 16px" }}>
          Call next patient
        </button>
      )}

      <h3>Waiting ({waiting.length})</h3>
      {waiting.length === 0 ? (
        <p>No patients waiting</p>
      ) : (
        <ul>
          {waiting.map((t) => (
            <li key={t.token_id}>
              Token {t.token_number} - {t.patient_name} ({t.priority})
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

export default Doctor;