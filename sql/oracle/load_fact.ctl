-- SQL*Loader Control File for loading cleaned Fact CSV into Oracle
-- Usage:
--   sqlldr userid=analytics/password@ORCLPDB1 control=sql/oracle/load_fact.ctl log=load_fact.log

OPTIONS (SKIP=1, ERRORS=50, DIRECT=TRUE)
LOAD DATA
INFILE 'data/cleaned/star_schema/fact_post_engagement.csv'
TRUNCATE INTO TABLE FACT_POST_ENGAGEMENT
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    post_key                      INTEGER EXTERNAL,
    post_id                       CHAR(40),
    channel_key                   INTEGER EXTERNAL,
    category_key                  INTEGER EXTERNAL,
    content_type_key              INTEGER EXTERNAL,
    datetime_key                  INTEGER EXTERNAL,
    post_title                    CHAR(300),
    published_at_utc              TIMESTAMP "YYYY-MM-DD HH24:MI:SS",
    duration_sec                  INTEGER EXTERNAL,
    views                         INTEGER EXTERNAL,
    likes                         INTEGER EXTERNAL,
    comments                      INTEGER EXTERNAL,
    shares                        INTEGER EXTERNAL,
    saves                         INTEGER EXTERNAL,
    total_engagements             INTEGER EXTERNAL,
    engagement_rate_pct           DECIMAL EXTERNAL,
    weighted_engagement_rate_pct  DECIMAL EXTERNAL,
    virality_share_rate_pct       DECIMAL EXTERNAL,
    is_zero_view                  "CASE WHEN UPPER(:is_zero_view) = 'TRUE' THEN 'Y' ELSE 'N' END",
    is_viral_outlier              "CASE WHEN UPPER(:is_viral_outlier) = 'TRUE' THEN 'Y' ELSE 'N' END",
    outlier_reason                CHAR(60),
    post_status                   CHAR(20)
)
