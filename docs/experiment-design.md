# Experiment Design

## Hypotheses

Two-tailed, α = 0.05.

- H0₁: there is no difference in **accuracy** between unified and side-by-side diffs.
- H0₂: there is no difference in **response time on correct answers** between unified and side-by-side diffs.

Each hypothesis is tested overall, for the code track and for the text track: 6 tests, each at α = 0.05,
no p-value correction (professor, 25 Nov: correction is not part of this course).

## Variables

| Type | Variable | Levels / unit |
|---|---|---|
| Independent (main) | Layout | unified, side-by-side |
| Independent (secondary) | Track | code, text |
| Dependent | Correctness | 0 / 1 per task |
| Dependent | Response time | ms, from the diff being visible to the answer click |
| Controlled | Scenario | 16 per track, the same 16 for everyone in a track |
| Controlled | Modification kind | correct, incorrect (8 / 8) |
| Recorded | Programming experience, diff-tool familiarity, task position | — |

## Design

- **Within-subjects** for layout: every participant sees 8 tasks in unified and 8 in side-by-side.
- **Between-subjects** for track, assigned by the background question “Can you comfortably read simple code?”.
- Each participant sees each scenario **exactly once**.

### Counterbalancing

The 16 scenarios are split into two halves, **S1** and **S2**, each with 4 correct and 4 incorrect, matched in difficulty.

| List | S1 shown as | S2 shown as |
|---|---|---|
| A | unified | side-by-side |
| B | side-by-side | unified |

- The experimenter gives each participant a number, counted separately per track. Odd → list A, even → list B, so the lists alternate within each track.
- Task order: the 12 normal tasks first, then the 4 hard tasks, each group **shuffled per participant**, with the two layouts mixed (not blocked). Task position is recorded.
- The 4 hard tasks are one hard correct + one hard incorrect per half, so every participant gets 2 hard tasks in each layout.

## Scenario rules

- Every scenario changes **exactly 2 lines**.
  - Correct: 2 requested edits.
  - Incorrect: 1 requested edit + **exactly 1** unintended edit.
- Similar length and complexity across the 16 scenarios of a track: code 4–6 lines, text 3–4 lines
  (a text twin needs fewer lines because one sentence replaces the function header and a code line).
- Kinds of unintended change, spread evenly over S1 and S2: changed number, changed condition/boundary, removed rule, added rule.
- Every request ends with "; keep everything else unchanged.", for correct and incorrect scenarios alike, so the wording gives no hint.
- Every code scenario has a text twin with the same rules (same `scenario` id).
- Practice: one task per track **for each layout**, not analyzed; feedback is shown only here.

## Procedure

1. Welcome + neutral instructions + participant number + consent
2. Background form → track, anonymous ID
3. Practice tasks in both layouts (with feedback)
4. 16 measured tasks, no feedback
5. Thank-you page. Participants who stop early close the page; such sessions are marked `unfinished`

Expected duration: ~10–15 minutes.

## Analysis plan

Only techniques from Lectures 3–8.

**Unit of analysis = one task response** (professor, 25 Nov). N counts data points, not participants:
20 participants × 8 tasks per layout = 160 responses per layout (about 80 per track), so N ≥ 30 holds and
the z-methods apply. No per-participant differences.

1. **Cleaning:** stack the per-participant files, drop pilot runs and incomplete sessions.
2. **Time outliers:** response time uses correct answers only. Task times above **Q3 + 1.5·IQR**, computed per track over both layouts, are removed; the count is reported. Report the resulting N per layout, since it is smaller than for accuracy.
3. **Descriptives** per layout and track, over all task responses: accuracy (% correct); time mean, median, SD, IQR, range.
4. **Plots** (axes labelled, with units): accuracy by layout and track; boxplots and histograms of response time by layout and track.
5. **95% CI** per layout: mean ± 1.96·SD/√N.
6. **z-test** unified vs side-by-side, two-tailed, α = 0.05: accuracy and time, each overall, code track and text track (6 tests). The exact procedure follows the next lecture.
7. Accuracy and time are reported side by side (speed–accuracy trade-off).

## Threats to validity (to expand in the report)

- **Internal:** learning/fatigue (random order within normal and hard groups; hard tasks always come last, so difficulty and fatigue overlap there, but equally for both layouts), scenario difficulty (counterbalancing), self-reported track assignment.
- **Construct:** a Yes/No answer can be guessed (50% chance); time includes reading the request.
- **External:** short toy changes vs real pull requests; convenience sample, mostly students.
- **Conclusion:** 6 tests at α = 0.05 without p-value correction; responses from the same participant are not independent.
