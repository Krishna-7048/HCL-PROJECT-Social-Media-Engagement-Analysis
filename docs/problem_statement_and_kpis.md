# Problem Statement & KPI Definitions

## 1. Business Problem Statement
Sports and entertainment media teams publish thousands of videos and short-form clips across YouTube, YouTube Shorts, and Instagram Reels—ranging from match recaps and 45-second highlights to film trailers, live stream replays, and long-form podcasts. Because raw view counts alone do not reflect audience interaction quality, editorial and growth teams lack reliable answers to three operational questions:

1. **Which content formats actually drive the highest audience engagement efficiency?**
2. **Which posting days and hours (UTC) maximize engagement rate without wasting prime-time inventory?**
3. **How do deleted posts, zero-view posts, and rare mega-viral hits distort KPI reporting if left uncleaned?**

This project establishes an auditable end-to-end analytics pipeline (**Python ETL -> Oracle Star Schema -> Power BI & Interactive Dashboard**) to clean raw post telemetry, enforce strict data-quality rules, and surface trustworthy content rankings and scheduling insights.

---

## 2. Canonical KPI Definitions & Formulas

### Primary KPI: Post-Level Engagement Rate (%)
$$\text{Engagement Rate (\%)} = \begin{cases} 0.0 & \text{if } \text{Views} = 0 \text{ (and } \text{Likes} + \text{Comments} + \text{Shares} = 0\text{)} \\ \dfrac{\text{Likes} + \text{Comments} + \text{Shares}}{\text{Views}} \times 100 & \text{if } \text{Views} > 0 \end{cases}$$

- **Oracle SQL Equivalent**: `NVL(ROUND(((likes + comments + shares) / NULLIF(views, 0)) * 100, 4), 0)`
- **Power BI DAX Equivalent**: `DIVIDE([Total Engagements], [Total Views], 0) * 100`

### Secondary & Robustness KPIs
| KPI | Formula | Purpose |
| --- | --- | --- |
| **Total Engagements** | $\text{Likes} + \text{Comments} + \text{Shares}$ | Core interaction volume |
| **Portfolio Weighted ER (%)** | $\dfrac{\sum \text{Total Engagements}}{\sum \text{Views}} \times 100$ | Impression-weighted channel health |
| **Weighted Engagement Rate (%)** | $\dfrac{\text{Likes} + 2\cdot\text{Comments} + 3\cdot\text{Shares}}{\text{Views}} \times 100$ | Rewards higher-effort conversation & sharing |
| **Virality / Share Rate (%)** | $\dfrac{\text{Shares}}{\text{Views}} \times 100$ | Measures organic distribution velocity |
| **Median Engagement Rate (%)** | 50th percentile of post-level ER | Skew-resistant benchmark against viral outliers |
| **Baseline Mean ER (Excl. Outliers)** | Mean ER where `is_viral_outlier = FALSE` | Day-to-day editorial benchmark |

---

## 3. Edge-Case & Data Quality Rules
1. **Zero Views (`views = 0`)**:
   - Valid zero-view active posts (`likes = comments = shares = 0`, e.g., `POST_ZERO_001`, `POST_ZERO_002`) are retained with `is_zero_view = TRUE` and `engagement_rate_pct = 0.0000` using safe division (`NULLIF(views, 0)`).
   - Physically impossible records (`views = 0` with `likes + comments + shares > 0`, e.g., `POST_ZERO_003`) are quarantined (`CORRUPTED_ZERO_VIEW_WITH_ENGAGEMENTS`).
2. **Deleted / Unavailable Posts**:
   - Posts with `post_status != 'ACTIVE'` (`DELETED`, `PRIVATE`) or placeholder titles (`[Deleted video]`, `[Private video]`) are quarantined (`DELETED_OR_UNAVAILABLE_POST`) and excluded from `FACT_POST_ENGAGEMENT`.
3. **Outlier Viral Posts**:
   - Flagged when `views > Q3_views + 3.0 * IQR_views` OR `engagement_rate_pct > Q3_er + 2.5 * IQR_er`.
   - Preserved in `FACT_POST_ENGAGEMENT` with `is_viral_outlier = TRUE` and `outlier_reason` so Power BI users can toggle them via slicer without losing true viral wins.
