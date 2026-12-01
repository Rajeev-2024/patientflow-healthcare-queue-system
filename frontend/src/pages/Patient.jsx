import { Link, useNavigate } from "react-router-dom";
import MyToken from "../components/MyToken";

function Patient() {
  const navigate = useNavigate();
  const user = JSON.parse(localStorage.getItem("user") || "{}");

  function logout() {
    localStorage.removeItem("token");
    localStorage.removeItem("user");
    navigate("/login");
  }

  return (
    <div style={{ maxWidth: 480, margin: "40px auto", padding: 16 }}>
      <h2>Patient Screen</h2>
      <p>Hello, {user.full_name}</p>
      <MyToken />
      <p style={{ textAlign: "center", marginTop: 24 }}>
        <button onClick={logout}>Logout</button>
      </p>
    </div>
  );
}

export default Patient;