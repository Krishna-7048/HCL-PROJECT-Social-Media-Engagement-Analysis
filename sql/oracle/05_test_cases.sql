-- ============================================================================
-- 05_test_cases.sql
-- Executable Oracle SQL Verification Suite
-- Tests: (1) Zero views, (2) Deleted posts exclusion, (3) Viral outliers,
-- (4) 10-post formula parity check.
-- ============================================================================

-- TEST 1: Zero Views Safety (Must return 0.0000 engagement rate, no ORA-01476 divisor = 0)
SELECT
    post_id,
    views,
    total_engagements,
    NVL(ROUND(((likes + comments + shares) / NULLIF(views, 0)) * 100, 4), 0) AS recomputed_er_pct,
    engagement_rate_pct,
    is_zero_view
FROM FACT_POST_ENGAGEMENT
WHERE views = 0
ORDER BY post_id;

-- TEST 2: Deleted / Private Posts Excluded from Fact Table (Must return 0 rows)
SELECT post_id, post_status
FROM FACT_POST_ENGAGEMENT
WHERE post_status <> 'ACTIVE'
   OR post_id IN ('POST_DEL_001', 'POST_DEL_002', 'POST_DEL_003');

-- TEST 3: Viral Outlier Posts Properly Flagged & Quantified
SELECT
    post_id,
    post_title,
    views,
    total_engagements,
    engagement_rate_pct,
    outlier_reason
FROM FACT_POST_ENGAGEMENT
WHERE post_id IN ('POST_VIRAL_001', 'POST_VIRAL_002', 'POST_VIRAL_003')
ORDER BY views DESC;

-- TEST 4: 10-Post Engagement Rate Audit Sample (Deterministic Benchmark Set)
SELECT
    post_id,
    views,
    likes,
    comments,
    shares,
    total_engagements,
    NVL(ROUND(((likes + comments + shares) / NULLIF(views, 0)) * 100, 4), 0) AS sql_recomputed_er_pct,
    engagement_rate_pct AS stored_er_pct,
    CASE
        WHEN ABS(NVL(ROUND(((likes + comments + shares) / NULLIF(views, 0)) * 100, 4), 0) - engagement_rate_pct) < 0.0002
        THEN 'PASS'
        ELSE 'FAIL'
    END AS verification_status
FROM FACT_POST_ENGAGEMENT
WHERE post_id IN (
    'POST_00001', 'POST_00002', 'POST_00010', 'POST_00050', 'POST_00100',
    'POST_ZERO_001', 'POST_ZERO_002',
    'POST_VIRAL_001', 'POST_VIRAL_002', 'POST_VIRAL_003'
)
ORDER BY post_id;
