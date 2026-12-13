# Data Science Portfolio

**Joss Xiu · Business analysis, applied statistics, and decision support**

Five reproducible case studies based on my internship and research experience. Each starts with a decision someone needs to make, then follows the data, method, result, and limits of the evidence.

> Each case is a new reconstruction using synthetic data or explicitly defined scenarios. The code and results here are demonstrations. They do not reproduce the original employer or academic data or substantiate outcomes from that work.

## Start here

[**Credit card application funnel →**](case-studies/application-funnel.md)

Verification accounted for the largest absolute stage drop in the synthetic cohort. The case compares web and branch conversion, reconciles the weekly backlog, and explains which records an operations team would review first.

[Read the sample weekly brief](examples/verification-weekly-brief.md)

[![Credit card funnel with stage counts and conversion relative to the previous stage](assets/application-funnel.svg)](case-studies/application-funnel.md)

## Case studies

| Business question | Method | What to open |
| --- | --- | --- |
| Where do applicants stall, and which backlog records need review? | Cohort funnels, point-in-time queues, weekly KPI reporting | [Application funnel](case-studies/application-funnel.md) |
| How is digital literacy associated with service adoption among older adults? | Survey cleaning, Welch's t-test, adjusted logistic regression | [Digital adoption](case-studies/digital-adoption.md) |
| Which publishing window is worth testing next? | SQL aggregation, normalized engagement, temporal holdout | [Publishing windows](case-studies/publishing-windows.md) |
| When does a guided path change a simulated service decision? | Rule-based decision nodes, paired scenarios, path traces | [Behavioral simulation](case-studies/behavioral-simulation.md) |
| How well can a personal baseline flag a simulated change in routine? | Robust baseline scoring, time-ordered evaluation, threshold sensitivity | [Digital twin](case-studies/digital-twin.md) |

## Run locally

Python 3.12 was used to verify these examples. The SQL case runs in SQLite, and the outputs can be opened in a spreadsheet or imported into a dashboard without cloud credentials.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m portfolio
python -m unittest discover -s tests -v
```

Run a single case with `python -m portfolio --case application-funnel --seed 42`. Each case writes a figure, CSV outputs, and a JSON summary to its subdirectory under `outputs/`. Use `--out` to change the destination.

[GitHub profile](https://github.com/Joss-bx) · [LinkedIn](https://www.linkedin.com/in/joss-xiu-a06a19455/)
