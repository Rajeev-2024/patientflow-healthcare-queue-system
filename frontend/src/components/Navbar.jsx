import { useLocation, useNavigate } from "react-router-dom";

function Navbar() {
  const navigate = useNavigate();
  const location = useLocation();
  const user = JSON.parse(localStorage.getItem("user") || "null");

  if (!user || location.pathname === "/login" || location.pathname === "/register") {
    return null;
  }

  function logout() {
    localStorage.removeItem("token");
    localStorage.removeItem("user");
    navigate("/login");
  }

  return (
    <header className="navbar">
      <b>PatientFlow</b>
      <span>
        {user.full_name} ({user.role})
      </span>
      <button onClick={logout}>Logout</button>
    </header>
  );
}

export default Navbar;