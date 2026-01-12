from flask import Flask, request, jsonify, render_template, session, redirect
from db import get_db
from ai_engine import analyze_session, interpret_admin_query, humanize_answer
from aws_mailer import send_email
from crypto_utils import encrypt_text, decrypt_text
import json

app = Flask(__name__, template_folder="templates")
app.secret_key="clinical_admin_secret"


@app.route("/")
def home():
    return render_template("add_session.html")


@app.route("/login",methods=["GET","POST"])
def login():
    if request.method=="POST":
        if request.form["username"]=="admin" and request.form["password"]=="hopequre123":
            session["admin"]=True
            return redirect("/dashboard")
    return render_template("login.html")


@app.route("/dashboard")
def dashboard():
    if not session.get("admin"):
        return redirect("/login")
    return render_template("dashboard.html")


# ---------------- MAIN ADMIN RAG SEARCH ----------------
@app.route("/api/admin-search",methods=["POST"])
def admin_search():
    if not session.get("admin"):
        return jsonify({"answer":"Unauthorized"}),403

    q=request.json["query"]
    intent_raw=interpret_admin_query(q)

    try:
        intent=json.loads(intent_raw)
    except:
        return jsonify({"answer":"I could not understand your question."})

    db=get_db()
    cur=db.cursor()

    if intent["intent"]=="doctor_lookup":
        cur.execute("SELECT * FROM doctors WHERE name LIKE ? OR email LIKE ?",
                    (f"%{intent['entity']}%",f"%{intent['entity']}%"))
        rows=[dict(r) for r in cur.fetchall()]

    elif intent["intent"]=="patient_lookup":
        cur.execute("SELECT * FROM patients WHERE name LIKE ? OR email LIKE ?",
                    (f"%{intent['entity']}%",f"%{intent['entity']}%"))
        rows=[dict(r) for r in cur.fetchall()]

    elif intent["intent"]=="latest_session":
        cur.execute("SELECT short_summary FROM clinical_sessions ORDER BY session_id DESC LIMIT 1")
        r=cur.fetchone()
        rows=decrypt_text(r["short_summary"]) if r else "No sessions found."

    elif intent["intent"]=="latest_email":
        cur.execute("SELECT email_body FROM email_logs ORDER BY log_id DESC LIMIT 1")
        r=cur.fetchone()
        rows=decrypt_text(r["email_body"]) if r else "No emails found."

    elif intent["intent"]=="self_harm_stats":
        cur.execute("SELECT self_harm_risk FROM email_logs")
        rows=[r["self_harm_risk"] for r in cur.fetchall()]

    else:
        return jsonify({"answer":"Please provide more information."})

    db.close()
    answer=humanize_answer(q,rows)
    return jsonify({"answer":answer})


# ---------------- SESSION ANALYSIS PIPELINE ----------------
@app.route("/analyze-session",methods=["POST"])
def analyze():
    summary=request.json["summary"]
    res=analyze_session(summary)

    db=get_db()
    cur=db.cursor()
    cur.execute("SELECT patient_id,email,assigned_doctor FROM patients LIMIT 1")
    pid,pemail,did=cur.fetchone()
    cur.execute("SELECT email FROM doctors WHERE doctor_id=?",(did,))
    demail=cur.fetchone()[0]

    recipient=demail if res["risk"]=="HIGH" else pemail
    send_email(recipient,"HopeQure Follow-up",res["email_text"])

    enc_sum=encrypt_text(summary)
    enc_mail=encrypt_text(res["email_text"])

    cur.execute("INSERT INTO clinical_sessions(patient_id,short_summary) VALUES (?,?)",(pid,enc_sum))
    sid=cur.lastrowid

    cur.execute("""INSERT INTO email_logs(patient_id,session_id,email_body,recipient_type,
                anxiety,burnout_risk,depression_risk,self_harm_risk)
                VALUES (?,?,?,?,?,?,?,?)""",
                (pid,sid,enc_mail,res["risk"],res["anxiety"],res["burnout_risk"],
                 res["depression_risk"],res["self_harm_risk"]))

    db.commit()
    db.close()
    return jsonify({"recipient":recipient,"risk":res["risk"]})


if __name__=="__main__":
    app.run(host="0.0.0.0",port=9000,debug=True)
