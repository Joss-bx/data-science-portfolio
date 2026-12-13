# Behavioral Simulation and Decision Paths

**Decision** · Which barriers can a guided onboarding path address under an explicit set of rules?

![Simulated outcomes with baseline and guided onboarding rules](../assets/behavioral-simulation.svg)

## How the analysis works

- Define awareness, time availability, and friction as explicit decision nodes. Every run records which branch each node took.
- Hold the same 40 scenario inputs fixed and compare each baseline result with its guided counterpart. Guidance affects awareness and the friction threshold under the chosen rules, and leaves time availability fixed.
- Summarize final outcomes, transitions, and paths so a reviewer can inspect why an outcome changed.

## What the demo shows

Guidance changed **19 of 40** scenario outcomes in this model, with completions increasing from **6 to 15**. Some scenarios changed outcomes without completing the process. The rule traces show where scheduling or time constraints could still block completion.

The scenario grid is deterministic and gives equal weight to its designed combinations. The result is sensitive to the rules and scenario mix and is not a population effect estimate.

**Outputs** · `scenario_traces.csv`, `transitions.csv`, `summary.json`

```bash
python -m portfolio --case behavioral-simulation
```

[Python implementation](../portfolio/behavioral.py) · [All case studies](../README.md)
