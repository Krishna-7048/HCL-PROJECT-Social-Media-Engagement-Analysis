# Demo Video Storyboard & Narration Script

> **Preview Asset**: An automated 4-slide visual walkthrough has been rendered to `demo/walkthrough_preview.gif`. Use this script if recording a narrated `.mp4` screen capture (e.g., via OBS Studio or Windows Snipping Tool).

## Runtime Target: 2 Minutes 30 Seconds

### Scene 1 (0:00–0:30) — Problem Statement & Raw Data Defects
- **Visual**: Show `README.md` KPI formula and open `data/raw/social_posts_raw.csv` alongside `docs/data_quality_report.md`.
- **Narration**: *"Sports and entertainment channels publish across Shorts, highlights, trailers, and podcasts—but raw view counts hide engagement quality and uncleaned exports contain deleted posts, duplicate IDs, negative metrics, and zero-view records. Our primary KPI is `(Likes + Comments + Shares) / NULLIF(Views, 0) * 100`."*

### Scene 2 (0:30–1:05) — Python Cleaning & Quarantine Pipeline
- **Visual**: Terminal running `python python/clean_social_posts.py` and displaying `data/cleaned/social_posts_quarantine.csv`.
- **Narration**: *"Running our Python ETL pipeline ingests 2,392 raw rows, deduplicates 3 snapshots, quarantines 3 deleted or private posts, 1 invalid date, 1 negative share anomaly, and 1 corrupted zero-view record, leaving 2,383 validated posts and exporting 5 Kimball star-schema CSVs."*

### Scene 3 (1:05–1:40) — Oracle Star Schema & SQL Verification
- **Visual**: Show `sql/oracle/01_ddl_star_schema.sql`, `03_engagement_queries.sql`, and run `python python/verify_10_posts.py`.
- **Narration**: *"In Oracle SQL, we protect against ORA-01476 divide-by-zero errors with `NULLIF(views, 0)` and compute median vs. mean engagement rates using `PERCENTILE_CONT`. Live cross-verification confirms 10 out of 10 sampled posts—including zero-view and mega-viral outliers—match identically across manual calculation, Python ETL, and SQL."*

### Scene 4 (1:40–2:30) — Interactive Dashboard Slicers, Heatmap & Insights
- **Visual**: Open `dashboard/interactive_dashboard.html` (or `streamlit run dashboard/app.py`), toggle **Exclude Viral Outliers**, filter by **Sports**, inspect the **Day × Hour Heatmap** and **Drill-Down Table**.
- **Narration**: *"On the interactive dashboard, Short Highlights lead all formats at 7.23% mean engagement rate, followed by Trailers & Teasers at 6.16%. Sunday at 19:00 UTC stands out as the peak posting window at 7.98%, while toggling off the 42 viral outliers shifts baseline mean engagement from 5.50% to 5.45%."*
