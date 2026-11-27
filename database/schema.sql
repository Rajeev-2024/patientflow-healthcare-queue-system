-- =====================================================================
-- PatientFlow - Healthcare Administration & Patient Flow
-- MySQL 8.0.16+ schema (CHECK constraints are enforced from 8.0.16)
-- Run:  mysql -u root -p < database/schema.sql
-- Scope: front-desk administration only. No clinical diagnosis data.
-- =====================================================================

CREATE DATABASE IF NOT EXISTS patientflow
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;
USE patientflow;

-- ---------------------------------------------------------------------
-- 1. clinics  (was Businesses in QFlow)
-- ---------------------------------------------------------------------
CREATE TABLE clinics (
    clinic_id   INT PRIMARY KEY AUTO_INCREMENT,
    name        VARCHAR(100) NOT NULL,
    address     VARCHAR(255),
    phone       VARCHAR(20),
    created_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 2. users  (login accounts for staff and, optionally, patients)
--    password_hash stores a bcrypt hash, NEVER the plain password.
-- ---------------------------------------------------------------------
CREATE TABLE users (
    user_id        INT PRIMARY KEY AUTO_INCREMENT,
    clinic_id      INT NOT NULL,
    full_name      VARCHAR(100) NOT NULL,
    email          VARCHAR(120) NOT NULL,
    password_hash  VARCHAR(255) NOT NULL,
    role           ENUM('admin', 'reception', 'doctor', 'patient') NOT NULL,
    is_active      BOOLEAN NOT NULL DEFAULT TRUE,
    created_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT uq_users_email UNIQUE (email),
    CONSTRAINT fk_users_clinic FOREIGN KEY (clinic_id) REFERENCES clinics(clinic_id)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 3. departments  (was Services in QFlow)
-- ---------------------------------------------------------------------
CREATE TABLE departments (
    department_id        INT PRIMARY KEY AUTO_INCREMENT,
    clinic_id            INT NOT NULL,
    name                 VARCHAR(100) NOT NULL,
    avg_consult_minutes  INT NOT NULL DEFAULT 10,   -- used for wait-time estimates
    is_active            BOOLEAN NOT NULL DEFAULT TRUE,

    CONSTRAINT chk_dept_minutes CHECK (avg_consult_minutes > 0),
    CONSTRAINT uq_dept_clinic_name UNIQUE (clinic_id, name),
    CONSTRAINT fk_dept_clinic FOREIGN KEY (clinic_id) REFERENCES clinics(clinic_id)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 4. doctors  (a doctor is a user with the 'doctor' role + a department)
--    room_name replaces the QFlow Counters table.
-- ---------------------------------------------------------------------
CREATE TABLE doctors (
    doctor_id      INT PRIMARY KEY AUTO_INCREMENT,
    user_id        INT NOT NULL,
    department_id  INT NOT NULL,
    specialization VARCHAR(100),
    room_name      VARCHAR(50),
    is_active      BOOLEAN NOT NULL DEFAULT TRUE,

    CONSTRAINT uq_doctors_user UNIQUE (user_id),
    CONSTRAINT fk_doctors_user FOREIGN KEY (user_id) REFERENCES users(user_id),
    CONSTRAINT fk_doctors_dept FOREIGN KEY (department_id) REFERENCES departments(department_id)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 5. doctor_schedules  (weekly availability, split into slots)
--    weekday: 0 = Monday ... 6 = Sunday
-- ---------------------------------------------------------------------
CREATE TABLE doctor_schedules (
    schedule_id   INT PRIMARY KEY AUTO_INCREMENT,
    doctor_id     INT NOT NULL,
    weekday       TINYINT NOT NULL,
    start_time    TIME NOT NULL,
    end_time      TIME NOT NULL,
    slot_minutes  INT NOT NULL DEFAULT 15,

    CONSTRAINT chk_sched_weekday CHECK (weekday BETWEEN 0 AND 6),
    CONSTRAINT chk_sched_time    CHECK (end_time > start_time),
    CONSTRAINT chk_sched_slot    CHECK (slot_minutes > 0),
    CONSTRAINT uq_sched UNIQUE (doctor_id, weekday, start_time),
    CONSTRAINT fk_sched_doctor FOREIGN KEY (doctor_id) REFERENCES doctors(doctor_id)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 6. patients  (was customers in QFlow Users)
--    user_id is optional: only set if the patient has their own login.
-- ---------------------------------------------------------------------
CREATE TABLE patients (
    patient_id         INT PRIMARY KEY AUTO_INCREMENT,
    clinic_id          INT NOT NULL,
    user_id            INT NULL,
    full_name          VARCHAR(100) NOT NULL,
    phone              VARCHAR(20) NOT NULL,
    date_of_birth      DATE,
    gender             ENUM('Male', 'Female', 'Other'),
    address            VARCHAR(255),
    emergency_contact  VARCHAR(100),
    created_at         DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT uq_patients_user UNIQUE (user_id),
    CONSTRAINT fk_patients_clinic FOREIGN KEY (clinic_id) REFERENCES clinics(clinic_id),
    CONSTRAINT fk_patients_user   FOREIGN KEY (user_id)   REFERENCES users(user_id),
    INDEX idx_patients_phone (clinic_id, phone),
    INDEX idx_patients_name  (clinic_id, full_name)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 7. appointments
--    Double-booking is prevented in the Python service: inside one
--    transaction it locks the doctor's row (SELECT ... FOR UPDATE),
--    checks for a live booking at the same slot, then saves.
--    The index idx_appt_doctor_day makes that check fast.
-- ---------------------------------------------------------------------
CREATE TABLE appointments (
    appointment_id  INT PRIMARY KEY AUTO_INCREMENT,
    clinic_id       INT NOT NULL,
    patient_id      INT NOT NULL,
    doctor_id       INT NOT NULL,
    slot_start      DATETIME NOT NULL,
    slot_end        DATETIME NOT NULL,
    status          ENUM('Booked', 'CheckedIn', 'Completed', 'Cancelled', 'NoShow')
                        NOT NULL DEFAULT 'Booked',
    reason          VARCHAR(255),
    created_by      INT NULL,
    created_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT chk_appt_time CHECK (slot_end > slot_start),
    CONSTRAINT fk_appt_clinic  FOREIGN KEY (clinic_id)  REFERENCES clinics(clinic_id),
    CONSTRAINT fk_appt_patient FOREIGN KEY (patient_id) REFERENCES patients(patient_id),
    CONSTRAINT fk_appt_doctor  FOREIGN KEY (doctor_id)  REFERENCES doctors(doctor_id),
    CONSTRAINT fk_appt_creator FOREIGN KEY (created_by) REFERENCES users(user_id),
    INDEX idx_appt_patient (patient_id, slot_start),
    INDEX idx_appt_doctor_day (doctor_id, slot_start)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 8. queues  (one queue per department per day)
--    last_token_number replaces QFlow's  MAX(token_number) + 1.
--    The service locks this row (SELECT ... FOR UPDATE), increments it,
--    and uses the new value, so two patients can never get the same token.
-- ---------------------------------------------------------------------
CREATE TABLE queues (
    queue_id           INT PRIMARY KEY AUTO_INCREMENT,
    department_id      INT NOT NULL,
    queue_date         DATE NOT NULL,
    status             ENUM('Active', 'Paused', 'Closed') NOT NULL DEFAULT 'Active',
    last_token_number  INT NOT NULL DEFAULT 0,

    CONSTRAINT uq_queue_dept_date UNIQUE (department_id, queue_date),
    CONSTRAINT fk_queue_dept FOREIGN KEY (department_id) REFERENCES departments(department_id)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 9. tokens  (a patient's place in a queue)
--    Status flow:
--      Waiting -> Called -> Serving -> Completed
--      plus Skipped, Cancelled, NoShow
--    "One active patient per doctor" is checked in the Python service
--    before a token is called.
-- ---------------------------------------------------------------------
CREATE TABLE tokens (
    token_id        INT PRIMARY KEY AUTO_INCREMENT,
    queue_id        INT NOT NULL,
    patient_id      INT NOT NULL,
    appointment_id  INT NULL,
    doctor_id       INT NULL,                -- set when the token is called
    token_number    INT NOT NULL,
    priority        ENUM('Normal', 'Senior', 'Emergency') NOT NULL DEFAULT 'Normal',
    status          ENUM('Waiting', 'Called', 'Serving', 'Completed',
                         'Skipped', 'Cancelled', 'NoShow') NOT NULL DEFAULT 'Waiting',
    joined_at       DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    called_at       DATETIME NULL,
    serving_at      DATETIME NULL,
    completed_at    DATETIME NULL,

    CONSTRAINT chk_token_number CHECK (token_number > 0),
    CONSTRAINT uq_token_queue_number UNIQUE (queue_id, token_number),
    CONSTRAINT uq_token_appointment UNIQUE (appointment_id),
    CONSTRAINT fk_token_queue   FOREIGN KEY (queue_id)       REFERENCES queues(queue_id),
    CONSTRAINT fk_token_patient FOREIGN KEY (patient_id)     REFERENCES patients(patient_id),
    CONSTRAINT fk_token_appt    FOREIGN KEY (appointment_id) REFERENCES appointments(appointment_id),
    CONSTRAINT fk_token_doctor  FOREIGN KEY (doctor_id)      REFERENCES doctors(doctor_id),
    INDEX idx_token_next (queue_id, status, priority, token_number),
    INDEX idx_token_doctor_status (doctor_id, status),
    INDEX idx_token_patient (patient_id, joined_at)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 10. token_events  (audit trail, was Queue_History in QFlow)
--     Records WHO did it and what changed, not just that it happened.
-- ---------------------------------------------------------------------
CREATE TABLE token_events (
    event_id       INT PRIMARY KEY AUTO_INCREMENT,
    token_id       INT NOT NULL,
    actor_user_id  INT NULL,                 -- NULL for system actions
    from_status    VARCHAR(20) NULL,         -- NULL when the token is created
    to_status      VARCHAR(20) NOT NULL,
    note           VARCHAR(255),
    created_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_event_token FOREIGN KEY (token_id)      REFERENCES tokens(token_id),
    CONSTRAINT fk_event_actor FOREIGN KEY (actor_user_id) REFERENCES users(user_id),
    INDEX idx_event_token (token_id, created_at)
) ENGINE=InnoDB;