"""Score departures from personal baselines using simulated routine telemetry."""

from pathlib import Path

import numpy as np
import pandas as pd

from .common import CORAL, INK, TEAL, figure, save_figure

FEATURES = ["rest_hours", "active_minutes", "sessions"]
FLOORS = pd.Series({"rest_hours": 0.3, "active_minutes": 5.0, "sessions": 1.0})
BASELINE_DAYS = 14
THRESHOLD = 1.35


def generate(seed: int) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows = []
    for participant in range(30):
        offset = rng.normal(0, [0.45, 12, 1.2])
        drift_start = int(rng.integers(26, 41))
        for day in range(1, 57):
            drift = participant % 3 == 0 and drift_start <= day < drift_start + 7
            values = np.array([7.6, 55.0, 6.5]) + offset + rng.normal(0, [0.35, 8, 1.2])
            if drift:
                values += [-1.45, -24.0, -3.0]
            rows.append(
                {
                    "participant": f"S{participant:02d}",
                    "day": day,
                    **dict(zip(FEATURES, np.maximum(values, 0))),
                    "injected_shift": drift,
                }
            )
    return pd.DataFrame(rows)


def score(events: pd.DataFrame) -> pd.DataFrame:
    baseline = events.loc[events["day"].le(BASELINE_DAYS)]
    baseline_groups = baseline.groupby("participant")[FEATURES]
    centers = baseline_groups.median()
    absolute_error = baseline[FEATURES] - baseline[["participant"]].join(
        centers, on="participant"
    )[FEATURES]
    mad = absolute_error.abs().groupby(baseline["participant"]).median()
    scales = (1.4826 * mad).clip(lower=FLOORS, axis=1)
    order = events.sort_values(["participant", "day"]).copy()
    index = order[["participant"]]
    locations = index.join(centers, on="participant")[FEATURES]
    sizes = index.join(scales, on="participant")[FEATURES]
    order["drift_score"] = ((order[FEATURES] - locations).abs() / sizes).mean(axis=1)
    order["trailing_score"] = order.groupby("participant")["drift_score"].transform(
        lambda history: history.rolling(3, min_periods=3).mean()
    )
    order["alert"] = order["day"].gt(BASELINE_DAYS) & order["trailing_score"].ge(THRESHOLD)
    return order


def run(seed: int, destination: Path) -> dict:
    days = score(generate(seed))
    outcomes = days.loc[days["day"].gt(BASELINE_DAYS)]
    positives = outcomes["injected_shift"]
    alerts = outcomes["alert"]
    true_positive = int((positives & alerts).sum())
    false_positive = int((~positives & alerts).sum())
    sample = days.loc[days["participant"].eq("S00")]
    days.to_csv(destination / "daily_scores.csv", index=False)
    tradeoffs = []
    for threshold in (1.10, THRESHOLD, 1.60, 2.00):
        predicted = outcomes["trailing_score"].ge(threshold)
        hits = int((positives & predicted).sum())
        tradeoffs.append(
            {
                "threshold": threshold,
                "alerts": int(predicted.sum()),
                "false_alerts": int((~positives & predicted).sum()),
                "precision": hits / int(predicted.sum()) if predicted.any() else None,
                "recall": hits / int(positives.sum()),
            }
        )
    pd.DataFrame(tradeoffs).to_csv(destination / "threshold_tradeoffs.csv", index=False)

    fig, ax = figure("Detecting a shift in daily routines", "Participant S00 • simulated measurements and injected shift")
    start = sample.loc[sample["injected_shift"], "day"]
    ax.axvspan(1, BASELINE_DAYS, color=TEAL, alpha=0.10, label="Baseline window")
    ax.axvspan(start.min() - 0.5, start.max() + 0.5, color=CORAL, alpha=0.16, label="Injected shift")
    ax.plot(sample["day"], sample["trailing_score"], color=TEAL, lw=2, label="Trailing score")
    ax.axhline(THRESHOLD, color=CORAL, linestyle="--", lw=1, label="Alert threshold")
    ax.set_xlabel("Simulation day", color=INK)
    ax.set_ylabel("Deviation score", color=INK)
    ax.grid(axis="y", alpha=0.23)
    ax.legend(loc="upper left", ncols=2, frameon=False, fontsize=8)
    save_figure(fig, destination / "figure.svg")
    return {
        "synthetic_participants": int(days["participant"].nunique()),
        "baseline_days_per_participant": BASELINE_DAYS,
        "evaluated_participant_days": len(outcomes),
        "injected_shift_days": int(positives.sum()),
        "true_positive_days": true_positive,
        "false_positive_days": false_positive,
        "day_level_precision": round(true_positive / int(alerts.sum()), 3) if alerts.any() else None,
        "day_level_recall": round(true_positive / int(positives.sum()), 3),
    }
