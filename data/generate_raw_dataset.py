"""Deterministic generator for the raw Sports & Entertainment social media dataset.

Produces `data/raw/social_posts_raw.csv` modeled on YouTube & cross-platform
Sports and Entertainment channels, complete with realistic temporal patterns
and explicit edge-case test records (zero views, deleted posts, viral outliers,
duplicates, inconsistent casing, mixed date formats, and negative/null counts).
"""

from __future__ import annotations

import argparse
from pathlib import Path
import numpy as np
import pandas as pd


CHANNELS = [
    ("CH_SP_01", "Gridiron & Pitch Daily", "Sports", "Football", "YouTube"),
    ("CH_SP_02", "CourtSide Breakdown", "Sports", "Basketball", "YouTube"),
    ("CH_SP_03", "Boundary & Wicket Hub", "Sports", "Cricket", "YouTube Shorts"),
    ("CH_SP_04", "Apex Esports Arena", "Sports", "Esports", "YouTube"),
    ("CH_EN_01", "CinePulse Trailers", "Entertainment", "Film & TV", "YouTube"),
    ("CH_EN_02", "Backstage Soundwave", "Entertainment", "Music & Live", "YouTube Shorts"),
    ("CH_EN_03", "PopCulture Overtime", "Entertainment", "Comedy & Talk", "YouTube"),
    ("CH_SP_05", "Track & Field Insider", "Sports", "Athletics", "Instagram Reels"),
]

CONTENT_TYPES = {
    "Short Highlight": {"base_views": 42000, "base_er": 0.072, "dur_range": (25, 60)},
    "Match Recap": {"base_views": 68000, "base_er": 0.056, "dur_range": (240, 600)},
    "Behind the Scenes": {"base_views": 31000, "base_er": 0.049, "dur_range": (180, 480)},
    "Trailer & Teaser": {"base_views": 95000, "base_er": 0.061, "dur_range": (60, 180)},
    "Live Stream Replay": {"base_views": 54000, "base_er": 0.038, "dur_range": (1800, 5400)},
    "Podcast Episode": {"base_views": 24000, "base_er": 0.029, "dur_range": (2400, 4800)},
}

# Realistic day/hour engagement multipliers (0=Mon .. 6=Sun)
DAY_MULTIPLIER = {0: 0.88, 1: 0.92, 2: 0.95, 3: 1.00, 4: 1.12, 5: 1.24, 6: 1.28}


def hour_multiplier(hour: int) -> float:
    """Return engagement multiplier favoring evening prime-time (18:00-21:00)."""
    if 18 <= hour <= 21:
        return 1.32 if hour == 19 else 1.22
    if 12 <= hour <= 17:
        return 1.04
    if 8 <= hour <= 11:
        return 0.90
    return 0.72


