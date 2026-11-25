"""Backend for the diff-visualization experiment.

Responsibilities:
  - serve the static frontend (app/static)
  - create anonymous participants and assign them to a counterbalancing list (A/B)
  - serve the tasks for a participant's track
  - store responses (append to CSV) and export them

Run:  python server.py   ->  http://localhost:5000
"""

from __future__ import annotations

import csv
import json
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path

from flask import Flask, jsonify, request, send_file, send_from_directory

ROOT = Path(__file__).resolve().parent
TASKS_DIR = ROOT / "tasks"
DATA_DIR = ROOT.parent / "data" / "raw"
RESPONSES_CSV = DATA_DIR / "responses.csv"
PARTICIPANTS_CSV = DATA_DIR / "participants.csv"

RESPONSE_FIELDS = [
    "participant_id", "track", "list", "task_id", "scenario", "kind", "half",
    "layout", "position", "answer", "correct", "time_ms", "timestamp",
]
PARTICIPANT_FIELDS = [
    "participant_id", "track", "list", "reads_code", "programming_years",
    "diff_familiarity", "is_pilot", "started_at",
]

app = Flask(__name__, static_folder="static", static_url_path="")


def load_tasks(track: str) -> list[dict]:
    with open(TASKS_DIR / f"{track}_tasks.json", encoding="utf-8") as f:
        return json.load(f)


def append_row(path: Path, fields: list[str], row: dict) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    new_file = not path.exists()
    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        if new_file:
            writer.writeheader()
        writer.writerow({k: row.get(k, "") for k in fields})


def next_list(track: str) -> str:
    """Balanced assignment: alternate A/B within each track.

    TODO(app): count only completed, non-pilot participants if dropouts unbalance the lists.
    """
    if not PARTICIPANTS_CSV.exists():
        return "A"
    with open(PARTICIPANTS_CSV, encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["track"] == track and r["is_pilot"] != "1"]
    n_a = sum(r["list"] == "A" for r in rows)
    return "A" if n_a <= len(rows) - n_a else "B"


@app.get("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.post("/api/participants")
def create_participant():
    """Body: background form answers. Returns participant id, track, list."""
    body = request.get_json(force=True)
    track = "code" if body.get("reads_code") == "yes" else "text"
    participant = {
        "participant_id": uuid.uuid4().hex[:8],
        "track": track,
        "list": next_list(track),
        "reads_code": body.get("reads_code", ""),
        "programming_years": body.get("programming_years", ""),
        "diff_familiarity": body.get("diff_familiarity", ""),
        "is_pilot": "1" if body.get("is_pilot") else "0",
        "started_at": datetime.now(timezone.utc).isoformat(),
    }
    append_row(PARTICIPANTS_CSV, PARTICIPANT_FIELDS, participant)
    return jsonify(participant)


@app.get("/api/tasks/<track>")
def get_tasks(track: str):
    """Returns tasks for a track. Layout assignment + shuffling happen in the frontend
    (static/app.js) based on the participant's list.

    TODO(app): strip the "unintended" field before sending (participants could read it in devtools).
    """
    if track not in ("code", "text"):
        return jsonify({"error": "unknown track"}), 404
    return jsonify(load_tasks(track))


@app.get("/api/practice/<track>")
def get_practice(track: str):
    with open(TASKS_DIR / "practice.json", encoding="utf-8") as f:
        return jsonify(json.load(f)[track])


@app.post("/api/responses")
def save_response():
    """Body: one response object (see RESPONSE_FIELDS).

    TODO(app): compute `correct` on the server from the task kind instead of trusting the client.
    TODO(app): ignore duplicates (same participant_id + task_id), e.g. after a page refresh.
    """
    body = request.get_json(force=True)
    body["timestamp"] = datetime.now(timezone.utc).isoformat()
    append_row(RESPONSES_CSV, RESPONSE_FIELDS, body)
    return jsonify({"ok": True})


@app.get("/api/export/<name>")
def export_csv(name: str):
    """Download responses.csv or participants.csv.

    TODO(app): protect with a simple token before deploying publicly.
    """
    path = {"responses": RESPONSES_CSV, "participants": PARTICIPANTS_CSV}.get(name)
    if path is None or not path.exists():
        return jsonify({"error": "no data"}), 404
    return send_file(path, as_attachment=True)


if __name__ == "__main__":
    # macOS uses port 5000 for AirPlay, so the default is 5050
    app.run(debug=True, port=int(os.environ.get("PORT", 5050)))
