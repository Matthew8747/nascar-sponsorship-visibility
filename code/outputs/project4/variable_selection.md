
# Visibility Score: Variable Selection

## Selected Variables

### Race Performance (2 variables)

1. **Finish Position** (inverted for scoring)
   - *Rationale*: The most direct measure of on-track success. Better finishes (lower numbers) create the exposure opportunity that fans, media, and sponsors react to.
   - *EDA Support*: In our 2024 sample linear correlations with downstream visibility were weak (|r| <= 0.11 with reddit/youtube/news). Finish position is retained on **relevance** grounds, not statistical strength: it is the primary outcome sponsors report to executives.
   - *Note*: Inverted during normalization so 1st place -> 100, worst -> 0.

2. **Laps Led**
   - *Rationale*: Measures race dominance beyond the finish. Leading laps keeps the car (and sponsor logo) at the front of the field on the broadcast.
   - *EDA Support*: The **strongest** on-track signal in our data: r = -0.199 with finish_position, r = +0.245 (p<0.001) with news_total_mentions, r = +0.160 (p<0.05) with youtube_sponsor_views.
   - *Note*: High variance; some races have one dominant leader, others many.

### Social Media (2 variables)

3. **Reddit Mentions**
   - *Rationale*: r/NASCAR is the largest online fan community. Mention count is a clean volume proxy for fan conversation.
   - *EDA Support*: Sparse but interpretable (season mean ~0.5 mentions/race, max 9).
   - *Why not Reddit Score / Engagement?*: reddit_total_score and reddit_engagement_per_mention are near-collinear with each other (r = 0.96) and are easily skewed by a single viral post. Mention count is the cleaner, less gameable signal.

4. **YouTube Sponsor Views**
   - *Rationale*: Views on sponsor-relevant video measure visual brand exposure.
   - *EDA Support*: Non-zero for 55 of 180 sponsor-races; heavy-tailed, so log-transformed before scoring.
   - *Why not Total Views?*: youtube_total_views is a whole-race figure, not sponsor-specific.

### Traditional Media (1 variable)

5. **News Weighted Mentions**
   - *Rationale*: Coverage from tier-1 sources (ESPN, NASCAR.com) should count for more than a regional blog.
   - *EDA Support*: Tracks total mentions almost perfectly (r = 0.99) while adding source-quality nuance.
   - *Why not Total Mentions?*: Near-collinear with weighted (r = 0.99); weighted carries the same signal plus quality weighting.

## Excluded Variables (with rationale)

| Variable | Reason for Exclusion |
|----------|---------------------|
| reddit_total_score | Volatile/gameable; part of the collinear reddit-score cluster (r = 0.96 with engagement_per_mention). reddit_mentions kept as the clean volume signal. |
| reddit_engagement_per_mention | High volatility with sparse mentions; near-collinear with reddit_total_score (r = 0.96). |
| youtube_total_views | Whole-race figure, not sponsor-specific. |
| youtube_view_share | Near-collinear with youtube_sponsor_views (r = 0.91); derivative, adds no new information. |
| news_total_mentions | Near-collinear with news_weighted_mentions (r = 0.99); weighted version preferred. |

## Special Events Flag (Bonus Variables)

In addition to the five core variables, we create binary flags for high-visibility events:
- **is_win**: finish_position == 1 (6 wins across the 5 tracked sponsors in 2024)
- **is_playoff**: race_number >= 27

*Rationale*: These events generate disproportionate visibility spikes that a purely linear combination of the core metrics under-counts, so they receive a small dedicated bonus weight.
