# HCL Project: Social Media Engagement Analysis — YouTube India Trending (`INvideos.csv`)

An end-to-end data analytics project (**HCL Project — Social Media Engagement Analysis**) combining **Python ETL & Data Quality Auditing**, **Oracle SQL Star-Schema Modeling**, **Power BI Semantic Modeling**, a **Stage & Stadium Editorial Dashboard** (`Control Room` & `Ink & Paper` themes), and **Automated 10-Video Live Verification** built on **37,352** YouTube India Trending snapshots (`data/raw/INvideos.csv`).

![Walkthrough Preview](demo/walkthrough_preview.gif)

---

## Executive Summary & Verified Findings (`INvideos.csv`)

| Metric / Finding | Verified Result |
| --- | --- |
| **Raw → Unique Clean Videos** | `37,352` raw rows → `16,304` unique active videos (`529` quarantined, `20,519` repeat snapshots collapsed) |
| **Total Views Analyzed** | `11.14 Billion` (`11,142,892,908` views) |
| **Overall Mean / Median ER** | `2.19%` mean / `0.94%` median (`1.56%` baseline excluding `2,017` viral outliers) |
| **Portfolio Weighted ER** | `2.47%` (`SUM(Engagements) / SUM(Views)`) |
| **Best Posting Day** | **Friday** (`2.30%` mean ER, `1.02%` median ER across `2,694` videos) |
| **Best Posting Hour (UTC)** | **03:00 UTC** (`3.61%` mean ER, `2.04%` median ER across `686` videos) |
| **Best Day × Hour Slot** | **Monday 03:00 UTC** (`4.95%` mean ER across `85` videos) |
| **#1 Category Ranked** | **Science & Technology** (`10.41%` mean ER, `300` videos) |
| **Highest-Reach Category** | **Entertainment** (`4.34B` views across `7,546` videos, `1.47%` mean ER) |
| **10-Video Live Audit** | **10 / 10 PASS** (exact parity across Manual Formula, Python ETL & SQL) |

---

## Engagement Rate Formula

$$\text{Engagement Rate (\%)} = \begin{cases} 0.0 & \text{if } \text{Views} = 0 \\ \dfrac{\text{Likes} + \text{Dislikes} + \text{Comments}}{\text{Views}} \times 100 & \text{if } \text{Views} > 0 \end{cases}$$

---

## Key Test Cases & Data Quality Audit

1. **Excel-Corrupted Video IDs**: `518` rows with `#NAME?` / `#VALUE!` `video_id`s quarantined as `CORRUPTED_EXCEL_VIDEO_ID`.
2. **Removed / Deleted Videos**: `11` rows with `video_error_or_removed = True` (e.g. `q8v9MvManKE`) quarantined as `DELETED_OR_REMOVED_VIDEO` and verified absent (`0` rows) from `FACT_POST_ENGAGEMENT`.
3. **Repeat Snapshot Collapse**: `20,519` repeat daily trending rows deduplicated per `video_id` keeping the highest-views snapshot.
4. **Zero-View Safe Division**: `NULLIF(views, 0)` in Oracle SQL and `np.where(views > 0, ..., 0.0)` in Python verified via automated unit tests.
5. **Viral Outliers & Disabled Interactions**: `2,017` viral outliers flagged via IQR fences, and `407` `ratings_disabled` / `592` `comments_disabled` videos retained with explicit flags. See [docs/live_verification_report.md](docs/live_verification_report.md).

---

## Quickstart & Live Verification

```bash
# 1. Run Python ETL cleaning, star-schema export & markdown reporting on INvideos.csv
python python/clean_social_posts.py

# 2. Run 10-video live verification & SQLite star-schema parity checks
python python/verify_10_posts.py

# 3. Rebuild standalone HTML dashboard & demo GIF
python dashboard/build_html_dashboard.py
python demo/generate_demo_walkthrough.py

# 4. Run automated test suite
python -m unittest discover -s tests -v

# 5. Launch live Stage & Stadium dashboard (or open dashboard/interactive_dashboard.html)
python -m streamlit run dashboard/app.py --server.port 8501
```

---

## Repository Structure

```text
├── dashboard/
│   ├── app.py                            # Live Streamlit dashboard (Control Room & Ink & Paper themes)
│   ├── build_html_dashboard.py           # Standalone HTML dashboard builder
│   └── interactive_dashboard.html        # Portable single-file HTML dashboard
├── data/
│   ├── raw/INvideos.csv                  # Excluded from Git (>50 MB); place local raw CSV here
│   └── cleaned/
│       ├── social_posts_cleaned.csv      # 16,304 deduplicated active videos
│       ├── social_posts_quarantine.csv   # 529 quarantined records with failure reasons
│       ├── etl_metrics_summary.json      # Verified summary metrics & rankings
│       ├── benchmark_10_posts.json       # Deterministic 10-video audit IDs
│       └── star_schema/                  # fact_post_engagement & 4 dimension CSVs + audit log
├── demo/
│   ├── generate_demo_walkthrough.py      # Generates walkthrough_preview.gif
│   └── walkthrough_preview.gif           # 4-slide visual walkthrough
├── docs/
│   ├── problem_statement_and_kpis.md     # Problem statement, KPI formulas & edge-case rules
│   ├── data_quality_report.md            # Stage reconciliation & quarantine breakdown
│   ├── insights_summary.md               # Category, domain, and posting-time findings
│   ├── live_verification_report.md       # 10-video audit & SQL parity proof
│   ├── star_schema_er_diagram.md         # Kimball Star Schema Mermaid ER diagram
│   ├── powerbi_dashboard_guide.md        # Power BI Desktop import & DAX guide
│   └── demo_video_script.md              # 2m 30s walkthrough narration script
├── powerbi/
│   ├── SocialMediaEngagement.pbip        # Power BI Project scaffolding
│   ├── dax_measures.dax                  # Production DAX measures
│   └── power_query_m_scripts.pq          # Power Query M star-schema loader
├── python/
│   ├── clean_social_posts.py             # End-to-end ETL, outlier flagging & report generator
│   ├── verify_10_posts.py                # SQLite star-schema replica & 10-video audit
│   └── social_media_cleaning_analysis.ipynb
├── sql/oracle/
│   ├── 01_ddl_star_schema.sql            # Oracle 19c+ DDL & indexes
│   ├── 02_load_and_staging.sql           # Staging & quarantine tables
│   ├── 03_engagement_queries.sql         # Core analytical queries
│   ├── 04_analytical_views.sql           # Power BI ready views
│   ├── 05_test_cases.sql                 # Oracle SQL verification suite
│   └── load_fact.ctl                     # SQL*Loader control file
├── tests/
│   └── test_engagement_pipeline.py       # Automated unit & integration test suite (5 tests)
└── requirements.txt
```

