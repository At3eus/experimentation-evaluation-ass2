# Experiment Design

## Hypotheses

Two-tailed, α = 0.05.

- H0₁: there is no difference in **accuracy** between unified and side-by-side diffs.
- H0₂: there is no difference in **response time on correct answers** between unified and side-by-side diffs.

Secondary: the same comparisons within each track (code, text).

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

- Participants alternate between list A and list B **within each track**.
- Task order: the 12 normal tasks first, then the 4 hard tasks, each group **shuffled per participant**, with the two layouts mixed (not blocked). Task position is recorded.
- The 4 hard tasks are one hard correct + one hard incorrect per half, so every participant gets 2 hard tasks in each layout.

## Scenario rules

- Every scenario changes **exactly 2 lines**.
  - Correct: 2 requested edits.
  - Incorrect: 1 requested edit + **exactly 1** unintended edit.
- 4–8 lines per scenario; similar length and complexity across all 16.
- Kinds of unintended change, spread evenly over S1 and S2: changed number, changed condition/boundary, removed rule, added rule.
- Every code scenario has a text twin with the same rules (same `scenario` id).
- Practice: one task per track **for each layout**, not analyzed; feedback is shown only here.

## Procedure

1. Welcome + neutral instructions + consent
2. Background form → track, anonymous ID
3. Practice tasks in both layouts (with feedback)
4. 16 measured tasks, no feedback
5. Thank-you page

Expected duration: ~10–15 minutes.

## Analysis plan

Only techniques from Lectures 3–8.

1. **Cleaning:** drop pilot/test runs and incomplete sessions.
2. **Time outliers:** response time uses correct answers only. Task times above **Q3 + 1.5·IQR**, computed per track over both layouts, are removed; the count is reported.
3. **Per participant and layout:** accuracy (% correct) and median response time.
4. **Descriptives** per layout and track: mean, median, SD, IQR, range. Boxplots of accuracy and time by layout and track; histogram of per-participant differences.
5. **Inference on paired differences:** for each participant d = side-by-side − unified.
   SE = SD(d) / √N, 95% CI = mean(d) ± 1.96·SE, z = mean(d) / SE; reject H0 if |z| > 1.96.
6. **Main tests:** accuracy and time over all participants (2 tests). Per-track results are secondary.
7. Accuracy and time are reported side by side (speed–accuracy trade-off).

## Threats to validity (to expand in the report)

- **Internal:** learning/fatigue (random order within normal and hard groups; hard tasks always come last, so difficulty and fatigue overlap there, but equally for both layouts), scenario difficulty (counterbalancing), self-reported track assignment.
- **Construct:** a Yes/No answer can be guessed (50% chance); time includes reading the request.
- **External:** short toy changes vs real pull requests; mostly students; small sample.
- **Conclusion:** N < 30, while the z-methods from the slides assume N ≥ 30; several tests are run.
