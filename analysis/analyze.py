"""Analysis of the diff-visualization experiment.

Usage:
    python analyze.py ../data/raw/responses.csv [../data/raw/participants.csv]

Plan (see docs/experiment-design.md -> "Analysis plan"):
  1. Load + clean (drop pilots, incomplete sessions)
  2. Descriptive statistics (accuracy, time) per layout / track / kind
  3. Plots -> report/figures/
  4. Accuracy: z-test + 95% CI on per-participant differences (side-by-side - unified)
  5. Time: same, on per-participant median time (correct answers only, outliers removed)
  6. Same tests within each track (secondary)

Only techniques from Lectures 3-8 (z-based CI and z-test).
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
FIGURES = ROOT / "report" / "figures"
PROCESSED = ROOT / "data" / "processed"

N_TASKS = 16              # TODO(analysis): keep in sync with the final number of scenarios
IQR_K = 1.5               # task times > Q3 + IQR_K * IQR (per track, both layouts) are outliers
Z_CRIT = 1.96             # two-tailed, alpha = 0.05


def load(responses_path: str, participants_path: str | None) -> pd.DataFrame:
    df = pd.read_csv(responses_path)
    if participants_path:
        parts = pd.read_csv(participants_path)
        df = df.merge(parts.drop(columns=["track", "list"]), on="participant_id", how="left")
    return df


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """TODO(analysis):
    - drop pilot participants (is_pilot == 1) and test runs by the team
    - drop duplicate (participant_id, task_id) rows (keep first)
    - drop participants with fewer than N_TASKS responses (report how many)
    """
    return df


def mark_time_outliers(df: pd.DataFrame) -> pd.DataFrame:
    """Add a boolean column `time_outlier`.

    TODO(analysis): among correct answers, flag time_ms > Q3 + IQR_K * IQR,
    with Q1/Q3 computed per track over both layouts together.
    Report the number of flagged responses in the report.
    """
    df["time_outlier"] = False
    return df


def descriptives(df: pd.DataFrame) -> None:
    """TODO(analysis): tables of
    - per participant and layout: accuracy (% correct) and median time (correct answers, outliers removed)
    - mean, median, SD, IQR, range of those values by layout and by layout x track
    - number of participants per track and per list
    """


def plots(df: pd.DataFrame) -> None:
    """TODO(analysis): save to FIGURES
    - boxplots of accuracy and of time by layout and track (axes labelled, with units)
    - histogram of per-participant differences (side-by-side - unified)
    """
    FIGURES.mkdir(parents=True, exist_ok=True)


def z_test_paired(d: pd.Series) -> dict:
    """z-test and 95% CI on paired differences d (one value per participant).

    TODO(analysis): SE = d.std() / sqrt(N); CI = d.mean() +- Z_CRIT * SE; z = d.mean() / SE;
    reject H0 if |z| > Z_CRIT. Return mean, SE, CI, z, decision.
    """
    raise NotImplementedError


def test_accuracy(df: pd.DataFrame) -> None:
    """TODO(analysis):
    per participant: d = accuracy_side_by_side - accuracy_unified -> z_test_paired(d)
    All participants = main test; per track = secondary.
    """


def test_time(df: pd.DataFrame) -> None:
    """TODO(analysis):
    correct answers only, outliers removed
    per participant: d = median_time_side_by_side - median_time_unified -> z_test_paired(d)
    All participants = main test; per track = secondary. Report next to accuracy (speed-accuracy trade-off).
    """


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    df = load(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    df = clean(df)
    df = mark_time_outliers(df)
    PROCESSED.mkdir(parents=True, exist_ok=True)
    df.to_csv(PROCESSED / "responses_clean.csv", index=False)

    descriptives(df)
    plots(df)
    test_accuracy(df)
    test_time(df)


if __name__ == "__main__":
    main()
