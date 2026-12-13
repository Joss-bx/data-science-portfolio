"""Analyze a simulated application funnel and build a point-in-time work queue."""

from pathlib import Path

import numpy as np
import pandas as pd

from .common import CORAL, INK, TEAL, figure, save_figure

AS_OF = pd.Timestamp("2025-04-07")
HORIZON_DAYS = 14
BACKLOG_AGE_DAYS = 2
MAX_QUEUE_AGE = 21
REVIEW_CAPACITY = 100
STAGES = ["submitted_at", "verification_started", "verified_at", "approved_at"]


def generate(seed: int, size: int = 3000) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    start = pd.Timestamp("2025-01-06")
    submitted = start + pd.to_timedelta(rng.integers(0, 91, size), unit="D")
    channel = rng.choice(["Branch", "Web"], size, p=[0.35, 0.65])
    verification = pd.Series(submitted + pd.to_timedelta(rng.integers(0, 4, size), unit="D"))
    verification = verification.where(rng.random(size) < 0.90)
    verification_probability = np.where(channel == "Branch", 0.78, 0.67)
    verified = verification + pd.to_timedelta(rng.integers(1, 12, size), unit="D")
    verified = verified.where(rng.random(size) < verification_probability)
    approved = verified + pd.to_timedelta(rng.integers(1, 5, size), unit="D")
    approved = approved.where(rng.random(size) < 0.82)
    return pd.DataFrame(
        {
            "application_id": [f"A{i:05d}" for i in range(size)],
            "channel": channel,
            "submitted_at": submitted,
            "verification_started": verification,
            "verified_at": verified,
            "approved_at": approved,
        }
    )


def funnel_counts(applications: pd.DataFrame, as_of: pd.Timestamp) -> pd.DataFrame:
    deadline = applications["submitted_at"] + pd.Timedelta(days=HORIZON_DAYS)
    mature = applications.loc[deadline.le(as_of)]
    rows = []
    for channel, group in [("All", mature), *mature.groupby("channel")]:
        group_deadline = deadline.loc[group.index]
        previous = len(group)
        for stage in STAGES:
            count = int(group[stage].le(group_deadline).sum())
            rows.append(
                {
                    "channel": channel,
                    "stage": stage,
                    "applications": count,
                    "pct_of_previous": count / previous if previous else None,
                }
            )
            previous = count
    return pd.DataFrame(rows)


def verification_backlog(applications: pd.DataFrame, as_of: pd.Timestamp) -> pd.DataFrame:
    entered = applications["verification_started"]
    age = (as_of - entered).dt.days
    still_waiting = applications["verified_at"].isna() | applications["verified_at"].gt(as_of)
    queue = applications.loc[
        age.ge(BACKLOG_AGE_DAYS) & still_waiting,
        ["application_id", "channel", "verification_started"],
    ].copy()
    queue["days_waiting"] = age.loc[queue.index].astype(int)
    return queue


def verification_queue(backlog: pd.DataFrame) -> pd.DataFrame:
    eligible = backlog.loc[backlog["days_waiting"].le(MAX_QUEUE_AGE)]
    return eligible.sort_values(
        ["days_waiting", "application_id"], ascending=[False, True]
    ).head(REVIEW_CAPACITY)


def weekly_report(applications: pd.DataFrame, as_of: pd.Timestamp) -> pd.DataFrame:
    crosses_threshold = applications["verification_started"] + pd.Timedelta(days=BACKLOG_AGE_DAYS)
    verified = applications["verified_at"]
    qualifies = verified.isna() | verified.gt(crosses_threshold)
    entered_at = crosses_threshold.where(qualifies)
    exited_at = verified.where(entered_at.notna())
    rows = []
    for week in pd.date_range("2025-01-27", as_of, freq="W-MON"):
        previous_snapshot = week - pd.Timedelta(days=7)
        # Each snapshot represents the start of the week. The prior fully
        # matured submission cohort is used for the comparable completion rate.
        cohort_end = week - pd.Timedelta(days=HORIZON_DAYS)
        cohort = applications["submitted_at"].ge(cohort_end - pd.Timedelta(days=7))
        cohort &= applications["submitted_at"].lt(cohort_end)
        block = applications.loc[cohort]
        within_window = block["approved_at"].le(
            block["submitted_at"] + pd.Timedelta(days=HORIZON_DAYS)
        )
        rows.append(
            {
                "snapshot_date": week,
                "mature_cohort_submissions": len(block),
                "approved_within_14d": int(within_window.sum()),
                "approved_14d_rate": within_window.mean(),
                "verification_backlog": len(verification_backlog(applications, week)),
                "backlog_entered": int((entered_at.gt(previous_snapshot) & entered_at.le(week)).sum()),
                "backlog_exited": int((exited_at.gt(previous_snapshot) & exited_at.le(week)).sum()),
            }
        )
    return pd.DataFrame(rows)


