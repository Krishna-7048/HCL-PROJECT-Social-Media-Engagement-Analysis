# Star Schema & ER Diagram

The analytical warehouse follows a **Kimball Star Schema** centered on `FACT_POST_ENGAGEMENT` (grain: 1 row per active, data-quality-validated social media post), surrounded by 4 conformed dimensions and 1 pipeline audit table.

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
        NUMBER duration_sec
        NUMBER views
        NUMBER likes
        NUMBER comments
        NUMBER shares
        NUMBER saves
        NUMBER total_engagements
        NUMBER engagement_rate_pct
        NUMBER weighted_engagement_rate_pct
        NUMBER virality_share_rate_pct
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
        VARCHAR2 notes
        TIMESTAMP logged_at
    }
```

## Table Inventory & Cardinality
- `FACT_POST_ENGAGEMENT`: **2,383 rows** (active valid posts; `is_zero_view` = 2 rows, `is_viral_outlier` = 42 rows)
- `DIM_CHANNEL`: **8 channels** across YouTube, YouTube Shorts, and Instagram Reels
- `DIM_CATEGORY`: **7 domain/subcategory pairs** across Sports (Football, Basketball, Cricket, Esports, Athletics) and Entertainment (Film & TV, Music & Live, Comedy & Talk)
- `DIM_CONTENT_TYPE`: **6 standardized content formats**
- `DIM_DATETIME`: **Hour-grain calendar dimension** (`YYYYMMDDHH`) enabling fast Day × Hour heatmap slicing without runtime timestamp parsing
- `AUDIT_DATA_QUALITY_LOG`: **6 pipeline stage checkpoints** reconciling raw (`2,392`) → quarantined (`9`) → analytical (`2,383`)
