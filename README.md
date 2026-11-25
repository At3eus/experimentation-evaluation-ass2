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
Short plan for discussion with the professor: [docs/experiment-plan.md](docs/experiment-plan.md).

> **Note (24 Nov):** the statistics in both docs are out of date. We use **only techniques from
> Lectures 3–8** (z-based CI and z-test, as confirmed by the professor on 25 Nov — see section 8). The decisions in sections 1 and 6 below take precedence until the docs are rewritten.

## Repository layout

```
app/                    Web application used to run the experiment
  server.py             Flask backend: serves the app, assigns lists, stores responses, CSV export
  static/               Frontend (welcome, background form, practice, tasks, thank-you)
    diff.js             Renderers for unified and side-by-side diffs
  tasks/                Scenario files (JSON) — see tasks/SCHEMA.md
analysis/
  analyze.py            Data cleaning, descriptive stats, plots, statistical tests
data/
  raw/                  CSV exported from the app (anonymous IDs only)
  processed/            Cleaned data produced by analysis/analyze.py
docs/
  assignment.pdf        Original assignment
  experiment-design.md  Hypotheses, variables, design, counterbalancing, analysis plan
  experiment-plan.md    One-page plan to agree on with the professor
  pilot-notes.md        Pilot sessions log
  recruitment.md        Invitation text + participant tracking (no personal data!)
  genai-usage.md        Required log of GenAI tool usage
report/
  figures/              Plots exported for the report
```

## Quick start

```bash
cd app
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python server.py          # http://localhost:5000
```

Analysis:

```bash
cd analysis
pip install -r requirements.txt
python analyze.py ../data/raw/responses.csv
```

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
- [ ] Rewrite the statistics parts of `docs/experiment-design.md` and `docs/experiment-plan.md` to use only
      Lectures 3–8 techniques (see section 6). Remove Shapiro-Wilk, Wilcoxon, t-test, Cohen's d / rank-biserial, the MAD rule and GLMM/LMM
- [ ] Decide deployment option: (a) hosted link, (b) local program, (c) our laptop

### 2. Experimental tasks — owner: Workstream B
- [ ] Write 16 **code** scenarios in `app/tasks/code_tasks.json`
- [ ] Write 16 matching **text** scenarios in `app/tasks/text_tasks.json` (same `scenario` ids)
- [ ] Half correct (only the requested change), half incorrect (exactly 1 unintended change)
- [ ] Every scenario changes **exactly 2 lines**. A correct scenario has 2 requested edits; an incorrect one has
      1 requested + 1 unintended edit. This way the number of changes doesn't give the answer away
- [ ] Keep length/complexity **similar** (4–8 lines). Difficulty must **not** increase across tasks (assignment
      text: "Keep the scenarios reasonably similar in complexity and length")
- [ ] Split into halves S1/S2 (4 correct + 4 incorrect each), matched in difficulty
- [ ] Vary the *kind* of unintended change (changed number, changed condition, removed rule, extra rule)
- [ ] Practice tasks in `app/tasks/practice.json`: one per track **for each layout** (not analyzed, may be easier)
- [ ] Cross-check every scenario: expected answer is unambiguous

### 3. Web application — owner: Workstream A
- [ ] Welcome page with **neutral** instructions (never hint which layout is “better”)
- [ ] Consent checkbox + anonymous participant ID (generated, not entered)
- [ ] Background form: programming experience, familiarity with diff tools, “Can you comfortably read simple code?” → track
- [ ] Practice task in **both** layouts (feedback allowed here only). Currently unified only
- [ ] Task loop: change request + diff (unified **or** side-by-side) + question *“Does this modification implement the request without introducing any unintended changes?”* → Yes / No
- [ ] No correctness feedback during measured tasks
- [ ] Record answer, correctness, response time (ms), layout, position, list
- [ ] **Keep the answer key on the server**: strip `kind` and `unintended` before sending tasks to the browser
      (`server.py` line 97), and compute `correct` on the server (`server.py` line 114). Today the browser can see the answers
