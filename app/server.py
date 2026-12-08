"""Backend for the diff-visualization experiment.

Responsibilities:
  - serve the static frontend (app/static)
  - create anonymous participants; the participant number decides the list (odd -> A, even -> B);
    number 0 = test run: saved with is_pilot = 1 and never counted in the analysis
  - serve the tasks for a participant's track WITHOUT the answer key
  - score every response on the server and store it (append to CSV); ignore duplicates
  - record how each session ended and export the data (token-protected)
  - keep data/raw/results.csv up to date: ONE file for the analysis, one row per answered task with the
    questionnaire answers, the expected and given answer, correctness, task time and the session timers

Run:  python server.py   ->  http://localhost:5050
Env:  PORT (default 5050), EXPORT_TOKEN (enables /api/export), FLASK_DEBUG=1 (local development only;
      never with a public link: the debugger lets visitors run code on this computer)
"""

from __future__ import annotations

import csv
import json
import os
import secrets
import threading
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
RESULTS_CSV = DATA_DIR / "results.csv"

RESPONSE_FIELDS = [
    "participant_id", "participant_number", "track", "list", "task_id", "scenario", "kind", "half",
    "difficulty", "layout", "position", "answer", "correct", "time_ms", "timestamp",
]
PARTICIPANT_FIELDS = [
    "participant_id", "participant_number", "track", "list", "reads_code", "programming_years",
    "diff_familiarity", "questionnaire_ms", "is_pilot", "started_at",
]
SESSION_FIELDS = [
    "participant_id", "participant_number", "status", "answered", "total",
    "practice_ms", "tasks_ms", "total_ms", "finished_at",
]
# results.csv = responses joined with the participant's questionnaire and the session timers
RESULT_FIELDS = [
    # who
    "participant_id", "participant_number", "is_pilot", "track", "list",
    # questionnaire
    "reads_code", "programming_years", "diff_familiarity", "questionnaire_ms",
    # task
    "position", "task_id", "scenario", "half", "difficulty", "kind", "layout",
    # answer: expected from the answer key, given by the participant, correct = 1 if they match
    "expected_answer", "answer", "correct", "time_ms",
    # session
    "status", "answered", "total", "practice_ms", "tasks_ms", "total_ms", "started_at", "finished_at",
]
TRACKS = ("code", "text")
HIDDEN_TASK_FIELDS = ("kind", "unintended")   # the answer key never leaves the server

app = Flask(__name__, static_folder="static", static_url_path="")
lock = threading.Lock()


def load_tasks(track: str) -> list[dict]:
    with open(TASKS_DIR / f"{track}_tasks.json", encoding="utf-8") as f:
        return json.load(f)


def find_task(track: str, task_id: str) -> dict | None:
    return next((t for t in load_tasks(track) if t["id"] == task_id), None)


