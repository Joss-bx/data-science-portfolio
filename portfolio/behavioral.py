"""Inspect a rule-based behavioral simulation across paired scenarios."""

from collections.abc import Callable
from dataclasses import dataclass, replace
from itertools import product
from pathlib import Path

import pandas as pd

from .common import INK, PALE, TEAL, figure, save_figure


@dataclass(frozen=True)
class Scenario:
    awareness: int
    friction: int
    time_available: bool
    guided: bool = False


@dataclass(frozen=True)
class DecisionNode:
    condition: Callable[[Scenario], bool]
    yes: str
    no: str


NODES = {
    "aware": DecisionNode(lambda s: s.awareness >= 2 or s.guided, "time", "unaware"),
    "time": DecisionNode(lambda s: s.time_available, "friction", "deferred"),
    "friction": DecisionNode(lambda s: s.friction <= (2 if s.guided else 1), "completed", "abandoned"),
}
TERMINALS = {"unaware", "deferred", "completed", "abandoned"}


def evaluate(scenario: Scenario) -> tuple[str, str]:
    current = "aware"
    trace = []
    while current not in TERMINALS:
        node = NODES[current]
        passed = node.condition(scenario)
        trace.append(f"{current}:{'yes' if passed else 'no'}")
        current = node.yes if passed else node.no
    return current, " > ".join([*trace, current])


def compare_scenarios() -> pd.DataFrame:
    rows = []
    for awareness, friction, available in product(range(5), range(4), [False, True]):
        scenario = Scenario(awareness, friction, available)
        baseline, baseline_trace = evaluate(scenario)
        guided, guided_trace = evaluate(replace(scenario, guided=True))
        rows.append(
            {
                "awareness": awareness,
                "friction": friction,
                "time_available": available,
                "baseline": baseline,
                "guided": guided,
                "changed": baseline != guided,
                "baseline_trace": baseline_trace,
                "guided_trace": guided_trace,
            }
        )
    return pd.DataFrame(rows)


def run(_seed: int, destination: Path) -> dict:
    results = compare_scenarios()
    results.to_csv(destination / "scenario_traces.csv", index=False)
    order = ["completed", "abandoned", "deferred", "unaware"]
    baseline = results["baseline"].value_counts().reindex(order, fill_value=0)
    guided = results["guided"].value_counts().reindex(order, fill_value=0)
    transitions = pd.crosstab(results["baseline"], results["guided"]).reindex(
        index=order, columns=order, fill_value=0
    )
    transitions.to_csv(destination / "transitions.csv")

    fig, ax = figure("What changes with guided onboarding?", "A fixed grid of 40 paired scenarios")
    y = list(range(len(order)))
    a = ax.barh([i - 0.17 for i in y], baseline, height=0.29, color=PALE, label="Baseline")
    b = ax.barh([i + 0.17 for i in y], guided, height=0.29, color=TEAL, label="Guided")
    ax.bar_label(a, padding=4, color=INK)
    ax.bar_label(b, padding=4, color=INK)
    ax.set_yticks(y, [item.capitalize() for item in order])
    ax.set_xlim(0, max(baseline.max(), guided.max()) + 4)
    ax.set_xticks([])
    ax.invert_yaxis()
    ax.legend(loc="lower right", frameon=False)
    save_figure(fig, destination / "figure.svg")
    return {
        "scenarios": len(results),
        "changed_outcomes": int(results["changed"].sum()),
        "changed_outcomes_pct": round(results["changed"].mean() * 100, 2),
        "completed_baseline": int(baseline["completed"]),
        "completed_guided": int(guided["completed"]),
    }
