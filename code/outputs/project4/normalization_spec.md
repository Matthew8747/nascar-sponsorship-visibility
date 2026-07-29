
# Visibility Score: Normalization Specification

## Normalization Method

**Method**: Min-Max Normalization to 0-100 Scale

**Formula**:
- Direct variables: `score = (x - min) / (max - min) * 100`
- Inverse variables: `score = (max - x) / (max - min) * 100`

**Output Range**: 0-100 for all variables

## Variable-Specific Transformations

| Variable | Direction | Pre-Transform | Notes |
|----------|-----------|---------------|-------|
| finish_position | Inverse | None | Position 1 = 100, worst = 0 |
| laps_led | Direct | None | 0 laps = 0, max laps = 100 |
| reddit_mentions | Direct | None | Standard min-max |
| youtube_sponsor_views | Direct | log(x+1) | Log reduces outlier impact |
| news_weighted_mentions | Direct | None | Standard min-max |
| is_win | Direct | x * 100 | Binary: 0 or 100 |
| is_playoff | Direct | x * 100 | Binary: 0 or 100 |

## Normalization Scope

**Scope**: Season-wide (all 36 races for all 5 sponsors)

Min and max values are calculated across the entire dataset, not per-sponsor or per-race. This ensures consistent scoring where a "perfect" performance always = 100.

## Aggregation Method

**Weekly to Season**: Sum

Each sponsor's weekly visibility scores are summed to produce a **Season Total Visibility Score**.

**Theoretical Maximum**: 100 * 36 races = 3,600 points (if perfect score every race)
**Expected Range**: 500-2,000 points (based on EDA variance)

## Edge Case Handling

| Scenario | Handling |
|----------|----------|
| All values identical | Return 50 (middle of scale) |
| Zero values | Treated as valid (0 = no exposure) |
| Negative values | Should not occur; raise error if found |
| Missing values | Should not occur; data validation in Step 2.3 |

## Implementation Reference

The normalization logic will be implemented in `visibility_scoring_model.ipynb` following this specification.
