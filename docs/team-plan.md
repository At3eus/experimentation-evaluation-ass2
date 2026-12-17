# Team plan (internal, not part of the reproduction package)

Moved out of the README on 16 December. Deadline: Thursday 17 December 2026 @ 18:00 on iCorsi.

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
      edits; an incorrect one has 1 requested + 1 unintended edit. Known issue, found on 16 Dec: the *request* gives
      a hint, because correct scenarios always ask for 2 changes and incorrect ones for 1 (in docs/experiment-design.md, not in the report)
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
- [x] **Invite Gabriele and Giuseppe** (mandatory)
- [x] Reach ≥ **20 valid participants** total, ideally ≥ **10 per track** (Gabriele and Giuseppe count; pilots and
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
- [x] Drop pilot/test runs and sessions that are not `completed`
- [x] **Drop sessions answered without reading: median response time < 2 s.** Nobody can read a diff that fast.
      This removes numbers 8 and 9 (medians 0.8 and 0.4 s), whose accuracy (6 and 7 of 16) is at guessing
      level; every other session has a median ≥ 6 s. Number 12 was only a test run (file deleted,
      13c7a93)
- [x] Time uses **correct answers only**; drop task times > Q3 + 1.5·IQR (per track) and report how many

**Descriptives and plots**
- [x] **N = data points (task responses), not participants** (professor, 25 Nov): 20 participants × 8 tasks per
      layout = 160 per layout (about 80 per track)
- [x] Per layout and track: N; accuracy (% correct); time mean, median, SD, IQR, range
- [x] Plots (axes labelled, with units): accuracy by layout and track; boxplots and histograms of response time
      by layout and track

**Tests** (two-tailed, α = 0.05; 6 tests = accuracy and time × overall, code track, text track; no correction)
- [x] **Unpaired (independent) comparison of the two layouts** (professor, 10 Dec). For time it has to be unpaired:
      only correct answers are kept, so each layout has a different number of time values and they don't form pairs.
      Accuracy uses the same test on the 0/1 `correct` values
- [x] With N ≥ 30 in both groups, use the z version (Lecture 9: valid for large samples even if not normal):
      z = (mean_U − mean_S) / √(s_U²/N_U + s_S²/N_S); reject H0 if |z| > 1.96.
      If a group has N < 30 (possible per track), use the t-table (Lecture 9) instead of 1.96
- [x] 95% CI per layout: mean ± 1.96·s/√N
- [x] **Effect size, Cohen's d** (Lecture 9: significant ≠ relevant): d = (mean_U − mean_S) / √((s_U² + s_S²)/2).
      Report it for every test, roughly 0.2 small, 0.5 medium, 0.8 large
- [x] Report accuracy and time side by side (speed–accuracy trade-off)

**Code and docs**
- [x] Update `analysis/analyze.py` (`clean`, `ci95`, `z_test`, Cohen's d) and `docs/experiment-design.md` to this plan
- [ ] Every test used must be explainable by every team member

### 7. Report — owner: everyone, coordinated by Workstream D
- [x] Use the official template: <https://docs.google.com/document/d/15bMj3uRYM_1-wCPNZNBcXN3XaaIgWIdU_XxSeQloqb4/edit?usp=sharing>
- [x] Sections: introduction/RQ, design, tasks, participants, procedure, results, threats to validity, conclusion
- [x] State clearly how incorrect answers and long times were handled
- [x] Threats to validity:
  - convenience sample, mostly students
  - 6 tests at α = 0.05 without correction → risk of a false positive (Type I error, Lecture 9); the small text
    track → risk of missing a real effect (Type II error)
  - responses from the same participant are not independent
  - side-by-side columns were far apart, which may make comparing lines harder (similar to GitHub's split view)
  - participants were not told clearly that the first 2 tasks were practice
  - the request hints at the answer (two changes requested = correct, one = incorrect)
  - hard tasks always come last (difficulty and fatigue overlap, but equally for both layouts)
  - sessions excluded as "answered without reading" (median < 2 s)
- [ ] Keep it short and focused (graded better than long reports)
- [x] Document GenAI usage in detail (from `docs/genai-usage.md`)
- [ ] Final proofread by both, submit the PDF on iCorsi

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
