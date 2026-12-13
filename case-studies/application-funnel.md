# Credit Card Application Funnel

**Recommendation.** Investigate web verification first. In the synthetic cohort, verification had the largest absolute drop between stages. **636 of 2,305** applications that entered verification had yet to complete it by day 14, including **450 web applications**. Start by sampling open web cases and comparing elapsed verification time by channel.

*Portfolio reconstruction using synthetic data · Seed 42*

[Read the sample weekly brief](../examples/verification-weekly-brief.md) · [Inspect the Python](../portfolio/funnel.py)

![Application counts and conversion from the previous stage, with verification highlighted](../assets/application-funnel.svg)

## Evidence and next action

| Signal | What the simulation shows | What I would do |
| --- | --- | --- |
| Verification completion | **69.4% web** (1,020 / 1,470) and **77.7% branch** (649 / 835) within 14 days of submission. | Sample open web records for missing documents, retries, and routing delays. Check whether cases are still open or were closed without a recorded event. |
| Verification backlog | **814 open**, up from **743**. **190 entered** the backlog and **119 exited** through verification. | Review **100 of 264** eligible records aged 2–21 days, oldest first. Reconcile **550** older records separately before deciding how to handle them. |
| 14-day approval | **44.3%** (105 / 237) in the latest mature weekly cohort, down **3.4 percentage points**. | Track approval as a downstream outcome. If a pilot changes the verification workflow, monitor completion by day 14 and analyst handling time. |

## Measurement

- **Funnel.** Include the 2,573 applications with a full 14 days of observation as of April 7, 2025. Each stage count uses the same 14-day clock from submission. Stage conversion divides by the prior stage count.
- **Backlog.** At each Monday snapshot, count applications that entered verification at least two days earlier and were still unresolved. Track records entering or leaving that stock during the week, including any that do both between snapshots.
- **Work queue.** Apply an illustrative 2–21 day review window and a 100-record capacity. Queue ranking uses age and an application-ID tie breaker.

The channel gap is descriptive and the generator intentionally gives channels different completion probabilities. The backlog movement shows the flow imbalance. The simulation has no closure events beyond verification, so an actual operations report should reconcile closed and withdrawn cases before any outreach.

## Reproduce

```bash
python -m portfolio --case application-funnel --seed 42
```

The run writes the cohort funnel, weekly KPI series with backlog movements, ranked review queue, chart, and brief to `outputs/application-funnel/`. The CSVs can be opened in Excel or imported into Tableau.

[All case studies](../README.md)