- [ ] Start the timer only once the diff is visible on screen
- [ ] Unified + side-by-side renderers (`app/static/diff.js`) — identical colors/fonts in both
- [ ] Balanced assignment to list A/B within each track; layouts mixed in random task order
- [ ] Persist data on server + CSV export (`/api/export`), protected by a token
- [ ] Handle refresh / back button (don't lose or duplicate data)
- [ ] Test on desktop browsers (Chrome, Firefox, Safari); decide whether to block mobile
- [ ] Deploy (if option a) and test end-to-end with a fake participant

### 4. Pilot — owner: Workstream C
- [ ] Pilot with ≥1 person from the **code** track
- [ ] Pilot with ≥1 person from the **text** track
- [ ] Log issues in `docs/pilot-notes.md`, fix tasks/app, exclude pilot data from analysis

### 5. Recruitment & data collection — owner: Workstream C (everyone recruits)
- [ ] Write invitation text in `docs/recruitment.md`
- [ ] **Invite Gabriele and Giuseppe** (mandatory)
- [ ] Reach ≥ **20 participants** total, ideally ≥ **10 per track** (Gabriele and Giuseppe count; pilots don't)
- [ ] Track progress per track (counts only, no names)
- [ ] Export final CSV to `data/raw/` and freeze it

### 6. Analysis — owner: Workstream D
**Use only techniques from Lectures 3–8.** No t-test, Wilcoxon, Shapiro-Wilk, effect sizes or mixed models.

- [ ] Data cleaning: remove pilot/test runs and incomplete sessions. Time is measured on correct answers only;
      drop task times > Q3 + 1.5·IQR (per track) and report how many were dropped
- [ ] **N = data points (task responses), not participants** (prof, 25 Nov). For example, 20 participants × 8 tasks
      per layout = 160 data points per layout (about 80 per track), so N ≥ 30 holds and the z-methods apply
- [ ] Descriptive stats per layout and track, over all task responses: accuracy (% correct); time mean, median,
      SD, IQR, range
- [ ] Plots (axes labelled, with units): accuracy by layout and track; boxplots and histograms of response time
      by layout and track
- [ ] 95% CI: mean ± 1.96·SD/√N per layout
- [ ] z-test unified vs side-by-side: two-tailed, α = 0.05. **No per-participant differences needed** (prof). The exact
      procedure is taught in the next lecture; for now just collect the data
- [ ] 6 tests: accuracy and time, each overall, for the code track and for the text track. α = 0.05 for each,
      no correction (prof: p-value correction is not part of this course)
- [ ] Report accuracy and time side by side (speed–accuracy trade-off)
- [ ] Update `analysis/analyze.py` and `analysis/requirements.txt` accordingly (drop libraries no longer needed)
- [ ] Every test used must be explainable by every team member

### 7. Report — owner: everyone, coordinated by Workstream D
- [ ] Use the official template: <https://docs.google.com/document/d/15bMj3uRYM_1-wCPNZNBcXN3XaaIgWIdU_XxSeQloqb4/edit?usp=sharing>
- [ ] Sections: introduction/RQ, design, tasks, participants, procedure, results, threats to validity, conclusion
- [ ] State clearly how incorrect answers and long times were handled
- [ ] Threats to validity: mention the convenience sample and that 6 tests were run without p-value correction
- [ ] Keep it short and focused (graded better than long reports)
- [ ] Document GenAI usage in detail (from `docs/genai-usage.md`)
- [ ] Final proofread, export PDF, submit on iCorsi

### 8. Questions for the professor — answered 25 Nov
- [x] *Can we use z-methods with about 20 participants (N ≥ 30 rule)?* Yes. N counts data points, not participants:
      20 × 8 tasks = 160 per layout.
- [x] *Should we run the z-test on per-participant differences?* No, differences aren't needed. The z-test will be
      covered in the next lecture; for now, collect the data.
- [x] *Is α = 0.05 fine for all 6 tests?* Yes. P-value correction exists but is not part of this course.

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
- CSVs in `data/raw/` are gitignored during development. Once data collection is over, commit the
  frozen export with `git add -f data/raw/*.csv` so the analysis is reproducible.
