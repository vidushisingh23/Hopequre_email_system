from db import get_db

db = get_db()
cur = db.cursor()

for row in cur.execute("SELECT * FROM email_logs"):
    print(dict(row))