def generate_dataset(seed: int = 42, n_organic: int = 2380) -> pd.DataFrame:
    """Generate raw dataset with organic posts plus deterministic edge-case rows."""
    rng = np.random.default_rng(seed)

    start_ts = pd.Timestamp("2025-01-01 00:00:00", tz="UTC")
    end_ts = pd.Timestamp("2025-12-31 23:59:59", tz="UTC")
    total_seconds = int((end_ts - start_ts).total_seconds())

    content_names = list(CONTENT_TYPES.keys())
    content_weights = [0.26, 0.20, 0.16, 0.15, 0.12, 0.11]

    rows: list[dict] = []

    for i in range(1, n_organic + 1):
        ch_id, ch_name, domain, subcat, platform = CHANNELS[rng.integers(0, len(CHANNELS))]
        ctype = rng.choice(content_names, p=content_weights)
        spec = CONTENT_TYPES[ctype]

        # Sample timestamp with slight preference toward afternoon/evening
        offset_sec = int(rng.integers(0, total_seconds))
        pub_ts = start_ts + pd.Timedelta(seconds=offset_sec)
        dow = pub_ts.dayofweek
        hr = pub_ts.hour

        # Lognormal view distribution modulated by day/hour
        d_mult = DAY_MULTIPLIER[dow]
        h_mult = hour_multiplier(hr)
        views = int(max(120, rng.lognormal(mean=np.log(spec["base_views"]), sigma=0.55) * d_mult))

        # Engagement rate modulated by day, hour, and domain
        domain_boost = 1.05 if domain == "Sports" else 1.00
        er_target = spec["base_er"] * d_mult * h_mult * domain_boost * rng.uniform(0.75, 1.28)
        er_target = float(np.clip(er_target, 0.004, 0.24))

        total_eng = max(1, int(round(views * er_target)))
        like_share = rng.uniform(0.70, 0.80)
        comment_share = rng.uniform(0.10, 0.16)
        likes = int(round(total_eng * like_share))
        comments = int(round(total_eng * comment_share))
        shares = max(0, total_eng - likes - comments)
        saves = int(round(likes * rng.uniform(0.05, 0.18)))

        duration_sec = int(rng.integers(spec["dur_range"][0], spec["dur_range"][1] + 1))

        # Inject realistic raw formatting noise into ~8% of organic rows
        raw_ctype = ctype
        if rng.random() < 0.06:
            raw_ctype = rng.choice([ctype.lower(), f" {ctype} ", ctype.upper()])

        raw_ts_str = pub_ts.strftime("%Y-%m-%dT%H:%M:%SZ")
        if rng.random() < 0.05:
            raw_ts_str = pub_ts.strftime("%Y/%m/%d %H:%M")
        elif rng.random() < 0.03:
            raw_ts_str = pub_ts.strftime("%m-%d-%Y %H:%M")

        rows.append(
            {
                "post_id": f"POST_{i:05d}",
                "channel_id": ch_id,
                "channel_name": ch_name,
                "domain": domain,
                "subcategory": subcat,
                "platform": platform,
                "post_title": f"{subcat} {ctype} #{i}",
                "content_type": raw_ctype,
                "published_at": raw_ts_str,
                "duration_sec": duration_sec,
                "views": views,
                "likes": likes,
                "comments": comments,
                "shares": shares,
                "saves": saves,
                "post_status": "ACTIVE",
            }
        )

    # Inject controlled data quality anomalies into a few organic rows
    rows[14]["likes"] = np.nan
    rows[42]["comments"] = np.nan
    rows[88]["shares"] = -4
    rows[120]["published_at"] = "INVALID_DATE"

    # Explicit Key Test Cases: Zero Views
    zero_view_cases = [
        {
            "post_id": "POST_ZERO_001",
            "channel_id": "CH_SP_01",
            "channel_name": "Gridiron & Pitch Daily",
            "domain": "Sports",
            "subcategory": "Football",
            "platform": "YouTube",
            "post_title": "Pre-Match Tactical Preview (Unlisted Test)",
            "content_type": "Match Recap",
            "published_at": "2025-08-16T19:15:00Z",
            "duration_sec": 310,
            "views": 0,
            "likes": 0,
            "comments": 0,
            "shares": 0,
            "saves": 0,
            "post_status": "ACTIVE",
        },
        {
            "post_id": "POST_ZERO_002",
            "channel_id": "CH_EN_02",
            "channel_name": "Backstage Soundwave",
            "domain": "Entertainment",
            "subcategory": "Music & Live",
            "platform": "YouTube Shorts",
            "post_title": "Soundcheck Clip (0 Views)",
            "content_type": "Short Highlight",
            "published_at": "2025-09-05T14:30:00Z",
            "duration_sec": 35,
            "views": 0,
            "likes": 0,
            "comments": 0,
            "shares": 0,
            "saves": 0,
            "post_status": "ACTIVE",
        },
        {
            "post_id": "POST_ZERO_003",
            "channel_id": "CH_SP_02",
            "channel_name": "CourtSide Breakdown",
            "domain": "Sports",
            "subcategory": "Basketball",
            "platform": "YouTube",
            "post_title": "Corrupted Telemetry Zero Views With Likes",
            "content_type": "Short Highlight",
            "published_at": "2025-10-11T19:00:00Z",
            "duration_sec": 45,
            "views": 0,
            "likes": 18,
            "comments": 2,
            "shares": 1,
            "saves": 0,
            "post_status": "ACTIVE",
        },
    ]

    # Explicit Key Test Cases: Deleted / Unavailable Posts
    deleted_cases = [
        {
            "post_id": "POST_DEL_001",
            "channel_id": "CH_SP_03",
            "channel_name": "Boundary & Wicket Hub",
            "domain": "Sports",
            "subcategory": "Cricket",
            "platform": "YouTube Shorts",
            "post_title": "[Deleted video]",
            "content_type": "Short Highlight",
            "published_at": "2025-07-12T18:20:00Z",
            "duration_sec": 40,
            "views": 12400,
            "likes": 910,
            "comments": 85,
            "shares": 110,
            "saves": 40,
            "post_status": "DELETED",
        },
        {
            "post_id": "POST_DEL_002",
            "channel_id": "CH_EN_01",
            "channel_name": "CinePulse Trailers",
            "domain": "Entertainment",
            "subcategory": "Film & TV",
            "platform": "YouTube",
            "post_title": "Leaked Teaser (Removed by Studio)",
            "content_type": "Trailer & Teaser",
            "published_at": "2025-06-20T20:00:00Z",
            "duration_sec": 95,
            "views": np.nan,
            "likes": np.nan,
            "comments": np.nan,
            "shares": np.nan,
            "saves": np.nan,
            "post_status": "DELETED",
        },
        {
            "post_id": "POST_DEL_003",
            "channel_id": "CH_SP_04",
            "channel_name": "Apex Esports Arena",
            "domain": "Sports",
            "subcategory": "Esports",
            "platform": "YouTube",
            "post_title": "Private Scrim VOD",
            "content_type": "Live Stream Replay",
            "published_at": "2025-05-03T21:10:00Z",
            "duration_sec": 2400,
            "views": 800,
            "likes": 45,
            "comments": 5,
            "shares": 2,
            "saves": 1,
            "post_status": "PRIVATE",
        },
    ]

    # Explicit Key Test Cases: Outlier Viral Posts
    viral_cases = [
        {
            "post_id": "POST_VIRAL_001",
            "channel_id": "CH_SP_01",
            "channel_name": "Gridiron & Pitch Daily",
            "domain": "Sports",
            "subcategory": "Football",
            "platform": "YouTube",
            "post_title": "Champions Final 90+4' Winning Goal Reaction",
            "content_type": "Short Highlight",
            "published_at": "2025-05-31T21:45:00Z",
            "duration_sec": 58,
            "views": 2450000,
            "likes": 318500,
            "comments": 41200,
            "shares": 89300,
            "saves": 52000,
            "post_status": "ACTIVE",
        },
        {
            "post_id": "POST_VIRAL_002",
            "channel_id": "CH_EN_01",
            "channel_name": "CinePulse Trailers",
            "domain": "Entertainment",
            "subcategory": "Film & TV",
            "platform": "YouTube",
            "post_title": "Summer Blockbuster Official World Premiere Trailer",
            "content_type": "Trailer & Teaser",
            "published_at": "2025-07-18T19:00:00Z",
            "duration_sec": 148,
            "views": 3820000,
            "likes": 420200,
            "comments": 58400,
            "shares": 112600,
            "saves": 64000,
            "post_status": "ACTIVE",
        },
        {
            "post_id": "POST_VIRAL_003",
            "channel_id": "CH_SP_03",
            "channel_name": "Boundary & Wicket Hub",
            "domain": "Sports",
            "subcategory": "Cricket",
            "platform": "YouTube Shorts",
            "post_title": "Last-Ball Six Super Over Thriller",
            "content_type": "Short Highlight",
            "published_at": "2025-11-09T19:30:00Z",
            "duration_sec": 49,
            "views": 1980000,
            "likes": 277200,
            "comments": 35600,
            "shares": 74100,
            "saves": 39500,
            "post_status": "ACTIVE",
        },
    ]

    # Duplicate rows (exact and near-duplicate with updated views)
    dup_rows = [
        dict(rows[0]),
        {**rows[5], "views": int(rows[5]["views"]) + 250},
        dict(rows[25]),
    ]

    all_rows = rows + zero_view_cases + deleted_cases + viral_cases + dup_rows
    df = pd.DataFrame(all_rows)
    return df


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate raw Sports & Entertainment social media CSV.")
    parser.add_argument("--output", default="data/raw/social_posts_raw.csv", help="Output CSV path")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    args = parser.parse_args()

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    df = generate_dataset(seed=args.seed)
    df.to_csv(out_path, index=False)
    print(f"Generated {len(df)} raw rows -> {out_path}")


if __name__ == "__main__":
    main()
