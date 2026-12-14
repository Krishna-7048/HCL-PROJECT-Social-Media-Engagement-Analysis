"""Python ETL, data-quality cleaning, and feature engineering pipeline
adapted for the YouTube India Trending dataset (`data/raw/INvideos.csv`).

Reads raw YouTube trending snapshots, enforces strict data-quality rules
(quarantining Excel `#NAME?` corrupted IDs, `video_error_or_removed` deleted
videos, duplicate trending-day snapshots, invalid timestamps, negative metrics,
and zero-view telemetry anomalies), engineers engagement KPIs and IQR viral
outlier flags, and exports cleaned flat files, star-schema CSVs, and reports.
"""

from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger("social_etl")

YOUTUBE_CATEGORY_MAP = {
    1: ("Film & Animation", "Entertainment"),
    2: ("Autos & Vehicles", "Lifestyle & Creators"),
    10: ("Music", "Entertainment"),
    15: ("Pets & Animals", "Lifestyle & Creators"),
    17: ("Sports", "Sports & Gaming"),
    19: ("Travel & Events", "Lifestyle & Creators"),
    20: ("Gaming", "Sports & Gaming"),
    22: ("People & Blogs", "Lifestyle & Creators"),
    23: ("Comedy", "Entertainment"),
    24: ("Entertainment", "Entertainment"),
    25: ("News & Politics", "News & Education"),
    26: ("Howto & Style", "Lifestyle & Creators"),
    27: ("Education", "News & Education"),
    28: ("Science & Technology", "News & Education"),
    29: ("Nonprofits & Activism", "News & Education"),
    30: ("Movies", "Entertainment"),
    43: ("Shows", "Entertainment"),
}

DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def assign_time_slot(hour: int) -> str:
    """Bucket UTC hour into human-readable daypart."""
    if 0 <= hour < 6:
        return "Late Night (00-05)"
    if 6 <= hour < 12:
        return "Morning (06-11)"
    if 12 <= hour < 18:
        return "Afternoon (12-17)"
    return "Evening Prime (18-23)"


def compute_engagement_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """Compute core YouTube engagement KPIs with explicit zero-view safety."""
    out = df.copy()
    out["total_engagements"] = out["likes"] + out["dislikes"] + out["comments"]
    out["is_zero_view"] = out["views"] == 0

    out["engagement_rate_pct"] = np.where(
        out["views"] > 0,
        (out["total_engagements"] / out["views"]) * 100.0,
        0.0,
    ).round(4)

    out["weighted_engagement_rate_pct"] = np.where(
        out["views"] > 0,
        ((out["likes"] + out["dislikes"] + 2.5 * out["comments"]) / out["views"]) * 100.0,
        0.0,
    ).round(4)

    rating_total = out["likes"] + out["dislikes"]
    out["like_ratio_pct"] = np.where(
        rating_total > 0,
        (out["likes"] / rating_total) * 100.0,
        0.0,
    ).round(4)
    return out


def flag_viral_outliers(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, float]]:
    """Flag viral outlier videos using extreme IQR fences on positive-view rows."""
    out = df.copy()
    pos = out[out["views"] > 0]

    q1_v, q3_v = pos["views"].quantile([0.25, 0.75])
    iqr_v = float(q3_v - q1_v)
    views_fence = float(q3_v + 3.0 * iqr_v)

    q1_er, q3_er = pos["engagement_rate_pct"].quantile([0.25, 0.75])
    iqr_er = float(q3_er - q1_er)
    er_fence = float(q3_er + 2.5 * iqr_er)

    is_view_outlier = out["views"] > views_fence
    is_er_outlier = out["engagement_rate_pct"] > er_fence
    out["is_viral_outlier"] = is_view_outlier | is_er_outlier

    conditions = [
        is_view_outlier & is_er_outlier,
        is_view_outlier,
        is_er_outlier,
    ]
    choices = [
        "Mega-Viral (Views & ER)",
        "High-Reach Viral (Views)",
        "High-Intensity Viral (ER)",
    ]
    out["outlier_reason"] = np.select(conditions, choices, default="Normal")

    thresholds = {
        "views_q1": round(float(q1_v), 2),
        "views_q3": round(float(q3_v), 2),
        "views_iqr": round(iqr_v, 2),
        "views_upper_fence": round(views_fence, 2),
        "er_q1": round(float(q1_er), 4),
        "er_q3": round(float(q3_er), 4),
        "er_iqr": round(iqr_er, 4),
        "er_upper_fence": round(er_fence, 4),
    }
    return out, thresholds


