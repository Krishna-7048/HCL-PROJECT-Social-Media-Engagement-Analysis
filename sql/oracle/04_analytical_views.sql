-- ============================================================================
-- 04_analytical_views.sql
-- Power BI Ready Oracle Views
-- ============================================================================

CREATE OR REPLACE VIEW VW_PBI_ENGAGEMENT_MASTER AS
SELECT
    f.post_key,
    f.post_id,
    f.post_title,
    f.published_at_utc,
    f.duration_sec,
    ch.channel_id,
    ch.channel_name,
    ch.platform,
    cat.domain,
    cat.subcategory,
    ct.content_type,
    dt.datetime_key,
    dt.published_date,
    dt.year,
    dt.quarter,
    dt.month_num,
    dt.month_name,
    dt.day_of_week_num,
    dt.day_of_week_name,
    dt.hour_of_day,
    dt.time_slot,
    dt.is_weekend,
    f.views,
    f.likes,
    f.comments,
    f.shares,
    f.saves,
    f.total_engagements,
    NVL(ROUND(((f.likes + f.comments + f.shares) / NULLIF(f.views, 0)) * 100, 4), 0) AS sql_verified_er_pct,
    f.engagement_rate_pct,
    f.weighted_engagement_rate_pct,
    f.virality_share_rate_pct,
    f.is_zero_view,
    f.is_viral_outlier,
    f.outlier_reason
FROM FACT_POST_ENGAGEMENT f
JOIN DIM_CHANNEL      ch  ON f.channel_key      = ch.channel_key
JOIN DIM_CATEGORY     cat ON f.category_key     = cat.category_key
JOIN DIM_CONTENT_TYPE ct  ON f.content_type_key = ct.content_type_key
JOIN DIM_DATETIME     dt  ON f.datetime_key     = dt.datetime_key;

CREATE OR REPLACE VIEW VW_PBI_POSTING_TIME_HEATMAP AS
SELECT
    dt.day_of_week_num,
    dt.day_of_week_name,
    dt.hour_of_day,
    dt.time_slot,
    COUNT(*)                                  AS post_count,
    ROUND(AVG(f.engagement_rate_pct), 4)      AS mean_er_pct,
    ROUND(AVG(f.views), 0)                    AS avg_views
FROM FACT_POST_ENGAGEMENT f
JOIN DIM_DATETIME dt ON f.datetime_key = dt.datetime_key
WHERE f.views > 0
GROUP BY dt.day_of_week_num, dt.day_of_week_name, dt.hour_of_day, dt.time_slot;

CREATE OR REPLACE VIEW VW_PBI_CONTENT_TYPE_RANKING AS
SELECT
    ct.content_type,
    COUNT(*)                                                              AS post_count,
    SUM(f.views)                                                          AS total_views,
    SUM(f.total_engagements)                                              AS total_engagements,
    ROUND(AVG(f.engagement_rate_pct), 4)                                  AS mean_er_pct,
    ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY f.engagement_rate_pct), 4)
                                                                          AS median_er_pct,
    SUM(CASE WHEN f.is_viral_outlier = 'Y' THEN 1 ELSE 0 END)             AS viral_outlier_count,
    RANK() OVER (ORDER BY AVG(f.engagement_rate_pct) DESC)                AS er_rank
FROM FACT_POST_ENGAGEMENT f
JOIN DIM_CONTENT_TYPE ct ON f.content_type_key = ct.content_type_key
GROUP BY ct.content_type;

CREATE OR REPLACE VIEW VW_PBI_OUTLIER_POSTS AS
SELECT *
FROM VW_PBI_ENGAGEMENT_MASTER
WHERE is_viral_outlier = 'Y';

CREATE OR REPLACE VIEW VW_PBI_DATA_QUALITY_SUMMARY AS
SELECT stage, row_count, notes, logged_at
FROM AUDIT_DATA_QUALITY_LOG
ORDER BY dq_log_id;
