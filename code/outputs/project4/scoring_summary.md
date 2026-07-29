# Visibility Scoring Model - Implementation Summary

Generated: 2026-07-25 20:13

## Model Configuration

### Category Weights
| Category | Weight |
|----------|--------|
| Race Performance | 40% |
| Media Coverage | 30% |
| Social Engagement | 20% |
| Special Events | 10% |

### Variable Weights
| Variable | Effective Weight |
|----------|-----------------|
| Finish Position | 28% |
| Laps Led | 12% |
| News Weighted Mentions | 30% |
| Reddit Mentions | 10% |
| YouTube Sponsor Views | 10% |
| Wins | 6% |
| Playoffs | 4% |

## Score Statistics

| Metric | Value |
|--------|-------|
| Mean Weekly Score | 27.54 |
| Std Dev | 12.85 |
| Min Weekly Score | 2.87 |
| Max Weekly Score | 77.77 |

## Season Rankings (Preview)

| sponsor     |   total_visibility |   visibility_rank |
|:------------|-------------------:|------------------:|
| FedEx       |             1210.8 |                 1 |
| NAPA        |             1044.9 |                 2 |
| Ally        |              915.2 |                 3 |
| McDonald's  |              902.5 |                 4 |
| Busch Light |              884   |                 5 |

## Files Generated

- scored_dataset.csv: full dataset with visibility scores
- season_totals.csv: season summary by sponsor
- weekly_scores.csv: week-by-week scores
- weekly_visibility_scores.png: visualization