def run(seed: int, destination: Path) -> dict:
    applications = generate(seed)
    counts = funnel_counts(applications, AS_OF)
    backlog = verification_backlog(applications, AS_OF)
    queue = verification_queue(backlog)
    weekly = weekly_report(applications, AS_OF)
    counts.to_csv(destination / "funnel.csv", index=False)
    queue.to_csv(destination / "verification_queue.csv", index=False)
    weekly.to_csv(destination / "weekly_report.csv", index=False)

    overall = counts.loc[counts["channel"].eq("All")].reset_index(drop=True)
    applications_by_stage = overall["applications"].tolist()
    latest, previous = weekly.iloc[-1], weekly.iloc[-2]
    rate_delta = 100 * (latest["approved_14d_rate"] - previous["approved_14d_rate"])
    backlog_delta = int(latest["verification_backlog"] - previous["verification_backlog"])
    eligible = int(backlog["days_waiting"].le(MAX_QUEUE_AGE).sum())
    overdue = len(backlog) - eligible
    entered, exited = int(latest["backlog_entered"]), int(latest["backlog_exited"])
    (destination / "weekly_brief.md").write_text(
        "# Weekly Verification Brief\n\n"
        f"Synthetic operations snapshot for {AS_OF.date()} · seed {seed}\n\n"
        "| Operations measure | Previous week | This week | Change |\n"
        "| --- | ---: | ---: | ---: |\n"
        f"| Verification backlog at snapshot | {previous['verification_backlog']:,} "
        f"| {latest['verification_backlog']:,} | {backlog_delta:+,} |\n"
        f"| Approval within 14 days of submission | {previous['approved_14d_rate']:.1%} "
        f"| {latest['approved_14d_rate']:.1%} | {rate_delta:+.1f} pp |\n"
        f"| 14-day approvals / mature submissions | {previous['approved_within_14d']:,}"
        f" / {previous['mature_cohort_submissions']:,} | {latest['approved_within_14d']:,}"
        f" / {latest['mature_cohort_submissions']:,} | |\n\n"
        f"**Inventory movement.** {entered:,} records crossed the {BACKLOG_AGE_DAYS}-day waiting threshold "
        f"while unresolved and {exited:,} were verified out of the backlog. The difference reconciles "
        "the opening and closing balances.\n\n"
        f"**Review plan.** The oldest-first queue contains {len(queue):,} of {eligible:,} eligible records "
        f"aged {BACKLOG_AGE_DAYS}–{MAX_QUEUE_AGE} days. Reconcile the {overdue:,} older records separately "
        "to confirm status. The queue supports human review.\n\n"
        "**Next check.** Compare the elapsed time from verification start to completion by channel and "
        "sample open cases for missing documents, retries, or routing issues before testing a workflow change. "
        "Repeat the backlog measures on the next reporting date.\n\n"
        "Approval uses a fully observed weekly submission cohort. Backlog uses open verification records "
        "at the snapshot date, across submission cohorts.\n",
        encoding="utf-8",
    )

    fig, ax = figure("Credit card application funnel", f"Synthetic data · seed {seed} · 14 days from submission")
    bars = ax.barh(
        ["Submitted", "Verification started", "Verified", "Approved"],
        applications_by_stage,
        color=[TEAL, TEAL, CORAL, TEAL],
    )
    ax.invert_yaxis()
    ax.set_xlim(0, max(applications_by_stage) * 1.37)
    conversion = overall["pct_of_previous"].tolist()
    labels = [f"{applications_by_stage[0]:,}"]
    labels.extend(
        f"{count:,}  ·  {rate:.1%} of prior"
        for count, rate in zip(applications_by_stage[1:], conversion[1:])
    )
    ax.bar_label(bars, labels=labels, padding=5, color=INK)
    ax.set_xticks([])
    save_figure(fig, destination / "figure.svg")
    return {
        "as_of": str(AS_OF.date()),
        "follow_up_days": HORIZON_DAYS,
        "mature_applications": applications_by_stage[0],
        "stage_counts": dict(zip(STAGES, applications_by_stage)),
        "verification_completion_pct": round(overall.loc[2, "pct_of_previous"] * 100, 2),
        "verification_backlog": len(backlog),
        "eligible_for_review": eligible,
        "queued_for_review": len(queue),
        "weekly_approval_change_pp": round(rate_delta, 2),
        "weekly_backlog_change": backlog_delta,
        "weekly_backlog_entered": entered,
        "weekly_backlog_exited": exited,
    }
