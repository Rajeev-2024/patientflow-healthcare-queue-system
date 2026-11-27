-- =====================================================================
-- PatientFlow - demo data
-- Run AFTER schema.sql:  mysql -u root -p patientflow < database/seed.sql
-- All demo users share the password:  Password@123  (stored as a bcrypt hash)
-- Dates and times are relative to today (CURDATE()), so the demo
-- always shows "today's" queue. Run this file only ONCE on an empty database.
-- =====================================================================

USE patientflow;

-- 1. Clinic ------------------------------------------------------------
INSERT INTO clinics (clinic_id, name, address, phone) VALUES
(1, 'City Care Hospital', 'Kukatpally, Hyderabad', '9876543210');

-- 2. Users (admin, reception, 3 doctors, 1 patient with a login) -------
INSERT INTO users (user_id, clinic_id, full_name, email, password_hash, role) VALUES
(1, 1, 'Raj Admin',       'admin@citycare.com',     '$2b$12$vIbYPMwH3h.SSjxSOd448ek0/eA5.QswQ.deYaRCFg65cHtag/oTK', 'admin'),
(2, 1, 'Sita Reception',  'sita@citycare.com',      '$2b$12$vIbYPMwH3h.SSjxSOd448ek0/eA5.QswQ.deYaRCFg65cHtag/oTK', 'reception'),
(3, 1, 'Dr. Kumar',       'kumar@citycare.com',     '$2b$12$vIbYPMwH3h.SSjxSOd448ek0/eA5.QswQ.deYaRCFg65cHtag/oTK', 'doctor'),
(4, 1, 'Dr. Meena',       'meena@citycare.com',     '$2b$12$vIbYPMwH3h.SSjxSOd448ek0/eA5.QswQ.deYaRCFg65cHtag/oTK', 'doctor'),
(5, 1, 'Dr. Rao',         'rao@citycare.com',       '$2b$12$vIbYPMwH3h.SSjxSOd448ek0/eA5.QswQ.deYaRCFg65cHtag/oTK', 'doctor'),
(6, 1, 'Priya Sharma',    'priya@gmail.com',        '$2b$12$vIbYPMwH3h.SSjxSOd448ek0/eA5.QswQ.deYaRCFg65cHtag/oTK', 'patient');

-- 3. Departments --------------------------------------------------------
INSERT INTO departments (department_id, clinic_id, name, avg_consult_minutes) VALUES
(1, 1, 'General Medicine', 10),
(2, 1, 'Dental',           20),
(3, 1, 'Pediatrics',       15);

-- 4. Doctors (each points to a doctor-user and a department) -----------
INSERT INTO doctors (doctor_id, user_id, department_id, specialization, room_name) VALUES
(1, 3, 1, 'General Physician', 'Room 1'),
(2, 4, 2, 'Dentist',           'Room 2'),
(3, 5, 3, 'Pediatrician',      'Room 3');

-- 5. Weekly schedules (weekday: 0 = Monday ... 6 = Sunday) -------------
INSERT INTO doctor_schedules (doctor_id, weekday, start_time, end_time, slot_minutes) VALUES
(1, 0, '09:00:00', '13:00:00', 15),
(1, 0, '16:00:00', '19:00:00', 15),
(1, 2, '09:00:00', '13:00:00', 15),
(1, 4, '09:00:00', '13:00:00', 15),
(2, 1, '10:00:00', '14:00:00', 30),
(2, 3, '10:00:00', '14:00:00', 30),
(3, 0, '14:00:00', '18:00:00', 15),
(3, 2, '14:00:00', '18:00:00', 15),
(3, 4, '14:00:00', '18:00:00', 15);

-- 6. Patients (patient 2 has a login: user 6; the rest are walk-ins) ----
INSERT INTO patients (patient_id, clinic_id, user_id, full_name, phone, date_of_birth, gender, address, emergency_contact) VALUES
(1, 1, NULL, 'Ravi Kumar',     '9876500001', '1998-04-12', 'Male',   'Miyapur, Hyderabad',     'Suresh Kumar - 9876511111'),
(2, 1, 6,    'Priya Sharma',   '9876500002', '2001-09-30', 'Female', 'Kukatpally, Hyderabad',  'Anil Sharma - 9876522222'),
(3, 1, NULL, 'Arjun Reddy',    '9876500003', '1995-01-20', 'Male',   'KPHB, Hyderabad',        'Lata Reddy - 9876533333'),
(4, 1, NULL, 'Lakshmi Devi',   '9876500004', '1950-06-15', 'Female', 'Moosapet, Hyderabad',    'Ramesh - 9876544444'),
(5, 1, NULL, 'Suresh Babu',    '9876500005', '1985-11-02', 'Male',   'Bachupally, Hyderabad',  'Geeta Babu - 9876555555'),
(6, 1, NULL, 'Anitha Rao',     '9876500006', '1992-07-08', 'Female', 'Nizampet, Hyderabad',    'Vijay Rao - 9876566666'),
(7, 1, NULL, 'Baby Rohan',     '9876500007', '2021-03-14', 'Male',   'Miyapur, Hyderabad',     'Kavya (mother) - 9876577777'),
(8, 1, NULL, 'Mohammed Ali',   '9876500008', '1978-12-25', 'Male',   'Balanagar, Hyderabad',   'Fatima Ali - 9876588888');

