import { useEffect } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import "./Navbar.css";

const LINKS_BY_ROLE = {
  admin: [
    { to: "/reception", label: "Reception", icon: "🗂️" },
    { to: "/display", label: "Waiting display", icon: "📺" },
  ],
  reception: [
    { to: "/reception", label: "Reception", icon: "🗂️" },
    { to: "/display", label: "Waiting display", icon: "📺" },
  ],
  doctor: [
    { to: "/doctor", label: "Doctor console", icon: "🩺" },
    { to: "/display", label: "Waiting display", icon: "📺" },
  ],
  patient: [{ to: "/patient", label: "My token", icon: "🎟️" }],
};

function Navbar() {
  const navigate = useNavigate();
  const location = useLocation();
  const user = JSON.parse(localStorage.getItem("user") || "null");
  const hidden = !user || location.pathname === "/login" || location.pathname === "/register";

  useEffect(() => {
    document.body.classList.toggle("has-sidebar", !hidden);
    return () => document.body.classList.remove("has-sidebar");
  }, [hidden]);

  if (hidden) {
    return null;
  }

  const links = LINKS_BY_ROLE[user.role] || [];

  function logout() {
    localStorage.removeItem("token");
    localStorage.removeItem("user");
    navigate("/login");
  }

  return (
    <aside className="sidebar">
      <div className="sidebar-logo">
        <span className="logo-mark">✚</span>
        <span>PatientFlow</span>
      </div>

      <nav className="sidebar-links">
        {links.map((link) => (
          <Link
            key={link.to}
            to={link.to}
            className={location.pathname === link.to ? "active" : ""}
          >
            <span className="icon">{link.icon}</span>
            {link.label}
          </Link>
        ))}
      </nav>

      <div className="sidebar-user">
        <div className="avatar">{user.full_name.charAt(0).toUpperCase()}</div>
        <div className="who">
          <b>{user.full_name}</b>
          <small>{user.role}</small>
        </div>
        <button onClick={logout}>Logout</button>
      </div>
    </aside>
  );
}

export default Navbar;