# Assignment 2 — Does the Visualization of Changes Affect Review Effectiveness?

Experimentation & Evaluation 2026 (Prof. Gabriele Bavota, Giuseppe Crupi).
Full assignment text: [docs/assignment.pdf](docs/assignment.pdf).

**Deadline: Thursday 17 December 2026 @ 18:00 — report submitted on iCorsi.**
Internal target: report finished by **Tue 15 Dec**, submitted by **Wed 16 Dec**.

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
  figures/              Plots exported for the report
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

  | Numbers | Handed out by | Reserved |
  |---|---|---|
  | 1–10 | Pavlo | 1 = Giuseppe |
  | 11–20 | Vladyslav | 11 = Gabriele |
  | 31–32 | Pavlo | offline files (see (b) below) |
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

It stacks the participant files, saves them as `data/processed/results_all.csv`, and drops rows of tasks that
were never answered.

---

## What has to be done

Tick items as they are completed (`[x]`). Put your name next to an item when you take it.

### 1. Experiment design — owner: Workstream D (everyone reviews)
- [x] Hypotheses: two-tailed, α = 0.05. H0: there is no difference between unified and side-by-side in
      (a) accuracy and (b) response time on correct answers
- [x] Scenarios per track: **16** = 8 correct + 8 incorrect. **Everyone in a track gets the same 16 scenarios**,
      each one seen exactly once
- [x] Counterbalancing: halves S1/S2 (4 correct + 4 incorrect each). List A sees S1 unified + S2 side-by-side,
      list B sees the reverse. Layouts are **mixed in random task order** (not blocked)
- [x] Time handling: response time is analysed on **correct answers only**. Task times above **Q3 + 1.5·IQR**
      (per track) are removed and the count is reported
- [x] `docs/experiment-design.md` rewritten with the decisions above and the Lectures 3–8 analysis plan
- [x] Deployment: (c) our laptop for people we meet + (a) link via VS Code port forwarding for remote people

