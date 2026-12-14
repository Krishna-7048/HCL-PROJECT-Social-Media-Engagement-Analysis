# Live Verification Report — 10-Post Audit & Cross-Layer Parity

Executed by `python/verify_10_posts.py` against `data/cleaned/star_schema/*.csv` loaded into an in-memory relational SQLite replica of the Oracle Star Schema.

## 1. 10-Post Engagement Rate Verification

| Post ID | Case | Content Type | Views | Likes | Comments | Shares | Manual ER % | Python ETL ER % | SQL ER % | Status |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| `POST_00001` | Standard | Match Recap | 115,075 | 5,417 | 1,211 | 1,008 | 6.6357% | 6.6357% | 6.6357% | **PASS** |
| `POST_00002` | Standard | Podcast Episode | 39,259 | 514 | 95 | 102 | 1.8110% | 1.8110% | 1.8110% | **PASS** |
| `POST_00010` | Standard | Match Recap | 34,409 | 1,527 | 338 | 280 | 6.2338% | 6.2338% | 6.2338% | **PASS** |
| `POST_00050` | Standard | Live Stream Replay | 100,612 | 2,723 | 384 | 476 | 3.5612% | 3.5612% | 3.5612% | **PASS** |
| `POST_00100` | Standard | Match Recap | 47,499 | 2,823 | 546 | 527 | 8.2023% | 8.2023% | 8.2023% | **PASS** |
| `POST_VIRAL_001` | Viral Outlier | Short Highlight | 2,450,000 | 318,500 | 41,200 | 89,300 | 18.3265% | 18.3265% | 18.3265% | **PASS** |
| `POST_VIRAL_002` | Viral Outlier | Trailer & Teaser | 3,820,000 | 420,200 | 58,400 | 112,600 | 15.4764% | 15.4764% | 15.4764% | **PASS** |
| `POST_VIRAL_003` | Viral Outlier | Short Highlight | 1,980,000 | 277,200 | 35,600 | 74,100 | 19.5404% | 19.5404% | 19.5404% | **PASS** |
| `POST_ZERO_001` | Zero Views | Match Recap | 0 | 0 | 0 | 0 | 0.0000% | 0.0000% | 0.0000% | **PASS** |
| `POST_ZERO_002` | Zero Views | Short Highlight | 0 | 0 | 0 | 0 | 0.0000% | 0.0000% | 0.0000% | **PASS** |

## 2. Edge-Case & Cross-Layer Parity Checks

| Check | Expected Outcome | Live Observed Result | Status |
| --- | --- | --- | :---: |
| Zero-View Safe Division | `POST_ZERO_001` & `POST_ZERO_002` return `0.0000%` | Both returned `0.0000%` in Python & SQL (`NULLIF`) | **PASS** |
| Deleted/Private Exclusion | 0 deleted posts in `FACT_POST_ENGAGEMENT`; 3 in quarantine | `0` in fact table, `3` in `social_posts_quarantine.csv` | **PASS** |
| Corrupted Zero-View Quarantine | `POST_ZERO_003` (0 views, 21 eng) quarantined | Quarantined as `CORRUPTED_ZERO_VIEW_WITH_ENGAGEMENTS` | **PASS** |
| Best Posting Day Parity | Python == SQL best day | Both = **Sunday** (`6.8578%`) | **PASS** |
| Best Posting Hour Parity | Python == SQL best hour | Both = **19:00 UTC** (`7.9778%`) | **PASS** |
| Content Type Ranking Parity | Python == SQL 6-type rank order | Exact match: `Short Highlight > Trailer & Teaser > Match Recap > Behind the Scenes > Live Stream Replay > Podcast Episode` | **PASS** |
