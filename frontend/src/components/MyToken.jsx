import { useEffect, useState } from "react";
import client from "../api/client";
import useQueueSocket from "../hooks/useQueueSocket";
import "./MyToken.css";

function MyToken() {
  const [token, setToken] = useState(null);
  const [message, setMessage] = useState("");

  async function loadToken() {
    try {
      const response = await client.get("/patient/token");
      setToken(response.data);
      setMessage("");
    } catch (err) {
      setToken(null);
      if (err.response && err.response.status === 404) {
        setMessage("You have no active token today");
      } else {
        setMessage("Could not load your token");
      }
    }
  }

  useEffect(() => {
    loadToken();
    const timer = setInterval(loadToken, 30000);
    return () => clearInterval(timer);
  }, []);

  useQueueSocket(loadToken);

  if (!token) {
    return (
      <div className="now-card idle">
        <div className="now-name">{message || "Loading..."}</div>
        <p className="hint">Your token will appear here after reception issues it.</p>
      </div>
    );
  }

  return (
    <div className="now-card">
      <div className="now-label">Your token</div>
      <div className="now-token">{token.token_number}</div>
      <span className={`badge ${token.status}`}>{token.status}</span>

      {token.status === "Called" && <p className="call-alert">Please go to the room now</p>}
      {token.status === "Waiting" && (
        <p className="now-name">People ahead of you: {token.people_ahead}</p>
      )}

      <div className="info-row">
        <div>
          <span>Doctor</span>
          <b>{token.doctor_name || "Will be assigned"}</b>
        </div>
        <div>
          <span>Room</span>
          <b>{token.room_name || "Will be assigned"}</b>
        </div>
      </div>
    </div>
  );
}

export default MyToken;