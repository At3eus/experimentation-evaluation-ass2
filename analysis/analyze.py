"""Analysis of the diff-visualization experiment.

Usage:
    python analyze.py                      # reads ../data/raw/participants/*.csv
    python analyze.py <folder or files>    # e.g. data copied from another laptop

The server writes one CSV per participant (16 rows, one per scenario, with the questionnaire answers,
expected and given answer, `correct`, time and session timers). load() stacks them into one table
and saves it as data/processed/results_all.csv.

Plan (see docs/experiment-design.md -> "Analysis plan"):
  1. Load + clean: drop pilots, incomplete sessions and sessions answered without reading (median time < 2 s)
  2. Time: correct answers only; times > Q3 + 1.5 * IQR (per track) are removed
  3. Descriptive statistics (accuracy, time) per layout, overall and per track; 95% CI of each mean
  4. Plots -> report/figures/
  5. Unpaired comparison unified vs side-by-side + Cohen's d, for accuracy and for time,
     each overall, code track and text track: 6 tests, two-tailed, alpha = 0.05, no correction

Unit of analysis = one task response, not a participant (professor, 25 Nov).
Unpaired: time uses correct answers only, so the two layouts have different numbers of values (professor, 10 Dec).
Only techniques from the lectures:
  Lecture 5  mean, median, SD, quartiles, IQR, range, histograms, boxplots
  Lecture 7  95% CI = mean +- 1.96 * s / sqrt(N)
  Lecture 8  hypothesis testing with z-scores, two-tailed tests
  Lecture 9  t-table when N < 30, independent (unpaired) comparison, Cohen's d, paired t-test

Extra check, NOT planned (added on 16 Dec, after the results were known): paired t-test per participant.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")   # only write files, never open a window
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
FIGURES = ROOT / "report" / "figures"
PROCESSED = ROOT / "data" / "processed"
RAW = ROOT / "data" / "raw" / "participants"

N_TASKS = 16              # measured tasks per participant
MIN_MEDIAN_MS = 2000      # sessions with a lower median time were answered without reading
IQR_K = 1.5               # task times > Q3 + IQR_K * IQR (per track, both layouts together) are outliers
Z_CRIT = 1.96             # two-tailed, alpha = 0.05
MIN_N = 30                # from this N on (in both groups) the z version is used, below it the t-table

# t-table, two-tailed, alpha = 0.05: degrees of freedom -> critical value.
# If the exact df is not in the table, the next smaller one is used (slightly stricter).
T_TABLE = {4: 2.776, 10: 2.228, 15: 2.131, 19: 2.093, 20: 2.086, 25: 2.060, 30: 2.042, 40: 2.021, 50: 2.009, 60: 2.000,
           80: 1.990, 100: 1.984, 120: 1.980}

LAYOUTS = ["unified", "side-by-side"]
GROUPS = {"all": ["code", "text"], "code": ["code"], "text": ["text"]}   # the 3 comparisons per variable
COLORS = {"unified": "#257de0", "side-by-side": "#f47230"}
INK, MUTED, GRID = "#191919", "#666666", "#e4e4e4"


# ---------------------------------------------------------------- 1. load and clean

def load(paths: list[str]) -> pd.DataFrame:
    """Stack all participant files. Rows of tasks the participant never reached (empty answer) are dropped."""
    files = []
    for p in map(Path, paths or [RAW]):
        files += sorted(p.glob("*.csv")) if p.is_dir() else [p]
    if not files:
        sys.exit(f"No participant files found in {paths or RAW}")
    df = pd.concat((pd.read_csv(f, dtype={"participant_id": str, "programming_years": str}) for f in files),
                   ignore_index=True)
    PROCESSED.mkdir(parents=True, exist_ok=True)
    df.to_csv(PROCESSED / "results_all.csv", index=False)
    print(f"{len(files)} participant files, {df['participant_id'].nunique()} participants")
    return df[df["answer"].notna()]


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Drop pilot runs, unfinished sessions and sessions answered without reading the tasks."""
    df = df[df["is_pilot"] != 1]   # pilot runs (?pilot=1); test1/test2 runs are never saved
    df = df.drop_duplicates(["participant_id", "task_id"], keep="first")

    answered = df.groupby("participant_id")["task_id"].transform("count")
    unfinished = (df["status"] != "completed") | (answered != N_TASKS)
    print(f"Dropped, not completed: {df.loc[unfinished, 'participant_id'].nunique()} sessions")
    df = df[~unfinished]

    median = df.groupby("participant_id")["time_ms"].transform("median")
    too_fast = median < MIN_MEDIAN_MS
    numbers = sorted(df.loc[too_fast, "participant_number"].unique().tolist())
    print(f"Dropped, median time < {MIN_MEDIAN_MS / 1000:g} s: {len(numbers)} sessions (numbers {numbers})")
    df = df[~too_fast].copy()
    df["time_s"] = df["time_ms"] / 1000
    print(f"Kept: {df['participant_id'].nunique()} participants, {len(df)} responses")
    return df


