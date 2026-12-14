"""Automated unit & integration tests for the Social Media Engagement pipeline."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "python"))

from clean_social_posts import clean_pipeline, compute_engagement_metrics  # noqa: E402
from verify_10_posts import run_live_verification  # noqa: E402


class TestSocialMediaEngagementPipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.raw_csv = ROOT / "data" / "raw" / "social_posts_raw.csv"
        cls.clean_dir = ROOT / "data" / "cleaned"
        cls.summary = clean_pipeline(cls.raw_csv, cls.clean_dir, ROOT / "docs")
        cls.df_clean = pd.read_csv(cls.clean_dir / "social_posts_cleaned.csv")
        cls.df_quarantine = pd.read_csv(cls.clean_dir / "social_posts_quarantine.csv")

    def test_zero_views_handled_without_error(self) -> None:
        sample = pd.DataFrame(
            [
                {"views": 0, "likes": 0, "comments": 0, "shares": 0},
                {"views": 1000, "likes": 50, "comments": 10, "shares": 5},
            ]
        )
        res = compute_engagement_metrics(sample)
        self.assertEqual(float(res.loc[0, "engagement_rate_pct"]), 0.0)
        self.assertTrue(bool(res.loc[0, "is_zero_view"]))
        self.assertAlmostEqual(float(res.loc[1, "engagement_rate_pct"]), 6.5, places=4)

        zero_rows = self.df_clean[self.df_clean["post_id"].isin(["POST_ZERO_001", "POST_ZERO_002"])]
        self.assertEqual(len(zero_rows), 2)
        self.assertTrue((zero_rows["engagement_rate_pct"] == 0.0).all())

    def test_corrupted_zero_view_and_deleted_posts_quarantined(self) -> None:
        deleted_in_clean = self.df_clean["post_id"].isin(["POST_DEL_001", "POST_DEL_002", "POST_DEL_003", "POST_ZERO_003"]).sum()
        self.assertEqual(int(deleted_in_clean), 0)

        q_reasons = dict(zip(self.df_quarantine["post_id"], self.df_quarantine["dq_failure_reason"]))
        self.assertEqual(q_reasons.get("POST_DEL_001"), "DELETED_OR_UNAVAILABLE_POST")
        self.assertEqual(q_reasons.get("POST_DEL_002"), "DELETED_OR_UNAVAILABLE_POST")
        self.assertEqual(q_reasons.get("POST_DEL_003"), "DELETED_OR_UNAVAILABLE_POST")
        self.assertEqual(q_reasons.get("POST_ZERO_003"), "CORRUPTED_ZERO_VIEW_WITH_ENGAGEMENTS")

    def test_viral_outliers_flagged_and_preserved(self) -> None:
        viral_rows = self.df_clean[self.df_clean["post_id"].isin(["POST_VIRAL_001", "POST_VIRAL_002", "POST_VIRAL_003"])]
        self.assertEqual(len(viral_rows), 3)
        self.assertTrue(viral_rows["is_viral_outlier"].all())
        self.assertLess(self.summary["non_outlier_mean_er_pct"], self.summary["overall_mean_er_pct"])

    def test_best_posting_time_and_content_ranking(self) -> None:
        self.assertEqual(self.summary["best_day"]["day_of_week_name"], "Sunday")
        self.assertEqual(int(self.summary["best_hour"]["hour_of_day"]), 19)
        self.assertEqual(self.summary["top_content_types"][0]["content_type"], "Short Highlight")

    def test_live_10_post_sql_parity(self) -> None:
        result = run_live_verification(ROOT)
        self.assertEqual(len(result["ten_posts"]), 10)
        self.assertTrue(all(r["status"] == "PASS" for r in result["ten_posts"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
