# PatientFlow: Healthcare Queue and Appointment System

A full stack front-desk system for clinics. Reception registers patients, books appointments, checks patients in and issues queue tokens. Doctors call and serve patients from a live queue. Patients can sign up and watch their own token update in real time.

This project handles **front-desk administration only**. It stores no diagnoses or clinical records.

It extends my earlier console project, [QFlow](https://github.com/Rajeev-2024/QFlow-Queue-Management-System).

## Features

- **Role-based access** for admin, reception, doctor and patient, using JWT authentication
- **Patients:** register, search by name or phone
- **Appointments:** doctor-wise free slots, booking, cancel, check-in
- **Queue and tokens:** walk-in and appointment tokens, with priority (Emergency, then Senior, then Normal, then first come first served)
- **Doctor screen:** call next, start, complete and skip, with a live waiting list
- **Patient screen:** sign up, log in, see my token, my status and people ahead of me
- **Live updates** over WebSockets (no page refresh needed)
- **History:** every token status change is recorded in an audit table

## Tech stack

| Layer | Technology |
|---|---|
| Backend | Python, FastAPI, Pydantic, JWT (PyJWT), bcrypt |
| Database | MySQL (plain SQL with mysql-connector-python) |
| Frontend | React (Vite), React Router, Axios |
| Real time | WebSockets |

## Screenshots

Add your screenshots to `docs/screenshots/` and keep these lines.

| Login | Reception | Doctor |
|---|---|---|
| ![Login](docs/screenshots/login.png) | ![Reception](docs/screenshots/reception.png) | ![Doctor](docs/screenshots/doctor.png) |

| Patient token | Waiting-room display |
|---|---|
| ![Patient](docs/screenshots/patient.png) | ![Display](docs/screenshots/display.png) |

## How it works

1. **Booking (before the visit):** reception selects the patient, picks a doctor, date and slot, and books it. Status: `Booked`.
2. **Arrival (visit day):** reception checks the patient in (`CheckedIn`) and issues a token. Walk-ins skip booking and get a token directly.
3. **Queue:** the token is `Waiting`. The doctor presses Call next (`Called`), then Start (`Serving`), then Complete (`Completed`), or Skip (`Skipped`) if the patient is absent.
4. Every change is pushed to all open screens through a WebSocket, and each screen reloads its data.

## Engineering highlights

- **No double booking:** the doctor row is locked (`SELECT ... FOR UPDATE`) inside a transaction, then the slot is checked, so two receptionists cannot book the same slot.
- **No duplicate token numbers:** token numbers come from a counter on the queue row, not from `MAX() + 1`.
- **Safe status changes:** every update is guarded (`UPDATE ... WHERE status = 'Waiting'`) and checks `rowcount`, so a token cannot be taken by two doctors.
- **Transactions:** each action either fully succeeds or is rolled back.
- **SQL injection protection:** all queries are parameterized.
- **Passwords** are hashed with bcrypt. Role checks run on the server through a `require_role` dependency.
- **Database design:** 10 tables with foreign keys, CHECK constraints, UNIQUE constraints and composite indexes.

## Project structure

```
patientflow-healthcare-queue-system/
├── backend/
│   └── app/
│       ├── core/         settings, security (JWT, bcrypt), dependencies
│       ├── db/           database connection
│       ├── routers/      API endpoints
│       ├── schemas/      Pydantic request and response shapes
│       ├── services/     reusable SQL helpers
│       ├── websockets/   live update connection manager
│       └── main.py
├── frontend/
│   └── src/
│       ├── api/          axios client
│       ├── components/   ProtectedRoute
│       ├── hooks/        useQueueSocket
│       └── pages/        Login, Register, Reception, Doctor, Patient, Display
└── database/
    ├── schema.sql        10 tables
    └── seed.sql          demo data
```

## Run it locally

You need Python 3.11, Node.js and MySQL 8.

**1. Database**

Run `database/schema.sql`, then `database/seed.sql`, in MySQL (Workbench or the command line).

**2. Backend**

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
```

Create `backend/.env` (never commit this file):

```
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=the_database_name_used_in_schema_sql
JWT_SECRET=use-a-long-random-string-of-at-least-32-characters
```

```bash
uvicorn app.main:app --reload
```

The API runs at http://127.0.0.1:8000 and the interactive docs are at http://127.0.0.1:8000/docs

**3. Frontend**

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

## Demo logins

All demo accounts use the password `Password@123`.

| Role | Email |
|---|---|
| Admin | admin@citycare.com |
| Reception | sita@citycare.com |
| Doctor | kumar@citycare.com |

Patients can create their own account on the Sign up page.

## Main API endpoints

| Method | Path | Who | Purpose |
|---|---|---|---|
| POST | /auth/login | everyone | log in, get a JWT |
| POST | /auth/register | everyone | patient sign up |
| POST, GET | /patients | admin, reception | register and search patients |
| GET | /doctors, /doctors/{id}/slots | staff | list doctors and free slots |
| POST | /appointments | admin, reception | book a slot |
| PATCH | /appointments/{id}/check-in | admin, reception | mark the patient as arrived |
| POST | /queue/tokens | admin, reception | issue a token (walk-in or appointment) |
| POST | /queue/call-next | doctor | call the next patient |
| POST | /queue/{id}/start, /complete, /skip | doctor | move a token through its statuses |
| GET | /queue/waiting | staff | live waiting list |
| GET | /patient/token | patient | my current token |
| WS | /ws | screens | live "queue changed" messages |

## Planned improvements

- Automated tests (pytest)
- Docker setup and deployment
- Appointment cancel and no-show handling on the UI
- Estimated waiting time using each department's average consultation time