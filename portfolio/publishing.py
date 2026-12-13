"""Find publishing windows on an earlier period and check them on a holdout."""

from contextlib import closing
from pathlib import Path
import sqlite3

import matplotlib.colors as mcolors
import numpy as np
import pandas as pd
from statsmodels.stats.proportion import proportion_confint

from .common import INK, PALE, TEAL, figure, save_figure

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri"]
SLOTS = ["09:00", "12:00", "16:00"]
SPLIT_WEEK = 12
MIN_DISCOVERY_IMPRESSIONS = 3000


def generate(seed: int) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows = []
    for week in range(18):
        for day_index, day in enumerate(DAYS):
            for slot in SLOTS:
                impressions = int(rng.integers(470, 1750))
                rate = 0.044 + (0.023 if day == "Tue" and slot == "12:00" else 0)
                rate += 0.010 if day == "Thu" and slot == "12:00" else 0
                rate += rng.normal(0, 0.005) + 0.003 * np.sin(week / 3)
                rows.append(
                    {
                        "week": week,
                        "weekday": day,
                        "slot": slot,
                        "date": pd.Timestamp("2025-02-03") + pd.Timedelta(days=7 * week + day_index),
                        "split": "discovery" if week < SPLIT_WEEK else "holdout",
                        "impressions": impressions,
                        "engagements": int(rng.binomial(impressions, np.clip(rate, 0.005, 0.25))),
                    }
                )
    return pd.DataFrame(rows)


def aggregate(events: pd.DataFrame) -> pd.DataFrame:
    query = Path(__file__).with_name("publishing_slots.sql").read_text(encoding="utf-8")
    with closing(sqlite3.connect(":memory:")) as connection:
        events.to_sql("post_events", connection, index=False)
        return pd.read_sql_query(query, connection)


def run(seed: int, destination: Path) -> dict:
    events = generate(seed)
    counts = aggregate(events)
    lows, highs = proportion_confint(counts["engagements"], counts["impressions"], method="wilson")
    counts["interval_low"] = lows
    counts["interval_high"] = highs
    discovery = counts.loc[
        counts["split"].eq("discovery") & counts["impressions"].ge(MIN_DISCOVERY_IMPRESSIONS)
    ]
    selected = discovery.sort_values(
        ["interval_low", "weekday", "slot"], ascending=[False, True, True]
    ).iloc[0]
    holdout = counts.loc[counts["split"].eq("holdout")]
    matches = holdout["weekday"].eq(selected["weekday"]) & holdout["slot"].eq(selected["slot"])
    held_out = holdout.loc[matches].iloc[0]
    other = holdout.loc[~matches]
    other_rate = other["engagements"].sum() / other["impressions"].sum()
    counts.to_csv(destination / "window_metrics.csv", index=False)
    holdout.pivot(index="weekday", columns="slot", values="engagement_rate").reindex(DAYS).to_csv(
        destination / "holdout_pivot.csv"
    )

    fig, ax = figure("When should we publish?", "Synthetic data • weekday and time on a later holdout")
    matrix = holdout.pivot(index="weekday", columns="slot", values="engagement_rate").reindex(DAYS)
    cmap = mcolors.LinearSegmentedColormap.from_list("teal", [PALE, TEAL])
    ax.imshow(matrix, cmap=cmap, aspect="auto", vmin=0.03, vmax=0.08)
    ax.set_xticks(range(len(SLOTS)), SLOTS)
    ax.set_yticks(range(len(DAYS)), DAYS)
    for row, weekday in enumerate(DAYS):
        for column, slot in enumerate(SLOTS):
            value = matrix.loc[weekday, slot]
            ax.text(column, row, f"{value:.1%}", ha="center", va="center", color="white" if value > 0.062 else INK)
    save_figure(fig, destination / "figure.svg")
    return {
        "selected_window": f"{selected['weekday']} {selected['slot']}",
        "discovery_weeks": SPLIT_WEEK,
        "holdout_weeks": 18 - SPLIT_WEEK,
        "holdout_impressions": int(held_out["impressions"]),
        "holdout_engagement_pct": round(float(held_out["engagement_rate"] * 100), 2),
        "other_windows_holdout_pct": round(float(other_rate * 100), 2),
        "holdout_difference_pp": round(float((held_out["engagement_rate"] - other_rate) * 100), 2),
    }
