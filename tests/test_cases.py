"""Regression checks for the decisions shown in the portfolio."""

import unittest

import pandas as pd

from portfolio import adoption, behavioral, digital_twin, funnel, publishing


class PortfolioCases(unittest.TestCase):
    def test_funnel_uses_mature_cohort_and_nested_stages(self):
        data = funnel.generate(42)
        counts = funnel.funnel_counts(data, funnel.AS_OF)
        all_applications = counts.loc[counts["channel"].eq("All"), "applications"].tolist()
        self.assertEqual(all_applications, [2573, 2305, 1669, 1190])
        self.assertEqual(all_applications, sorted(all_applications, reverse=True))

    def test_verification_queue_cannot_see_future_completions(self):
        data = pd.DataFrame(
            {
                "application_id": ["future", "done", "new", "stale"],
                "channel": "Web",
                "verification_started": pd.to_datetime(["2025-01-05", "2025-01-05", "2025-01-10", "2024-11-20"]),
                "verified_at": pd.to_datetime(["2025-01-12", "2025-01-09", None, None]),
            }
        )
        backlog = funnel.verification_backlog(data, pd.Timestamp("2025-01-10"))
        self.assertEqual(set(backlog["application_id"]), {"future", "stale"})
        self.assertEqual(funnel.verification_queue(backlog)["application_id"].tolist(), ["future"])

    def test_weekly_backlog_flows_account_for_same_week_entries_and_exits(self):
        events = pd.DataFrame(
            {
                "application_id": ["existing", "same-week", "new", "no-backlog"],
                "channel": "Web",
                "submitted_at": pd.to_datetime(["2025-01-17", "2025-01-27", "2025-01-30", "2025-01-28"]),
                "verification_started": pd.to_datetime(["2025-01-18", "2025-01-28", "2025-01-31", "2025-01-29"]),
                "verified_at": pd.to_datetime(["2025-01-29", "2025-02-02", None, "2025-01-31"]),
                "approved_at": pd.to_datetime([None, None, None, None]),
            }
        )
        weekly = funnel.weekly_report(events, pd.Timestamp("2025-02-03"))
        first, second = weekly.iloc[0], weekly.iloc[1]
        self.assertEqual(first["verification_backlog"], 1)
        self.assertEqual(second["backlog_entered"], 2)
        self.assertEqual(second["backlog_exited"], 2)
        self.assertEqual(
            second["verification_backlog"],
            first["verification_backlog"] + second["backlog_entered"] - second["backlog_exited"],
        )

    def test_survey_cleaning_reconciles_rows(self):
        data, audit = adoption.clean(adoption.generate(42))
        self.assertEqual(len(data), 638)
        self.assertTrue(data["respondent_id"].is_unique)
        self.assertEqual(
            audit["input_rows"],
            audit["duplicate_rows"] + audit["incomplete_unique_rows"] + audit["analysis_rows"],
        )

    def test_sql_aggregates_engagement_on_the_same_impressions(self):
        events = publishing.generate(42)
        summary = publishing.aggregate(events)
        self.assertEqual(int(summary["impressions"].sum()), int(events["impressions"].sum()))
        self.assertEqual(int(summary["engagements"].sum()), int(events["engagements"].sum()))
        self.assertLess(events.loc[events["split"].eq("discovery"), "week"].max(), publishing.SPLIT_WEEK)
        self.assertEqual(events.loc[events["split"].eq("holdout"), "week"].min(), publishing.SPLIT_WEEK)

    def test_paired_scenarios_preserve_inputs_and_explain_transitions(self):
        result = behavioral.compare_scenarios()
        self.assertEqual(len(result), 40)
        self.assertEqual(int(result["changed"].sum()), 19)
        self.assertTrue(result.apply(lambda row: row["guided_trace"].endswith(row["guided"]), axis=1).all())

    def test_future_measurements_cannot_change_earlier_drift_scores(self):
        events = digital_twin.generate(42)
        original = digital_twin.score(events)
        changed = events.copy()
        changed.loc[changed["day"].gt(25), digital_twin.FEATURES] *= 1.6
        revised = digital_twin.score(changed)
        early = original["day"].le(25)
        pd.testing.assert_series_equal(original.loc[early, "trailing_score"], revised.loc[early, "trailing_score"])
        self.assertFalse(original.loc[original["day"].le(digital_twin.BASELINE_DAYS), "alert"].any())


if __name__ == "__main__":
    unittest.main()
