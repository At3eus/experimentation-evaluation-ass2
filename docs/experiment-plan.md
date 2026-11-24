# Assignment 2 — Experiment Plan (draft)

**Group:** Vladyslav Nechaiev, Pavlo Harabadzhiiev
**Date:** 24 November 2026

This plan lists only the choices we added on top of the suggested design in the assignment.

## Hypotheses

- **H1 (accuracy):** the share of correct answers differs between unified and side-by-side.
- **H2 (time):** the time to a correct answer differs between unified and side-by-side.
- **Exploratory:** whether the effect differs between the code track and the text track.

## Design

- **Number of tasks:** each participant does 16 tasks (8 unified, 8 side-by-side) and sees each scenario only once.
- **Counterbalancing:** the scenarios are split into two halves, S1 and S2. List A shows S1 as unified and S2 as side-by-side; list B shows the reverse. Participants alternate between A and B within each track.
- **Order:** tasks appear in a random order per participant, with the two layouts interleaved.
- **Track assignment:** based on the self-reported answer to "Can you comfortably read simple code?".

## Materials

- 16 scenarios per track, 8 correct and 8 incorrect. Each half (S1 and S2) contains 4 of each.
- Code scenarios are short Python snippets of 4–8 lines with 1–2 changed lines. Every code scenario has a text twin.
- Unintended changes vary in kind: a different number, a flipped comparison, a changed condition, or an added or removed rule.

## Analysis

- **Accuracy:** each participant's accuracy per layout, compared with a Wilcoxon signed-rank test (or a paired t-test if the differences are normal), plus an effect size.
- **Time:** correct answers only, using each participant's median time per layout, compared with a Wilcoxon signed-rank test.
- **Outliers:** a response is excluded if it is above 180 s or more than 3 MAD above that participant's median.
- We also check for a speed–accuracy trade-off and repeat the tests within each track.

## Questions for the professor

1. Is it acceptable to assign the track from a self-reported answer?
2. Should the layouts be interleaved randomly, or shown in two blocks?
3. Are 16 tasks per participant a reasonable number?
4. Is the outlier rule (180 s cap / 3 MAD) acceptable?
5. Are paired tests enough, or do you expect mixed-effects models?
