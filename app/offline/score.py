"""Score a CSV file sent back from an offline study file and put it into data/raw/participants/.

The offline HTML file has no answer key, so its CSV has empty kind, expected_answer and correct columns.
This script fills them in from app/tasks/<track>_tasks.json with the same rules as server.py:
  expected_answer = "yes" if kind == "correct" else "no";   correct = 1 if answer == expected_answer else 0
and writes the scored file into data/raw/participants/ under the name the server would use,
<track>-<number>-<participant_id>.csv, taken from the file's contents (so a renamed attachment is fine).
The original file is not changed.

Run:  python app/offline/score.py ~/Downloads/code-031-1a2b3c4d.csv [more files ...]
      then commit it like the other participant files: git add data/raw/participants/ && git commit && git push
"""

from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path

from build import load_tasks, server_fields

PARTICIPANTS_DIR = Path(__file__).resolve().parents[2] / "data" / "raw" / "participants"
NAME = re.compile(r"(?:pilot-)?(code|text)-(\d{3,})-([0-9a-f]{8})\.csv")


def score(src: Path, to: Path) -> Path:
    fields = server_fields()
    with open(src, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != fields:
            raise SystemExit(f"{src.name}: the columns are not the study's columns")
        rows = list(reader)

    who = {(r["track"], r["participant_number"], r["participant_id"], r["is_pilot"]) for r in rows}
    if len(who) != 1:
        raise SystemExit(f"{src.name}: expected the rows of one participant")
    track, number, pid, is_pilot = who.pop()
    if track not in ("code", "text") or not number.isdigit() or not re.fullmatch(r"[0-9a-f]{8}", pid):
        raise SystemExit(f"{src.name}: unexpected track, number or participant id")
    key = {t["id"]: t["kind"] for t in load_tasks(track)}
    if sorted(r["task_id"] for r in rows) != sorted(key):
        raise SystemExit(f"{src.name}: the rows don't match the {track} tasks")
    number = int(number)
    name = f"{'pilot-' if is_pilot == '1' else ''}{track}-{number:03d}-{pid}.csv"

    for r in rows:
        r["kind"] = key[r["task_id"]]
        r["expected_answer"] = "yes" if r["kind"] == "correct" else "no"
        r["correct"] = "" if not r["answer"] else (1 if r["answer"] == r["expected_answer"] else 0)

    # Participant numbers are unique across both tracks, so warn about any other file with the same number.
    others = [p.name for p in to.glob("*.csv")
              if (m := NAME.fullmatch(p.name)) and int(m[2]) == number and p.name != name]
    if others:
        print(f"WARNING: number {number} is already used by {', '.join(others)}")

    dest = to / name
    if dest.exists():
        raise SystemExit(f"{dest} already exists; not overwritten")
    to.mkdir(parents=True, exist_ok=True)
    with open(dest, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    answered = [r for r in rows if r["answer"]]
    status = rows[0]["status"]
    print(f"{dest}: {track}, number {number}, list {rows[0]['list']}, {status}, "
          f"{sum(int(r['correct']) for r in answered)}/{len(answered)} correct")
    if status != "completed":
        print(f"WARNING: {src.name} is not completed ({len(answered)} of {len(rows)} answered)")
    return dest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Score CSV files from the offline study and store them.")
    parser.add_argument("files", nargs="+", type=Path, help="CSV files sent back by participants")
    parser.add_argument("--to", type=Path, default=PARTICIPANTS_DIR, help="output folder (default: %(default)s)")
    args = parser.parse_args()
    for path in args.files:
        score(path, args.to)