def export_star_schema(df_clean: pd.DataFrame, dq_summary: list[dict[str, Any]], star_dir: Path) -> None:
    """Normalize cleaned analytical dataset into star-schema CSV tables."""
    star_dir.mkdir(parents=True, exist_ok=True)

    # 1. DIM_CHANNEL
    dim_channel = (
        df_clean[["channel_id", "channel_name", "platform"]]
        .drop_duplicates()
        .sort_values("channel_id")
        .reset_index(drop=True)
    )
    dim_channel.insert(0, "channel_key", range(1, len(dim_channel) + 1))

    # 2. DIM_CATEGORY
    dim_category = (
        df_clean[["domain", "subcategory"]]
        .drop_duplicates()
        .sort_values(["domain", "subcategory"])
        .reset_index(drop=True)
    )
    dim_category.insert(0, "category_key", range(1, len(dim_category) + 1))

    # 3. DIM_CONTENT_TYPE
    dim_content_type = (
        df_clean[["content_type"]]
        .drop_duplicates()
        .sort_values("content_type")
        .reset_index(drop=True)
    )
    dim_content_type.insert(0, "content_type_key", range(1, len(dim_content_type) + 1))

    # 4. DIM_DATETIME (hour grain)
    dt_cols = [
        "datetime_key",
        "published_date",
        "year",
        "quarter",
        "month_num",
        "month_name",
        "day_of_week_num",
        "day_of_week_name",
        "hour_of_day",
        "time_slot",
        "is_weekend",
    ]
    dim_datetime = (
        df_clean[dt_cols]
        .drop_duplicates(subset=["datetime_key"])
        .sort_values("datetime_key")
        .reset_index(drop=True)
    )

    # 5. FACT_POST_ENGAGEMENT
    fact = (
        df_clean.merge(dim_channel, on=["channel_id", "channel_name", "platform"], how="left")
        .merge(dim_category, on=["domain", "subcategory"], how="left")
        .merge(dim_content_type, on=["content_type"], how="left")
    )
    fact = fact.sort_values("post_id").reset_index(drop=True)
    fact.insert(0, "post_key", range(1, len(fact) + 1))

    fact_cols = [
        "post_key",
        "post_id",
        "channel_key",
        "category_key",
        "content_type_key",
        "datetime_key",
        "post_title",
        "published_at_utc",
        "trending_date_iso",
        "views",
        "likes",
        "dislikes",
        "comments",
        "total_engagements",
        "engagement_rate_pct",
        "weighted_engagement_rate_pct",
        "like_ratio_pct",
        "comments_disabled",
        "ratings_disabled",
        "is_zero_view",
        "is_viral_outlier",
        "outlier_reason",
        "post_status",
    ]
    fact[fact_cols].to_csv(star_dir / "fact_post_engagement.csv", index=False)
    dim_channel.to_csv(star_dir / "dim_channel.csv", index=False)
    dim_category.to_csv(star_dir / "dim_category.csv", index=False)
    dim_content_type.to_csv(star_dir / "dim_content_type.csv", index=False)
    dim_datetime.to_csv(star_dir / "dim_datetime.csv", index=False)
    pd.DataFrame(dq_summary).to_csv(star_dir / "audit_dq_summary.csv", index=False)


