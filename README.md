# Assignment 2 — Does the Visualization of Changes Affect Review Effectiveness?

Experimentation & Evaluation 2026 (Prof. Gabriele Bavota, Giuseppe Crupi).
Full assignment text: [docs/assignment.pdf](docs/assignment.pdf).

## Research question

> Does the visualization of changes (**unified diff** vs **side-by-side diff**) affect how
> **accurately** and how **quickly** people identify unintended modifications?

We design, implement, run, and analyze a controlled within-subjects experiment with two
participant tracks:

| Track | Who | Material |
|---|---|---|
| **Code** | People who can comfortably read simple code | Short Python snippets |
| **Text** | People without programming proficiency | Everyday rules in natural language (fares, access policies, registration rules) |

Each code scenario has a text twin describing the same underlying rules, so tracks are comparable.
Design details: [docs/experiment-design.md](docs/experiment-design.md).

## Repository layout

```
app/                    Web application used to run the experiment
  server.py             Flask backend: serves the app, assigns lists, stores responses, CSV export
  static/               Frontend (welcome, background form, practice, tasks, thank-you)
    diff.js             Renderers for unified and side-by-side diffs
  tasks/                Scenario files (JSON) — see tasks/SCHEMA.md
    build_tasks.py      Source of all scenarios; generates code_tasks.json + text_tasks.json
analysis/
  analyze.py            Data cleaning, descriptive stats, plots, statistical tests
data/
  raw/participants/     one CSV per participant, written by the app (anonymous IDs only)
  processed/            Cleaned data produced by analysis/analyze.py
docs/
  assignment.pdf        Original assignment
  experiment-design.md  Hypotheses, variables, design, counterbalancing, analysis plan
  pilot-notes.md        Pilot sessions log
  recruitment.md        Invitation text + participant tracking (no personal data!)
  genai-usage.md        Required log of GenAI tool usage
report/
  report.tex            The report in LaTeX (same sections as the course template)
  report.pdf            The compiled report
  figures/              Plots used in the report (layouts.png: screenshots of the app)
```

## How to run

### 1. Start the app

First time only (from the repository root):

```bash
python3 -m venv app/.venv
app/.venv/bin/pip install -r app/requirements.txt
```

Every time:

```bash
app/.venv/bin/python app/server.py
```

Then open <http://localhost:5050> in the browser. Stop the server with `Ctrl+C`.

**What a participant goes through:** start page (enter the participant number + consent) → questionnaire about
code knowledge (decides the code or text track) → 2 practice tasks, one in each layout, with feedback and a
**Continue** button → 16 tasks without feedback → thank-you page. To stop early, the participant closes the page: the
answers given so far are kept and the session is marked `unfinished`.

- **Participant number:** we give each participant a number. **Odd → list A** (S1 unified, S2 side-by-side),
  **even → list B** (the reverse). Numbers are **unique across both tracks** and split between us (see
  **Two laptops** below). To keep A and B balanced within each track, first ask whether the person can read code,
  then give a number with the parity that track needs. A number already used in the same track on the same laptop
  is refused (after the questionnaire) and the participant is sent back to the start page.
- **Test runs:** type **`test1`** (behaves like an odd number, list A) or **`test2`** (like an even number,
  list B) as the participant number. A yellow "TEST RUN" strip is shown and **nothing is saved**.
- **Pilot runs:** open <http://localhost:5050/?pilot=1> and use any number. They are saved with `is_pilot = 1`,
  may reuse numbers, and are dropped by `analyze.py`.
- **Another port:** `PORT=8000 app/.venv/bin/python app/server.py` (5050 is the default because macOS uses 5000).
- **Data: one CSV file per participant** in `data/raw/participants/` on the computer running the server,
  named `<track>-<number>-<participant_id>.csv` (e.g. `code-007-1a2b3c4d.csv`; pilot runs get a `pilot-` prefix).
  Because every file has its own name, data from **two laptops** can be committed side by side without git
  conflicts. Each file has 16 rows, one per scenario of the track, from the moment the participant starts;
  a row's answer stays empty until that task is answered. Columns:
  - participant: `participant_id`, `participant_number`, `is_pilot`, `track`, `list`
  - questionnaire: `reads_code`, `programming_years`, `diff_familiarity`, `questionnaire_ms` (time spent on the form)
  - task: `position` (1–16, order shown), `task_id`, `scenario`, `half`, `difficulty`, `kind`, `layout`
  - answer: `expected_answer` (from the answer key: `yes` for correct changes, `no` for incorrect ones),
    `answer` (given), `correct` (1 if they match), `time_ms` (from the diff being visible to the click), `answered_at`
  - session: `status` (`completed`, or `unfinished` until the last task is answered), `answered`, `total`,
    `practice_ms`, `tasks_ms` (all measured tasks), `total_ms` (from Start to the end), `started_at`, `finished_at`
