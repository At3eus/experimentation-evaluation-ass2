"""Build the offline version of the study: one self-contained HTML file per participant number.

The person opens the file in a browser (no server, no internet needed), does the study, and at the end a CSV
file is downloaded with the same columns and name as the server's files, e.g. code-031-1a2b3c4d.csv. They send
it back. The file contains NO answer key, so kind, expected_answer and correct are empty in the CSV; score.py
fills them in and puts the file into data/raw/participants/ (python app/offline/score.py <file.csv>).

The file is built from the current app (static/index.html, styles.css, diff.js, app.js and the task JSON), so
rebuild it after changing the app or the scenarios. offline.js replaces the server inside the browser.

Run:  python app/offline/build.py 31 32   ->  app/offline/out/change-review-study-31.html, ...-32.html
Test: open the file with "?test" or "#test" at the end of the address: a test run that saves nothing.
"""

from __future__ import annotations

import ast
import json
import sys
from pathlib import Path

HIDDEN_TASK_FIELDS = ("kind", "unintended")   # the answer key, as in server.py

HERE = Path(__file__).resolve().parent
APP = HERE.parent
STATIC = APP / "static"
TASKS = APP / "tasks"
OUT = HERE / "out"


def server_fields() -> list[str]:
    """The CSV columns from server.py (read, not imported, so Flask isn't needed)."""
    tree = ast.parse((APP / "server.py").read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "FIELDS" for t in node.targets):
            return ast.literal_eval(node.value)
    raise SystemExit("FIELDS not found in server.py")


def replace_once(html: str, old: str, new: str) -> str:
    if html.count(old) != 1:
        raise SystemExit(f"index.html changed: expected {old!r} exactly once")
    return html.replace(old, new)


def inline_script(path: Path) -> str:
    code = path.read_text(encoding="utf-8")
    if "</script" in code:
        raise SystemExit(f"{path.name} contains '</script', it can't be inlined")
    return f"<script>\n{code}\n</script>"


def load_tasks(track: str) -> list[dict]:
    return json.loads((TASKS / f"{track}_tasks.json").read_text(encoding="utf-8"))


def build(number: int) -> Path:
    # Measured tasks without the answer key. Practice tasks keep `kind`: practice shows whether the answer was right.
    data = {track: [{k: v for k, v in t.items() if k not in HIDDEN_TASK_FIELDS} for t in load_tasks(track)]
            for track in ("code", "text")}
    data["practice"] = json.loads((TASKS / "practice.json").read_text(encoding="utf-8"))
    # "<" escaped, so no text in a task can end the <script> element
    data_js = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    shim = (HERE / "offline.js").read_text(encoding="utf-8")
    shim = (shim.replace("__NUMBER__", str(number))
                .replace("__FIELDS__", json.dumps(server_fields()))
                .replace("__DATA__", data_js))

    html = (STATIC / "index.html").read_text(encoding="utf-8")
    css = (STATIC / "styles.css").read_text(encoding="utf-8")
    html = replace_once(html, '<link rel="stylesheet" href="styles.css">', f"<style>\n{css}\n</style>")
    html = replace_once(html, '<script src="diff.js"></script>',
                        f"<script>\n{shim}\n</script>\n  {inline_script(STATIC / 'diff.js')}")
    html = replace_once(html, '<script src="app.js"></script>', inline_script(STATIC / "app.js"))

    OUT.mkdir(exist_ok=True)
    path = OUT / f"change-review-study-{number}.html"
    path.write_text(html, encoding="utf-8")
    return path


if __name__ == "__main__":
    numbers = [int(a) for a in sys.argv[1:]]
    if not numbers or min(numbers) < 1:
        raise SystemExit("usage: python app/offline/build.py <participant number> [<number> ...]")
    for n in numbers:
        print(build(n))
