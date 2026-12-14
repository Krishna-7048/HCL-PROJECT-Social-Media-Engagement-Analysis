# Data Quality Report — `INvideos.csv`

Generated automatically by `python/clean_social_posts.py`.

## 1. Pipeline Stage Reconciliation

| Stage | Row Count | Notes |
| --- | ---: | --- |
| `01_raw_input` | 37,352 | Total rows ingested from INvideos.csv |
| `02_valid_video_ids` | 36,834 | Quarantined 518 Excel #NAME?/#VALUE! corrupted IDs |
| `03_active_videos_only` | 36,823 | Quarantined 11 removed/deleted video snapshots |
| `04_deduplicated_videos` | 16,304 | Collapsed 20,519 repeat trending-day snapshots into unique videos |
| `05_valid_timestamps` | 16,304 | Quarantined 0 unparseable timestamps |
| `06_valid_metrics` | 16,304 | Quarantined 0 negative/null and 0 corrupted zero-view rows |
| `07_final_analytical_ready` | 16,304 | Unique valid videos (0 zero-view, 2017 viral outliers, 407 ratings-disabled) |

## 2. Quarantine & Deduplication Breakdown

| Quality Rule | Count | Handling Policy |
| --- | ---: | --- |
| `CORRUPTED_EXCEL_VIDEO_ID` | 518 | Excel-corrupted `#NAME?` / `#VALUE!` IDs quarantined |
| `DELETED_OR_REMOVED_VIDEO` | 11 | `video_error_or_removed = True` quarantined |
| `DUPLICATE_TRENDING_SNAPSHOTS` | 20,519 | Collapsed per `video_id`, keeping highest-views snapshot |
| `INVALID_PUBLISHED_AT_TIMESTAMP` | 0 | Unparseable timestamps quarantined |
| `NEGATIVE_OR_NULL_METRIC` | 0 | Negative/null metrics quarantined |
| `CORRUPTED_ZERO_VIEW_WITH_ENGAGEMENTS` | 0 | Zero views with non-zero engagements quarantined |

## 3. YouTube Feature Flags Retained

- **Ratings Disabled (`likes = 0, dislikes = 0`)**: `407` unique videos
- **Comments Disabled (`comments = 0`)**: `592` unique videos
- **Zero-View Active Posts**: `0` rows

## 4. Viral Outlier Detection Thresholds (IQR Method)

| Metric | Q1 | Q3 | IQR | Upper Fence | Flagged Outliers |
| --- | ---: | ---: | ---: | ---: | ---: |
| Views (`Q3 + 3.0 * IQR`) | 88,578 | 529,454 | 440,875 | 1,852,079 | — |
| Engagement Rate % (`Q3 + 2.5 * IQR`) | 0.50% | 2.54% | 2.04% | 7.65% | `2,017` total |

## 5. Quarantined Sample Records (First 12)

| `post_id` | `post_title` | `views` | `likes` | `dq_failure_reason` |
| --- | --- | ---: | ---: | --- |
| `#NAME?` | స‌మంత కంట‌త‌డి / Samantha became EMOTIONAL @  | 31,052 | 36 | `CORRUPTED_EXCEL_VIDEO_ID` |
| `#NAME?` | कुंभ राशि वालों के लिए 12 नवंबर - 18 नवंबर का | 30,659 | 180 | `CORRUPTED_EXCEL_VIDEO_ID` |
| `#NAME?` | घर में चुपचाप यहाँ रख दे एक लौंग , इतना बरसेग | 743,321 | 2,570 | `CORRUPTED_EXCEL_VIDEO_ID` |
| `#NAME?` | 18 नवम्बर 2017शनि अमावस्या को जरा से काले तिल | 28,816 | 376 | `CORRUPTED_EXCEL_VIDEO_ID` |
| `#NAME?` | BEST MOM EVER- Things you would love to hear  | 14,529 | 1,018 | `CORRUPTED_EXCEL_VIDEO_ID` |
| `#NAME?` | 18 नवम्बर 2017शनि अमावस्या को जरा से काले तिल | 36,956 | 442 | `CORRUPTED_EXCEL_VIDEO_ID` |
| `#NAME?` | BEST MOM EVER- Things you would love to hear  | 20,289 | 1,221 | `CORRUPTED_EXCEL_VIDEO_ID` |
| `#NAME?` | জিৎ তার মেয়ের সঙ্গে Children's Day-তে কি করলে | 12,462 | 74 | `CORRUPTED_EXCEL_VIDEO_ID` |
| `#NAME?` | জিৎ তার মেয়ের সঙ্গে Children's Day-তে কি করলে | 40,104 | 170 | `CORRUPTED_EXCEL_VIDEO_ID` |
| `#NAME?` | Hyper Aadi's Skits target women & vulnerable  | 228,047 | 1,395 | `CORRUPTED_EXCEL_VIDEO_ID` |
| `#NAME?` | Hyper aadhi vs Social Activist Devi part 2 // | 90,335 | 856 | `CORRUPTED_EXCEL_VIDEO_ID` |
| `#NAME?` | 17 November 2017-The Hindu Editorial News Pap | 52,068 | 2,581 | `CORRUPTED_EXCEL_VIDEO_ID` |
