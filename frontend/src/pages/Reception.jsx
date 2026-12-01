import { useEffect, useState } from "react";
import client from "../api/client";

function Reception() {
  const today = new Date().toLocaleDateString("en-CA");

  const [tab, setTab] = useState("patient");
  const [message, setMessage] = useState("");
  const [selectedPatient, setSelectedPatient] = useState(null);

  const [query, setQuery] = useState("");
  const [patients, setPatients] = useState([]);
  const [fullName, setFullName] = useState("");
  const [phone, setPhone] = useState("");

  const [doctors, setDoctors] = useState([]);
  const [doctorId, setDoctorId] = useState("");
  const [day, setDay] = useState(today);
  const [slots, setSlots] = useState([]);

  const [apptDay, setApptDay] = useState(today);
  const [appointments, setAppointments] = useState([]);

  const [walkinDept, setWalkinDept] = useState("");
  const [priority, setPriority] = useState("Normal");

  useEffect(() => {
    async function loadDoctors() {
      try {
        const response = await client.get("/doctors");
        setDoctors(response.data);
      } catch (err) {
        setMessage("Could not load doctors");
      }
    }
    loadDoctors();
  }, []);

  useEffect(() => {
    if (tab === "checkin") {
      loadAppointments();
    }
  }, [tab]);

  const departments = [];
  doctors.forEach((d) => {
    if (!departments.find((x) => x.id === d.department_id)) {
      departments.push({ id: d.department_id, name: d.department_name });
    }
  });

  function errorText(err, fallback) {
    const detail = err.response?.data?.detail;
    return typeof detail === "string" ? detail : fallback;
  }

  function openTab(name) {
    setTab(name);
    setMessage("");
  }

  async function searchPatients(event) {
    event.preventDefault();
    setMessage("");
    try {
      const response = await client.get("/patients", { params: { q: query } });
      setPatients(response.data);
      if (response.data.length === 0) {
        setMessage("No patient found. Register them below.");
      }
    } catch (err) {
      setMessage("Could not search patients");
    }
  }

  async function registerPatient(event) {
    event.preventDefault();
    setMessage("");
    try {
      const response = await client.post("/patients", { full_name: fullName, phone: phone });
      setMessage(`Registered ${response.data.full_name} (id ${response.data.patient_id})`);
      setSelectedPatient(response.data);
      setFullName("");
      setPhone("");
    } catch (err) {
      setMessage(errorText(err, "Could not register the patient"));
    }
  }

  async function loadSlots(event) {
    event.preventDefault();
    setMessage("");
    try {
      const response = await client.get(`/doctors/${doctorId}/slots`, { params: { day: day } });
      setSlots(response.data);
      if (response.data.length === 0) {
        setMessage("No free slots on that day (check the doctor's working days)");
      }
    } catch (err) {
      setMessage("Could not load slots");
    }
  }

  async function bookSlot(slotStart) {
    setMessage("");
    if (!selectedPatient) {
      setMessage("Select a patient first (tab 1)");
      return;
    }
    try {
      const response = await client.post("/appointments", {
        patient_id: selectedPatient.patient_id,
        doctor_id: Number(doctorId),
        slot_start: slotStart,
      });
      setMessage(`Booked appointment #${response.data.appointment_id} for ${selectedPatient.full_name}`);
      const slotsResponse = await client.get(`/doctors/${doctorId}/slots`, { params: { day: day } });
      setSlots(slotsResponse.data);
    } catch (err) {
      setMessage(errorText(err, "Could not book the appointment"));
    }
  }

  async function loadAppointments(event) {
    if (event) {
      event.preventDefault();
    }
    try {
      const response = await client.get("/appointments", { params: { day: apptDay } });
      setAppointments(response.data);
    } catch (err) {
      setMessage("Could not load appointments");
    }
  }

  async function checkIn(appointmentId) {
    setMessage("");
    try {
      await client.patch(`/appointments/${appointmentId}/check-in`);
      loadAppointments();
    } catch (err) {
      setMessage(errorText(err, "Could not check in"));
    }
  }

  async function issueToken(appointment) {
    setMessage("");
    try {
      const response = await client.post("/queue/tokens", {
        patient_id: appointment.patient_id,
        department_id: appointment.department_id,
        appointment_id: appointment.appointment_id,
      });
      setMessage(`Token ${response.data.token_number} issued for ${appointment.patient_name}`);
    } catch (err) {
      setMessage(errorText(err, "Could not issue the token"));
    }
  }

  async function issueWalkInToken(event) {
    event.preventDefault();
    setMessage("");
    if (!selectedPatient) {
      setMessage("Select a patient first (tab 1)");
      return;
    }
    try {
      const response = await client.post("/queue/tokens", {
        patient_id: selectedPatient.patient_id,
        department_id: Number(walkinDept),
        priority: priority,
      });
      setMessage(`Token ${response.data.token_number} issued for ${selectedPatient.full_name}`);
    } catch (err) {
      setMessage(errorText(err, "Could not issue the token"));
    }
  }

  const isGood = /^(Token|Booked|Registered)/.test(message);

  return (
    <div style={{ maxWidth: 680, margin: "32px auto", padding: 16 }}>
      <h2>Reception</h2>

      <div className="banner">
        {selectedPatient ? (
          <span>
            Selected patient: <b>{selectedPatient.full_name}</b> (#{selectedPatient.patient_id})
          </span>
        ) : (
          <span>No patient selected. Start in tab 1.</span>
        )}
        {selectedPatient && (
          <button className="link" onClick={() => setSelectedPatient(null)}>
            Clear
          </button>
        )}
      </div>

      <div className="tabs">
        <button className={tab === "patient" ? "tab active" : "tab"} onClick={() => openTab("patient")}>
          1. Patient
        </button>
        <button className={tab === "book" ? "tab active" : "tab"} onClick={() => openTab("book")}>
          2. Book
        </button>
        <button className={tab === "checkin" ? "tab active" : "tab"} onClick={() => openTab("checkin")}>
          3. Check-in
        </button>
        <button className={tab === "walkin" ? "tab active" : "tab"} onClick={() => openTab("walkin")}>
          4. Walk-in
        </button>
      </div>

      {message && <p style={{ color: isGood ? "green" : "red", fontWeight: 600 }}>{message}</p>}

      {tab === "patient" && (
        <div>
          <p className="hint">Find the patient by name or phone and click Select. New patient? Register below.</p>
          <h3>Search patient</h3>
          <form onSubmit={searchPatients}>
            <input placeholder="Name or phone" value={query} onChange={(e) => setQuery(e.target.value)} required />{" "}
            <button type="submit">Search</button>
          </form>
          <ul>
            {patients.map((p) => (
              <li key={p.patient_id}>
                #{p.patient_id} - {p.full_name} ({p.phone})
                <button onClick={() => setSelectedPatient(p)}>Select</button>
              </li>
            ))}
          </ul>

          <h3>Register new patient</h3>
          <form onSubmit={registerPatient}>
            <input placeholder="Full name" value={fullName} onChange={(e) => setFullName(e.target.value)} required />{" "}
            <input placeholder="Phone" value={phone} onChange={(e) => setPhone(e.target.value)} required />{" "}
            <button type="submit">Register</button>
          </form>
        </div>
      )}

      {tab === "book" && (
        <div>
          <p className="hint">Book a future visit. Choose a doctor and a date, then click Book on a free time.</p>
          <form onSubmit={loadSlots}>
            <select value={doctorId} onChange={(e) => setDoctorId(e.target.value)} required>
              <option value="">Choose doctor</option>
              {doctors.map((d) => (
                <option key={d.doctor_id} value={d.doctor_id}>
                  {d.full_name} - {d.department_name}
                </option>
              ))}
            </select>{" "}
            <input type="date" value={day} onChange={(e) => setDay(e.target.value)} required />{" "}
            <button type="submit">Show slots</button>
          </form>
          <ul>
            {slots.map((s) => (
              <li key={s.slot_start}>
                {s.slot_start.slice(11, 16)} - {s.slot_end.slice(11, 16)}
                <button onClick={() => bookSlot(s.slot_start)}>Book</button>
              </li>
            ))}
          </ul>
        </div>
      )}

      {tab === "checkin" && (
        <div>
          <p className="hint">When a patient arrives: click Check in, then Get token.</p>
          <form onSubmit={loadAppointments}>
            <input type="date" value={apptDay} onChange={(e) => setApptDay(e.target.value)} required />{" "}
            <button type="submit">Load appointments</button>
          </form>
          <ul>
            {appointments.map((a) => (
              <li key={a.appointment_id}>
                {a.slot_start.slice(11, 16)} - {a.patient_name} with {a.doctor_name} [{a.status}]
                {a.status === "Booked" && <button onClick={() => checkIn(a.appointment_id)}>Check in</button>}
                {a.status === "CheckedIn" && <button onClick={() => issueToken(a)}>Get token</button>}
              </li>
            ))}
          </ul>
          {appointments.length === 0 && <p>No appointments on this day.</p>}
        </div>
      )}

      {tab === "walkin" && (
        <div>
          <p className="hint">For a patient with no appointment. Select the patient in tab 1 first.</p>
          <form onSubmit={issueWalkInToken}>
            <select value={walkinDept} onChange={(e) => setWalkinDept(e.target.value)} required>
              <option value="">Choose department</option>
              {departments.map((dep) => (
                <option key={dep.id} value={dep.id}>
                  {dep.name}
                </option>
              ))}
            </select>{" "}
            <select value={priority} onChange={(e) => setPriority(e.target.value)}>
              <option value="Normal">Normal</option>
              <option value="Senior">Senior</option>
              <option value="Emergency">Emergency</option>
            </select>{" "}
            <button type="submit">Get walk-in token</button>
          </form>
        </div>
      )}
    </div>
  );
}

export default Reception;