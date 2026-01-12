import os
import pickle
import sqlite3
from dotenv import load_dotenv
import google.generativeai as genai
from sentence_transformers import SentenceTransformer
import faiss

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

DB_PATH = "clinic.db"
VECTOR_FILE = "vector_store.pkl"
model = SentenceTransformer("all-MiniLM-L6-v2")

def fetch_all_records():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    cur = con.cursor()

    cur.execute("""
        SELECT s.session_id, p.name AS patient, d.name AS doctor, s.short_summary
        FROM clinical_sessions s
        JOIN patients p ON s.patient_id=p.patient_id
        JOIN doctors d ON p.assigned_doctor=d.doctor_id
    """)

    records = []
    for r in cur.fetchall():
        text = f"Session {r['session_id']} Patient {r['patient']} Doctor {r['doctor']} Summary: {r['short_summary']}"
        records.append(text)

    con.close()
    return records

def build_vector_store():
    texts = fetch_all_records()
    embeddings = model.encode(texts)

    index = faiss.IndexFlatL2(embeddings.shape[1])
    index.add(embeddings)

    with open(VECTOR_FILE, "wb") as f:
        pickle.dump((index, texts), f)

def rag_query(question):
    with open(VECTOR_FILE, "rb") as f:
        index, texts = pickle.load(f)

    q_emb = model.encode([question])
    _, ids = index.search(q_emb, 3)
    context = "\n".join([texts[i] for i in ids[0]])

    prompt = f"""
You are a clinical AI assistant.
Answer naturally like ChatGPT.

Context:
{context}

User Question:
{question}
"""

    response = genai.GenerativeModel("gemini-pro").generate_content(prompt)
    return response.text.strip()
