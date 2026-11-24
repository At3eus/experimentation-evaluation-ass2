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
- [ ] Finalize hypotheses, variables and design in `docs/experiment-design.md`
- [ ] Decide final number of scenarios per track (proposal: **16** = 8 correct + 8 incorrect)
- [ ] Decide counterbalancing scheme (proposal: two lists A/B, see design doc)
- [ ] Decide time handling rules (incorrect answers, outliers, timeout) **before** collecting data
- [ ] Decide deployment option: (a) hosted link, (b) local program, (c) our laptop

### 2. Experimental tasks — owner: Workstream B
- [ ] Write 16 **code** scenarios in `app/tasks/code_tasks.json`
- [ ] Write 16 matching **text** scenarios in `app/tasks/text_tasks.json` (same `scenario` ids)
- [ ] Half correct (only requested change), half incorrect (≥1 unintended change)
- [ ] Keep length/complexity similar (e.g. 4–8 lines, 1–2 changed lines each)
- [ ] Vary the *kind* of unintended change (changed number, changed condition, removed rule, extra rule)
- [ ] One practice task per track in `app/tasks/practice.json` (not analyzed)
- [ ] Cross-check every scenario: expected answer is unambiguous

### 3. Web application — owner: Workstream A
- [ ] Welcome page with **neutral** instructions (never hint which layout is “better”)
- [ ] Consent checkbox + anonymous participant ID (generated, not entered)
- [ ] Background form: programming experience, familiarity with diff tools, “Can you comfortably read simple code?” → track
- [ ] Practice task (feedback allowed here only)
- [ ] Task loop: change request + diff (unified **or** side-by-side) + question *“Does this modification implement the request without introducing any unintended changes?”* → Yes / No
- [ ] No correctness feedback during measured tasks
- [ ] Record answer, correctness, response time (ms), layout, position, list
- [ ] Unified + side-by-side renderers (`app/static/diff.js`) — identical colors/fonts in both
- [ ] Balanced assignment to list A/B within each track
- [ ] Persist data on server + CSV export (`/api/export`)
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
- [ ] Reach ≥ **20 participants** total, ideally ≥ **10 per track**
- [ ] Track progress per track (counts only, no names)
- [ ] Export final CSV to `data/raw/` and freeze it

### 6. Analysis — owner: Workstream D
- [ ] Data cleaning: remove pilot/test runs, incomplete sessions; apply outlier rule
- [ ] Descriptive stats: accuracy and time per layout, per track, per kind (correct/incorrect)
- [ ] Plots: accuracy bar chart with CIs, time box/violin plots, per-participant paired plot
- [ ] Accuracy test (paired, per participant) + effect size
- [ ] Time test on correct answers only (paired) + effect size
- [ ] Separate the analyses for accuracy vs speed; check speed–accuracy trade-off
- [ ] Cohort-specific analysis (code vs text) and layout × track interaction
- [ ] Optional: mixed-effects models (participant + scenario as random effects)
- [ ] Every test used must be explainable by every team member

### 7. Report — owner: everyone, coordinated by Workstream D
- [ ] Use the official template: <https://docs.google.com/document/d/15bMj3uRYM_1-wCPNZNBcXN3XaaIgWIdU_XxSeQloqb4/edit?usp=sharing>
- [ ] Sections: introduction/RQ, design, tasks, participants, procedure, results, threats to validity, conclusion
- [ ] State clearly how incorrect answers and long times were handled
- [ ] Keep it short and focused (graded better than long reports)
- [ ] Document GenAI usage in detail (from `docs/genai-usage.md`)
- [ ] Final proofread, export PDF, submit on iCorsi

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
| A | _TBD_ |
| B | _TBD_ |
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