- **Two laptops:** both must run the same code (`git pull` first) and must **not hand out the same numbers**,
  because each laptop only checks its own files. The numbers are split:

  | Numbers | Handed out by | |
  |---|---|---|
  | 1–10 | Pavlo | |
  | 11–20 | Vladyslav | |
  | 30 and above | both | offline files (see (b) below), except 34, who used the server; number 1 also used an offline file |
- **Answer key:** the browser never receives `kind` or `unintended`, so participants cannot look up the answers.
  Offline files don't contain it either (see (b) below).

### Three ways to run a session

**(c) On our laptop (in person):** start the server, open <http://localhost:5050>, type the participant number,
hand over the laptop.

**(a) Remote participants via a link (VS Code port forwarding):** the server still runs on our laptop; VS Code
makes it reachable from the internet.

1. Start the server and keep the Mac awake while it runs:
   ```bash
   caffeinate -i app/.venv/bin/python app/server.py
   ```
2. In VS Code open the **Ports** panel (next to Terminal) → **Forward a Port** → `5050`. Sign in with GitHub
   when asked.
3. Right-click the port → **Port Visibility** → **Public**. Otherwise visitors have to sign in to GitHub.
4. Copy the **Forwarded Address** (`https://…devtunnels.ms`) and open it once from your phone on mobile data to
   check it works. Visitors first see a Microsoft page warning about a developer tunnel and click **Continue**;
   tell participants about it in the invitation.
5. Send each participant the link **and their participant number**.
6. After the session: stop forwarding the port in VS Code and stop the server (`Ctrl+C`).

Rules while the link is public:
- Never set `FLASK_DEBUG=1`: the Flask debugger lets anyone with the link run code on the laptop.
- The laptop must stay on, online and with the server running until the participant has finished.
- Data export over the link is disabled unless you start the server with `EXPORT_TOKEN=<secret>`; then
  `<address>/api/export?token=<secret>` downloads all participants as one CSV. Normally you don't need it: the
  files are in `data/raw/participants/` on the laptop.

**(b) Offline file (no server):** one HTML file per participant number, with the number already filled in. The
person opens it in a browser on a laptop, does the study, and at the end a CSV file is downloaded (same columns and
name as the server's files, e.g. `code-031-1a2b3c4d.csv`), which they send back. The file has **no answer key**, so
`kind`, `expected_answer` and `correct` are empty in that CSV until you score it (step 4).

1. Build the files from the current app: `python app/offline/build.py 31 32` → `app/offline/out/change-review-study-31.html`, `…-32.html`
   (rebuild after changing the app or the scenarios; the folder is gitignored).
2. Send **one file to one person**: the number is fixed in the file, and the number decides the list (31 → A, 32 → B).
3. To try a file yourself without producing data, add `#test` at the end of the address in the browser
   (a test run, like `test1`/`test2`).
4. When a CSV comes back: `python app/offline/score.py ~/Downloads/code-031-1a2b3c4d.csv`. It fills in the three
   columns from `app/tasks/`, saves the file into `data/raw/participants/` (the original isn't changed; a renamed
   attachment is fine), warns if the number is already used, and never overwrites a file. Then commit it like
   the others.

A finished file can't be run a second time in the same browser: it shows the end screen with a button to download
the CSV again.

### 2. Change the scenarios

Edit the scenarios in `app/tasks/build_tasks.py` (not the JSON files), then regenerate:

```bash
python3 app/tasks/build_tasks.py app/tasks
```

The script stops with an error if a scenario doesn't change exactly 2 lines, or if a half (S1/S2) is not
4 correct + 4 incorrect with one hard task of each kind. Restart the server or reload the page to see the changes.

### 3. Analysis

```bash
cd analysis
pip install -r requirements.txt
python analyze.py                                  # all files in ../data/raw/participants/
python analyze.py ../data/raw/participants ~/mac2   # or several folders / files
```

It stacks the participant files, saves them as `data/processed/results_all.csv`, cleans them, prints
the descriptive statistics, the six tests and an extra paired check, and saves the plots in `report/figures/`.

### 4. Report

```bash
cd report && latexmk -pdf report.tex
```

The numbers in `report.tex` are typed in, not read from the data. If the data changes, run `analyze.py` again and update
the tables, the text and the conclusions.
