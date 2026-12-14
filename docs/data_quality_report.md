# Data Quality Report

Generated automatically by `python/clean_social_posts.py`.

## 1. Pipeline Stage Reconciliation

| Stage | Row Count | Notes |
| --- | ---: | --- |
| `01_raw_input` | 2392 | Total rows ingested from raw CSV |
| `02_deduplicated` | 2389 | Removed 3 duplicate post_id rows |
| `03_active_posts_only` | 2386 | Quarantined 3 deleted/private posts |
| `04_valid_timestamps` | 2385 | Quarantined 1 unparseable timestamps |
| `05_valid_metrics` | 2383 | Quarantined 1 negative/null and 1 corrupted zero-view rows |
| `06_final_analytical_ready` | 2383 | Active valid posts (2 valid zero-view, 42 viral outliers) |

## 2. Quarantine Breakdown by Failure Reason

| Quarantine Reason | Count | Handling Policy |
| --- | ---: | --- |
| `DUPLICATE_POST_ID` | 3 | Deduplicated keeping highest-views snapshot |
| `DELETED_OR_UNAVAILABLE_POST` | 3 | Excluded from active KPIs; stored in quarantine |
| `INVALID_PUBLISHED_AT_TIMESTAMP` | 1 | Unparseable timestamp quarantined |
| `NEGATIVE_OR_NULL_METRIC` | 1 | Negative shares/metrics quarantined |
| `CORRUPTED_ZERO_VIEW_WITH_ENGAGEMENTS` | 1 | Zero views with non-zero likes/comments/shares quarantined |

## 3. Standardization & Imputation Audit

- **Content type casing/whitespace standardized**: `120` rows
- **Missing `likes` imputed to `0`**: `1` rows
- **Missing `comments` imputed to `0`**: `1` rows
- **Valid zero-view active posts retained (ER = 0.0000%)**: `2` rows

## 4. Viral Outlier Detection Thresholds (IQR Method)

| Metric | Q1 | Q3 | IQR | Upper Fence | Flagged Outliers |
| --- | ---: | ---: | ---: | ---: | ---: |
| Views (`Q3 + 3.0 * IQR`) | 31,552 | 80,978 | 49,426 | 229,256 | — |
| Engagement Rate % (`Q3 + 2.5 * IQR`) | 3.85% | 6.79% | 2.94% | 14.15% | `42` total |

## 5. Quarantined Sample Records

| `post_id` | `post_status` | `views` | `likes` | `dq_failure_reason` |
| --- | --- | ---: | ---: | --- |
| `POST_00001` | `ACTIVE` | 115075.0 | 5417.0 | `DUPLICATE_POST_ID` |
| `POST_00006` | `ACTIVE` | 31013.0 | 1815.0 | `DUPLICATE_POST_ID` |
| `POST_00026` | `ACTIVE` | 46944.0 | 1380.0 | `DUPLICATE_POST_ID` |
| `POST_DEL_001` | `DELETED` | 12400.0 | 910.0 | `DELETED_OR_UNAVAILABLE_POST` |
| `POST_DEL_002` | `DELETED` | nan | nan | `DELETED_OR_UNAVAILABLE_POST` |
| `POST_DEL_003` | `PRIVATE` | 800.0 | 45.0 | `DELETED_OR_UNAVAILABLE_POST` |
| `POST_00121` | `ACTIVE` | 19270.0 | 930.0 | `INVALID_PUBLISHED_AT_TIMESTAMP` |
| `POST_00089` | `ACTIVE` | 80579.0 | 4392.0 | `NEGATIVE_OR_NULL_METRIC` |
| `POST_ZERO_003` | `ACTIVE` | 0.0 | 18.0 | `CORRUPTED_ZERO_VIEW_WITH_ENGAGEMENTS` |
