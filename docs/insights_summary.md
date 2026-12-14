# Executive Insights Summary — YouTube India Trending (`INvideos.csv`)

## 1. Headline KPIs (Cleaned Unique Videos)

- **Unique Active Videos Analyzed**: `16,304` (from `37,352` raw trending snapshots; `20,519` repeat trending rows collapsed, `529` defective rows quarantined)
- **Overall Mean Engagement Rate**: `2.19%` (Median: `0.94%`)
- **Outlier-Excluded Mean Engagement Rate**: `1.56%` (isolating `2,017` viral outliers)
- **Portfolio Volume-Weighted Engagement Rate** (`SUM(Engagements) / SUM(Views)`): `2.47%`

## 2. Best Posting Day & Hour

- **Best Single Posting Day**: **Friday** (`2.30%` mean ER, `1.02%` median ER across `2,694` videos)
- **Best Single Posting Hour (UTC)**: **03:00 UTC** (`3.61%` mean ER, `2.04%` median ER across `686` videos)
- **Best Day × Hour Combination**: **Monday at 03:00 UTC** (`4.95%` mean ER across `85` videos)

### Day-of-Week Performance

| Day | Videos | Mean ER (%) | Median ER (%) |
| --- | ---: | ---: | ---: |
| Friday | 2,694 | 2.30% | 1.02% |
| Sunday | 1,720 | 2.27% | 0.99% |
| Thursday | 2,503 | 2.22% | 0.92% |
| Saturday | 2,419 | 2.19% | 0.93% |
| Monday | 2,246 | 2.15% | 0.88% |
| Tuesday | 2,390 | 2.13% | 0.88% |
| Wednesday | 2,332 | 2.05% | 0.93% |

## 3. Top Content Categories Ranked (by Mean Engagement Rate)

| Rank | Category | Videos | Total Views | Mean ER (%) | Median ER (%) | Weighted ER (%) | Viral Outliers |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | Science & Technology | 300 | 199,386,704 | 10.41% | 7.92% | 13.83% | 166 |
| 2 | Pets & Animals | 1 | 2,490,776 | 8.47% | 8.47% | 9.76% | 1 |
| 3 | Education | 797 | 73,816,757 | 5.68% | 5.76% | 6.61% | 214 |
| 4 | Gaming | 20 | 68,728,039 | 5.06% | 3.77% | 5.61% | 13 |
| 5 | Comedy | 1,114 | 798,799,060 | 5.04% | 4.47% | 5.68% | 303 |
| 6 | Nonprofits & Activism | 69 | 3,929,208 | 3.57% | 3.93% | 3.76% | 2 |
| 7 | Music | 1,213 | 2,448,508,274 | 2.48% | 1.99% | 2.71% | 308 |
| 8 | Autos & Vehicles | 34 | 11,331,023 | 2.28% | 1.31% | 2.71% | 1 |
| 9 | Travel & Events | 4 | 771,631 | 2.19% | 2.17% | 2.55% | 0 |
| 10 | Film & Animation | 521 | 936,896,798 | 2.11% | 1.72% | 2.37% | 118 |
| 11 | People & Blogs | 1,232 | 554,921,583 | 1.96% | 0.74% | 2.23% | 163 |
| 12 | Howto & Style | 478 | 395,218,494 | 1.93% | 1.25% | 2.29% | 81 |
| 13 | Entertainment | 7,546 | 4,337,784,773 | 1.47% | 0.67% | 1.69% | 525 |
| 14 | Sports | 347 | 478,958,707 | 1.45% | 1.00% | 1.60% | 66 |
| 15 | News & Politics | 2,505 | 745,070,411 | 1.11% | 0.76% | 1.36% | 53 |
| 16 | Movies | 2 | 7,724,380 | 0.98% | 0.98% | 1.06% | 1 |
| 17 | Shows | 121 | 78,556,290 | 0.87% | 0.78% | 1.03% | 2 |

## 4. Domain Comparison

| Domain | Videos | Total Views | Mean ER (%) | Median ER (%) |
| --- | ---: | ---: | ---: | ---: |
| News & Education | 3,671 | 1,022,203,080 | 2.91% | 1.05% |
| Entertainment | 10,517 | 8,608,269,575 | 1.99% | 0.89% |
| Lifestyle & Creators | 1,749 | 964,733,507 | 1.97% | 0.94% |
| Sports & Gaming | 367 | 547,686,746 | 1.64% | 1.05% |

## 5. Key Takeaways

1. **Highest-Engagement Category**: `Science & Technology` leads at `10.41%` mean ER (followed by `Pets & Animals` at `8.47%`).
2. **Peak Publishing Window**: `Friday` and `03:00 UTC` deliver the strongest average interaction efficiency.
3. **Outlier & Disabled-Feature Transparency**: Isolating viral outliers and flagging `ratings_disabled` / `comments_disabled` videos prevents baseline averages from being skewed.
