# Demo Video Storyboard & Narration Script (`INvideos.csv`)

> **Preview Asset**: An automated 4-slide visual walkthrough has been rendered to `demo/walkthrough_preview.gif`.

## Runtime Target: 2 Minutes 30 Seconds

### Scene 1 (0:00–0:30) — Problem Statement & Raw Data Defects
- **Visual**: Show `README.md` KPI formula and open `data/raw/INvideos.csv` alongside `docs/data_quality_report.md`.
- **Narration**: *"YouTube India Trending exports contain 37,352 snapshots with repeat trending-day rows, 518 Excel-corrupted #NAME? and #VALUE! IDs, 11 removed videos, and disabled ratings flags. Our Engagement Rate formula is `(Likes + Dislikes + Comments) / NULLIF(Views, 0) * 100`."*

### Scene 2 (0:30–1:05) — Python Cleaning & Quarantine Pipeline
- **Visual**: Terminal running `python python/clean_social_posts.py` and showing `data/cleaned/social_posts_quarantine.csv`.
- **Narration**: *"Our Python ETL pipeline quarantines 529 defective rows, collapses 20,519 repeat trending snapshots into 16,304 unique active videos across 17 YouTube categories, and exports Kimball star-schema CSVs."*

### Scene 3 (1:05–1:40) — Oracle Star Schema & 10-Video Verification
- **Visual**: Show `sql/oracle/01_ddl_star_schema.sql`, `03_engagement_queries.sql`, and run `python python/verify_10_posts.py`.
- **Narration**: *"Oracle SQL uses `NULLIF(views, 0)` for zero-view safety and `PERCENTILE_CONT` for skew-resistant medians. Live cross-verification confirms 10 out of 10 sampled videos and all 17 categories match identically across Manual Formula, Python ETL, and SQL."*

### Scene 4 (1:40–2:30) — Stage & Stadium Interactive Dashboard
- **Visual**: Open `http://localhost:8501` (or `dashboard/interactive_dashboard.html`), switch between **Control Room** (Dark) and **Ink & Paper** (Light) themes, inspect the **Bento Gauge & Domain Duel**, **24-Hour Broadcast Clock**, **Viral Box-Office Ticket Stubs**, and **10-Post Audit**.
- **Narration**: *"Science & Technology leads efficiency at 10.41% mean ER while Entertainment dominates reach at 4.34 billion views. Friday and 03:00 UTC stand out as the peak engagement window across 11.14 billion total views."*
