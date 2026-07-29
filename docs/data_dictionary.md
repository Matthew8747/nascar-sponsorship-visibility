
# Data Dictionary: NASCAR Sponsorship ROI Master Dataset

**File**: `data/processed/master_dataset.csv`
**Created**: 2026-07-22
**Records**: 180 sponsor-race combinations (36 races x 5 sponsors)
**Columns**: 22
**Coverage**: 2024 NASCAR Cup Series, races 1-36 (2024-02-19 to 2024-11-10)
**Sponsors**: FedEx, NAPA, McDonald's, Ally, Busch Light

One row = one sponsor at one race. This is the analysis grain for the whole project.

---

## Data Sources

| Source | Type | Collection Method | Rows collected | Rows with data in master |
|--------|------|-------------------|----------------|--------------------------|
| Race Results | Performance | Kaggle / Racing-Reference | 1356 | 180 |
| Reddit | Social media | PRAW + PullPush (r/NASCAR) | 63 | 63 |
| YouTube | Video | YouTube Data API v3 | 180 | 180 |
| News | Traditional media | GNews / search collection | 83 | 83 |

---

## Column Definitions

### Identifier columns

| Column | Type | Description | Example |
|--------|------|-------------|---------|
| `race_number` | integer | Sequential race number in the 2024 season (1-36) | 1 |
| `race_name` | string | Official race name (canonical form) | Daytona 500 |
| `race_date` | date (YYYY-MM-DD) | Date the race was held | 2024-02-19 |
| `sponsor` | string | Season-long primary sponsor (standardized) | FedEx |
| `driver` | string | Driver of that sponsor's car | Denny Hamlin |
| `team` | string | Team fielding the car | Joe Gibbs Racing |
| `merge_key` | string | `race_number` + `_` + `sponsor`; unique per row | 1_FedEx |

### Race performance columns

| Column | Type | Description | Range in data |
|--------|------|-------------|---------------|
| `finish_position` | integer | Final finishing position | 1-40 |
| `laps_led` | integer | Laps spent leading the race | 0-163 |

Notes:
- Lower `finish_position` is better; 1 = race win.
- `laps_led` is an on-track visibility proxy: a car at the front is on camera.

### Reddit exposure columns

| Column | Type | Description | Source |
|--------|------|-------------|--------|
| `reddit_mentions` | integer | r/NASCAR posts mentioning the sponsor in the race window | PRAW / PullPush search |
| `reddit_total_score` | integer | Sum of post upvote scores across those mentions | Post metadata |
| `reddit_avg_score` | float | Mean upvote score per mention | Calculated |
| `reddit_total_comments` | integer | Sum of comment counts across those mentions | Post metadata |
| `reddit_engagement_per_mention` | float | (total_score + total_comments) / mentions | Calculated |

Notes:
- 0 means the search found no mentions. It does not mean data is missing.
- Scores are as at collection time, not as at race time.

### YouTube exposure columns

| Column | Type | Description | Source |
|--------|------|-------------|--------|
| `youtube_total_views` | integer | Views on all race highlight videos for that race | YouTube Data API |
| `youtube_sponsor_videos` | integer | Count of those videos featuring the sponsor or its driver | Title keyword match |
| `youtube_sponsor_views` | integer | Views on the sponsor-relevant videos | YouTube Data API |
| `youtube_sponsor_likes` | integer | Likes on the sponsor-relevant videos | YouTube Data API |
| `youtube_view_share` | float (%) | sponsor_views / total_race_views x 100 | Calculated |

Notes:
- `youtube_total_views` is race-level and therefore identical across the 5 sponsors for a
  given race; `youtube_sponsor_views` is the sponsor-specific figure.
- Observed `youtube_view_share` range: 0.0% to 95.5%.

### News exposure columns

| Column | Type | Description | Source |
|--------|------|-------------|--------|
| `news_total_mentions` | integer | Articles mentioning the sponsor in the race window | News collection |
| `news_primary_mentions` | integer | Articles where the sponsor is the main subject | Classified |
| `news_weighted_mentions` | float | Mentions weighted by outlet tier | Calculated |

