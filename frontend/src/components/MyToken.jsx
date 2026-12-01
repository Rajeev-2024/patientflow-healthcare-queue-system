import { useEffect, useState } from "react";
import client from "../api/client";
import useQueueSocket from "../hooks/useQueueSocket";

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

  return (
    <div style={{ textAlign: "center" }}>
      <h3>My token</h3>
      {message && <p>{message}</p>}
      {token && (
        <div>
          <p style={{ fontSize: 64, margin: 0 }}>{token.token_number}</p>
          <p>Status: {token.status}</p>
          {token.status === "Called" && <p><b>Please go to the room now</b></p>}
          {token.status === "Waiting" && <p>People ahead of you: {token.people_ahead}</p>}
          <p>Doctor: {token.doctor_name || "Will be assigned"}</p>
          <p>Room: {token.room_name || "Will be assigned"}</p>
        </div>
      )}
    </div>
  );
}

export default MyToken;