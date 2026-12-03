import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import client from "../api/client";
import "./Auth.css";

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
    <div className="auth-page">
      <div className="auth-hero">
        <h1>PatientFlow</h1>
        <p>Smarter clinic queues. Book a visit, track your token and skip the crowded waiting room.</p>

        <div className="hero-point">
          <div className="hero-icon">📅</div>
          <div>
            <b>Book in seconds</b>
            <span>Pick a doctor and a time that suits you</span>
          </div>
        </div>
        <div className="hero-point">
          <div className="hero-icon">🎫</div>
          <div>
            <b>Live token tracking</b>
            <span>See how many people are ahead of you</span>
          </div>
        </div>
        <div className="hero-point">
          <div className="hero-icon">⚡</div>
          <div>
            <b>Instant updates</b>
            <span>Your screen changes the moment you are called</span>
          </div>
        </div>
      </div>

      <div className="auth-form-wrap">
        <form className="auth-card" onSubmit={handleSubmit}>
          <h2>Welcome back</h2>
          <p className="sub">Log in to continue</p>

          <label>
            Email
            <input
              type="email"
              placeholder="you@example.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
          </label>
          <label>
            Password
            <input
              type="password"
              placeholder="Your password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
          </label>

          {error && <p className="error">{error}</p>}
          <button type="submit">Log in</button>

          <p className="auth-alt">
            New patient? <Link to="/register">Create an account</Link>
          </p>
        </form>
      </div>
    </div>
  );
}

export default Login;