import os, requests, json
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")
URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3-flash-preview:generateContent"


def call_gemini(prompt):
    payload = {"contents":[{"parts":[{"text":prompt}]}]}
    r = requests.post(f"{URL}?key={API_KEY}", json=payload)
    return r.json()["candidates"][0]["content"]["parts"][0]["text"]


# ---------------- SESSION ANALYSIS ----------------
def analyze_session(summary):
    text = call_gemini(f"""
Analyze the session and return ONLY JSON with:
risk, email_text, anxiety, burnout_risk, depression_risk, self_harm_risk

Session:
{summary}
""")
    try:
        return json.loads(text)
    except:
        return {
            "risk":"HIGH","email_text":"Immediate review required.",
            "anxiety":7,"burnout_risk":6,"depression_risk":7,"self_harm_risk":8
        }


# ---------------- ADMIN INTENT EXTRACTOR ----------------
def interpret_admin_query(query):
    return call_gemini(f"""
You are a clinical admin AI.

Extract intent and entity in JSON only:

Examples:
{{"intent":"doctor_lookup","entity":"sanjeev"}}
{{"intent":"patient_lookup","entity":"vidushi"}}
{{"intent":"latest_session"}}
{{"intent":"latest_email"}}
{{"intent":"self_harm_stats"}}

If unclear:
{{"intent":"invalid"}}

Question: {query}
""")


# ---------------- HUMAN ANSWER GENERATOR ----------------
def humanize_answer(question, data):
    return call_gemini(f"""
You are a clinical admin assistant.

User Question:
{question}

Database Data:
{data}

Respond in natural professional English. No JSON.
""")
