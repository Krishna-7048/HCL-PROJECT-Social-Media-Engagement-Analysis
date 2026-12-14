-- ============================================================================
-- 03_engagement_queries.sql
-- Core Analytical Oracle SQL Queries
-- Covers: Engagement Rate Formula (NULLIF zero-view safe), Best Posting Day
-- & Hour, Top Content Types Ranked, Viral Outlier Comparison, 10-Post Audit.
-- ============================================================================

-- 1. Portfolio Headline KPIs (All Active vs Non-Outlier Baseline)
SELECT
    COUNT(*)                                                                  AS total_active_posts,
    SUM(CASE WHEN f.views = 0 THEN 1 ELSE 0 END)                              AS zero_view_posts,
    SUM(CASE WHEN f.is_viral_outlier = 'Y' THEN 1 ELSE 0 END)                 AS viral_outlier_posts,
    ROUND(AVG(NVL(((f.likes + f.comments + f.shares) / NULLIF(f.views, 0)) * 100, 0)), 4)
                                                                              AS mean_engagement_rate_pct,
    ROUND(MEDIAN(NVL(((f.likes + f.comments + f.shares) / NULLIF(f.views, 0)) * 100, 0)), 4)
                                                                              AS median_engagement_rate_pct,
    ROUND(AVG(CASE WHEN f.is_viral_outlier = 'N'
                   THEN NVL(((f.likes + f.comments + f.shares) / NULLIF(f.views, 0)) * 100, 0)
              END), 4)                                                        AS baseline_mean_er_excl_outliers,
    ROUND((SUM(f.total_engagements) / NULLIF(SUM(f.views), 0)) * 100, 4)      AS portfolio_weighted_er_pct
FROM FACT_POST_ENGAGEMENT f;

-- 2. Best Posting Day of Week (Positive-View Active Posts)
SELECT
    d.day_of_week_num,
    d.day_of_week_name,
    COUNT(*)                                                                  AS post_count,
    ROUND(AVG(f.engagement_rate_pct), 4)                                      AS mean_er_pct,
    ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY f.engagement_rate_pct), 4)
                                                                              AS median_er_pct,
    RANK() OVER (ORDER BY AVG(f.engagement_rate_pct) DESC)                    AS day_rank
FROM FACT_POST_ENGAGEMENT f
JOIN DIM_DATETIME d ON f.datetime_key = d.datetime_key
WHERE f.views > 0
GROUP BY d.day_of_week_num, d.day_of_week_name
ORDER BY mean_er_pct DESC;

-- 3. Best Posting Hour (UTC)
SELECT
    d.hour_of_day,
    d.time_slot,
    COUNT(*)                                                                  AS post_count,
    ROUND(AVG(f.engagement_rate_pct), 4)                                      AS mean_er_pct,
    ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY f.engagement_rate_pct), 4)
                                                                              AS median_er_pct,
    RANK() OVER (ORDER BY AVG(f.engagement_rate_pct) DESC)                    AS hour_rank
FROM FACT_POST_ENGAGEMENT f
JOIN DIM_DATETIME d ON f.datetime_key = d.datetime_key
WHERE f.views > 0
GROUP BY d.hour_of_day, d.time_slot
ORDER BY mean_er_pct DESC;

-- 4. Best Day x Hour Heatmap Matrix (Top 10 Posting Slots)
SELECT *
FROM (
    SELECT
        d.day_of_week_name,
        d.hour_of_day,
        COUNT(*)                                                              AS post_count,
        ROUND(AVG(f.engagement_rate_pct), 4)                                  AS mean_er_pct,
        ROUND(AVG(f.views), 0)                                                AS avg_views,
        RANK() OVER (ORDER BY AVG(f.engagement_rate_pct) DESC)                AS slot_rank
    FROM FACT_POST_ENGAGEMENT f
    JOIN DIM_DATETIME d ON f.datetime_key = d.datetime_key
    WHERE f.views > 0
    GROUP BY d.day_of_week_name, d.hour_of_day
)
WHERE slot_rank <= 10
ORDER BY slot_rank;

-- 5. Top Content Types Ranked (Mean ER, Median ER, Total Views, Viral Count)
SELECT
    RANK() OVER (ORDER BY AVG(f.engagement_rate_pct) DESC)                    AS content_rank,
    ct.content_type,
    COUNT(*)                                                                  AS post_count,
    SUM(f.views)                                                              AS total_views,
    SUM(f.total_engagements)                                                  AS total_engagements,
    ROUND(AVG(f.engagement_rate_pct), 4)                                      AS mean_er_pct,
    ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY f.engagement_rate_pct), 4)
                                                                              AS median_er_pct,
    ROUND(AVG(f.weighted_engagement_rate_pct), 4)                             AS weighted_er_pct,
    SUM(CASE WHEN f.is_viral_outlier = 'Y' THEN 1 ELSE 0 END)                 AS viral_outlier_count
FROM FACT_POST_ENGAGEMENT f
JOIN DIM_CONTENT_TYPE ct ON f.content_type_key = ct.content_type_key
GROUP BY ct.content_type
ORDER BY content_rank;

-- 6. Sports vs Entertainment Domain Comparison
SELECT
    cat.domain,
    cat.subcategory,
    COUNT(*)                                                                  AS post_count,
    SUM(f.views)                                                              AS total_views,
    ROUND(AVG(f.engagement_rate_pct), 4)                                      AS mean_er_pct,
    ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY f.engagement_rate_pct), 4)
                                                                              AS median_er_pct
FROM FACT_POST_ENGAGEMENT f
JOIN DIM_CATEGORY cat ON f.category_key = cat.category_key
GROUP BY cat.domain, cat.subcategory
ORDER BY cat.domain, mean_er_pct DESC;
