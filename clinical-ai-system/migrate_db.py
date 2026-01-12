from db import get_db

db = get_db()
cur = db.cursor()

# create clean patients table
cur.execute("""
CREATE TABLE IF NOT EXISTS patients_new (
    patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    email TEXT,
    assigned_doctor INTEGER,
    FOREIGN KEY (assigned_doctor) REFERENCES doctors(doctor_id)
)
""")

# copy data
cur.execute("""
INSERT INTO patients_new(patient_id, name, email, assigned_doctor)
SELECT patient_id, name, email, assigned_doctor FROM patients
""")

# replace old table
cur.execute("DROP TABLE patients")
cur.execute("ALTER TABLE patients_new RENAME TO patients")

db.commit()
db.close()

print("Database migration complete.")
