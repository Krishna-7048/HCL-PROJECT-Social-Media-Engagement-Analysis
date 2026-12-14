# Problem Statement & KPI Definitions (`INvideos.csv`)

## 1. Business Problem Statement
Using the **YouTube India Trending Video Statistics (`data/raw/INvideos.csv`)** dataset (`37,352` trending-day snapshots across `17` YouTube categories), raw trending exports contain multi-day duplicate video snapshots, `518` Excel-corrupted video IDs (`#NAME?` / `#VALUE!`), `11` removed/errored videos (`video_error_or_removed = True`), and disabled-interaction flags (`ratings_disabled`, `comments_disabled`).

This pipeline cleans and deduplicates the raw telemetry (**Python ETL -> Oracle Star Schema -> Power BI & Stage & Stadium Dashboard**) to answer:
1. **Which YouTube categories drive the highest audience engagement efficiency vs. total reach?**
2. **Which posting days and UTC hours maximize engagement rate?**
3. **How do viral outliers and disabled-rating videos impact baseline KPIs?**

---

## 2. Canonical KPI Definitions & Formulas

### Primary KPI: Video-Level Engagement Rate (%)
$$\text{Engagement Rate (\%)} = \begin{cases} 0.0 & \text{if } \text{Views} = 0 \\ \dfrac{\text{Likes} + \text{Dislikes} + \text{Comments}}{\text{Views}} \times 100 & \text{if } \text{Views} > 0 \end{cases}$$

- **Oracle SQL Equivalent**: `NVL(ROUND(((likes + dislikes + comments) / NULLIF(views, 0)) * 100, 4), 0)`
- **Power BI DAX Equivalent**: `DIVIDE([Total Engagements], [Total Views], 0) * 100`

### Secondary & Robustness KPIs
| KPI | Formula | Purpose |
| --- | --- | --- |
| **Total Engagements** | $\text{Likes} + \text{Dislikes} + \text{Comments}$ | Core interaction volume |
| **Portfolio Weighted ER (%)** | $\dfrac{\sum \text{Total Engagements}}{\sum \text{Views}} \times 100$ | Impression-weighted overall engagement (`2.47%`) |
| **Weighted Engagement Rate (%)** | $\dfrac{\text{Likes} + \text{Dislikes} + 2.5\cdot\text{Comments}}{\text{Views}} \times 100$ | Upweights conversation depth |
| **Like Ratio (%)** | $\dfrac{\text{Likes}}{\text{Likes} + \text{Dislikes}} \times 100$ | Positive sentiment ratio (`0.0` when ratings disabled) |
| **Median Engagement Rate (%)** | 50th percentile of video-level ER | Skew-resistant benchmark (`0.94%`) |
| **Baseline Mean ER (Excl. Outliers)** | Mean ER where `is_viral_outlier = FALSE` | Day-to-day baseline (`1.56%` vs `2.19%` overall) |

---

## 3. Data Quality & Edge-Case Rules
1. **Excel-Corrupted Video IDs**: Any row with `video_id` starting with `#` (`#NAME?`, `#VALUE!`) is quarantined (`CORRUPTED_EXCEL_VIDEO_ID`, `518` rows).
2. **Removed / Errored Videos**: Any row with `video_error_or_removed = True` is quarantined (`DELETED_OR_REMOVED_VIDEO`, `11` rows, including `q8v9MvManKE`).
3. **Multi-Day Snapshot Deduplication**: `20,519` repeat trending-day snapshots are collapsed per `video_id`, keeping the highest-views latest snapshot (`16,304` unique videos).
4. **Zero-View Safe Division**: `NULLIF(views, 0)` in SQL and `np.where(views > 0, ..., 0.0)` in Python prevent divide-by-zero errors.
5. **Viral Outliers**: Flagged via extreme IQR fences (`views > Q3 + 3.0*IQR` or `ER > Q3 + 2.5*IQR`, `2,017` videos) and isolatable via dashboard toggles.
