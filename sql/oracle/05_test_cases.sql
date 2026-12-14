-- ============================================================================
-- 05_test_cases.sql
-- Executable Oracle SQL Verification Suite (INvideos.csv)
-- ============================================================================

-- TEST 1: Zero Views Safety (Must return 0.0000 engagement rate, no ORA-01476)
SELECT
    post_id,
    views,
    total_engagements,
    NVL(ROUND(((likes + dislikes + comments) / NULLIF(views, 0)) * 100, 4), 0) AS recomputed_er_pct,
    engagement_rate_pct
FROM FACT_POST_ENGAGEMENT
WHERE views = 0;

-- TEST 2: Removed / Corrupted Videos Excluded from Fact Table (Must return 0 rows)
SELECT post_id, post_status
FROM FACT_POST_ENGAGEMENT
WHERE post_status <> 'ACTIVE'
   OR post_id IN ('#NAME?', 'q8v9MvManKE');

-- TEST 3: Top Viral Outliers Flagged
SELECT *
FROM (
    SELECT post_id, post_title, views, total_engagements, engagement_rate_pct, outlier_reason
    FROM FACT_POST_ENGAGEMENT
    WHERE is_viral_outlier = 'Y'
    ORDER BY views DESC
)
WHERE ROWNUM <= 5;

-- TEST 4: 10-Video Engagement Rate Audit Sample (Top 10 by Post Key / Deterministic Sample)
SELECT *
FROM (
    SELECT
        post_id,
        views,
        likes,
        dislikes,
        comments,
        total_engagements,
        NVL(ROUND(((likes + dislikes + comments) / NULLIF(views, 0)) * 100, 4), 0) AS sql_recomputed_er_pct,
        engagement_rate_pct AS stored_er_pct,
        CASE
            WHEN ABS(NVL(ROUND(((likes + dislikes + comments) / NULLIF(views, 0)) * 100, 4), 0) - engagement_rate_pct) < 0.0002
            THEN 'PASS'
            ELSE 'FAIL'
        END AS verification_status
    FROM FACT_POST_ENGAGEMENT
    WHERE post_id IN (
        SELECT post_id FROM (SELECT post_id FROM FACT_POST_ENGAGEMENT ORDER BY views DESC) WHERE ROWNUM <= 5
        UNION
        SELECT post_id FROM (SELECT post_id FROM FACT_POST_ENGAGEMENT WHERE is_viral_outlier = 'N' ORDER BY post_id) WHERE ROWNUM <= 5
    )
);