def clean_pipeline(raw_csv: Path, clean_dir: Path, docs_dir: Path | None = None) -> dict[str, Any]:
    """Execute end-to-end cleaning, feature engineering, star-schema export, and reporting."""
    clean_dir.mkdir(parents=True, exist_ok=True)
    raw_df = pd.read_csv(raw_csv)
    raw_count = len(raw_df)
    logger.info("Loaded %d raw rows from %s", raw_count, raw_csv)

    quarantine_parts: list[pd.DataFrame] = []
    dq_summary: list[dict[str, Any]] = [
        {"stage": "01_raw_input", "row_count": raw_count, "notes": f"Total rows ingested from {raw_csv.name}"}
    ]

    df = raw_df.copy()
    # Normalize INvideos.csv columns to canonical internal names
    df = df.rename(
        columns={
            "video_id": "post_id",
            "title": "post_title",
            "channel_title": "channel_name",
            "publish_time": "published_at",
            "comment_count": "comments",
        }
    )

    # Step 1: Quarantine Excel-corrupted ('#NAME?', '#VALUE!', etc.) video IDs
    bad_id_mask = df["post_id"].isna() | df["post_id"].astype(str).str.strip().str.startswith("#")
    bad_id_rows = df[bad_id_mask].copy()
    if not bad_id_rows.empty:
        bad_id_rows["dq_failure_reason"] = "CORRUPTED_EXCEL_VIDEO_ID"
        quarantine_parts.append(bad_id_rows)
    df = df[~bad_id_mask].copy()
    dq_summary.append(
        {"stage": "02_valid_video_ids", "row_count": len(df), "notes": f"Quarantined {len(bad_id_rows)} Excel #NAME?/#VALUE! corrupted IDs"}
    )

    # Step 2: Quarantine deleted / removed / errored videos
    removed_mask = df["video_error_or_removed"].astype(bool) | df["post_title"].astype(str).str.strip().isin(
        ["Deleted video", "[Deleted video]", "Private video", "[Private video]"]
    )
    removed_rows = df[removed_mask].copy()
    if not removed_rows.empty:
        removed_rows["dq_failure_reason"] = "DELETED_OR_REMOVED_VIDEO"
        quarantine_parts.append(removed_rows)
    df = df[~removed_mask].copy()
    df["post_status"] = "ACTIVE"
    dq_summary.append(
        {"stage": "03_active_videos_only", "row_count": len(df), "notes": f"Quarantined {len(removed_rows)} removed/deleted video snapshots"}
    )

    # Step 3: Deduplicate multi-day trending snapshots by post_id (keep highest-views latest snapshot)
    df["_views_sort"] = pd.to_numeric(df["views"], errors="coerce").fillna(-1)
    df = df.sort_values(["post_id", "_views_sort"], ascending=[True, False])
    dup_mask = df.duplicated(subset=["post_id"], keep="first")
    dup_count = int(dup_mask.sum())
    df = df[~dup_mask].drop(columns=["_views_sort"]).copy()
    dq_summary.append(
        {"stage": "04_deduplicated_videos", "row_count": len(df), "notes": f"Collapsed {dup_count:,} repeat trending-day snapshots into unique videos"}
    )

    # Step 4: Normalize timestamps (publish_time & trending_date YY.DD.MM)
    parsed_ts = pd.to_datetime(df["published_at"].astype(str).str.strip(), utc=True, errors="coerce")
    bad_ts_mask = parsed_ts.isna()
    bad_ts_rows = df[bad_ts_mask].copy()
    if not bad_ts_rows.empty:
        bad_ts_rows["dq_failure_reason"] = "INVALID_PUBLISHED_AT_TIMESTAMP"
        quarantine_parts.append(bad_ts_rows)
    df = df[~bad_ts_mask].copy()
    df["published_at_utc"] = parsed_ts[~bad_ts_mask]

    parsed_trend = pd.to_datetime(df["trending_date"].astype(str).str.strip(), format="%y.%d.%m", errors="coerce")
    df["trending_date_iso"] = parsed_trend.dt.strftime("%Y-%m-%d").fillna("UNKNOWN")
    dq_summary.append(
        {"stage": "05_valid_timestamps", "row_count": len(df), "notes": f"Quarantined {len(bad_ts_rows)} unparseable timestamps"}
    )

    # Step 5: Numeric coercion & negative/corrupted metric quarantine
    metric_cols = ["views", "likes", "dislikes", "comments"]
    for col in metric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")
        if col != "views":
            df[col] = df[col].fillna(0)

    neg_or_null_mask = df["views"].isna() | (df[metric_cols] < 0).any(axis=1)
    neg_rows = df[neg_or_null_mask].copy()
    if not neg_rows.empty:
        neg_rows["dq_failure_reason"] = "NEGATIVE_OR_NULL_METRIC"
        quarantine_parts.append(neg_rows)
    df = df[~neg_or_null_mask].copy()

    corrupt_zero_mask = (df["views"] == 0) & ((df["likes"] + df["dislikes"] + df["comments"]) > 0)
    corrupt_zero_rows = df[corrupt_zero_mask].copy()
    if not corrupt_zero_rows.empty:
        corrupt_zero_rows["dq_failure_reason"] = "CORRUPTED_ZERO_VIEW_WITH_ENGAGEMENTS"
        quarantine_parts.append(corrupt_zero_rows)
    df = df[~corrupt_zero_mask].copy()

    for col in metric_cols:
        df[col] = df[col].astype("int64")

    dq_summary.append(
        {
            "stage": "06_valid_metrics",
            "row_count": len(df),
            "notes": f"Quarantined {len(neg_rows)} negative/null and {len(corrupt_zero_rows)} corrupted zero-view rows",
        }
    )

    # Step 6: Map YouTube Category IDs -> Content Type & Domain, engineer temporal features
    df["category_id"] = pd.to_numeric(df["category_id"], errors="coerce").fillna(-1).astype(int)
    df["content_type"] = df["category_id"].map(lambda c: YOUTUBE_CATEGORY_MAP.get(c, ("Other", "Lifestyle & Creators"))[0])
    df["domain"] = df["category_id"].map(lambda c: YOUTUBE_CATEGORY_MAP.get(c, ("Other", "Lifestyle & Creators"))[1])
    df["subcategory"] = df["content_type"]
    df["platform"] = "YouTube (India Trending)"

    df["channel_name"] = df["channel_name"].astype(str).str.strip()
    df["post_title"] = df["post_title"].astype(str).str.strip()
    # Deterministic channel_id slug from channel_name
    ch_codes = df["channel_name"].astype("category").cat.codes + 1
    df["channel_id"] = ch_codes.map(lambda c: f"CH_IN_{c:04d}")

    df["comments_disabled"] = df["comments_disabled"].astype(bool)
    df["ratings_disabled"] = df["ratings_disabled"].astype(bool)

    ts = df["published_at_utc"]
    df["published_date"] = ts.dt.strftime("%Y-%m-%d")
    df["year"] = ts.dt.year.astype(int)
    df["quarter"] = ts.dt.quarter.astype(int)
    df["month_num"] = ts.dt.month.astype(int)
    df["month_name"] = ts.dt.strftime("%Y-%m")
    df["day_of_week_num"] = ts.dt.dayofweek.astype(int)
    df["day_of_week_name"] = df["day_of_week_num"].map(lambda d: DAY_NAMES[d])
    df["hour_of_day"] = ts.dt.hour.astype(int)
    df["time_slot"] = df["hour_of_day"].map(assign_time_slot)
    df["is_weekend"] = df["day_of_week_num"].isin([5, 6])
    df["datetime_key"] = ts.dt.strftime("%Y%m%d%H").astype("int64")
    df["published_at_utc"] = ts.dt.strftime("%Y-%m-%d %H:%M:%S")

    # Step 7: Engagement KPIs & viral outlier detection
    df = compute_engagement_metrics(df)
    df, thresholds = flag_viral_outliers(df)

    dq_summary.append(
        {
            "stage": "07_final_analytical_ready",
            "row_count": len(df),
            "notes": (
                f"Unique valid videos ({int(df['is_zero_view'].sum())} zero-view, "
                f"{int(df['is_viral_outlier'].sum())} viral outliers, "
                f"{int(df['ratings_disabled'].sum())} ratings-disabled)"
            ),
        }
    )

    cleaned_csv = clean_dir / "social_posts_cleaned.csv"
    quarantine_csv = clean_dir / "social_posts_quarantine.csv"
    df.sort_values("post_id").to_csv(cleaned_csv, index=False)

    if quarantine_parts:
        q_df = pd.concat(quarantine_parts, ignore_index=True)
    else:
        q_df = pd.DataFrame(columns=["post_id", "post_title", "views", "likes", "dq_failure_reason"])
    q_export_cols = [c for c in ["post_id", "post_title", "channel_name", "views", "likes", "dislikes", "comments", "video_error_or_removed", "dq_failure_reason"] if c in q_df.columns]
    q_df[q_export_cols].to_csv(quarantine_csv, index=False)

    export_star_schema(df, dq_summary, clean_dir / "star_schema")

    # Aggregated Insights
    active_pos = df[df["views"] > 0]
    by_day_hour = (
        active_pos.groupby(["day_of_week_num", "day_of_week_name", "hour_of_day"], as_index=False)
        .agg(
            post_count=("post_id", "count"),
            avg_er_pct=("engagement_rate_pct", "mean"),
            median_er_pct=("engagement_rate_pct", "median"),
            avg_views=("views", "mean"),
        )
        .sort_values(["avg_er_pct", "post_count"], ascending=[False, False])
    )
    by_day = (
        active_pos.groupby(["day_of_week_num", "day_of_week_name"], as_index=False)
        .agg(post_count=("post_id", "count"), avg_er_pct=("engagement_rate_pct", "mean"), median_er_pct=("engagement_rate_pct", "median"))
        .sort_values("avg_er_pct", ascending=False)
    )
    by_hour = (
        active_pos.groupby(["hour_of_day"], as_index=False)
        .agg(post_count=("post_id", "count"), avg_er_pct=("engagement_rate_pct", "mean"), median_er_pct=("engagement_rate_pct", "median"))
        .sort_values("avg_er_pct", ascending=False)
    )
    by_content = (
        df.groupby("content_type", as_index=False)
        .agg(
            post_count=("post_id", "count"),
            total_views=("views", "sum"),
            total_engagements=("total_engagements", "sum"),
            avg_er_pct=("engagement_rate_pct", "mean"),
            median_er_pct=("engagement_rate_pct", "median"),
            weighted_avg_er_pct=("weighted_engagement_rate_pct", "mean"),
            viral_posts=("is_viral_outlier", "sum"),
        )
        .sort_values("avg_er_pct", ascending=False)
        .reset_index(drop=True)
    )
    by_content["rank_by_avg_er"] = range(1, len(by_content) + 1)

    non_outlier = df[~df["is_viral_outlier"]]
    summary = {
        "source_file": raw_csv.name,
        "raw_rows": raw_count,
        "cleaned_rows": len(df),
        "quarantined_rows": len(q_df),
        "corrupted_hash_name_ids": len(bad_id_rows),
        "deleted_or_removed_quarantined": len(removed_rows),
        "duplicate_snapshots_collapsed": dup_count,
        "invalid_timestamps_quarantined": len(bad_ts_rows),
        "negative_or_null_quarantined": len(neg_rows),
        "corrupted_zero_view_quarantined": len(corrupt_zero_rows),
        "valid_zero_view_posts": int(df["is_zero_view"].sum()),
        "viral_outlier_posts": int(df["is_viral_outlier"].sum()),
        "ratings_disabled_posts": int(df["ratings_disabled"].sum()),
        "comments_disabled_posts": int(df["comments_disabled"].sum()),
        "outlier_thresholds": thresholds,
        "overall_mean_er_pct": round(float(df["engagement_rate_pct"].mean()), 4),
        "overall_median_er_pct": round(float(df["engagement_rate_pct"].median()), 4),
        "non_outlier_mean_er_pct": round(float(non_outlier["engagement_rate_pct"].mean()), 4),
        "portfolio_weighted_er_pct": round(float((df["total_engagements"].sum() / df["views"].sum()) * 100.0), 4),
        "best_day": by_day.iloc[0].to_dict(),
        "best_hour": by_hour.iloc[0].to_dict(),
        "best_day_hour_slot": by_day_hour.iloc[0].to_dict(),
        "top_content_types": by_content.round(4).to_dict(orient="records"),
    }

    with open(clean_dir / "etl_metrics_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, default=str)

    if docs_dir is not None:
        docs_dir.mkdir(parents=True, exist_ok=True)
        write_data_quality_report(summary, q_df, dq_summary, docs_dir / "data_quality_report.md")
        write_insights_summary(summary, df, by_day, by_hour, by_content, docs_dir / "insights_summary.md")

    logger.info(
        "ETL complete (%s): %d unique clean videos, %d quarantined rows, %d repeat snapshots collapsed -> %s",
        raw_csv.name,
        len(df),
        len(q_df),
        dup_count,
        clean_dir,
    )
    return summary


def write_data_quality_report(
    summary: dict[str, Any],
    q_df: pd.DataFrame,
    dq_summary: list[dict[str, Any]],
    out_path: Path,
) -> None:
    """Write reproducible markdown Data Quality Report."""
    reason_counts = q_df["dq_failure_reason"].value_counts().to_dict() if not q_df.empty else {}
    t = summary["outlier_thresholds"]

    lines = [
        f"# Data Quality Report — `{summary['source_file']}`",
        "",
        "Generated automatically by `python/clean_social_posts.py`.",
        "",
        "## 1. Pipeline Stage Reconciliation",
        "",
        "| Stage | Row Count | Notes |",
        "| --- | ---: | --- |",
    ]
    for row in dq_summary:
        lines.append(f"| `{row['stage']}` | {row['row_count']:,} | {row['notes']} |")

    lines.extend(
        [
            "",
            "## 2. Quarantine & Deduplication Breakdown",
            "",
            "| Quality Rule | Count | Handling Policy |",
            "| --- | ---: | --- |",
            f"| `CORRUPTED_EXCEL_VIDEO_ID` | {reason_counts.get('CORRUPTED_EXCEL_VIDEO_ID', 0)} | Excel-corrupted `#NAME?` / `#VALUE!` IDs quarantined |",
            f"| `DELETED_OR_REMOVED_VIDEO` | {reason_counts.get('DELETED_OR_REMOVED_VIDEO', 0)} | `video_error_or_removed = True` quarantined |",
            f"| `DUPLICATE_TRENDING_SNAPSHOTS` | {summary['duplicate_snapshots_collapsed']:,} | Collapsed per `video_id`, keeping highest-views snapshot |",
            f"| `INVALID_PUBLISHED_AT_TIMESTAMP` | {reason_counts.get('INVALID_PUBLISHED_AT_TIMESTAMP', 0)} | Unparseable timestamps quarantined |",
            f"| `NEGATIVE_OR_NULL_METRIC` | {reason_counts.get('NEGATIVE_OR_NULL_METRIC', 0)} | Negative/null metrics quarantined |",
            f"| `CORRUPTED_ZERO_VIEW_WITH_ENGAGEMENTS` | {reason_counts.get('CORRUPTED_ZERO_VIEW_WITH_ENGAGEMENTS', 0)} | Zero views with non-zero engagements quarantined |",
            "",
            "## 3. YouTube Feature Flags Retained",
            "",
            f"- **Ratings Disabled (`likes = 0, dislikes = 0`)**: `{summary['ratings_disabled_posts']}` unique videos",
            f"- **Comments Disabled (`comments = 0`)**: `{summary['comments_disabled_posts']}` unique videos",
            f"- **Zero-View Active Posts**: `{summary['valid_zero_view_posts']}` rows",
            "",
            "## 4. Viral Outlier Detection Thresholds (IQR Method)",
            "",
            "| Metric | Q1 | Q3 | IQR | Upper Fence | Flagged Outliers |",
            "| --- | ---: | ---: | ---: | ---: | ---: |",
            f"| Views (`Q3 + 3.0 * IQR`) | {t['views_q1']:,.0f} | {t['views_q3']:,.0f} | {t['views_iqr']:,.0f} | {t['views_upper_fence']:,.0f} | — |",
            f"| Engagement Rate % (`Q3 + 2.5 * IQR`) | {t['er_q1']:.2f}% | {t['er_q3']:.2f}% | {t['er_iqr']:.2f}% | {t['er_upper_fence']:.2f}% | `{summary['viral_outlier_posts']:,}` total |",
            "",
            "## 5. Quarantined Sample Records (First 12)",
            "",
            "| `post_id` | `post_title` | `views` | `likes` | `dq_failure_reason` |",
            "| --- | --- | ---: | ---: | --- |",
        ]
    )
    for _, r in q_df.head(12).iterrows():
        title = str(r.get("post_title", ""))[:45].replace("|", "/")
        lines.append(
            f"| `{r['post_id']}` | {title} | {int(r['views']):,} | {int(r['likes']):,} | `{r['dq_failure_reason']}` |"
        )

    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_insights_summary(
    summary: dict[str, Any],
    df: pd.DataFrame,
    by_day: pd.DataFrame,
    by_hour: pd.DataFrame,
    by_content: pd.DataFrame,
    out_path: Path,
) -> None:
    """Write executive Insights Summary backed by exact cleaned calculations."""
    best_day = summary["best_day"]
    best_hr = summary["best_hour"]
    best_slot = summary["best_day_hour_slot"]
    by_domain = (
        df.groupby("domain", as_index=False)
        .agg(
            posts=("post_id", "count"),
            total_views=("views", "sum"),
            avg_er_pct=("engagement_rate_pct", "mean"),
            median_er_pct=("engagement_rate_pct", "median"),
        )
        .sort_values("avg_er_pct", ascending=False)
    )

    lines = [
        f"# Executive Insights Summary — YouTube India Trending (`{summary['source_file']}`)",
        "",
        "## 1. Headline KPIs (Cleaned Unique Videos)",
        "",
        f"- **Unique Active Videos Analyzed**: `{summary['cleaned_rows']:,}` (from `{summary['raw_rows']:,}` raw trending snapshots; `{summary['duplicate_snapshots_collapsed']:,}` repeat trending rows collapsed, `{summary['quarantined_rows']}` defective rows quarantined)",
        f"- **Overall Mean Engagement Rate**: `{summary['overall_mean_er_pct']:.2f}%` (Median: `{summary['overall_median_er_pct']:.2f}%`)",
        f"- **Outlier-Excluded Mean Engagement Rate**: `{summary['non_outlier_mean_er_pct']:.2f}%` (isolating `{summary['viral_outlier_posts']:,}` viral outliers)",
        f"- **Portfolio Volume-Weighted Engagement Rate** (`SUM(Engagements) / SUM(Views)`): `{summary['portfolio_weighted_er_pct']:.2f}%`",
        "",
        "## 2. Best Posting Day & Hour",
        "",
        f"- **Best Single Posting Day**: **{best_day['day_of_week_name']}** (`{best_day['avg_er_pct']:.2f}%` mean ER, `{best_day['median_er_pct']:.2f}%` median ER across `{int(best_day['post_count']):,}` videos)",
        f"- **Best Single Posting Hour (UTC)**: **{int(best_hr['hour_of_day']):02d}:00 UTC** (`{best_hr['avg_er_pct']:.2f}%` mean ER, `{best_hr['median_er_pct']:.2f}%` median ER across `{int(best_hr['post_count']):,}` videos)",
        f"- **Best Day × Hour Combination**: **{best_slot['day_of_week_name']} at {int(best_slot['hour_of_day']):02d}:00 UTC** (`{best_slot['avg_er_pct']:.2f}%` mean ER across `{int(best_slot['post_count']):,}` videos)",
        "",
        "### Day-of-Week Performance",
        "",
        "| Day | Videos | Mean ER (%) | Median ER (%) |",
        "| --- | ---: | ---: | ---: |",
    ]
    for _, r in by_day.iterrows():
        lines.append(
            f"| {r['day_of_week_name']} | {int(r['post_count']):,} | {r['avg_er_pct']:.2f}% | {r['median_er_pct']:.2f}% |"
        )

    lines.extend(
        [
            "",
            "## 3. Top Content Categories Ranked (by Mean Engagement Rate)",
            "",
            "| Rank | Category | Videos | Total Views | Mean ER (%) | Median ER (%) | Weighted ER (%) | Viral Outliers |",
            "| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
    )
    for _, r in by_content.iterrows():
        lines.append(
            f"| {int(r['rank_by_avg_er'])} | {r['content_type']} | {int(r['post_count']):,} | {int(r['total_views']):,} | "
            f"{r['avg_er_pct']:.2f}% | {r['median_er_pct']:.2f}% | {r['weighted_avg_er_pct']:.2f}% | {int(r['viral_posts']):,} |"
        )

    lines.extend(
        [
            "",
            "## 4. Domain Comparison",
            "",
            "| Domain | Videos | Total Views | Mean ER (%) | Median ER (%) |",
            "| --- | ---: | ---: | ---: | ---: |",
        ]
    )
    for _, r in by_domain.iterrows():
        lines.append(
            f"| {r['domain']} | {int(r['posts']):,} | {int(r['total_views']):,} | {r['avg_er_pct']:.2f}% | {r['median_er_pct']:.2f}% |"
        )

    lines.extend(
        [
            "",
            "## 5. Key Takeaways",
            "",
            f"1. **Highest-Engagement Category**: `{by_content.iloc[0]['content_type']}` leads at `{by_content.iloc[0]['avg_er_pct']:.2f}%` mean ER (followed by `{by_content.iloc[1]['content_type']}` at `{by_content.iloc[1]['avg_er_pct']:.2f}%`).",
            f"2. **Peak Publishing Window**: `{best_day['day_of_week_name']}` and `{int(best_hr['hour_of_day']):02d}:00 UTC` deliver the strongest average interaction efficiency.",
            "3. **Outlier & Disabled-Feature Transparency**: Isolating viral outliers and flagging `ratings_disabled` / `comments_disabled` videos prevents baseline averages from being skewed.",
        ]
    )

    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Clean YouTube INvideos.csv dataset and export star schema.")
    parser.add_argument("--input", default="data/raw/INvideos.csv", help="Path to raw CSV")
    parser.add_argument("--output-dir", default="data/cleaned", help="Directory for cleaned CSVs & star schema")
    parser.add_argument("--docs-dir", default="docs", help="Directory for generated DQ & insights markdown reports")
    args = parser.parse_args()

    clean_pipeline(Path(args.input), Path(args.output_dir), Path(args.docs_dir))


if __name__ == "__main__":
    main()
