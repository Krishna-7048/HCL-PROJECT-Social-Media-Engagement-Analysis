-- SQL*Loader Control File for loading cleaned Fact CSV (INvideos.csv ETL output)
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
    post_title                    CHAR(400),
    published_at_utc              TIMESTAMP "YYYY-MM-DD HH24:MI:SS",
    trending_date_iso             CHAR(12),
    views                         INTEGER EXTERNAL,
    likes                         INTEGER EXTERNAL,
    dislikes                      INTEGER EXTERNAL,
    comments                      INTEGER EXTERNAL,
    total_engagements             INTEGER EXTERNAL,
    engagement_rate_pct           DECIMAL EXTERNAL,
    weighted_engagement_rate_pct  DECIMAL EXTERNAL,
    like_ratio_pct                DECIMAL EXTERNAL,
    comments_disabled             "CASE WHEN UPPER(:comments_disabled) = 'TRUE' THEN 'Y' ELSE 'N' END",
    ratings_disabled              "CASE WHEN UPPER(:ratings_disabled) = 'TRUE' THEN 'Y' ELSE 'N' END",
    is_zero_view                  "CASE WHEN UPPER(:is_zero_view) = 'TRUE' THEN 'Y' ELSE 'N' END",
    is_viral_outlier              "CASE WHEN UPPER(:is_viral_outlier) = 'TRUE' THEN 'Y' ELSE 'N' END",
    outlier_reason                CHAR(60),
    post_status                   CHAR(20)
)