### 2. Experimental tasks — owner: Workstream B
Source of all scenarios: `app/tasks/build_tasks.py` (the JSON files are generated from it, don't edit them by hand).
- [x] 16 **code** scenarios (`app/tasks/code_tasks.json`) and 16 matching **text** scenarios
      (`app/tasks/text_tasks.json`, same `scenario` ids)
- [x] Half correct (only the requested change), half incorrect (exactly 1 unintended change)
- [x] Every scenario changes **exactly 2 lines** (checked by `build_tasks.py`). A correct scenario has 2 requested
      edits; an incorrect one has 1 requested + 1 unintended edit, so the number of changes doesn't give the answer away
- [x] 4 hard scenarios (`difficulty: "hard"`: gym, delivery, borrowing, grades) are shown **last**:
      per half 1 hard correct + 1 hard incorrect (checked by `build_tasks.py`)
- [x] Split into halves S1/S2 (4 correct + 4 incorrect each, checked by `build_tasks.py`)
- [x] Vary the *kind* of unintended change (changed number, changed condition, removed rule, extra rule)
- [x] Practice tasks in `app/tasks/practice.json`: one per track **for each layout** (not analyzed, may be easier)
- [x] Similar length within each track: code 4–6 lines, text 3–4 lines (assignment: "Keep the scenarios
      reasonably similar in complexity and length"; tracks are never compared with each other)
- [x] Same wording in every change request: each one ends with "; keep everything else unchanged."
- [ ] Font for the text track (now the same monospace font as code)
- [ ] Cross-check every scenario by hand: the expected answer is unambiguous, code and text twin say the same thing

### 3. Web application — owner: Workstream A
- [x] Welcome page with **neutral** instructions (never hint which layout is “better”)
- [x] Start page: participant number (odd → list A, even → list B) + consent; anonymous ID generated on the server
- [x] Background form: programming experience, familiarity with diff tools, “Can you comfortably read simple code?” → track
- [x] Practice task in **both** layouts (feedback allowed here only), with a Continue button
- [ ] Add a short screen **before** the practice: "The next 2 tasks are practice and don't count; you will see
      whether your answer is right." (professor's feedback, 10 Dec: it was not clear these were practice tasks).
      Change only this text, never the diff layouts (see section 5)
- [x] Task loop: change request + diff (unified **or** side-by-side) + question *“Does this modification implement the request without introducing any unintended changes?”* → Yes / No
- [x] No correctness feedback during measured tasks
- [x] Record answer, correctness, response time (ms), layout, position, list
- [x] **Keep the answer key on the server**: `kind` and `unintended` are not sent to the browser; `correct` is
      computed on the server; repeated answers to the same task are ignored
- [x] Start the timer only once the diff is visible on screen
- [x] Unified + side-by-side renderers (`app/static/diff.js`) — identical colors/fonts in both
- [x] List A/B from the participant number; layouts mixed in random task order, hard tasks last
- [x] Yes/No buttons stay in the same place for every task and layout; no early-finish button (closing the page = `unfinished`)
- [x] Persist data on server + CSV export (`/api/export`), protected by a token (`EXPORT_TOKEN`)
- [x] Reused participant number in the same track is refused (pilot runs excepted)
- [ ] Handle refresh / back button (now a refresh loses the progress; the session shows up as `unfinished`)
- [ ] Test on desktop browsers (Chrome, Firefox, Safari); decide whether to block mobile
- [ ] Test the VS Code public link end-to-end from another device (phone on mobile data)

### 4. Pilot — owner: Workstream C
- [ ] Pilot with ≥1 person from the **code** track
- [ ] Pilot with ≥1 person from the **text** track
- [ ] Log issues in `docs/pilot-notes.md`, fix tasks/app, exclude pilot data from analysis

### 5. Recruitment & data collection — owner: Workstream C (everyone recruits)
- [ ] Write invitation text in `docs/recruitment.md`
- [ ] **Invite Gabriele and Giuseppe** (mandatory): Gabriele = number 11, Giuseppe = number 1 (reserved)
- [ ] Reach ≥ **20 valid participants** total, ideally ≥ **10 per track** (Gabriele and Giuseppe count; pilots and
      excluded sessions don't, see section 6)
- [ ] Track progress per track (counts only, no names)
- [ ] **Don't change the diff layouts or the scenarios while collecting data.** Every participant must see the same
      two treatments. Known issue to report instead of fixing: in side-by-side the two columns are far apart
- [ ] Commit the participant files from every laptop: `git add data/raw/participants/ && git commit && git push`
      (pilot files stay local). Check that no two files share a number

### 6. Analysis — owner: Workstream D
**Use only techniques from Lectures 3–9:** descriptives, z- and t-tests, confidence intervals, Cohen's d.
No Wilcoxon, Shapiro-Wilk or mixed models.

**Cleaning** (rules fixed before looking at any unified vs side-by-side result):
- [ ] Drop pilot/test runs and sessions that are not `completed`
- [ ] **Drop sessions answered without reading: median response time < 2 s.** Nobody can read a diff that fast.
      This removes code-008 (median 0.8 s) and code-009 (0.4 s), whose accuracy (6 and 7 of 16) is at guessing
      level; every other session so far has a median ≥ 6 s. Report how many sessions were dropped
- [ ] Time uses **correct answers only**; drop task times > Q3 + 1.5·IQR (per track) and report how many

**Descriptives and plots**
- [ ] **N = data points (task responses), not participants** (professor, 25 Nov): 20 participants × 8 tasks per
      layout = 160 per layout (about 80 per track)
- [ ] Per layout and track: N; accuracy (% correct); time mean, median, SD, IQR, range
- [ ] Plots (axes labelled, with units): accuracy by layout and track; boxplots and histograms of response time
      by layout and track

**Tests** (two-tailed, α = 0.05; 6 tests = accuracy and time × overall, code track, text track; no correction)
- [ ] **Unpaired (independent) comparison of the two layouts** (professor, 10 Dec). For time it has to be unpaired:
      only correct answers are kept, so each layout has a different number of time values and they don't form pairs.
      Accuracy uses the same test on the 0/1 `correct` values
- [ ] With N ≥ 30 in both groups, use the z version (Lecture 9: valid for large samples even if not normal):
      z = (mean_U − mean_S) / √(s_U²/N_U + s_S²/N_S); reject H0 if |z| > 1.96.
      If a group has N < 30 (possible per track), use the t-table (Lecture 9) instead of 1.96
- [ ] 95% CI per layout: mean ± 1.96·s/√N
- [ ] **Effect size, Cohen's d** (Lecture 9: significant ≠ relevant): d = (mean_U − mean_S) / √((s_U² + s_S²)/2).
      Report it for every test, roughly 0.2 small, 0.5 medium, 0.8 large
- [ ] Report accuracy and time side by side (speed–accuracy trade-off)

**Code and docs**
- [ ] Update `analysis/analyze.py` (`clean`, `ci95`, `z_test`, Cohen's d) and `docs/experiment-design.md` to this plan
- [ ] Every test used must be explainable by every team member

### 7. Report — owner: everyone, coordinated by Workstream D
- [ ] Use the official template: <https://docs.google.com/document/d/15bMj3uRYM_1-wCPNZNBcXN3XaaIgWIdU_XxSeQloqb4/edit?usp=sharing>
- [ ] Sections: introduction/RQ, design, tasks, participants, procedure, results, threats to validity, conclusion
- [ ] State clearly how incorrect answers and long times were handled
- [ ] Threats to validity:
  - convenience sample, mostly students
  - 6 tests at α = 0.05 without correction → risk of a false positive (Type I error, Lecture 9); the small text
    track → risk of missing a real effect (Type II error)
  - responses from the same participant are not independent
  - side-by-side columns were far apart, which may make comparing lines harder (similar to GitHub's split view)
  - early participants were not told clearly that the first 2 tasks were practice (fixed from participant …)
  - hard tasks always come last (difficulty and fatigue overlap, but equally for both layouts)
  - sessions excluded as "answered without reading" (median < 2 s)
- [ ] Keep it short and focused (graded better than long reports)
- [ ] Document GenAI usage in detail (from `docs/genai-usage.md`)
- [ ] Final proofread, export PDF, submit on iCorsi

### 8. Questions for the professor — answered 25 Nov
- [x] *Can we use z-methods with about 20 participants (N ≥ 30 rule)?* Yes. N counts data points, not participants:
      20 × 8 tasks = 160 per layout.
- [x] *Should we run the z-test on per-participant differences?* No, differences aren't needed. The z-test will be
      covered in the next lecture; for now, collect the data.
- [x] *Is α = 0.05 fine for all 6 tests?* Yes. P-value correction exists but is not part of this course.

Professor's feedback after checking the app (10 Dec):
- [x] The app is OK.
- [ ] Minor: it was not clear that the first tasks were practice → add an explanation (section 3).
- [x] Compare the layouts **unpaired**: time is taken from correct answers only, so the number of unified and
      side-by-side values differs (section 6).

---

## Team split

Proposed four workstreams. With 3 people merge **C** into **B**; with 2 people: person 1 = A + C, person 2 = B + D.

| Workstream | Responsibility | Main files |
|---|---|---|
| **A — App** | Web app, diff renderers, data storage, deployment | `app/` |
| **B — Materials** | Code + text scenarios, practice tasks, consistency checks | `app/tasks/` |
| **C — Pilot & recruitment** | Pilots, invitations, tracking participant counts, instructions wording | `docs/pilot-notes.md`, `docs/recruitment.md` |
| **D — Design & analysis** | Design doc, analysis script (developed on pilot/fake data early), report lead | `docs/experiment-design.md`, `analysis/` |

Names:

| Workstream | Member |
|---|---|
| A | Pavlo Harabadzhiiev |
| B | Vladyslav Nechaiev |
| C | _TBD_ |
| D | _TBD_ |

## Timeline

| Dates | Milestone |
|---|---|
| Tue 24 Nov – Sun 29 Nov | Design frozen, first 8 scenarios per track, app MVP runs locally |
| Mon 30 Nov – Thu 3 Dec | All scenarios done, app feature-complete + deployed, analysis script runs on fake data |
| Fri 4 Dec – Sun 6 Dec | Pilots (≥1 per track), fixes |
| Mon 7 Dec – Sat 12 Dec | Data collection (invite Gabriele & Giuseppe early; use the labs) |
| Sun 13 Dec – Mon 14 Dec | Freeze data, run analysis, produce figures |
| Tue 15 Dec | Report draft complete, team review |
| Wed 16 Dec | Final version submitted (1-day buffer before the deadline) |

## Git workflow

- `main` is always runnable. Work on branches: `app/...`, `tasks/...`, `analysis/...`, `docs/...`.
- Open a pull request, get one teammate to look at it, then merge.
- Never commit personal data (names, emails). Participant IDs only.
- **Participant files in `data/raw/participants/` are committed** (they are anonymous). Pilot files (`pilot-*.csv`)
  and old development CSVs in `data/raw/` stay gitignored. Each laptop commits and pushes its own files (no conflicts:
  every file has its own name). Check that no two files share a number.