def mark_time_outliers(df: pd.DataFrame) -> pd.DataFrame:
    """Add a boolean column `time_outlier`: correct answers slower than Q3 + 1.5 * IQR of their track."""
    df["time_outlier"] = False
    for track, limit in time_limits(df).items():
        df.loc[(df["track"] == track) & (df["correct"] == 1) & (df["time_s"] > limit), "time_outlier"] = True
        print(f"Time outliers, {track}: {int(df.loc[df['track'] == track, 'time_outlier'].sum())} "
              f"correct answers above {limit:.1f} s")
    return df


def time_limits(df: pd.DataFrame) -> dict[str, float]:
    """Q3 + 1.5 * IQR of the correct answers, per track, over both layouts together."""
    limits = {}
    for track, d in df[df["correct"] == 1].groupby("track"):
        q1, q3 = d["time_s"].quantile([0.25, 0.75])
        limits[track] = q3 + IQR_K * (q3 - q1)
    return limits


def values(df: pd.DataFrame, variable: str, group: str, layout: str, outliers: bool = False) -> pd.Series:
    """The responses of one cell. accuracy: 0/1 of every answer; time: seconds of the correct answers
    (without time outliers, unless outliers=True)."""
    d = df[df["track"].isin(GROUPS[group]) & (df["layout"] == layout)]
    if variable == "accuracy":
        return d["correct"]
    d = d[d["correct"] == 1]
    return (d if outliers else d[~d["time_outlier"]])["time_s"]


# ---------------------------------------------------------------- 2. statistics

def ci95(x: pd.Series) -> tuple[float, float]:
    """95% confidence interval of the mean (Lecture 7): mean +- 1.96 * s / sqrt(N), N = number of responses."""
    half = Z_CRIT * x.std() / math.sqrt(len(x))
    return x.mean() - half, x.mean() + half


def z_test(unified: pd.Series, side_by_side: pd.Series) -> dict:
    """Unpaired two-tailed comparison of two means, alpha = 0.05.

    z = (mean_U - mean_S) / sqrt(s_U^2 / N_U + s_S^2 / N_S)
    Critical value: 1.96 if both groups have N >= 30, otherwise from the t-table with df = N_U + N_S - 2.
    Effect size: Cohen's d = (mean_U - mean_S) / sqrt((s_U^2 + s_S^2) / 2).
    """
    n_u, n_s = len(unified), len(side_by_side)
    diff = unified.mean() - side_by_side.mean()
    score = diff / math.sqrt(unified.var() / n_u + side_by_side.var() / n_s)
    small = min(n_u, n_s) < MIN_N
    df = n_u + n_s - 2
    crit = T_TABLE[max(k for k in T_TABLE if k <= df)] if small else Z_CRIT
    return {
        "diff": diff,
        "statistic": "t" if small else "z",
        "score": score,
        "df": df if small else None,
        "critical": crit,
        "p": None if small else math.erfc(abs(score) / math.sqrt(2)),   # two-tailed, from the normal distribution
        "reject_h0": abs(score) > crit,
        "d": diff / math.sqrt((unified.var() + side_by_side.var()) / 2),
    }


def describe(x: pd.Series) -> dict:
    """N, five-number summary, mean, SD, IQR, range and 95% CI of one cell."""
    q1, med, q3 = x.quantile([0.25, 0.5, 0.75])
    lo, hi = ci95(x)
    return {"N": len(x), "min": x.min(), "Q1": q1, "median": med, "Q3": q3, "max": x.max(), "mean": x.mean(),
            "SD": x.std(), "IQR": q3 - q1, "range": x.max() - x.min(), "ci_low": lo, "ci_high": hi}


