# Experiment Design (draft — to be finalized by the team)

## Goal

Analyze **diff visualizations** for the purpose of **evaluating their effect** with respect to
**accuracy and speed of detecting unintended modifications**, from the point of view of
**reviewers**, in the context of **programmers (code track) and non-programmers (text track)**
reviewing short changes.

## Hypotheses

Accuracy (proportion of correct Yes/No answers):
- H0₁: There is no difference in accuracy between unified and side-by-side diffs.
- H1₁: Accuracy differs between unified and side-by-side diffs. *(two-sided)*

Time (seconds to answer, correct answers only):
- H0₂: There is no difference in response time between unified and side-by-side diffs.
- H1₂: Response time differs between unified and side-by-side diffs. *(two-sided)*

Secondary (exploratory): does the effect differ between tracks (layout × track interaction)?

## Variables

| Type | Variable | Levels / unit |
|---|---|---|
| Independent (main) | Layout | unified, side-by-side |
| Independent (secondary) | Track | code, text |
| Dependent | Correctness | 0 / 1 per task |
| Dependent | Response time | ms, from diff shown to answer click |
| Controlled / blocked | Scenario | 16 per track (same scenarios in both tracks) |
| Controlled | Modification kind | correct, incorrect (8 / 8) |
| Recorded covariates | Programming experience, diff-tool familiarity, task position | — |

## Design

- **Within-subjects** for layout: every participant sees half of the tasks in unified, half in side-by-side.
- **Between-subjects** for track: assigned by the background question “Can you comfortably read simple code?”.
- Each participant sees each scenario **exactly once** (never the same scenario in both layouts — learning effect).

### Counterbalancing (proposal)

Split the 16 scenarios into two halves **S1** and **S2**, each with 4 correct + 4 incorrect, matched in length.

| List | S1 shown as | S2 shown as |
|---|---|---|
| A | unified | side-by-side |
| B | side-by-side | unified |

- Participants are assigned to list A or B **alternately within each track** (balanced counts).
- Task order is **randomized per participant** (layouts interleaved), so order/fatigue effects
  do not align with layout. Record the position of each task for analysis.
- Practice task first, not analyzed, feedback allowed only there.

Open question for the team: interleaved (random) vs blocked layouts (8 + 8). Interleaved avoids
order confounds; blocked reduces switching cost. Current proposal: **interleaved**.

## Procedure

1. Welcome + neutral instructions + consent
2. Background form → track assignment, anonymous ID
3. Practice task (with feedback)
4. 16 measured tasks (no feedback), timer per task
5. Optional short post-questionnaire (e.g. which layout felt easier — careful, ask only at the end)
6. Thank-you page

Expected duration: ~10–15 minutes.

## Analysis plan (decide before data collection)

- **Unit of analysis for tests:** per-participant aggregates (accuracy per layout, median time per layout) → paired comparison.
- **Accuracy:** Wilcoxon signed-rank test (or paired t-test if differences are normal; check with Shapiro–Wilk).
  Effect size: matched-pairs rank-biserial *r* (or Cohen's *d*).
- **Time:** only **correct** answers; per-participant **median** time per layout; Wilcoxon signed-rank.
- **Outliers (time):** exclude single responses > 3 × MAD above the participant's median, or above a hard cap (e.g. 180 s — TBD). Report how many were removed.
- **Speed–accuracy trade-off:** report both side by side; check correlation of time and accuracy per participant.
- **Per track:** repeat tests in each track; layout × track via mixed model (optional).
- **Optional robust model:** logistic GLMM `correct ~ layout * track + (1|participant) + (1|scenario)`, LMM on `log(time)`.
- Significance level α = 0.05. Report exact p-values and effect sizes, not just significance.

## Threats to validity (to expand in report)

- **Internal:** learning/fatigue (mitigated by random order), scenario difficulty (counterbalancing), self-reported track assignment.
- **Construct:** Yes/No answer may be guessed (50% chance); time includes reading the request.
- **External:** short toy changes vs real pull requests; students as participants; small sample.
- **Conclusion:** low power with ~20 participants; multiple tests.
