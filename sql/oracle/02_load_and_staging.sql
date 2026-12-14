-- ============================================================================
-- 02_load_and_staging.sql
-- Staging & Quarantine ETL SQL for INvideos.csv
-- ============================================================================

BEGIN EXECUTE IMMEDIATE 'DROP TABLE STG_INVIDEOS_RAW CASCADE CONSTRAINTS PURGE'; EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE QUARANTINE_SOCIAL_POSTS CASCADE CONSTRAINTS PURGE'; EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF; END;
/

CREATE TABLE STG_INVIDEOS_RAW (
    video_id                VARCHAR2(40),
    trending_date           VARCHAR2(20),
    title                   VARCHAR2(400),
    channel_title           VARCHAR2(200),
    category_id             NUMBER(6),
    publish_time            VARCHAR2(40),
    views                   NUMBER(14),
    likes                   NUMBER(14),
    dislikes                NUMBER(14),
    comment_count           NUMBER(14),
    comments_disabled       VARCHAR2(10),
    ratings_disabled        VARCHAR2(10),
    video_error_or_removed  VARCHAR2(10)
);

CREATE TABLE QUARANTINE_SOCIAL_POSTS (
    post_id            VARCHAR2(40),
    post_title         VARCHAR2(400),
    views              NUMBER(14),
    likes              NUMBER(14),
    dq_failure_reason  VARCHAR2(80),
    quarantined_at     TIMESTAMP(0) DEFAULT SYSTIMESTAMP
);

INSERT INTO QUARANTINE_SOCIAL_POSTS (post_id, post_title, views, likes, dq_failure_reason)
SELECT
    video_id,
    title,
    views,
    likes,
    CASE
        WHEN video_id IS NULL OR TRIM(video_id) = '#NAME?'
            THEN 'CORRUPTED_VIDEO_ID_HASH_NAME'
        WHEN UPPER(TRIM(video_error_or_removed)) = 'TRUE'
            THEN 'DELETED_OR_REMOVED_VIDEO'
        WHEN views IS NULL OR views < 0 OR NVL(likes,0) < 0 OR NVL(dislikes,0) < 0 OR NVL(comment_count,0) < 0
            THEN 'NEGATIVE_OR_NULL_METRIC'
        WHEN views = 0 AND (NVL(likes,0) + NVL(dislikes,0) + NVL(comment_count,0)) > 0
            THEN 'CORRUPTED_ZERO_VIEW_WITH_ENGAGEMENTS'
    END AS dq_failure_reason
FROM STG_INVIDEOS_RAW
WHERE video_id IS NULL
   OR TRIM(video_id) = '#NAME?'
   OR UPPER(TRIM(video_error_or_removed)) = 'TRUE'
   OR views IS NULL OR views < 0 OR NVL(likes,0) < 0 OR NVL(dislikes,0) < 0 OR NVL(comment_count,0) < 0
   OR (views = 0 AND (NVL(likes,0) + NVL(dislikes,0) + NVL(comment_count,0)) > 0);

COMMIT;
