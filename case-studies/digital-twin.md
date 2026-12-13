# Digital Twin and Routine Change Detection

**Decision** · Can a basic personalized baseline surface sustained changes in simulated daily measurements, and how many alerts require review?

![Trailing deviation scores over an injected change in simulated daily routines](../assets/digital-twin.svg)

## How the analysis works

- Generate three daily measures for 30 synthetic participants and inject labeled week-long shifts after an initial baseline period.
- Establish each participant's baseline with a median and median absolute deviation. Apply per-feature scale floors and score new days with a trailing three-day average.
- Evaluate alerts on days after the baseline. Compare several thresholds and inspect the burden of false alerts as well as recall.

## What the demo shows

At the illustrative **1.35** threshold, the seed-42 run detected **67 of 70** injected shift days and flagged **67** other days. Recall was **95.7%** and precision **50.0%**. That review burden makes threshold selection and an independent validation period more important than the headline recall.

The exercise measures drift in generated signals with designed labels. It does not diagnose a condition, infer a psychological state, or demonstrate clinical usefulness. A trailing average also means alerts can persist past the end of an injected shift.

**Outputs** · `daily_scores.csv`, `threshold_tradeoffs.csv`, `summary.json`

```bash
python -m portfolio --case digital-twin
```

[Python implementation](../portfolio/digital_twin.py) · [All case studies](../README.md)
