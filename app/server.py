"""Backend for the diff-visualization experiment.

Responsibilities:
  - serve the static frontend (app/static)
  - create anonymous participants; the participant number decides the list (odd -> A, even -> B).
    Test runs (number test1 / test2) never reach the server; pilot runs (?pilot=1) are saved with is_pilot = 1
  - serve the tasks for a participant's track WITHOUT the answer key
  - score every response on the server; ignore duplicates
  - store ONE CSV file per participant in data/raw/participants/, so data from several laptops can be
    committed side by side without git conflicts (see "One file per participant" below)
  - export all participants as one CSV (token-protected)

Run:  python server.py   ->  http://localhost:5050
Env:  PORT (default 5050), EXPORT_TOKEN (enables /api/export), FLASK_DEBUG=1 (local development only;
      never with a public link: the debugger lets visitors run code on this computer)
"""

from __future__ import annotations

import csv
import io
import json
import os
import re
import secrets
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path

from flask import Flask, Response, jsonify, request, send_from_directory

ROOT = Path(__file__).resolve().parent
TASKS_DIR = ROOT / "tasks"
DATA_DIR = ROOT.parent / "data" / "raw"
PARTICIPANTS_DIR = DATA_DIR / "participants"

# One file per participant: data/raw/participants/[pilot-]<track>-<number, 3 digits>-<participant_id>.csv
# e.g. code-007-1a2b3c4d.csv. It has one row per scenario of the track (16 rows) from the moment the
# participant is created; a row's answer columns stay empty until that task is answered. Every row repeats
# the participant's questionnaire answers and the session columns, so each file stands on its own.
FIELDS = [
    # who
    "participant_id", "participant_number", "is_pilot", "track", "list",
    # questionnaire
    "reads_code", "programming_years", "diff_familiarity", "questionnaire_ms",
    # task (layout follows from list + half; position = order in which it was shown, 1-16)
    "position", "task_id", "scenario", "half", "difficulty", "kind", "layout",
    # answer: expected from the answer key, given by the participant, correct = 1 if they match
    "expected_answer", "answer", "correct", "time_ms", "answered_at",
    # session: status is "unfinished" until the last task is answered, then "completed"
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
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_rows(path: Path, rows: list[dict]) -> None:
    """Rewrite a participant file. Write to a temporary file first, so a crash never leaves half a file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows({k: r.get(k, "") for k in FIELDS} for r in rows)
    os.replace(tmp, path)


def participant_file(participant_id: str) -> Path | None:
    """The file of a participant, or None. The id is checked first, so it can't be used to reach other paths."""
    if not re.fullmatch(r"[0-9a-f]{8}", participant_id or ""):
        return None
    return next(PARTICIPANTS_DIR.glob(f"*-{participant_id}.csv"), None)


def layout_for(list_name: str, half: str) -> str:
    """List A: S1 unified, S2 side-by-side. List B: the reverse. Same rule as assignLayouts in static/app.js."""
    return "unified" if (half == "S1") == (list_name == "A") else "side-by-side"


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
    """
    body = request.get_json(force=True)
    try:
        number = int(body.get("participant_number"))
    except (TypeError, ValueError):
        number = 0
    if number < 1:
        return jsonify({"error": "participant_number must be a whole number >= 1"}), 400
    track = "code" if body.get("reads_code") == "yes" else "text"
    is_pilot = bool(body.get("is_pilot"))

    with lock:
        # Real participants' files start with "<track>-<number>-"; pilot files start with "pilot-".
        if not is_pilot and any(PARTICIPANTS_DIR.glob(f"{track}-{number:03d}-*.csv")):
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
        rows = [{
            **participant,
            "task_id": t["id"], "scenario": t["scenario"], "half": t["half"],
            "difficulty": t.get("difficulty", "normal"), "kind": t["kind"],
            "layout": layout_for(participant["list"], t["half"]),
            "expected_answer": "yes" if t["kind"] == "correct" else "no",
            "status": "unfinished", "answered": 0,
        } for t in load_tasks(track)]
        for r in rows:
            r["total"] = len(rows)
        name = f"{'pilot-' if is_pilot else ''}{track}-{number:03d}-{participant['participant_id']}.csv"
        write_rows(PARTICIPANTS_DIR / name, rows)
    return jsonify({k: participant[k] for k in ("participant_id", "participant_number", "track", "list")})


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

    The answer is stored in the participant's file and scored against the answer key (`correct`).
    A second answer to the same task by the same participant is ignored.
    """
    body = request.get_json(force=True)
    pid, task_id, answer = body.get("participant_id"), body.get("task_id"), body.get("answer")
    if answer not in ("yes", "no") or body.get("layout") not in ("unified", "side-by-side"):
        return jsonify({"error": "bad answer or layout"}), 400

    with lock:
        path = participant_file(pid)
        if path is None:
            return jsonify({"error": "unknown participant"}), 404
        rows = read_rows(path)
        row = next((r for r in rows if r["task_id"] == task_id), None)
        if row is None:
            return jsonify({"error": "unknown task"}), 404
        if row["answer"]:
            return jsonify({"ok": True, "duplicate": True})
        row.update({
            "layout": body["layout"],
            "position": body.get("position", ""),
            "answer": answer,
            "correct": 1 if answer == row["expected_answer"] else 0,
            "time_ms": body.get("time_ms", ""),
            "answered_at": datetime.now(timezone.utc).isoformat(),
        })
        answered = sum(1 for r in rows if r["answer"])
        for r in rows:
            r["answered"] = answered
        write_rows(path, rows)
    return jsonify({"ok": True})


@app.post("/api/finish")
def finish_session():
    """Body: participant_id, status ("completed"), practice_ms, tasks_ms, total_ms."""
    body = request.get_json(force=True)
    if body.get("status") != "completed":
        return jsonify({"error": "unknown status"}), 400
    with lock:
        path = participant_file(body.get("participant_id"))
        if path is None:
            return jsonify({"error": "unknown participant"}), 404
        rows = read_rows(path)
        session = {k: body.get(k, "") for k in ("practice_ms", "tasks_ms", "total_ms")}
        session["status"] = "completed"
        session["finished_at"] = datetime.now(timezone.utc).isoformat()
        for r in rows:
            r.update(session)
        write_rows(path, rows)
    return jsonify({"ok": True})


@app.get("/api/export")
def export_csv():
    """All participant files as one CSV: /api/export?token=<EXPORT_TOKEN>.

    Disabled unless the EXPORT_TOKEN environment variable is set. On the computer running the server
    the files are simply in data/raw/participants/.
    """
    token = os.environ.get("EXPORT_TOKEN", "")
    if not token or not secrets.compare_digest(request.args.get("token", ""), token):
        return jsonify({"error": "forbidden"}), 403
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=FIELDS)
    writer.writeheader()
    with lock:
        for path in sorted(PARTICIPANTS_DIR.glob("*.csv")):
            writer.writerows(read_rows(path))
    return Response(out.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=results.csv"})


if __name__ == "__main__":
    # macOS uses port 5000 for AirPlay, so the default is 5050
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1", port=int(os.environ.get("PORT", 5050)))
