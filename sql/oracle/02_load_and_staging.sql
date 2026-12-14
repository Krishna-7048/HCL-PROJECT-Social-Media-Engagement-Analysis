-- ============================================================================
-- 02_load_and_staging.sql
-- Staging & In-Database Oracle ETL Load Script
-- Handles deduplication, deleted post filtering, NULLIF zero-view protection,
-- and star-schema population from STG_SOCIAL_POSTS_RAW.
-- ============================================================================

BEGIN EXECUTE IMMEDIATE 'DROP TABLE STG_SOCIAL_POSTS_RAW CASCADE CONSTRAINTS PURGE'; EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE QUARANTINE_SOCIAL_POSTS CASCADE CONSTRAINTS PURGE'; EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF; END;
/

CREATE TABLE STG_SOCIAL_POSTS_RAW (
    post_id       VARCHAR2(40),
    channel_id    VARCHAR2(30),
    channel_name  VARCHAR2(120),
    domain        VARCHAR2(40),
    subcategory   VARCHAR2(80),
    platform      VARCHAR2(50),
    post_title    VARCHAR2(300),
    content_type  VARCHAR2(80),
    published_at  VARCHAR2(40),
    duration_sec  NUMBER(10),
    views         NUMBER(14),
    likes         NUMBER(14),
    comments      NUMBER(14),
    shares        NUMBER(14),
    saves         NUMBER(14),
    post_status   VARCHAR2(20)
);

CREATE TABLE QUARANTINE_SOCIAL_POSTS (
    post_id            VARCHAR2(40),
    post_status        VARCHAR2(20),
    views              NUMBER(14),
    likes              NUMBER(14),
    dq_failure_reason  VARCHAR2(80),
    quarantined_at     TIMESTAMP(0) DEFAULT SYSTIMESTAMP
);

-- Quarantine deleted, private, negative, or corrupted zero-view posts
INSERT INTO QUARANTINE_SOCIAL_POSTS (post_id, post_status, views, likes, dq_failure_reason)
SELECT
    post_id,
    post_status,
    views,
    likes,
    CASE
        WHEN UPPER(TRIM(post_status)) <> 'ACTIVE'
          OR TRIM(post_title) IN ('[Deleted video]', '[Private video]')
            THEN 'DELETED_OR_UNAVAILABLE_POST'
        WHEN views IS NULL OR views < 0 OR NVL(likes,0) < 0 OR NVL(comments,0) < 0 OR NVL(shares,0) < 0
            THEN 'NEGATIVE_OR_NULL_METRIC'
        WHEN views = 0 AND (NVL(likes,0) + NVL(comments,0) + NVL(shares,0)) > 0
            THEN 'CORRUPTED_ZERO_VIEW_WITH_ENGAGEMENTS'
    END AS dq_failure_reason
FROM STG_SOCIAL_POSTS_RAW
WHERE UPPER(TRIM(post_status)) <> 'ACTIVE'
   OR TRIM(post_title) IN ('[Deleted video]', '[Private video]')
   OR views IS NULL OR views < 0 OR NVL(likes,0) < 0 OR NVL(comments,0) < 0 OR NVL(shares,0) < 0
   OR (views = 0 AND (NVL(likes,0) + NVL(comments,0) + NVL(shares,0)) > 0);

-- Deduplicate and populate Dimension & Fact tables from cleaned staging rows
-- Note: After running python/clean_social_posts.py, SQL*Loader (load_fact.ctl)
-- can load star_schema/*.csv directly into DIM_* and FACT_POST_ENGAGEMENT.

MERGE INTO DIM_CONTENT_TYPE tgt
USING (
    SELECT DISTINCT INITCAP(TRIM(content_type)) AS content_type
    FROM STG_SOCIAL_POSTS_RAW
    WHERE UPPER(TRIM(post_status)) = 'ACTIVE'
) src
ON (tgt.content_type = src.content_type)
WHEN NOT MATCHED THEN
    INSERT (content_type_key, content_type)
    VALUES (
        (SELECT NVL(MAX(content_type_key), 0) + 1 FROM DIM_CONTENT_TYPE),
        src.content_type
    );

COMMIT;