def read_rows(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def append_row(path: Path, fields: list[str], row: dict) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    new_file = not path.exists()
    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        if new_file:
            writer.writeheader()
        writer.writerow({k: row.get(k, "") for k in fields})


def build_results() -> None:
    """Rewrite results.csv from participants.csv, responses.csv and sessions.csv.

    Sessions without a finish row (participant closed the page) get status "unfinished".
    Call with `lock` held.
    """
    participants = {r["participant_id"]: r for r in read_rows(PARTICIPANTS_CSV)}
    sessions = {r["participant_id"]: r for r in read_rows(SESSIONS_CSV)}
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with open(RESULTS_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=RESULT_FIELDS)
        writer.writeheader()
        for resp in read_rows(RESPONSES_CSV):
            part = participants.get(resp["participant_id"], {})
            sess = sessions.get(resp["participant_id"], {"status": "unfinished"})
            row = {**part, **sess, **resp}
            row["expected_answer"] = "yes" if resp.get("kind") == "correct" else "no"
            writer.writerow({k: row.get(k, "") for k in RESULT_FIELDS})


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
    """Body: participant number + background form answers. Returns participant id, number, track, list.

    A number already used by a real (non-pilot) participant in the same track is refused with 409.
    Number 0 is a test run (like ?pilot=1): it may be reused and is marked is_pilot = 1.
    """
    body = request.get_json(force=True)
    try:
        number = int(body.get("participant_number"))
    except (TypeError, ValueError):
        number = -1
    if number < 0:
        return jsonify({"error": "participant_number must be a whole number >= 0"}), 400
    track = "code" if body.get("reads_code") == "yes" else "text"
    is_pilot = bool(body.get("is_pilot")) or number == 0   # 0 = test run, not counted

    with lock:
        if not is_pilot and any(
            r["track"] == track and r["participant_number"] == str(number) and r["is_pilot"] != "1"
            for r in read_rows(PARTICIPANTS_CSV)
        ):
            return jsonify({"error": "number_used", "track": track, "participant_number": number}), 409
        participant = {
            "participant_id": uuid.uuid4().hex[:8],
            "participant_number": number,
            "track": track,
            "list": list_for_number(number),
            "reads_code": body.get("reads_code", ""),
            "programming_years": body.get("programming_years", ""),
            "diff_familiarity": body.get("diff_familiarity", ""),
            "questionnaire_ms": body.get("questionnaire_ms", ""),
            "is_pilot": "1" if is_pilot else "0",
            "started_at": datetime.now(timezone.utc).isoformat(),
        }
        append_row(PARTICIPANTS_CSV, PARTICIPANT_FIELDS, participant)
    return jsonify(participant)


@app.get("/api/tasks/<track>")
def get_tasks(track: str):
    """Tasks for a track, without the answer key. Layout assignment + order happen in static/app.js."""
    if track not in TRACKS:
        return jsonify({"error": "unknown track"}), 404
    return jsonify([{k: v for k, v in t.items() if k not in HIDDEN_TASK_FIELDS} for t in load_tasks(track)])


@app.get("/api/practice/<track>")
def get_practice(track: str):
    """Practice tasks (one per layout). They include `kind`, because practice shows feedback."""
    if track not in TRACKS:
        return jsonify({"error": "unknown track"}), 404
    with open(TASKS_DIR / "practice.json", encoding="utf-8") as f:
        return jsonify(json.load(f)[track])


@app.post("/api/responses")
def save_response():
    """Body: participant_id, task_id, layout, position, answer ("yes" | "no"), time_ms.

    Track, list and number come from participants.csv; scenario, kind, half, difficulty and `correct`
    come from the task file. A second answer to the same task by the same participant is ignored.
    """
    body = request.get_json(force=True)
    pid, task_id, answer = body.get("participant_id"), body.get("task_id"), body.get("answer")
    if answer not in ("yes", "no") or body.get("layout") not in ("unified", "side-by-side"):
        return jsonify({"error": "bad answer or layout"}), 400

    with lock:
        participant = next((r for r in read_rows(PARTICIPANTS_CSV) if r["participant_id"] == pid), None)
        if participant is None:
            return jsonify({"error": "unknown participant"}), 404
        task = find_task(participant["track"], task_id)
        if task is None:
            return jsonify({"error": "unknown task"}), 404
        if any(r["participant_id"] == pid and r["task_id"] == task_id for r in read_rows(RESPONSES_CSV)):
            return jsonify({"ok": True, "duplicate": True})
        append_row(RESPONSES_CSV, RESPONSE_FIELDS, {
            "participant_id": pid,
            "participant_number": participant["participant_number"],
            "track": participant["track"],
            "list": participant["list"],
            "task_id": task_id,
            "scenario": task["scenario"],
            "kind": task["kind"],
            "half": task["half"],
            "difficulty": task.get("difficulty", "normal"),
            "layout": body["layout"],
            "position": body.get("position", ""),
            "answer": answer,
            "correct": 1 if (answer == "yes") == (task["kind"] == "correct") else 0,
            "time_ms": body.get("time_ms", ""),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        })
        build_results()
    return jsonify({"ok": True})


@app.post("/api/finish")
def finish_session():
    """Body: participant_id, participant_number, status ("completed"), answered, total,
    practice_ms, tasks_ms, total_ms."""
    body = request.get_json(force=True)
    if body.get("status") != "completed":
        return jsonify({"error": "unknown status"}), 400
    body["finished_at"] = datetime.now(timezone.utc).isoformat()
    with lock:
        append_row(SESSIONS_CSV, SESSION_FIELDS, body)
        build_results()
    return jsonify({"ok": True})


@app.get("/api/export/<name>")
def export_csv(name: str):
    """Download results.csv (or responses/participants/sessions): /api/export/<name>?token=<EXPORT_TOKEN>.

    Disabled unless the EXPORT_TOKEN environment variable is set. On the computer running the server
    the files are simply in data/raw/.
    """
    token = os.environ.get("EXPORT_TOKEN", "")
    if not token or not secrets.compare_digest(request.args.get("token", ""), token):
        return jsonify({"error": "forbidden"}), 403
    paths = {"results": RESULTS_CSV, "responses": RESPONSES_CSV,
             "participants": PARTICIPANTS_CSV, "sessions": SESSIONS_CSV}
    path = paths.get(name)
    if name == "results":
        with lock:
            build_results()
    if path is None or not path.exists():
        return jsonify({"error": "no data"}), 404
    return send_file(path, as_attachment=True)


if __name__ == "__main__":
    # macOS uses port 5000 for AirPlay, so the default is 5050
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1", port=int(os.environ.get("PORT", 5050)))
