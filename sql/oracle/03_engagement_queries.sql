-- ============================================================================
-- 03_engagement_queries.sql
-- Core Analytical Oracle SQL Queries (INvideos.csv YouTube India Trending)
-- Formula: (likes + dislikes + comments) / NULLIF(views, 0) * 100
-- ============================================================================

-- 1. Portfolio Headline KPIs
SELECT
    COUNT(*)                                                                      AS total_unique_videos,
    SUM(CASE WHEN f.views = 0 THEN 1 ELSE 0 END)                                  AS zero_view_videos,
    SUM(CASE WHEN f.is_viral_outlier = 'Y' THEN 1 ELSE 0 END)                     AS viral_outlier_videos,
    ROUND(AVG(NVL(((f.likes + f.dislikes + f.comments) / NULLIF(f.views, 0)) * 100, 0)), 4)
                                                                                  AS mean_engagement_rate_pct,
    ROUND(MEDIAN(NVL(((f.likes + f.dislikes + f.comments) / NULLIF(f.views, 0)) * 100, 0)), 4)
                                                                                  AS median_engagement_rate_pct,
    ROUND(AVG(CASE WHEN f.is_viral_outlier = 'N'
                   THEN NVL(((f.likes + f.dislikes + f.comments) / NULLIF(f.views, 0)) * 100, 0)
              END), 4)                                                            AS baseline_mean_er_excl_outliers,
    ROUND((SUM(f.total_engagements) / NULLIF(SUM(f.views), 0)) * 100, 4)          AS portfolio_weighted_er_pct
FROM FACT_POST_ENGAGEMENT f;

-- 2. Best Posting Day of Week
SELECT
    d.day_of_week_num,
    d.day_of_week_name,
    COUNT(*)                                                                      AS video_count,
    ROUND(AVG(f.engagement_rate_pct), 4)                                          AS mean_er_pct,
    ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY f.engagement_rate_pct), 4)  AS median_er_pct,
    RANK() OVER (ORDER BY AVG(f.engagement_rate_pct) DESC)                        AS day_rank
FROM FACT_POST_ENGAGEMENT f
JOIN DIM_DATETIME d ON f.datetime_key = d.datetime_key
WHERE f.views > 0
GROUP BY d.day_of_week_num, d.day_of_week_name
ORDER BY mean_er_pct DESC;

-- 3. Best Posting Hour (UTC)
SELECT
    d.hour_of_day,
    d.time_slot,
    COUNT(*)                                                                      AS video_count,
    ROUND(AVG(f.engagement_rate_pct), 4)                                          AS mean_er_pct,
    ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY f.engagement_rate_pct), 4)  AS median_er_pct,
    RANK() OVER (ORDER BY AVG(f.engagement_rate_pct) DESC)                        AS hour_rank
FROM FACT_POST_ENGAGEMENT f
JOIN DIM_DATETIME d ON f.datetime_key = d.datetime_key
WHERE f.views > 0
GROUP BY d.hour_of_day, d.time_slot
ORDER BY mean_er_pct DESC;

-- 4. Top Content Categories Ranked
SELECT
    RANK() OVER (ORDER BY AVG(f.engagement_rate_pct) DESC)                        AS category_rank,
    ct.content_type,
    COUNT(*)                                                                      AS video_count,
    SUM(f.views)                                                                  AS total_views,
    SUM(f.total_engagements)                                                      AS total_engagements,
    ROUND(AVG(f.engagement_rate_pct), 4)                                          AS mean_er_pct,
    ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY f.engagement_rate_pct), 4)  AS median_er_pct,
    SUM(CASE WHEN f.is_viral_outlier = 'Y' THEN 1 ELSE 0 END)                     AS viral_outlier_count
FROM FACT_POST_ENGAGEMENT f
JOIN DIM_CONTENT_TYPE ct ON f.content_type_key = ct.content_type_key
GROUP BY ct.content_type
ORDER BY category_rank;
