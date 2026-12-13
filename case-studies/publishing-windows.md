# Content Engagement and Publishing Windows

**Decision** · Which publishing window should an editorial team test in its next scheduling experiment?

![Heatmap of held-out engagement rates by weekday and publishing time](../assets/publishing-windows.svg)

## How the analysis works

- Generate synthetic impressions and engagement counts for three daily slots over 18 weeks. Use the first 12 weeks to select a candidate, and reserve the last six weeks for evaluation.
- Aggregate engagement divided by impressions in SQL. Apply a minimum impression count and rank discovery windows by the lower Wilson bound to avoid choosing on the raw rate alone.
- Evaluate the chosen window once on the later holdout and export a spreadsheet-friendly pivot. The bundled query runs locally in SQLite and uses standard aggregation that can be adapted to BigQuery.

## What the demo shows

In the seed-42 run, **Tuesday at 12:00** was selected in the discovery period. Its holdout engagement rate was **6.40%** over **7,142 impressions**, versus **4.27%** for other holdout windows. Pilot that slot while rotating comparable content across days and times.

The generator builds in a timing signal. The Wilson interval is a screening heuristic and treats impressions as independent. The holdout is observational and does not estimate a causal scheduling effect. A real trial should control for content mix, audience, and repeated exposure.

**Outputs** · `window_metrics.csv`, `holdout_pivot.csv`, `summary.json`

```bash
python -m portfolio --case publishing-windows
```

[SQL](../portfolio/publishing_slots.sql) · [Python implementation](../portfolio/publishing.py) · [All case studies](../README.md)
