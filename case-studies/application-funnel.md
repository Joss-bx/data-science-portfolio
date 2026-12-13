# Credit Card Application Funnel

**Decision** · Where should an operations lead investigate delays, and which applications should analysts review this week?

![Four application stages on a synthetic cohort with 14 days of follow-up](../assets/application-funnel.svg)

## How the analysis works

- Generate synthetic application timelines with submission, verification, and approval events. Require a full 14 days of follow-up before comparing funnel conversion.
- Count stage entries within the same 14-day window. Report overall and channel-level counts with conversion measured against the previous stage.
- Build the queue as of the reporting date. A verified application belongs in the backlog only if its verification occurred after the snapshot. The example queue uses an assumed review window of 2–21 days and a capacity of 100. Older cases stay in the backlog count for separate review.
- Compare equivalent mature cohorts week over week for approval, and track backlog as a snapshot measure. Generate a short weekly brief for review.

## What the demo shows

In the seed-42 run, 2,573 applications qualified for the funnel. Verification completion was **72.4%** among applications that entered that stage. The backlog grew by **71** records week over week, and the 14-day approval rate fell **3.44 percentage points**. Check verification handling times and compare channels before deciding whether to change staffing or outreach.

The model does not estimate outreach impact or judge applicant eligibility. Queue rules and the review cap are illustrative. Dashboard-ready CSVs preserve the cohort and date definitions so they can be reviewed in Tableau.

**Outputs** · `funnel.csv`, `verification_queue.csv`, `weekly_report.csv`, `weekly_brief.md`

```bash
python -m portfolio --case application-funnel
```

[Python implementation](../portfolio/funnel.py) · [All case studies](../README.md)
