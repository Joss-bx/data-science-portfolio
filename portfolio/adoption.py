"""Compare digital literacy and service adoption in a simulated survey."""

from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import ttest_ind
import statsmodels.formula.api as smf

from .common import INK, TEAL, figure, save_figure

REQUIRED = ["age", "education", "literacy_score", "adopted"]


def generate(seed: int, size: int = 650) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    age = rng.integers(60, 90, size)
    education = rng.choice(["High school or less", "Some college", "College graduate"], size, p=[0.35, 0.38, 0.27])
    education_index = pd.Series(education).map(
        {"High school or less": 0, "Some college": 1, "College graduate": 2}
    ).to_numpy()
    literacy = np.clip(52 - 0.55 * (age - 70) + 6 * education_index + rng.normal(0, 13, size), 0, 100)
    log_odds = -0.45 + 0.45 * ((literacy - 50) / 10) - 0.045 * (age - 70) + 0.18 * education_index
    adoption_probability = 1 / (1 + np.exp(-log_odds))
    records = pd.DataFrame(
        {
            "respondent_id": [f"S{i:04d}" for i in range(size)],
            "age": age,
            "education": education,
            "literacy_score": np.round(literacy, 1),
            "adopted": rng.binomial(1, adoption_probability),
        }
    )
    records.loc[rng.choice(records.index, 12, replace=False), "literacy_score"] = np.nan
    return pd.concat([records, records.sample(8, random_state=seed % (2**32))], ignore_index=True)


def clean(records: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    unique = records.drop_duplicates(subset="respondent_id")
    complete = unique.dropna(subset=REQUIRED).copy()
    complete["literacy_10"] = complete["literacy_score"] / 10
    complete["age_10"] = (complete["age"] - 70) / 10
    audit = {
        "input_rows": len(records),
        "duplicate_rows": len(records) - len(unique),
        "incomplete_unique_rows": len(unique) - len(complete),
        "analysis_rows": len(complete),
    }
    return complete, audit


def run(seed: int, destination: Path) -> dict:
    data, audit = clean(generate(seed))
    adopters = data.loc[data["adopted"].eq(1), "literacy_score"]
    nonadopters = data.loc[data["adopted"].eq(0), "literacy_score"]
    welch = ttest_ind(adopters, nonadopters, equal_var=False)
    model = smf.logit("adopted ~ literacy_10 + age_10 + C(education)", data=data).fit(disp=False)
    intervals = model.conf_int()
    odds = pd.DataFrame(
        {
            "odds_ratio": np.exp(model.params),
            "ci_lower": np.exp(intervals[0]),
            "ci_upper": np.exp(intervals[1]),
        }
    )
    odds.drop(index="Intercept").to_csv(destination / "adjusted_odds_ratios.csv", index_label="term")
    data.to_csv(destination / "analysis_sample.csv", index=False)
    model_items = odds.loc[["literacy_10", "age_10"]]
    fig, ax = figure("Digital adoption and literacy", "Synthetic survey • adjusted odds ratios with 95% confidence intervals")
    ax.axvline(1, color=INK, lw=1, linestyle="--")
    point = model_items["odds_ratio"]
    errors = [point - model_items["ci_lower"], model_items["ci_upper"] - point]
    positions = [1, 0]
    ax.errorbar(point, positions, xerr=errors, fmt="o", color=TEAL, capsize=5)
    ax.set_yticks(positions, ["Literacy +10 points", "Age +10 years"])
    ax.set_xscale("log")
    ax.set_xticks([0.5, 0.75, 1, 1.5, 2, 2.5], ["0.5", "0.75", "1", "1.5", "2", "2.5"])
    ax.set_xlim(min(0.48, model_items["ci_lower"].min() * 0.92), max(2.55, model_items["ci_upper"].max() * 1.08))
    ax.set_ylim(-0.55, 1.55)
    ax.minorticks_off()
    ax.set_xlabel("Odds ratio (log scale)", color=INK)
    ax.grid(axis="x", alpha=0.24)
    save_figure(fig, destination / "figure.svg")
    return {
        **audit,
        "adoption_rate_pct": round(data["adopted"].mean() * 100, 2),
        "welch_mean_difference": round(float(adopters.mean() - nonadopters.mean()), 2),
        "welch_p_value": float(welch.pvalue),
        "literacy_odds_ratio_per_10_points": round(float(point["literacy_10"]), 3),
        "literacy_odds_ratio_ci_95": [
            round(float(model_items.loc["literacy_10", "ci_lower"]), 3),
            round(float(model_items.loc["literacy_10", "ci_upper"]), 3),
        ],
    }