-- 7. Appointments (times are relative to today) ------------------------
INSERT INTO appointments (appointment_id, clinic_id, patient_id, doctor_id, slot_start, slot_end, status, reason, created_by) VALUES
(1, 1, 1, 1, TIMESTAMP(CURDATE(), '10:00:00'), TIMESTAMP(CURDATE(), '10:15:00'), 'Completed', 'Fever',            2),
(2, 1, 3, 1, TIMESTAMP(CURDATE(), '10:15:00'), TIMESTAMP(CURDATE(), '10:30:00'), 'CheckedIn', 'Stomach pain',     2),
(3, 1, 2, 1, TIMESTAMP(CURDATE(), '10:30:00'), TIMESTAMP(CURDATE(), '10:45:00'), 'Booked',    'Regular checkup',  2),
(4, 1, 5, 1, TIMESTAMP(CURDATE(), '10:45:00'), TIMESTAMP(CURDATE(), '11:00:00'), 'Cancelled', 'Cold and cough',   2),
(5, 1, 7, 3, TIMESTAMP(CURDATE(), '14:00:00'), TIMESTAMP(CURDATE(), '14:15:00'), 'Booked',    'Vaccination',      2),
(6, 1, 6, 2, TIMESTAMP(DATE_ADD(CURDATE(), INTERVAL 1 DAY), '10:00:00'),
             TIMESTAMP(DATE_ADD(CURDATE(), INTERVAL 1 DAY), '10:30:00'), 'Booked', 'Tooth pain', 2);

-- 8. Today's queues (last_token_number = tokens handed out so far) -----
INSERT INTO queues (queue_id, department_id, queue_date, status, last_token_number) VALUES
(1, 1, CURDATE(), 'Active', 4),
(2, 2, CURDATE(), 'Active', 1),
(3, 3, CURDATE(), 'Active', 0);

-- 9. Tokens in today's queues ------------------------------------------
--    Token 1: Completed.  Token 2: Called (with Dr. Kumar right now).
--    Tokens 3 and 4: Waiting (token 3 is a Senior, so is called first).
INSERT INTO tokens (token_id, queue_id, patient_id, appointment_id, doctor_id, token_number, priority, status,
                    joined_at, called_at, serving_at, completed_at) VALUES
(1, 1, 1, 1,    1,    1, 'Normal', 'Completed', TIMESTAMP(CURDATE(), '09:55:00'), TIMESTAMP(CURDATE(), '10:00:00'),
                                                 TIMESTAMP(CURDATE(), '10:02:00'), TIMESTAMP(CURDATE(), '10:12:00')),
(2, 1, 3, 2,    1,    2, 'Normal', 'Called',    TIMESTAMP(CURDATE(), '10:10:00'), TIMESTAMP(CURDATE(), '10:13:00'), NULL, NULL),
(3, 1, 4, NULL, NULL, 3, 'Senior', 'Waiting',   TIMESTAMP(CURDATE(), '10:20:00'), NULL, NULL, NULL),
(4, 1, 8, NULL, NULL, 4, 'Normal', 'Waiting',   TIMESTAMP(CURDATE(), '10:25:00'), NULL, NULL, NULL),
(5, 2, 5, NULL, NULL, 1, 'Normal', 'Waiting',   TIMESTAMP(CURDATE(), '10:30:00'), NULL, NULL, NULL);

-- 10. Audit trail: one line per status change ---------------------------
INSERT INTO token_events (token_id, actor_user_id, from_status, to_status, note, created_at) VALUES
(1, 2, NULL,      'Waiting',   'Checked in at reception', TIMESTAMP(CURDATE(), '09:55:00')),
(1, 3, 'Waiting', 'Called',    NULL,                      TIMESTAMP(CURDATE(), '10:00:00')),
(1, 3, 'Called',  'Serving',   NULL,                      TIMESTAMP(CURDATE(), '10:02:00')),
(1, 3, 'Serving', 'Completed', NULL,                      TIMESTAMP(CURDATE(), '10:12:00')),
(2, 2, NULL,      'Waiting',   'Checked in at reception', TIMESTAMP(CURDATE(), '10:10:00')),
(2, 3, 'Waiting', 'Called',    NULL,                      TIMESTAMP(CURDATE(), '10:13:00')),
(3, 2, NULL,      'Waiting',   'Walk-in, senior citizen', TIMESTAMP(CURDATE(), '10:20:00')),
(4, 2, NULL,      'Waiting',   'Walk-in',                 TIMESTAMP(CURDATE(), '10:25:00')),
(5, 2, NULL,      'Waiting',   'Walk-in',                 TIMESTAMP(CURDATE(), '10:30:00'));

-- Quick check after running:
--   SELECT COUNT(*) FROM users;          -- 6
--   SELECT COUNT(*) FROM patients;       -- 8
--   SELECT COUNT(*) FROM tokens;         -- 5