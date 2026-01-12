from db import get_db

db = get_db()
cur = db.cursor()

cur.executescript("""
DROP TABLE IF EXISTS doctors;
DROP TABLE IF EXISTS patients;
DROP TABLE IF EXISTS clinical_sessions;
DROP TABLE IF EXISTS email_logs;

CREATE TABLE doctors (
    doctor_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    email TEXT
);

CREATE TABLE patients (
    patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    email TEXT,
    assigned_doctor INTEGER,
    FOREIGN KEY (assigned_doctor) REFERENCES doctors(doctor_id)
);

CREATE TABLE clinical_sessions (
    session_id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER,
    short_summary TEXT
);

CREATE TABLE email_logs (
    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER,
    session_id INTEGER,
    email_body TEXT,
    recipient_type TEXT,
    anxiety INTEGER,
    burnout_risk INTEGER,
    depression_risk INTEGER,
    self_harm_risk INTEGER
);
""")

db.commit()
db.close()
print("Fresh clinic.db created successfully.")
