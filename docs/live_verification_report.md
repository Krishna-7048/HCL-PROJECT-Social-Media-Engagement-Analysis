# Live Verification Report — `INvideos.csv` (10-Video Audit & SQL Parity)

Executed by `python/verify_10_posts.py` against `data/cleaned/star_schema/*.csv` loaded into an in-memory SQLite replica of the Oracle Star Schema.

## 1. 10-Video Engagement Rate Verification

| Video ID | Case | Category | Views | Likes | Dislikes | Comments | Manual ER % | Python ETL ER % | SQL ER % | Status |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| `FlsCjmMhFmw` | Viral Outlier | Entertainment | 125,432,237 | 2,912,710 | 1,545,017 | 807,558 | 4.1977% | 4.1977% | 4.1977% | **PASS** |
| `6ZfuNTqbHE8` | Viral Outlier | Entertainment | 89,930,713 | 2,606,663 | 53,011 | 347,982 | 3.3444% | 3.3444% | 3.3444% | **PASS** |
| `u9Mv98Gr5pY` | Viral Outlier | Entertainment | 53,822,757 | 1,250,535 | 44,796 | 135,405 | 2.6582% | 2.6582% | 2.6582% | **PASS** |
| `TyYV_h2bXM0` | Viral Outlier | Science & Technology | 1,158,291 | 370,533 | 2,519 | 382,685 | 65.2459% | 65.2459% | 65.2459% | **PASS** |
| `GqCAVnvb3QA` | Viral Outlier | Science & Technology | 921,731 | 252,602 | 2,006 | 295,139 | 59.6429% | 59.6429% | 59.6429% | **PASS** |
| `-0WuM6ctLHg` | Standard | People & Blogs | 333,432 | 4,086 | 161 | 96 | 1.3025% | 1.3025% | 1.3025% | **PASS** |
| `-0mcgX4ro7I` | Standard | Entertainment | 245,666 | 1,169 | 134 | 79 | 0.5626% | 0.5626% | 0.5626% | **PASS** |
| `-34EvVQ9sqo` | Ratings Disabled | News & Politics | 210,740 | 0 | 0 | 43 | 0.0204% | 0.0204% | 0.0204% | **PASS** |
| `-0N9r10xb_0` | Standard | Howto & Style | 133,438 | 1,381 | 208 | 39 | 1.2200% | 1.2200% | 1.2200% | **PASS** |
| `-4CQ-nBEgfs` | Ratings Disabled | Entertainment | 91,579 | 0 | 0 | 28 | 0.0306% | 0.0306% | 0.0306% | **PASS** |

## 2. Edge-Case & Cross-Layer Parity Checks

| Check | Expected Outcome | Live Observed Result | Status |
| --- | --- | --- | :---: |
| Excel `#NAME?`/`#VALUE!` Quarantine | Excel-corrupted IDs quarantined, 0 in fact table | `518` quarantined, `0` in `fact_post_engagement` | **PASS** |
| Removed Videos Exclusion | 11 `video_error_or_removed=True` rows quarantined | `11` quarantined (`q8v9MvManKE` etc.), `0` in fact table | **PASS** |
| Repeat Snapshot Collapse | Multi-day trending rows collapsed to unique videos | `20,519` repeat snapshots collapsed -> `16,304` unique videos | **PASS** |
| Best Posting Day Parity | Python == SQL best day | Both = **Friday** (`2.3008%`) | **PASS** |
| Best Posting Hour Parity | Python == SQL best hour | Both = **03:00 UTC** (`3.6081%`) | **PASS** |
| Category Ranking Parity | Python == SQL 17-category rank order | Exact 17/17 match (`#1 Science & Technology`, `#2 Pets & Animals`) | **PASS** |
