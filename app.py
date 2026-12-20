import os
import time
from flask import Flask, jsonify, redirect, render_template_string, request, url_for
import psycopg2
from psycopg2.extras import RealDictCursor

app = Flask(__name__)

DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    "postgresql://notes_user:notes_pass@db:5432/notes_db",
)

def get_connection(retries: int = 10, delay: float = 2.0):
    last_err = None
    for attempt in range(1, retries + 1):
        try:
            return psycopg2.connect(DATABASE_URL)
        except psycopg2.OperationalError as exc:
            last_err = exc
            print(f"DB not ready (attempt {attempt}/{retries}): {exc}", flush=True)
            time.sleep(delay)
    raise last_err

def init_db():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS notes (
                    id SERIAL PRIMARY KEY,
                    title TEXT NOT NULL,
                    body TEXT,
                    meta TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                """
            )
        conn.commit()

def fetch_notes():
    with get_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT id, title, body, meta FROM notes ORDER BY id ASC;")
            return cur.fetchall()

@app.route("/")
def home():
    notes = fetch_notes()
    html = "<h1>My Notes</h1><ul>" + "".join(
        f"<li>#{n['id']} <b>{n['title']}</b>: {n['body'] or ''}</li>" for n in notes
    ) + "</ul>"
    return render_template_string(html)

@app.route("/notes", methods=["GET"])
def get_notes():
    return jsonify(fetch_notes())

@app.route("/notes", methods=["POST"])
def create_note():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or data.get("note") or "").strip()
    body = (data.get("body") or "").strip() or None
    meta = (data.get("meta") or "").strip() or None
    if not title:
        return jsonify({"error": "title is required"}), 400
    with get_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                INSERT INTO notes (title, body, meta)
                VALUES (%s, %s, %s)
                RETURNING id, title, body, meta;
                """,
                (title, body, meta),
            )
            row = cur.fetchone()
        conn.commit()
    return jsonify(row), 201

@app.route("/health")
def health():
    try:
        with get_connection(retries=1, delay=0) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1;")
        return jsonify({"status": "ok", "db": "connected"})
    except Exception as exc:
        return jsonify({"status": "degraded", "db": str(exc)}), 503

init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
