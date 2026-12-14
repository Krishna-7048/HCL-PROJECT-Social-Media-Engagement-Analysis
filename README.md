# Social Media Engagement Analysis — Sports & Entertainment

An industry-grade data analytics project combining **Python ETL & Data Quality Auditing**, **Oracle SQL Star-Schema Modeling**, **Power BI Semantic Modeling & Interactive Dashboards**, and **Automated 10-Post Live Verification**.

![Walkthrough Preview](demo/walkthrough_preview.gif)

---

## Executive Summary & Verified Findings

| Metric / Finding | Verified Result |
| --- | --- |
| **Raw → Cleaned Records** | `2,392` raw rows → `2,383` active valid posts (`9` quarantined) |
| **Overall Mean / Median Engagement Rate** | `5.50%` mean / `5.16%` median (`5.45%` baseline excluding 42 viral outliers) |
| **Portfolio Weighted Engagement Rate** | `6.42%` (`SUM(Engagements) / SUM(Views)`) |
| **Best Posting Day** | **Sunday** (`6.86%` mean ER, `6.51%` median ER across `354` posts) |
| **Best Posting Hour (UTC)** | **19:00 UTC** (`7.98%` mean ER, `7.62%` median ER across `89` posts) |
| **Best Day × Hour Slot** | **Friday 19:00 UTC** (`10.22%` mean ER) |
| **#1 Content Type Ranked** | **Short Highlight** (`7.23%` mean ER, `6.86%` median ER) |
| **#2 Content Type Ranked** | **Trailer & Teaser** (`6.16%` mean ER, `39.3M` views, `21` viral hits) |
| **10-Post Live Audit** | **10 / 10 PASS** (exact parity across Manual Formula, Python ETL & SQL) |

---

## Engagement Rate Formula

$$\text{Engagement Rate (\%)} = \begin{cases} 0.0 & \text{if } \text{Views} = 0 \text{ (valid zero-view post)} \\ \dfrac{\text{Likes} + \text{Comments} + \text{Shares}}{\text{Views}} \times 100 & \text{if } \text{Views} > 0 \end{cases}$$

---

## Repository Structure

```text
├── data/
│   ├── generate_raw_dataset.py              # Deterministic Sports & Entertainment raw dataset generator
│   ├── raw/social_posts_raw.csv             # 2,392 raw posts with embedded DQ & edge-case anomalies
│   └── cleaned/
│       ├── social_posts_cleaned.csv         # 2,383 analytics-ready posts
│       ├── social_posts_quarantine.csv      # 9 quarantined rows with failure reasons
│       ├── etl_metrics_summary.json         # Machine-readable verified KPI summary
│       └── star_schema/                     # Normalized DIM_* and FACT_* CSVs
├── python/
│   ├── clean_social_posts.py                # Production cleaning, outlier detection, star-schema export & reporting
│   ├── social_media_cleaning_analysis.ipynb # Jupyter notebook walkthrough
│   └── verify_10_posts.py                   # Live 10-post & SQLite parity verification engine
├── sql/oracle/
│   ├── 01_ddl_star_schema.sql               # Oracle 19c+ Star Schema DDL + constraints + indexes
│   ├── 02_load_and_staging.sql              # Staging, quarantine & MERGE load logic
│   ├── load_fact.ctl                        # SQL*Loader control file
│   ├── 03_engagement_queries.sql            # Engagement rate, Day/Hour ranking, Content Type ranking queries
│   ├── 04_analytical_views.sql              # Power BI ready VW_PBI_* views
│   └── 05_test_cases.sql                    # Zero views, deleted posts, viral outliers & 10-post checks
├── powerbi/
│   ├── SocialMediaEngagement.pbip           # Power BI Project scaffolding
│   ├── power_query_m_scripts.pq             # Power Query (M) ingestion scripts
│   └── dax_measures.dax                     # Production DAX measures
├── dashboard/
│   ├── app.py                               # Live Streamlit dashboard (slicers, heatmap, drill-down)
│   ├── build_html_dashboard.py              # Standalone HTML dashboard builder
│   └── interactive_dashboard.html           # Zero-dependency browser-ready interactive dashboard
├── demo/
│   ├── generate_demo_walkthrough.py         # Animated GIF generator
│   └── walkthrough_preview.gif              # Rendered 4-slide KPI & verification walkthrough
├── docs/
│   ├── problem_statement_and_kpis.md
│   ├── star_schema_er_diagram.md
│   ├── data_quality_report.md
│   ├── insights_summary.md
│   ├── live_verification_report.md
│   ├── powerbi_dashboard_guide.md
│   └── demo_video_script.md
└── tests/
    └── test_engagement_pipeline.py          # Automated unittest suite (5/5 passing)
```

---

## Quickstart & Live Verification

```bash
# 1. Regenerate raw dataset (optional; already generated)
python data/generate_raw_dataset.py

# 2. Run Python ETL cleaning, star-schema export & markdown reporting
python python/clean_social_posts.py

# 3. Run 10-post live verification & SQLite star-schema parity checks
python python/verify_10_posts.py

# 4. Run automated test suite
python -m unittest discover -s tests -v

# 5. Launch live Streamlit dashboard (or open dashboard/interactive_dashboard.html directly)
streamlit run dashboard/app.py
```

---

## Key Test Cases Verified

1. **Zero Views**: `POST_ZERO_001` and `POST_ZERO_002` return `0.0000%` engagement rate safely without divide-by-zero errors; `POST_ZERO_003` (`0` views with `18` likes) is quarantined as `CORRUPTED_ZERO_VIEW_WITH_ENGAGEMENTS`.
2. **Deleted / Private Posts**: `POST_DEL_001`, `POST_DEL_002`, and `POST_DEL_003` are quarantined (`DELETED_OR_UNAVAILABLE_POST`) and verified absent (`0` rows) from `FACT_POST_ENGAGEMENT`.
3. **Outlier Viral Posts**: `POST_VIRAL_001` (`18.33%` ER), `POST_VIRAL_002` (`15.48%` ER), and `POST_VIRAL_003` (`19.54%` ER) are flagged (`is_viral_outlier = TRUE`) and isolatable via dashboard slicer.
4. **10-Post Audit**: See [docs/live_verification_report.md](docs/live_verification_report.md) for the complete 10-post verification matrix.

---

## Environment Notes & Manual Finalization Steps
- **Power BI `.pbix`**: Power BI Desktop is not installed in this environment, so `.pbip` project metadata, M scripts, DAX measures, and live Streamlit/HTML dashboards are included; open Power BI Desktop following [docs/powerbi_dashboard_guide.md](docs/powerbi_dashboard_guide.md) to save `.pbix`.
- **Oracle Database**: SQL scripts target Oracle 19c+ syntax; live SQL execution parity was verified via an in-memory SQLite relational replica (`python/verify_10_posts.py`).
- **GitHub Remote**: Local Git repository is initialized and committed; run `gh auth login && gh repo create social-media-engagement-analysis --public --source=. --push` to publish to GitHub.
