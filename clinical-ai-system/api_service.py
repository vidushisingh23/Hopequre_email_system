from flask import Flask, jsonify, request
from db import get_db
from crypto_utils import decrypt_text

app = Flask(__name__)

API_KEY = "hopequre_test_token_2026"


def require_token():
    token = request.headers.get("X-API-KEY")
    if token != API_KEY:
        return False
    return True


@app.before_request
def authenticate():
    if request.path.startswith("/api/"):
        if not require_token():
            return jsonify({"error": "Unauthorized"}), 401


@app.route("/api/health")
def health():
    return jsonify({"status": "HopeQure Clinical API running"})


@app.route("/api/patients", methods=["GET"])
def patients():
    db = get_db()
    cur = db.cursor()
    cur.execute("SELECT patient_id, name, email, assigned_doctor FROM patients")
    rows = cur.fetchall()
    db.close()

    return jsonify([
        {
            "patient_id": r[0],
            "name": r[1],
            "email": r[2],
            "assigned_doctor": r[3]
        }
        for r in rows
    ])


@app.route("/api/doctors", methods=["GET"])
def doctors():
    db = get_db()
    cur = db.cursor()
    cur.execute("SELECT doctor_id, name, email FROM doctors")
    rows = cur.fetchall()
    db.close()

    return jsonify([
        {
            "doctor_id": r[0],
            "name": r[1],
            "email": r[2]
        }
        for r in rows
    ])


@app.route("/api/patients/<int:pid>/sessions", methods=["GET"])
def sessions(pid):
    db = get_db()
    cur = db.cursor()
    cur.execute("""
        SELECT session_id, short_summary
        FROM clinical_sessions
        WHERE patient_id = ?
    """, (pid,))
    rows = cur.fetchall()
    db.close()

    return jsonify([
        {
            "session_id": r[0],
            "short_summary": r[1]
        }
        for r in rows
    ])


@app.route("/api/email-logs", methods=["GET"])
def email_logs():
    db = get_db()
    cur = db.cursor()
    cur.execute("""
        SELECT log_id, patient_id, session_id, email_body,
               recipient_type, anxiety, burnout_risk, depression_risk, self_harm_risk
        FROM email_logs
        ORDER BY log_id DESC
    """)
    rows = cur.fetchall()
    db.close()

    logs = []
    for r in rows:
        logs.append({
            "log_id": r[0],
            "patient_id": r[1],
            "session_id": r[2],
            "email_body": decrypt_text(r[3]),
            "recipient_type": r[4],
            "anxiety": r[5],
            "burnout_risk": r[6],
            "depression_risk": r[7],
            "self_harm_risk": r[8]
        })

    return jsonify(logs)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=9000, debug=True)