Notes:
- Outlet tiers: Tier 1 (ESPN, NASCAR.com) = 1.0, Tier 2 = 0.8, Tier 3 = 0.6, Tier 4 = 0.4.
- Primary vs secondary is based on whether the sponsor drives the headline / lede.
- Search window is the week following each race.

---

## Missing Value Treatment

Every exposure metric uses **0**, never NULL:

| Source | 0 means |
|--------|---------|
| Reddit | No r/NASCAR post mentioning the sponsor was found |
| YouTube | No video featuring the sponsor or driver was found |
| News | No article was found in search |

The dataset contains **no NULL values**. A NULL would have meant "not collected"; that case
does not occur, because collection ran for all 36 races and all 5 sponsors.

---

## How the dataset was built

1. **Base grid**: 36 races x 5 sponsors = 180 rows, taken from the cleaned race results using
   the season-long `Primary_Sponsor` field (not the per-race car livery text, which changes
   week to week and would give FedEx 8 races instead of 36).
2. **Race names**: race results carry no race name, so names were joined from the YouTube
   dataset on `race_number`, then verified by checking `race_date` agreed across sources
   (0 mismatches / 36 races).
3. **Merge**: left joins of Reddit, YouTube and News onto the base, keyed on
   `race_number_sponsor`. Left join preserves the zero-coverage rows, which are themselves a
   finding.
4. **Verification**: every merged value was reconciled row-by-row against its source file
   (0 mismatches), plus targeted spot checks on races 1, 18 and 35.

---

## Known Limitations

1. **Temporal accuracy**: social and video metrics are as at collection time, not race time.
   Later races have had less time to accumulate views and scores.
2. **Reddit coverage is sparse**: 63 of 180 rows have any mention.
3. **News coverage is sparse**: 83 of 180 rows have any article.
4. **Tagging accuracy**: sponsor-to-video association is keyword-based and can miss
   contextual mentions or mis-attribute shared-name terms.
5. **Sponsor attribution**: alternate paint schemes are still credited to the primary sponsor.
6. **Search depth**: news collection is capped per query and skews to English-language outlets.

---

## Example Queries

Filter to one sponsor:

```python
fedex_df = master_df[master_df['sponsor'] == 'FedEx']
```

Find all race wins:

```python
wins = master_df[master_df['finish_position'] == 1]
```

Total season exposure by sponsor:

```python
season_exposure = master_df.groupby('sponsor').agg({
    'reddit_mentions': 'sum',
    'youtube_sponsor_views': 'sum',
    'news_total_mentions': 'sum',
})
```

Compare exposure on wins vs non-wins:

```python
wins = master_df[master_df['finish_position'] == 1]
non_wins = master_df[master_df['finish_position'] > 1]
print(wins['reddit_mentions'].mean(), non_wins['reddit_mentions'].mean())
```

Exposure trend across the season:

```python
weekly = master_df.groupby('race_number').agg({
    'reddit_mentions': 'sum',
    'youtube_total_views': 'sum',
})
weekly.plot()
```

Does on-track visibility track media exposure?

```python
master_df[['laps_led', 'finish_position', 'reddit_mentions',
           'youtube_sponsor_views', 'news_total_mentions']].corr()
```

---

## File Manifest

| File | Location | Description |
|------|----------|-------------|
| `master_dataset.csv` | data/processed/ | Final analysis-ready dataset (180 x 22) |
| `master_dataset_merged.csv` | data/processed/ | Pre-finalization merge output |
| `data_dictionary.md` | docs/ | This document |
| `data_quality_report.md` | docs/ | Validation results |
| `gap_analysis.json` | data/processed/ | Machine-readable limitations |
| `standardization_log.json` | data/processed/ | Format standardization rules |
| `merge_statistics.json` | data/processed/ | Merge operation summary |
| `data_merge_master.ipynb` | code/ | Reproducible build of everything above |

*Last updated: 2026-07-22*
