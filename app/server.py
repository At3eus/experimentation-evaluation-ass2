"""Backend for the diff-visualization experiment.

Responsibilities:
  - serve the static frontend (app/static)
  - create anonymous participants; the participant number decides the list (odd -> A, even -> B)
  - serve the tasks for a participant's track
  - store responses and how each session ended (append to CSV) and export them

Run:  python server.py   ->  http://localhost:5050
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
SESSIONS_CSV = DATA_DIR / "sessions.csv"

RESPONSE_FIELDS = [
    "participant_id", "participant_number", "track", "list", "task_id", "scenario", "kind", "half",
    "layout", "position", "answer", "correct", "time_ms", "timestamp",
]
PARTICIPANT_FIELDS = [
    "participant_id", "participant_number", "track", "list", "reads_code", "programming_years",
    "diff_familiarity", "is_pilot", "started_at",
]
SESSION_FIELDS = [
    "participant_id", "participant_number", "status", "answered", "total", "finished_at",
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


def list_for_number(number: int) -> str:
    """Counterbalancing list from the participant number: odd -> A, even -> B.

    List A: S1 unified, S2 side-by-side. List B: the reverse (see static/app.js, assignLayouts).
    Number participants separately per track (1, 2, 3, ... in each) so A and B stay balanced within a track.
    """
    return "A" if number % 2 == 1 else "B"


@app.get("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.post("/api/participants")
def create_participant():
    """Body: participant number + background form answers. Returns participant id, number, track, list."""
    body = request.get_json(force=True)
    try:
        number = int(body.get("participant_number"))
    except (TypeError, ValueError):
        number = 0
    if number < 1:
        return jsonify({"error": "participant_number must be a whole number >= 1"}), 400
    track = "code" if body.get("reads_code") == "yes" else "text"
    participant = {
        "participant_id": uuid.uuid4().hex[:8],
        "participant_number": number,
        "track": track,
        "list": list_for_number(number),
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


@app.post("/api/finish")
def finish_session():
    """Body: participant_id, participant_number, status ("completed" | "ended_early"), answered, total."""
    body = request.get_json(force=True)
    if body.get("status") not in ("completed", "ended_early"):
        return jsonify({"error": "unknown status"}), 400
    body["finished_at"] = datetime.now(timezone.utc).isoformat()
    append_row(SESSIONS_CSV, SESSION_FIELDS, body)
    return jsonify({"ok": True})


@app.get("/api/export/<name>")
def export_csv(name: str):
    """Download responses.csv, participants.csv or sessions.csv.

    TODO(app): protect with a simple token before deploying publicly.
    """
    path = {"responses": RESPONSES_CSV, "participants": PARTICIPANTS_CSV, "sessions": SESSIONS_CSV}.get(name)
    if path is None or not path.exists():
        return jsonify({"error": "no data"}), 404
    return send_file(path, as_attachment=True)


if __name__ == "__main__":
    # macOS uses port 5000 for AirPlay, so the default is 5050
    app.run(debug=True, port=int(os.environ.get("PORT", 5050)))
