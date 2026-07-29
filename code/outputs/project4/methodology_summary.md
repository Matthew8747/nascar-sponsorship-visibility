
# Visibility Scoring Methodology - Stage 1 Summary

## Objective
Combine race performance, social engagement, and media coverage into a single, defensible
0-100 visibility score that ranks NY Racing's tracked sponsors head-to-head.

## Selected variables (7)
| Category (weight) | Variable | Effective weight | Direction |
|---|---|---|---|
| Race performance (40%) | finish_position | 28% | inverse |
| Race performance (40%) | laps_led | 12% | direct |
| Media coverage (30%) | news_weighted_mentions | 30% | direct |
| Social engagement (20%) | reddit_mentions | 10% | direct |
| Social engagement (20%) | youtube_sponsor_views | 10% | direct (log) |
| Special events (10%) | is_win | 6% | binary |
| Special events (10%) | is_playoff | 4% | binary |

Five candidate variables were excluded for redundancy/volatility (see variable_selection.md).

## Normalization
Min-max to 0-100, season-wide scope. finish_position inverted; youtube_sponsor_views
log-transformed before scaling; binary flags mapped 0/1 -> 0/100. (see normalization_spec.md)

## Aggregation
Weekly race scores are **summed** into a Season Total Visibility Score (rewards total exposure
delivered across all 36 races).

## Weighting basis
Expert-judgment / hybrid weights, not regression. EDA correlations between finish position and
downstream visibility were weak (|r| <= 0.11); laps led was the strongest on-track signal
(r = 0.245 with news coverage, p < 0.001). Weak/noisy correlations and the absence of a labelled
outcome make transparent expert weights more defensible than statistical ones. (see weighting_rationale.md)

## Validation preview (2024)
Applying the methodology to the real master dataset produces:

 rank     sponsor  season_total  avg_per_race  best_race
    1       FedEx        1210.8          33.6       77.8
    2        NAPA        1044.9          29.0       68.5
    3        Ally         915.2          25.4       74.8
    4  McDonald's         902.5          25.1       46.4
    5 Busch Light         884.0          24.6       56.4

Top sponsor: **FedEx** (season total 1211). Per-race scores span
2.9-77.8; season totals
884-1211, within the expected range.
Rankings pass the smell test (front-running, better-finishing sponsors rank highest).

## Deliverables produced by this notebook
- variable_selection.md, weighting_rationale.md, normalization_spec.md
- score_variables.json, scoring_config.json
- correlation_matrix_variables.png
- sponsor_visibility_scores_preview.csv, methodology_summary.md

## Next step
Step 2 implements this configuration as the production scoring pipeline and adds ROI /
cost-efficiency metrics and formal sensitivity analysis.
