import MyToken from "../components/MyToken";
import PageHeader from "../components/PageHeader";
import "./Patient.css";

function Patient() {
  const user = JSON.parse(localStorage.getItem("user") || "null");

  return (
    <div>
      <PageHeader title={`Hello, ${user.full_name}`} subtitle="Your queue status updates live" />
      <div className="patient-wrap">
        <MyToken />
      </div>
    </div>
  );
}

export default Patient;