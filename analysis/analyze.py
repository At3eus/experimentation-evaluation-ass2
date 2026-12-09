"""Analysis of the diff-visualization experiment.

Usage:
    python analyze.py                      # reads ../data/raw/participants/*.csv
    python analyze.py <folder or files>    # e.g. data copied from another laptop

The server writes one CSV per participant (16 rows, one per scenario, with the questionnaire answers,
expected and given answer, `correct`, time and session timers). load() stacks them into one table
and saves it as data/processed/results_all.csv.

Plan (see docs/experiment-design.md -> "Analysis plan"):
  1. Load + clean (drop pilots, incomplete sessions)
  2. Descriptive statistics (accuracy, time) per layout / track / kind
  3. Plots -> report/figures/
  4. 95% CI per layout and z-test unified vs side-by-side, for accuracy and for time
     (time: correct answers only, outliers removed)
  5. Each test overall, for the code track and for the text track: 6 tests, alpha = 0.05, no correction

Unit of analysis = one task response, not a participant (professor, 25 Nov).
Only techniques from Lectures 3-8 (z-based CI and z-test).
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
FIGURES = ROOT / "report" / "figures"
PROCESSED = ROOT / "data" / "processed"
RAW = ROOT / "data" / "raw" / "participants"

N_TASKS = 16              # TODO(analysis): keep in sync with the final number of scenarios
IQR_K = 1.5               # task times > Q3 + IQR_K * IQR (per track, both layouts) are outliers
Z_CRIT = 1.96             # two-tailed, alpha = 0.05


def load(paths: list[str]) -> pd.DataFrame:
    """Stack all participant files. Rows of tasks the participant never reached (empty answer) are dropped."""
    files = []
    for p in map(Path, paths or [RAW]):
        files += sorted(p.glob("*.csv")) if p.is_dir() else [p]
    if not files:
        sys.exit(f"No participant files found in {paths or RAW}")
    df = pd.concat((pd.read_csv(f, dtype={"participant_id": str}) for f in files), ignore_index=True)
    PROCESSED.mkdir(parents=True, exist_ok=True)
    df.to_csv(PROCESSED / "results_all.csv", index=False)
    print(f"{len(files)} participant files, {df['participant_id'].nunique()} participants")
    return df[df["answer"].notna()]


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """TODO(analysis):
    - drop duplicate (participant_id, task_id) rows (keep first)
    - drop sessions with status != "completed" (unfinished; report how many)
    """
    df = df[df["is_pilot"] != 1]   # pilot runs (?pilot=1); test1/test2 runs are never saved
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
    """TODO(analysis): over all task responses, by layout and by layout x track:
    - N responses; accuracy (% correct)
    - time (correct answers, outliers removed): N, mean, median, SD, IQR, range
    - number of participants per track and per list
    """


def plots(df: pd.DataFrame) -> None:
    """TODO(analysis): save to FIGURES (axes labelled, with units)
    - accuracy by layout and track
    - boxplots and histograms of response time by layout and track
    """
    FIGURES.mkdir(parents=True, exist_ok=True)


def ci95(values: pd.Series) -> tuple[float, float]:
    """95% CI of the mean: mean +- Z_CRIT * SD / sqrt(N), N = number of task responses.

    TODO(analysis): for accuracy, `values` is the 0/1 `correct` column.
    """
    raise NotImplementedError


def z_test(unified: pd.Series, side_by_side: pd.Series) -> dict:
    """Two-tailed z-test unified vs side-by-side on task responses, alpha = 0.05.

    TODO(analysis): the exact procedure follows the next lecture. Return z, decision (|z| > Z_CRIT).
    """
    raise NotImplementedError


def test_accuracy(df: pd.DataFrame) -> None:
    """TODO(analysis): z_test on the `correct` column, unified vs side-by-side:
    overall, code track, text track (3 tests).
    """


def test_time(df: pd.DataFrame) -> None:
    """TODO(analysis): correct answers only, outliers removed; z_test on `time_ms`, unified vs side-by-side:
    overall, code track, text track (3 tests). Report next to accuracy (speed-accuracy trade-off).
    """


def main() -> None:
    df = load(sys.argv[1:])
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
