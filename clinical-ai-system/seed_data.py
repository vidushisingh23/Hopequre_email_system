from db import get_db

db = get_db()
cur = db.cursor()

# Clean previous data
cur.execute("DELETE FROM email_logs")
cur.execute("DELETE FROM clinical_sessions")
cur.execute("DELETE FROM patients")
cur.execute("DELETE FROM doctors")

# Reset autoincrement counters
cur.execute("DELETE FROM sqlite_sequence")

# Insert doctor
cur.execute("""
INSERT INTO doctors (name, email)
VALUES (?, ?)
""", ("Primary Doctor", "sanjeevrptt@gmail.com"))

doctor_id = cur.lastrowid

# Insert patient linked to doctor
cur.execute("""
INSERT INTO patients (name, email, assigned_doctor)
VALUES (?, ?, ?)
""", ("Primary Patient", "vidssspu@gmail.com", doctor_id))

db.commit()
db.close()

print("Doctor and patient linked correctly.")
