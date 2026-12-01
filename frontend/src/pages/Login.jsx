import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import client from "../api/client";

const HOME_BY_ROLE = {
  admin: "/reception",
  reception: "/reception",
  doctor: "/doctor",
  patient: "/patient",
};

function Login() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const navigate = useNavigate();

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");
    try {
      const response = await client.post("/auth/login", { email, password });
      const { access_token, user } = response.data;

      const home = HOME_BY_ROLE[user.role];
      if (!home) {
        setError("There is no screen for this role yet");
        return;
      }

      localStorage.setItem("token", access_token);
      localStorage.setItem("user", JSON.stringify(user));
      navigate(home);
    } catch (err) {
      if (err.response && err.response.status === 401) {
        setError("Wrong email or password");
      } else {
        setError("Cannot reach the server");
      }
    }
  }

  return (
    <div style={{ maxWidth: 360, margin: "80px auto", padding: 16 }}>
      <h2>PatientFlow Login</h2>
      <form onSubmit={handleSubmit}>
        <input
          type="email"
          placeholder="Email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          required
          style={{ display: "block", width: "100%", marginBottom: 12, padding: 8 }}
        />
        <input
          type="password"
          placeholder="Password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
          style={{ display: "block", width: "100%", marginBottom: 12, padding: 8 }}
        />
        <button type="submit" style={{ padding: "8px 16px" }}>
          Login
        </button>
      </form>
      {error && <p style={{ color: "red" }}>{error}</p>}
      <p>
        New patient? <Link to="/register">Sign up</Link>
      </p>
    </div>
  );
}

export default Login;