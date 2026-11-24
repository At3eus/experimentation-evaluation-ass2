"""Analysis of the diff-visualization experiment.

Usage:
    python analyze.py ../data/raw/responses.csv [../data/raw/participants.csv]

Plan (see docs/experiment-design.md -> "Analysis plan"):
  1. Load + clean (drop pilots, incomplete sessions)
  2. Descriptive statistics (accuracy, time) per layout / track / kind
  3. Plots -> report/figures/
  4. Accuracy: paired test on per-participant accuracy (unified vs side-by-side)
  5. Time: paired test on per-participant median time, correct answers only, after outlier removal
  6. Per-track analyses + layout x track (optional mixed models)
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
FIGURES = ROOT / "report" / "figures"
PROCESSED = ROOT / "data" / "processed"

N_TASKS = 16              # TODO(analysis): keep in sync with the final number of scenarios
TIME_CAP_MS = 180_000     # TODO(analysis): agree on hard cap before data collection
MAD_K = 3                 # responses > median + MAD_K * MAD (per participant) are outliers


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

    TODO(analysis): flag time_ms > TIME_CAP_MS or > per-participant median + MAD_K * MAD.
    Report the number of flagged responses in the report.
    """
    df["time_outlier"] = False
    return df


def descriptives(df: pd.DataFrame) -> None:
    """TODO(analysis): tables of
    - accuracy (mean, sd) by layout, by layout x track, by layout x kind
    - time (median, IQR) by layout, by layout x track — correct answers only, outliers removed
    - number of participants per track and per list
    """


def plots(df: pd.DataFrame) -> None:
    """TODO(analysis): save to FIGURES
    - accuracy by layout (and track) with 95% CI
    - time distribution by layout (box/violin), log scale if skewed
    - per-participant paired lines (unified vs side-by-side) for accuracy and time
    """
    FIGURES.mkdir(parents=True, exist_ok=True)


def test_accuracy(df: pd.DataFrame) -> None:
    """TODO(analysis):
    per participant: accuracy_unified, accuracy_sbs
    -> Shapiro-Wilk on differences -> paired t-test or Wilcoxon signed-rank (scipy.stats)
    -> effect size (Cohen's d or matched-pairs rank-biserial r)
    Repeat per track.
    """


def test_time(df: pd.DataFrame) -> None:
    """TODO(analysis):
    keep correct answers, drop outliers
    per participant: median time per layout -> Wilcoxon signed-rank + effect size
    Repeat per track. Also check speed-accuracy trade-off.
    """


def mixed_models(df: pd.DataFrame) -> None:
    """Optional. TODO(analysis):
    correct ~ layout * track + (1|participant) + (1|scenario)   (logistic)
    log(time) ~ layout * track + (1|participant) + (1|scenario)  (linear, statsmodels MixedLM)
    Only include if every team member can explain it.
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
    mixed_models(df)


if __name__ == "__main__":
    main()
