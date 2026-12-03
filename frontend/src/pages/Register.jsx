import "./Auth.css";
import { useState } from "react";
import { Link } from "react-router-dom";
import client from "../api/client";

function Register() {
  const [fullName, setFullName] = useState("");
  const [phone, setPhone] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");
    setSuccess("");
    try {
      await client.post("/auth/register", {
        full_name: fullName,
        phone: phone,
        email: email,
        password: password,
      });
      setSuccess("Account created. You can now log in.");
      setFullName("");
      setPhone("");
      setEmail("");
      setPassword("");
    } catch (err) {
      const detail = err.response?.data?.detail;
      setError(typeof detail === "string" ? detail : "Could not sign up. Check your details.");
    }
  }

  return (
    <div className="auth-page">
      <div className="auth-hero">
        <h1>PatientFlow</h1>
        <p>Create your patient account to track your visit and see your token live.</p>

        <div className="hero-point">
          <div className="hero-icon">📱</div>
          <div>
            <b>Your token on your phone</b>
            <span>No need to stand in line and wait</span>
          </div>
        </div>
        <div className="hero-point">
          <div className="hero-icon">🔒</div>
          <div>
            <b>Private and secure</b>
            <span>Only front-desk details, no medical records</span>
          </div>
        </div>
      </div>

      <div className="auth-form-wrap">
        <form className="auth-card" onSubmit={handleSubmit}>
          <h2>Create account</h2>
          <p className="sub">It takes less than a minute</p>

          <label>
            Full name
            <input
              placeholder="Your full name"
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              required
            />
          </label>
          <label>
            Phone
            <input
              placeholder="Your phone number"
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
              required
            />
          </label>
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
              placeholder="At least 6 characters"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              minLength={6}
            />
          </label>

          {error && <p className="error">{error}</p>}
          {success && <p className="success">{success}</p>}
          <button type="submit">Sign up</button>

          <p className="auth-alt">
            Already have an account? <Link to="/login">Log in</Link>
          </p>
        </form>
      </div>
    </div>
  );
}

export default Register;
