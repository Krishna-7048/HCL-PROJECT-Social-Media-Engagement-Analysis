# Executive Insights Summary — Sports & Entertainment Social Media

## 1. Headline KPIs (Cleaned Dataset)

- **Active Valid Posts Analyzed**: `2,383` (from `2,392` raw rows; `9` quarantined)
- **Overall Mean Engagement Rate**: `5.50%` (Median: `5.16%`)
- **Outlier-Excluded Mean Engagement Rate**: `5.45%` (isolating `42` viral outliers)
- **Portfolio Volume-Weighted Engagement Rate** (`SUM(Engagements) / SUM(Views)`): `6.42%`

## 2. Best Posting Day & Hour

- **Best Single Posting Day**: **Sunday** (`6.86%` mean ER, `6.51%` median ER across `354` posts)
- **Best Single Posting Hour (UTC)**: **19:00 UTC** (`7.98%` mean ER, `7.62%` median ER across `89` posts)
- **Best Day × Hour Combination**: **Friday at 19:00 UTC** (`10.22%` mean ER across `7` posts)

### Day-of-Week Performance

| Day | Posts | Mean ER (%) | Median ER (%) |
| --- | ---: | ---: | ---: |
| Sunday | 354 | 6.86% | 6.51% |
| Saturday | 332 | 6.47% | 6.12% |
| Friday | 324 | 5.85% | 5.55% |
| Thursday | 357 | 5.18% | 4.94% |
| Wednesday | 374 | 4.97% | 4.76% |
| Tuesday | 316 | 4.67% | 4.55% |
| Monday | 324 | 4.49% | 4.19% |

## 3. Top Content Types Ranked (by Mean Engagement Rate)

| Rank | Content Type | Posts | Total Views | Mean ER (%) | Median ER (%) | Weighted ER (%) | Viral Outliers |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | Short Highlight | 635 | 38,520,847 | 7.23% | 6.86% | 9.94% | 8 |
| 2 | Trailer & Teaser | 322 | 39,314,967 | 6.16% | 5.79% | 8.39% | 21 |
| 3 | Match Recap | 478 | 41,628,184 | 5.66% | 5.41% | 7.75% | 13 |
| 4 | Behind the Scenes | 385 | 14,900,908 | 4.95% | 4.66% | 6.78% | 0 |
| 5 | Live Stream Replay | 300 | 19,211,493 | 3.81% | 3.63% | 5.20% | 0 |
| 6 | Podcast Episode | 263 | 7,706,602 | 2.95% | 2.81% | 4.03% | 0 |

## 4. Sports vs Entertainment Domain Comparison

| Domain | Posts | Total Views | Mean ER (%) | Median ER (%) |
| --- | ---: | ---: | ---: | ---: |
| Sports | 1532 | 101,268,826 | 5.62% | 5.31% |
| Entertainment | 851 | 60,014,175 | 5.28% | 4.98% |

## 5. Strategic Recommendations

1. **Prioritize `Short Highlight` & `Trailer & Teaser`**: Highest engagement efficiency (`7.23%` and `6.16%` mean ER).
2. **Schedule tentpole drops on Sunday evenings (19:00 UTC)**: Weekend + prime-time slots deliver significantly stronger engagement intensity than weekday mornings.
3. **Report Median alongside Mean ER**: Viral mega-hits skew mean engagement rates; Power BI slicers include an explicit Viral Outlier toggle so editorial teams can evaluate baseline performance cleanly.
