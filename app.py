from flask import Flask, jsonify

app = Flask(__name__)

NOTES = [
    {"id": 1, "note": "My first note"},
    {"id": 2, "note": "Learning Docker and Git"},
]

@app.get("/")
def home():
    return "Welcome! Visit /notes or /health"

@app.get("/notes")
def get_notes():
    return jsonify(NOTES)

@app.get("/health")
def health():
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