def descriptives(df: pd.DataFrame) -> pd.DataFrame:
    people = df.drop_duplicates("participant_id")
    print("\nParticipants per track and list")
    print(people.groupby(["track", "list"]).size().unstack(fill_value=0).to_string())

    rows = [{"variable": v, "group": g, "layout": l, **describe(values(df, v, g, l))}
            for v in ("accuracy", "time") for g in GROUPS for l in LAYOUTS]
    table = pd.DataFrame(rows)
    print("\nDescriptive statistics (accuracy: share of correct answers; time: seconds, correct answers, no outliers)")
    print(table.round(3).to_string(index=False))

    wrong = df[df["correct"] == 0]
    print("\nWrong answers (kind 'incorrect' = missed unintended change, 'correct' = false alarm)")
    print(wrong.groupby(["track", "kind", "layout"]).size().unstack(fill_value=0).to_string())
    return table


def compare(df: pd.DataFrame, variable: str, outliers: bool = False) -> pd.DataFrame:
    """The 3 tests of one variable: overall, code track, text track."""
    rows = []
    for g in GROUPS:
        u, s = (values(df, variable, g, l, outliers) for l in LAYOUTS)
        rows.append({"variable": variable, "group": g, "N_U": len(u), "N_S": len(s),
                     "mean_U": u.mean(), "mean_S": s.mean(), **z_test(u, s)})
    return pd.DataFrame(rows)


def test_accuracy(df: pd.DataFrame) -> pd.DataFrame:
    table = compare(df, "accuracy")
    print("\nAccuracy, unified vs side-by-side")
    print(table.round(3).to_string(index=False))
    return table


def test_time(df: pd.DataFrame) -> pd.DataFrame:
    table = compare(df, "time")
    print("\nResponse time (s, correct answers, no outliers), unified vs side-by-side")
    print(table.round(3).to_string(index=False))
    print("\nExtra check, not one of the 6 planned tests: the same with the time outliers kept")
    print(compare(df, "time", outliers=True).round(3).to_string(index=False))
    return table


def paired_check(df: pd.DataFrame) -> pd.DataFrame:
    """Extra check, not planned: compare each participant with themselves (paired t-test, Lecture 9).

    One difference per participant: mean of their unified answers - mean of their side-by-side answers
    (accuracy: all answers; time: correct answers without outliers). t = mean / (s / sqrt(N)), df = N - 1.
    """
    rows = []
    for variable in ("accuracy", "time"):
        for g in GROUPS:
            u, s = (values(df, variable, g, l).groupby(df["participant_number"]).mean() for l in LAYOUTS)
            diff = u - s
            t, dof = diff.mean() / (diff.std() / math.sqrt(len(diff))), len(diff) - 1
            crit = T_TABLE[max(k for k in T_TABLE if k <= dof)]
            rows.append({"variable": variable, "group": g, "participants": len(diff), "mean_diff": diff.mean(),
                         "SD": diff.std(), "t": t, "df": dof, "critical": crit, "reject_h0": abs(t) > crit,
                         "no_difference": int((diff == 0).sum())})
    table = pd.DataFrame(rows)
    print("\nExtra check, not planned: paired comparison, one difference per participant")
    print(table.round(3).to_string(index=False))
    last = df.loc[df["finished_at"] == df["finished_at"].max(), "participant_number"].iloc[0]
    u, s = (values(df, "accuracy", "all", l).groupby(df["participant_number"]).mean() for l in LAYOUTS)
    diff = (u - s).drop(last)
    print(f"Accuracy, all, without the last participant ({last}): t = {diff.mean() / (diff.std() / math.sqrt(len(diff))):.2f}, "
          f"critical value {T_TABLE[len(diff) - 1]}")
    return table


def other_numbers(df: pd.DataFrame) -> None:
    """The remaining numbers used in the report: background (Table 1), session length, counts in the text."""
    people = df.drop_duplicates("participant_id")
    print("\nBackground of the participants (Table 1)")
    for col in ("programming_years", "diff_familiarity"):
        print(people.groupby(["track", col]).size().unstack(fill_value=0).to_string())
    minutes = people["total_ms"] / 60000
    print(f"Session length: median {minutes.median():.1f} min, range {minutes.min():.1f}-{minutes.max():.1f}")
    perfect = df.groupby(["track", "participant_number"])["correct"].sum().eq(N_TASKS).groupby("track").sum()
    print(f"Participants with all {N_TASKS} answers correct: {perfect.to_dict()}")
    right = df.loc[df["correct"] == 1, "time_s"]
    print(f"Correct answers that took 5 to 20 s: {100 * right.between(5, 20).mean():.0f}%")
    print(f"Time outliers per participant: {df[df['time_outlier']].groupby('participant_number').size().to_dict()}")


# ---------------------------------------------------------------- 3. plots

