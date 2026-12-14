"""Automated unit & integration tests for the INvideos.csv Engagement pipeline."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "python"))

from clean_social_posts import clean_pipeline, compute_engagement_metrics  # noqa: E402
from verify_10_posts import run_live_verification  # noqa: E402


class TestINvideosEngagementPipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.raw_csv = ROOT / "data" / "raw" / "INvideos.csv"
        cls.clean_dir = ROOT / "data" / "cleaned"
        cls.summary = clean_pipeline(cls.raw_csv, cls.clean_dir, ROOT / "docs")
        cls.df_clean = pd.read_csv(cls.clean_dir / "social_posts_cleaned.csv")
        cls.df_quarantine = pd.read_csv(cls.clean_dir / "social_posts_quarantine.csv")

    def test_zero_views_handled_without_error(self) -> None:
        sample = pd.DataFrame(
            [
                {"views": 0, "likes": 0, "dislikes": 0, "comments": 0},
                {"views": 1000, "likes": 45, "dislikes": 5, "comments": 10},
            ]
        )
        res = compute_engagement_metrics(sample)
        self.assertEqual(float(res.loc[0, "engagement_rate_pct"]), 0.0)
        self.assertTrue(bool(res.loc[0, "is_zero_view"]))
        self.assertAlmostEqual(float(res.loc[1, "engagement_rate_pct"]), 6.0, places=4)

    def test_removed_and_excel_corrupted_quarantined(self) -> None:
        self.assertEqual(int(self.df_clean["post_id"].astype(str).str.startswith("#").sum()), 0)
        self.assertEqual(int((self.df_clean["post_id"] == "q8v9MvManKE").sum()), 0)
        self.assertGreaterEqual(int((self.df_quarantine["dq_failure_reason"] == "CORRUPTED_EXCEL_VIDEO_ID").sum()), 511)
        self.assertEqual(int((self.df_quarantine["dq_failure_reason"] == "DELETED_OR_REMOVED_VIDEO").sum()), 11)

    def test_viral_outliers_flagged_and_preserved(self) -> None:
        self.assertGreater(self.summary["viral_outlier_posts"], 1000)
        self.assertLess(self.summary["non_outlier_mean_er_pct"], self.summary["overall_mean_er_pct"])

    def test_best_posting_time_and_category_ranking(self) -> None:
        self.assertEqual(self.summary["best_day"]["day_of_week_name"], "Friday")
        self.assertEqual(int(self.summary["best_hour"]["hour_of_day"]), 3)
        self.assertEqual(self.summary["top_content_types"][0]["content_type"], "Science & Technology")

    def test_live_10_post_sql_parity(self) -> None:
        result = run_live_verification(ROOT)
        self.assertEqual(len(result["ten_posts"]), 10)
        self.assertTrue(all(r["status"] == "PASS" for r in result["ten_posts"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
