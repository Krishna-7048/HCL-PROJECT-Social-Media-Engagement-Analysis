# Star Schema & ER Diagram (`INvideos.csv`)

The analytical warehouse follows a **Kimball Star Schema** centered on `FACT_POST_ENGAGEMENT` (grain: 1 row per unique, data-quality-validated YouTube video), surrounded by 4 conformed dimensions and 1 pipeline audit table.

```mermaid
erDiagram
    DIM_CHANNEL ||--o{ FACT_POST_ENGAGEMENT : "channel_key"
    DIM_CATEGORY ||--o{ FACT_POST_ENGAGEMENT : "category_key"
    DIM_CONTENT_TYPE ||--o{ FACT_POST_ENGAGEMENT : "content_type_key"
    DIM_DATETIME ||--o{ FACT_POST_ENGAGEMENT : "datetime_key"

    FACT_POST_ENGAGEMENT {
        NUMBER post_key PK
        VARCHAR2 post_id UK
        NUMBER channel_key FK
        NUMBER category_key FK
        NUMBER content_type_key FK
        NUMBER datetime_key FK
        VARCHAR2 post_title
        TIMESTAMP published_at_utc
        VARCHAR2 trending_date_iso
        NUMBER views
        NUMBER likes
        NUMBER dislikes
        NUMBER comments
        NUMBER total_engagements
        NUMBER engagement_rate_pct
        NUMBER weighted_engagement_rate_pct
        NUMBER like_ratio_pct
        CHAR comments_disabled
        CHAR ratings_disabled
        CHAR is_zero_view
        CHAR is_viral_outlier
        VARCHAR2 outlier_reason
        VARCHAR2 post_status
    }

    DIM_CHANNEL {
        NUMBER channel_key PK
        VARCHAR2 channel_id UK
        VARCHAR2 channel_name
        VARCHAR2 platform
    }

    DIM_CATEGORY {
        NUMBER category_key PK
        VARCHAR2 domain
        VARCHAR2 subcategory
    }

    DIM_CONTENT_TYPE {
        NUMBER content_type_key PK
        VARCHAR2 content_type UK
    }

    DIM_DATETIME {
        NUMBER datetime_key PK
        DATE published_date
        NUMBER year
        NUMBER quarter
        NUMBER month_num
        VARCHAR2 month_name
        NUMBER day_of_week_num
        VARCHAR2 day_of_week_name
        NUMBER hour_of_day
        VARCHAR2 time_slot
        CHAR is_weekend
    }

    AUDIT_DATA_QUALITY_LOG {
        NUMBER dq_log_id PK
        VARCHAR2 stage
        NUMBER row_count
        NUMBER notes
        TIMESTAMP logged_at
    }
```

## Table Inventory (`INvideos.csv` Run)
- `FACT_POST_ENGAGEMENT`: **16,304 rows** (unique valid videos; `2,017` viral outliers, `407` ratings-disabled)
- `DIM_CHANNEL`: Unique YouTube channels across India Trending
- `DIM_CATEGORY`: **17 domain/category pairs** across `Entertainment`, `News & Education`, `Lifestyle & Creators`, and `Sports & Gaming`
- `DIM_CONTENT_TYPE`: **17 standardized YouTube categories**
- `DIM_DATETIME`: **Hour-grain calendar dimension** (`YYYYMMDDHH`)
- `AUDIT_DATA_QUALITY_LOG`: **7 pipeline stage checkpoints** (`37,352` → `529` quarantined → `20,519` collapsed → `16,304` unique)
