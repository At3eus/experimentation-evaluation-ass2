# Assignment 2 — Experiment Plan (draft)

**Group:** _names_
**Date:** 24 November 2026

## Research question

Does the visualization of changes (unified diff vs side-by-side diff) affect how accurately and how quickly people identify unintended modifications?

- **H1 (accuracy):** the share of correct answers differs between unified and side-by-side.
- **H2 (time):** the time to a correct answer differs between unified and side-by-side.
- **Exploratory:** does the effect differ between programmers and non-programmers?

## Design

- **Within-subjects for layout:** each participant does 16 tasks, 8 in unified and 8 in side-by-side, and sees each scenario only once.
- **Between-subjects for track:** code track (people who can read simple code) and text track (everyone else). Each participant is assigned by a self-reported question.
- **Counterbalancing:** the scenarios are split into two halves (S1, S2). List A shows S1 as unified and S2 as side-by-side; list B shows the reverse. Participants alternate between A and B.
- **Order:** tasks appear in a random order per participant.

## Materials

- 16 scenarios per track: 8 correct (only the requested change) and 8 incorrect (at least one unintended change).
- Every code scenario (short Python, 4–8 lines) has a text twin with the same rules written in plain language.
- The unintended changes vary: a different number, a flipped comparison, a changed condition, or an added or removed rule.
- One practice task per track, which is not analyzed.

## Procedure

1. Welcome page with neutral instructions and consent.
2. Short background form, which assigns the track and an anonymous ID.
3. Practice task, the only task with feedback.
4. 16 tasks, each showing the request, the diff, and the question "Does this modification implement the request without introducing any unintended changes?" (Yes / No).
5. Thank-you page.

The web app records the answer, whether it is correct, and the response time, and exports everything as CSV. A session takes about 10–15 minutes.

## Participants

- At least 20 in total, at least 10 per track.
- A pilot with 1 person per track before collecting data; pilot data is excluded.
- Both professors will be invited.

## Analysis

- **Accuracy:** each participant's accuracy per layout, compared with a paired test (Wilcoxon signed-rank, or a paired t-test if the differences are normal), plus an effect size.
- **Time:** correct answers only, using each participant's median per layout, compared with Wilcoxon signed-rank.
- **Outliers:** a response is excluded if it is above 180 s or more than 3 MAD above that participant's median.
- Accuracy and time are reported separately, and we also check for a speed–accuracy trade-off.
- The same tests are repeated within each track.

## Timeline

| Dates | Step |
|---|---|
| 24 Nov – 3 Dec | Design, scenarios, web app |
| 4 – 6 Dec | Pilot |
| 7 – 12 Dec | Data collection |
| 13 – 16 Dec | Analysis and report |
| 17 Dec, 18:00 | Submission |

## Questions for the professor

1. Is it acceptable to assign the track from a self-reported answer?
2. Should the layouts be interleaved randomly, or shown in two blocks?
3. Are 16 tasks per participant a reasonable number?
4. Is the outlier rule (180 s cap / 3 MAD) acceptable?
5. Are paired tests enough, or do you expect mixed-effects models?
