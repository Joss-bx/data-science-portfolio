# Digital Divide and Service Adoption

**Decision** · Is digital literacy a plausible barrier to investigate when designing onboarding for older adults?

![Adjusted odds ratios for literacy and age with 95 percent confidence intervals](../assets/digital-adoption.svg)

## How the analysis works

- Generate a survey with 650 synthetic participants. Add duplicate rows and missing literacy values to make the cleaning rules auditable.
- Remove eight repeated IDs and 12 incomplete unique rows in the default run. Report exclusions and compare the literacy means of adopters and non-adopters using Welch's t-test.
- Fit a logistic model adjusted for age and education, with literacy measured in 10-point increments. Report adjusted odds ratios and 95% confidence intervals.

## What the demo shows

The seed-42 run retained **638** observations. The adjusted odds of adoption were **1.54×** as high per 10-point increase in literacy (95% CI **1.34–1.76**). In a real setting, this result would justify investigating guided onboarding in a pilot with a measured completion outcome. It would not establish that literacy caused adoption or that the pilot would improve it.

The effect is deliberately present in the synthetic data generator. The complete-case analysis is appropriate for exercising this pipeline. A real survey would also need a missingness assessment and review of sampling and measurement bias.

**Outputs** · `analysis_sample.csv`, `adjusted_odds_ratios.csv`, `summary.json`

```bash
python -m portfolio --case digital-adoption
```

[Python implementation](../portfolio/adoption.py) · [All case studies](../README.md)
