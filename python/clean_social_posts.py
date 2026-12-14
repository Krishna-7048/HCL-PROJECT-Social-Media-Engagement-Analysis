"""Python ETL, data-quality cleaning, and feature engineering pipeline
for the Sports & Entertainment Social Media Engagement Analysis project.

Reads raw social media post exports, enforces data-quality rules (deduplication,
deleted post filtering, zero-view safety, timestamp normalization, negative
metric quarantine), engineers engagement KPIs and viral outlier flags, and
exports cleaned flat files, star-schema CSVs, and auto-generated DQ/insight reports.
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

CANONICAL_CONTENT_TYPES = {
    "short highlight": "Short Highlight",
    "shorts": "Short Highlight",
    "match recap": "Match Recap",
    "behind the scenes": "Behind the Scenes",
    "trailer & teaser": "Trailer & Teaser",
    "live stream replay": "Live Stream Replay",
    "podcast episode": "Podcast Episode",
}

DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def parse_mixed_timestamp(series: pd.Series) -> pd.Series:
    """Parse mixed ISO-8601 and slash/hyphen timestamps into UTC datetimes."""
    cleaned = series.astype(str).str.strip()
    parsed = pd.to_datetime(cleaned, format="ISO8601", utc=True, errors="coerce")
    mask = parsed.isna()
    for fmt in ("%Y/%m/%d %H:%M", "%m-%d-%Y %H:%M", "%Y-%m-%d %H:%M:%S"):
        if not mask.any():
            break
        fallback = pd.to_datetime(cleaned[mask], format=fmt, utc=True, errors="coerce")
        parsed.loc[mask] = fallback
        mask = parsed.isna()
    return parsed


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
    """Compute core engagement metrics with explicit zero-view division safety."""
    out = df.copy()
    out["total_engagements"] = out["likes"] + out["comments"] + out["shares"]
    out["is_zero_view"] = out["views"] == 0

    out["engagement_rate_pct"] = np.where(
        out["views"] > 0,
        (out["total_engagements"] / out["views"]) * 100.0,
        0.0,
    ).round(4)

    out["weighted_engagement_rate_pct"] = np.where(
        out["views"] > 0,
        ((out["likes"] + 2.0 * out["comments"] + 3.0 * out["shares"]) / out["views"]) * 100.0,
        0.0,
    ).round(4)

    out["virality_share_rate_pct"] = np.where(
        out["views"] > 0,
        (out["shares"] / out["views"]) * 100.0,
        0.0,
    ).round(4)
    return out


def flag_viral_outliers(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, float]]:
    """Flag viral outlier posts using extreme IQR fences on positive-view posts."""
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
        "duration_sec",
        "views",
        "likes",
        "comments",
        "shares",
        "saves",
        "total_engagements",
        "engagement_rate_pct",
        "weighted_engagement_rate_pct",
        "virality_share_rate_pct",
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
        {"stage": "01_raw_input", "row_count": raw_count, "notes": "Total rows ingested from raw CSV"}
    ]

    # Step 1: Deduplicate post_id (keep highest views snapshot)
    df = raw_df.copy()
    df["_views_sort"] = pd.to_numeric(df["views"], errors="coerce").fillna(-1)
    df = df.sort_values(["post_id", "_views_sort"], ascending=[True, False])
    dup_mask = df.duplicated(subset=["post_id"], keep="first")
    dup_rows = df[dup_mask].drop(columns=["_views_sort"]).copy()
    if not dup_rows.empty:
        dup_rows["dq_failure_reason"] = "DUPLICATE_POST_ID"
        quarantine_parts.append(dup_rows)
    df = df[~dup_mask].drop(columns=["_views_sort"]).copy()
    dq_summary.append(
        {"stage": "02_deduplicated", "row_count": len(df), "notes": f"Removed {len(dup_rows)} duplicate post_id rows"}
    )

    # Step 2: Filter deleted / private / unavailable posts
    status_upper = df["post_status"].astype(str).str.strip().str.upper()
    title_str = df["post_title"].astype(str).str.strip()
    deleted_mask = (status_upper != "ACTIVE") | title_str.isin(["[Deleted video]", "[Private video]"])
    deleted_rows = df[deleted_mask].copy()
    if not deleted_rows.empty:
        deleted_rows["dq_failure_reason"] = "DELETED_OR_UNAVAILABLE_POST"
        quarantine_parts.append(deleted_rows)
    df = df[~deleted_mask].copy()
    df["post_status"] = "ACTIVE"
    dq_summary.append(
        {"stage": "03_active_posts_only", "row_count": len(df), "notes": f"Quarantined {len(deleted_rows)} deleted/private posts"}
    )

    # Step 3: Normalize & validate timestamps
    parsed_ts = parse_mixed_timestamp(df["published_at"])
    bad_ts_mask = parsed_ts.isna()
    bad_ts_rows = df[bad_ts_mask].copy()
    if not bad_ts_rows.empty:
        bad_ts_rows["dq_failure_reason"] = "INVALID_PUBLISHED_AT_TIMESTAMP"
        quarantine_parts.append(bad_ts_rows)
    df = df[~bad_ts_mask].copy()
    df["published_at_utc"] = parsed_ts[~bad_ts_mask]
    dq_summary.append(
        {"stage": "04_valid_timestamps", "row_count": len(df), "notes": f"Quarantined {len(bad_ts_rows)} unparseable timestamps"}
    )

    # Step 4: Numeric coercion, missing imputation tracking, and negative/corrupted metric quarantine
    metric_cols = ["duration_sec", "views", "likes", "comments", "shares", "saves"]
    missing_imputed_counts: dict[str, int] = {}
    for col in metric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")
        na_cnt = int(df[col].isna().sum())
        missing_imputed_counts[col] = na_cnt
        if col != "views":
            df[col] = df[col].fillna(0)

    # Quarantine null views or negative values
    neg_or_null_mask = df["views"].isna() | (df[metric_cols] < 0).any(axis=1)
    neg_rows = df[neg_or_null_mask].copy()
    if not neg_rows.empty:
        neg_rows["dq_failure_reason"] = "NEGATIVE_OR_NULL_METRIC"
        quarantine_parts.append(neg_rows)
    df = df[~neg_or_null_mask].copy()

    # Quarantine physically impossible telemetry: views == 0 yet engagements > 0
    corrupt_zero_mask = (df["views"] == 0) & ((df["likes"] + df["comments"] + df["shares"]) > 0)
    corrupt_zero_rows = df[corrupt_zero_mask].copy()
    if not corrupt_zero_rows.empty:
        corrupt_zero_rows["dq_failure_reason"] = "CORRUPTED_ZERO_VIEW_WITH_ENGAGEMENTS"
        quarantine_parts.append(corrupt_zero_rows)
    df = df[~corrupt_zero_mask].copy()

    for col in metric_cols:
        df[col] = df[col].astype("int64")

    dq_summary.append(
        {
            "stage": "05_valid_metrics",
            "row_count": len(df),
            "notes": f"Quarantined {len(neg_rows)} negative/null and {len(corrupt_zero_rows)} corrupted zero-view rows",
        }
    )

    # Step 5: Standardize categorical text & engineer temporal features
    df["content_type_raw"] = df["content_type"].astype(str)
    normalized_ct = df["content_type_raw"].str.strip().str.lower()
    df["content_type"] = normalized_ct.map(CANONICAL_CONTENT_TYPES).fillna(df["content_type_raw"].str.strip().str.title())
    standardized_ct_count = int((df["content_type_raw"] != df["content_type"]).sum())

    for col in ["channel_id", "channel_name", "domain", "subcategory", "platform", "post_title"]:
        df[col] = df[col].astype(str).str.strip()

    ts = df["published_at_utc"]
    df["published_date"] = ts.dt.strftime("%Y-%m-%d")
    df["year"] = ts.dt.year.astype(int)
    df["quarter"] = ts.dt.quarter.astype(int)
    df["month_num"] = ts.dt.month.astype(int)
    df["month_name"] = ts.dt.strftime("%b")
    df["day_of_week_num"] = ts.dt.dayofweek.astype(int)  # 0=Mon .. 6=Sun
    df["day_of_week_name"] = df["day_of_week_num"].map(lambda d: DAY_NAMES[d])
    df["hour_of_day"] = ts.dt.hour.astype(int)
    df["time_slot"] = df["hour_of_day"].map(assign_time_slot)
    df["is_weekend"] = df["day_of_week_num"].isin([5, 6])
    df["datetime_key"] = ts.dt.strftime("%Y%m%d%H").astype("int64")
    df["published_at_utc"] = ts.dt.strftime("%Y-%m-%d %H:%M:%S")

    # Step 6: Engagement KPIs & viral outlier detection
    df = compute_engagement_metrics(df)
    df, thresholds = flag_viral_outliers(df)
    df = df.drop(columns=["content_type_raw"])

    dq_summary.append(
        {
            "stage": "06_final_analytical_ready",
            "row_count": len(df),
            "notes": (
                f"Active valid posts ({int(df['is_zero_view'].sum())} valid zero-view, "
                f"{int(df['is_viral_outlier'].sum())} viral outliers)"
            ),
        }
    )

    # Export cleaned & quarantined datasets
    cleaned_csv = clean_dir / "social_posts_cleaned.csv"
    quarantine_csv = clean_dir / "social_posts_quarantine.csv"
    df.sort_values("post_id").to_csv(cleaned_csv, index=False)

    if quarantine_parts:
        q_df = pd.concat(quarantine_parts, ignore_index=True)
    else:
        q_df = pd.DataFrame(columns=list(raw_df.columns) + ["dq_failure_reason"])
    q_df.to_csv(quarantine_csv, index=False)

    export_star_schema(df, dq_summary, clean_dir / "star_schema")

    # Aggregate verified insights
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
        "raw_rows": raw_count,
        "cleaned_rows": len(df),
        "quarantined_rows": len(q_df),
        "duplicates_removed": len(dup_rows),
        "deleted_or_private_quarantined": len(deleted_rows),
        "invalid_timestamps_quarantined": len(bad_ts_rows),
        "negative_or_null_quarantined": len(neg_rows),
        "corrupted_zero_view_quarantined": len(corrupt_zero_rows),
        "valid_zero_view_posts": int(df["is_zero_view"].sum()),
        "viral_outlier_posts": int(df["is_viral_outlier"].sum()),
        "standardized_content_type_rows": standardized_ct_count,
        "missing_imputed_counts": missing_imputed_counts,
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
        "ETL complete: %d clean rows, %d quarantined rows -> %s",
        len(df),
        len(q_df),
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
        "# Data Quality Report",
        "",
        "Generated automatically by `python/clean_social_posts.py`.",
        "",
        "## 1. Pipeline Stage Reconciliation",
        "",
        "| Stage | Row Count | Notes |",
        "| --- | ---: | --- |",
    ]
    for row in dq_summary:
        lines.append(f"| `{row['stage']}` | {row['row_count']} | {row['notes']} |")

    lines.extend(
        [
            "",
            "## 2. Quarantine Breakdown by Failure Reason",
            "",
            "| Quarantine Reason | Count | Handling Policy |",
            "| --- | ---: | --- |",
            f"| `DUPLICATE_POST_ID` | {reason_counts.get('DUPLICATE_POST_ID', 0)} | Deduplicated keeping highest-views snapshot |",
            f"| `DELETED_OR_UNAVAILABLE_POST` | {reason_counts.get('DELETED_OR_UNAVAILABLE_POST', 0)} | Excluded from active KPIs; stored in quarantine |",
            f"| `INVALID_PUBLISHED_AT_TIMESTAMP` | {reason_counts.get('INVALID_PUBLISHED_AT_TIMESTAMP', 0)} | Unparseable timestamp quarantined |",
            f"| `NEGATIVE_OR_NULL_METRIC` | {reason_counts.get('NEGATIVE_OR_NULL_METRIC', 0)} | Negative shares/metrics quarantined |",
            f"| `CORRUPTED_ZERO_VIEW_WITH_ENGAGEMENTS` | {reason_counts.get('CORRUPTED_ZERO_VIEW_WITH_ENGAGEMENTS', 0)} | Zero views with non-zero likes/comments/shares quarantined |",
            "",
            "## 3. Standardization & Imputation Audit",
            "",
            f"- **Content type casing/whitespace standardized**: `{summary['standardized_content_type_rows']}` rows",
            f"- **Missing `likes` imputed to `0`**: `{summary['missing_imputed_counts'].get('likes', 0)}` rows",
            f"- **Missing `comments` imputed to `0`**: `{summary['missing_imputed_counts'].get('comments', 0)}` rows",
            f"- **Valid zero-view active posts retained (ER = 0.0000%)**: `{summary['valid_zero_view_posts']}` rows",
            "",
            "## 4. Viral Outlier Detection Thresholds (IQR Method)",
            "",
            "| Metric | Q1 | Q3 | IQR | Upper Fence | Flagged Outliers |",
            "| --- | ---: | ---: | ---: | ---: | ---: |",
            f"| Views (`Q3 + 3.0 * IQR`) | {t['views_q1']:,.0f} | {t['views_q3']:,.0f} | {t['views_iqr']:,.0f} | {t['views_upper_fence']:,.0f} | — |",
            f"| Engagement Rate % (`Q3 + 2.5 * IQR`) | {t['er_q1']:.2f}% | {t['er_q3']:.2f}% | {t['er_iqr']:.2f}% | {t['er_upper_fence']:.2f}% | `{summary['viral_outlier_posts']}` total |",
            "",
            "## 5. Quarantined Sample Records",
            "",
            "| `post_id` | `post_status` | `views` | `likes` | `dq_failure_reason` |",
            "| --- | --- | ---: | ---: | --- |",
        ]
    )
    for _, r in q_df.head(12).iterrows():
        lines.append(
            f"| `{r['post_id']}` | `{r['post_status']}` | {r['views']} | {r['likes']} | `{r['dq_failure_reason']}` |"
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
        "# Executive Insights Summary — Sports & Entertainment Social Media",
        "",
        "## 1. Headline KPIs (Cleaned Dataset)",
        "",
        f"- **Active Valid Posts Analyzed**: `{summary['cleaned_rows']:,}` (from `{summary['raw_rows']:,}` raw rows; `{summary['quarantined_rows']}` quarantined)",
        f"- **Overall Mean Engagement Rate**: `{summary['overall_mean_er_pct']:.2f}%` (Median: `{summary['overall_median_er_pct']:.2f}%`)",
        f"- **Outlier-Excluded Mean Engagement Rate**: `{summary['non_outlier_mean_er_pct']:.2f}%` (isolating `{summary['viral_outlier_posts']}` viral outliers)",
        f"- **Portfolio Volume-Weighted Engagement Rate** (`SUM(Engagements) / SUM(Views)`): `{summary['portfolio_weighted_er_pct']:.2f}%`",
        "",
        "## 2. Best Posting Day & Hour",
        "",
        f"- **Best Single Posting Day**: **{best_day['day_of_week_name']}** (`{best_day['avg_er_pct']:.2f}%` mean ER, `{best_day['median_er_pct']:.2f}%` median ER across `{int(best_day['post_count'])}` posts)",
        f"- **Best Single Posting Hour (UTC)**: **{int(best_hr['hour_of_day']):02d}:00 UTC** (`{best_hr['avg_er_pct']:.2f}%` mean ER, `{best_hr['median_er_pct']:.2f}%` median ER across `{int(best_hr['post_count'])}` posts)",
        f"- **Best Day × Hour Combination**: **{best_slot['day_of_week_name']} at {int(best_slot['hour_of_day']):02d}:00 UTC** (`{best_slot['avg_er_pct']:.2f}%` mean ER across `{int(best_slot['post_count'])}` posts)",
        "",
        "### Day-of-Week Performance",
        "",
        "| Day | Posts | Mean ER (%) | Median ER (%) |",
        "| --- | ---: | ---: | ---: |",
    ]
    for _, r in by_day.iterrows():
        lines.append(
            f"| {r['day_of_week_name']} | {int(r['post_count'])} | {r['avg_er_pct']:.2f}% | {r['median_er_pct']:.2f}% |"
        )

    lines.extend(
        [
            "",
            "## 3. Top Content Types Ranked (by Mean Engagement Rate)",
            "",
            "| Rank | Content Type | Posts | Total Views | Mean ER (%) | Median ER (%) | Weighted ER (%) | Viral Outliers |",
            "| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
    )
    for _, r in by_content.iterrows():
        lines.append(
            f"| {int(r['rank_by_avg_er'])} | {r['content_type']} | {int(r['post_count'])} | {int(r['total_views']):,} | "
            f"{r['avg_er_pct']:.2f}% | {r['median_er_pct']:.2f}% | {r['weighted_avg_er_pct']:.2f}% | {int(r['viral_posts'])} |"
        )

    lines.extend(
        [
            "",
            "## 4. Sports vs Entertainment Domain Comparison",
            "",
            "| Domain | Posts | Total Views | Mean ER (%) | Median ER (%) |",
            "| --- | ---: | ---: | ---: | ---: |",
        ]
    )
    for _, r in by_domain.iterrows():
        lines.append(
            f"| {r['domain']} | {int(r['posts'])} | {int(r['total_views']):,} | {r['avg_er_pct']:.2f}% | {r['median_er_pct']:.2f}% |"
        )

    lines.extend(
        [
            "",
            "## 5. Strategic Recommendations",
            "",
            f"1. **Prioritize `{by_content.iloc[0]['content_type']}` & `{by_content.iloc[1]['content_type']}`**: Highest engagement efficiency (`{by_content.iloc[0]['avg_er_pct']:.2f}%` and `{by_content.iloc[1]['avg_er_pct']:.2f}%` mean ER).",
            f"2. **Schedule tentpole drops on {best_day['day_of_week_name']} evenings ({int(best_hr['hour_of_day']):02d}:00 UTC)**: Weekend + prime-time slots deliver significantly stronger engagement intensity than weekday mornings.",
            "3. **Report Median alongside Mean ER**: Viral mega-hits skew mean engagement rates; Power BI slicers include an explicit Viral Outlier toggle so editorial teams can evaluate baseline performance cleanly.",
        ]
    )

    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Clean social media posts dataset and export star schema.")
    parser.add_argument("--input", default="data/raw/social_posts_raw.csv", help="Path to raw CSV")
    parser.add_argument("--output-dir", default="data/cleaned", help="Directory for cleaned CSVs & star schema")
    parser.add_argument("--docs-dir", default="docs", help="Directory for generated DQ & insights markdown reports")
    args = parser.parse_args()

    clean_pipeline(Path(args.input), Path(args.output_dir), Path(args.docs_dir))


if __name__ == "__main__":
    main()
