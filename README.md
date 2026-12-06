# PatientFlow: Healthcare Queue and Appointment System

![CI](https://github.com/Rajeev-2024/patientflow-healthcare-queue-system/actions/workflows/ci.yml/badge.svg)

A full stack front-desk system for clinics. Reception registers patients, books appointments, checks patients in and issues queue tokens. Doctors call and serve patients from a live queue. Patients can sign up and watch their own token update in real time, on a computer or on their phone.

This project handles **front-desk administration only**. It stores no diagnoses or clinical records.

It extends my earlier console project, [QFlow](https://github.com/Rajeev-2024/QFlow-Queue-Management-System).

## Features

- **Role-based access** for admin, reception, doctor and patient, using JWT authentication. Each role sees only its own pages.
- **Patients:** register, search by name or phone
- **Appointments:** doctor-wise free slots, booking, cancel, check-in
- **Queue and tokens:** walk-in and appointment tokens, with priority (Emergency, then Senior, then Normal, then first come first served)
- **Doctor console:** call next, start, complete and skip, with a live waiting list and counters
- **Patient screen:** sign up, log in, see my token, my status and how many people are ahead of me
- **Waiting-room display:** a big "now serving" screen for a TV, with the next tokens in line
- **Live updates** over WebSockets (no page refresh needed)
- **Responsive design:** a sidebar on computers, a top bar with a bottom tab bar on phones, and appointment cards instead of wide tables
- **History:** every token status change is recorded in an audit table

## Tech stack

| Layer | Technology |
|---|---|
| Backend | Python, FastAPI, Pydantic, JWT (PyJWT), bcrypt |
| Database | MySQL (plain SQL with mysql-connector-python) |
| Frontend | React (Vite), React Router, Axios, plain CSS (one file per page) |
| Real time | WebSockets |
| DevOps | Docker, Docker Compose, GitHub Actions (CI), pytest |

## Screenshots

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
4. Every change is pushed to all open screens through a WebSocket, and each screen reloads its data through the secured API.

## Engineering highlights

- **No double booking:** the doctor row is locked (`SELECT ... FOR UPDATE`) inside a transaction, then the slot is checked, so two receptionists cannot book the same slot.
- **No duplicate token numbers:** token numbers come from a counter on the queue row, not from `MAX() + 1`.
- **Safe status changes:** every update is guarded (`UPDATE ... WHERE status = 'Waiting'`) and checks `rowcount`, so a token cannot be taken by two doctors.
- **Transactions:** each action either fully succeeds or is rolled back.
- **SQL injection protection:** all queries are parameterized.
- **Passwords** are hashed with bcrypt. Role checks run on the server through a `require_role` dependency, and the frontend also guards each page with a `ProtectedRoute`.
- **Live updates without leaking data:** the WebSocket only says "the queue changed". Each screen then reloads its own data through the authenticated API.
- **Database design:** 10 tables with foreign keys, CHECK constraints, UNIQUE constraints and composite indexes.

## Project structure

```
patientflow-healthcare-queue-system/
├── .github/workflows/ci.yml   GitHub Actions: tests, frontend build, Docker build
├── docker-compose.yml         starts MySQL, backend and frontend together
├── backend/
│   ├── Dockerfile
│   ├── tests/                 pytest tests
│   └── app/
│       ├── core/         settings, security (JWT, bcrypt), dependencies
│       ├── db/           database connection
│       ├── routers/      API endpoints (auth, patients, doctors,
│       │                 appointments, queue, patient_portal)
│       ├── schemas/      Pydantic request and response shapes
│       ├── services/     reusable SQL helpers
│       ├── websockets/   live update connection manager
│       └── main.py
├── frontend/
│   ├── Dockerfile             builds the React app and serves it with nginx
│   ├── nginx.conf             serves the page and forwards /api and /ws to the backend
│   └── src/
│       ├── api/          axios client
│       ├── components/   Navbar (sidebar), PageHeader, MyToken, ProtectedRoute
│       │                 (each with its own .css file)
│       ├── hooks/        useQueueSocket
│       ├── pages/        Login, Register, Reception, Doctor, Patient, Display
│       │                 (each with its own .css file)
│       └── styles/       shared CSS: base, shared, layout, dashboard
└── database/
    ├── schema.sql        10 tables
    └── seed.sql          demo data (dates are relative to today)
```

## Run it with Docker (one command)

You only need Docker Desktop. It starts MySQL (with the tables and demo data), the backend and the frontend.

```bash
docker compose up --build
```

Open http://localhost:8080 and log in with one of the demo accounts below.

To stop everything press `Ctrl + C`, or run `docker compose down`. The passwords in `docker-compose.yml` are demo values for local use only.

## Tests and CI

```bash
cd backend
pip install pytest
python -m pytest -v
```

The tests cover password hashing, password rules and JWT creation and checks. They need no database. On every push, GitHub Actions runs the backend tests, builds the React app and builds the Docker images.

## Run it locally (without Docker)

You need Python 3.11, Node.js and MySQL 8.

**1. Database**

Run `database/schema.sql`, then `database/seed.sql`, in MySQL (Workbench or the command line). The seed uses `CURDATE()`, so the demo queue is always dated today.

To start again from a clean database:

```sql
DROP DATABASE patientflow;
CREATE DATABASE patientflow;
```

Then run `schema.sql` and `seed.sql` again.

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
DB_NAME=patientflow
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

The frontend sends its API calls to `/api` and its WebSocket to `/ws`. The Vite dev server forwards both to the backend on port 8000 (see `vite.config.js`), so there are no CORS problems.

**Try it on your phone (same Wi-Fi):** run `npm run dev -- --host`, then open `http://<your computer's IP>:5173` on the phone.

## Demo logins

All demo accounts use the password `Password@123`.

| Role | Email |
|---|---|
| Admin | admin@citycare.com |
| Reception | sita@citycare.com |
| Doctor (General Medicine) | kumar@citycare.com |
| Doctor (Dental) | meena@citycare.com |
| Doctor (Pediatrics) | rao@citycare.com |
| Patient | priya@gmail.com |

New patients can create their own account on the Sign up page.

Doctors work on fixed weekdays (for example Dr. Kumar works Monday, Wednesday and Friday), so appointment slots only appear on those days. Walk-in tokens work on any day.

## Main API endpoints

| Method | Path | Who | Purpose |
|---|---|---|---|
| POST | /auth/login | everyone | log in, get a JWT |
| POST | /auth/register | everyone | patient sign up |
| GET | /auth/me | logged in | who am I |
| POST, GET | /patients | admin, reception | register and search patients |
| GET | /doctors, /doctors/{id}/slots | staff | list doctors and free slots |
| POST | /appointments | admin, reception | book a slot |
| PATCH | /appointments/{id}/check-in | admin, reception | mark the patient as arrived |
| POST | /queue/tokens | admin, reception | issue a token (walk-in or appointment) |
| POST | /queue/call-next | doctor | call the next patient |
| POST | /queue/{id}/start, /complete, /skip | doctor | move a token through its statuses |
| GET | /queue/waiting | staff | live waiting list |
| GET | /patient/token | patient | my current token and people ahead of me |
| WS | /ws | screens | live "queue changed" messages |

## Planned improvements

- More tests: API endpoints and the queue rules, using a test database
- Deploy online (cloud hosting for the backend and database)
- Appointment cancel and no-show handling on the UI
- Estimated waiting time using each department's average consultation time