def style(ax, grid: str = "y") -> None:
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelcolor=INK, length=3)
    ax.grid(axis=grid, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def save(fig, name: str) -> None:
    FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURES / name, dpi=300, facecolor="white")
    plt.close(fig)


def plots(df: pd.DataFrame) -> None:
    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Arial", "DejaVu Sans"], "font.size": 10.5,     # drawn at the size printed in the report
                         
                         "text.color": INK, "axes.labelcolor": INK})
    plot_accuracy(df)
    plot_time_boxplot(df)
    plot_time_histogram(df)


def plot_accuracy(df: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(3.07, 2.7), layout="constrained")
    for i, track in enumerate(["code", "text"]):
        for k, layout in enumerate(LAYOUTS):
            x = values(df, "accuracy", track, layout)
            pos, mean = i + (k - 0.5) * 0.36, 100 * x.mean()
            lo, hi = (100 * v for v in ci95(x))
            hi = min(hi, 100)                       # the formula can give a little more than 100%
            ax.bar(pos, mean, width=0.32, color=COLORS[layout], label=layout if i == 0 else None)
            ax.errorbar(pos, mean, yerr=[[mean - lo], [hi - mean]], color=INK, capsize=3, linewidth=1.2)
            ax.text(pos, 4, f"{mean:.1f}", ha="center", color="white" if layout == "unified" else INK, fontsize=10)
    ax.set_xticks([0, 1], [f"{t} track" for t in ("code", "text")])
    ax.set_ylim(0, 105)
    ax.set_ylabel("Accuracy (% correct)")
    style(ax)
    fig.legend(loc="outside upper center", ncols=2, frameon=False, handlelength=1.2, columnspacing=1.2)
    save(fig, "accuracy.png")


def plot_time_boxplot(df: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(3.07, 2.7), layout="constrained")
    for i, track in enumerate(["code", "text"]):
        for k, layout in enumerate(LAYOUTS):
            x = values(df, "time", track, layout)
            box = ax.boxplot(x, positions=[i + (k - 0.5) * 0.36], widths=0.28, patch_artist=True, whis=IQR_K,
                             medianprops={"color": INK, "linewidth": 1.6}, whiskerprops={"color": MUTED},
                             capprops={"color": MUTED},
                             flierprops={"marker": "o", "markersize": 4, "markerfacecolor": COLORS[layout],
                                         "markeredgecolor": "white", "markeredgewidth": 0.5})
            box["boxes"][0].set(facecolor=COLORS[layout], edgecolor=COLORS[layout])
    handles = [plt.Rectangle((0, 0), 1, 1, color=COLORS[l], label=l) for l in LAYOUTS]
    ax.set_xticks([0, 1], [f"{t} track" for t in ("code", "text")])
    ax.set_xlim(-0.5, 1.5)
    ax.set_ylim(0, None)
    ax.set_ylabel("Response time (s)")
    style(ax)
    fig.legend(handles=handles, loc="outside upper center", ncols=2, frameon=False, handlelength=1.2, columnspacing=1.2)
    save(fig, "time_boxplot.png")


def plot_time_histogram(df: pd.DataFrame) -> None:
    """Times of the correct answers BEFORE the outliers are removed, with the cut-off of each track."""
    top = 110                                        # seconds shown; slower answers are named in the panel
    limits = time_limits(df)
    fig, axes = plt.subplots(2, 2, figsize=(6.26, 3.1), sharex=True, sharey="col", layout="constrained")
    for c, track in enumerate(["code", "text"]):
        for r, layout in enumerate(LAYOUTS):
            ax, x = axes[r][c], values(df, "time", track, layout, outliers=True)
            ax.hist(x[x <= top], bins=range(0, top + 1, 5), color=COLORS[layout], edgecolor="white", linewidth=1)
            ax.axvline(limits[track], color=MUTED, linestyle=(0, (6, 4)), linewidth=1.5)
            ax.set_title(f"{track} track, {layout} (N = {len(x)})", fontsize=10.5, loc="left")
            note = f"cut-off {limits[track]:.1f} s"
            if (x > top).any():
                note += "\nnot shown: " + ", ".join(f"{v:.0f} s" for v in sorted(x[x > top]))
            ax.text(limits[track] + 2, 0.93, note, transform=ax.get_xaxis_transform(), va="top",
                    color=INK, fontsize=10)
            style(ax)
            if c == 0:
                ax.set_ylabel("Number of answers")
            if r == 1:
                ax.set_xlabel("Response time (s)")
    save(fig, "time_histogram.png")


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
    paired_check(df)
    other_numbers(df)


if __name__ == "__main__":
    main()
