# NASCAR Sponsorship Visibility Scoring Model - Methodology

Version: 1.0
Date: 2026-07-28
Analyst: Matthew

## Executive Summary

This document sets out how visibility scores were calculated for five NASCAR Cup Series sponsors
across the 2024 season, and how those scores were turned into an efficiency ranking using
sponsorship cost estimates. The model combines race performance, media coverage, and social
engagement into one composite visibility score, then divides that score by estimated cost to get
value per dollar. On visibility, FedEx ranks first. On efficiency, Busch Light ranks first.

## 1. Variables and Weights

| Category | Variable | Description | Weight |
|----------|----------|-------------|--------|
| Race Performance | Finish Position | Race finish, inverted so first place scores highest | 28% |
| Race Performance | Laps Led | Laps spent leading the race | 12% |
| Media Coverage | News Weighted Mentions | Quality-adjusted news articles | 30% |
| Social Engagement | Reddit Mentions | r/NASCAR post count | 10% |
| Social Engagement | YouTube Sponsor Views | Views on sponsor-related videos | 10% |
| Special Events | Is Win | Flag for a race win | 6% |
| Special Events | Is Playoff | Flag for a playoff race | 4% |
| Total | | | 100% |

Weights were set by expert judgment informed by the exploratory analysis, not by regression,
because the per-race correlations were weak and there is no labelled visibility outcome to fit
against. Race performance gets the most weight because on-track results drive camera time and
coverage. Media is next because traditional outlets reach the widest audience. Social captures
engaged fans, and the special-event flags pick up the spikes around wins and playoff races.

## 2. Data Sources

| Area | Source | Method |
|------|--------|--------|
| Race results | Racing Reference and Kaggle | Download and clean |
| Reddit | r/NASCAR | PRAW API |
| YouTube | YouTube Data API | Sponsor-related video views |
| News | Sports news sites | Search and tracking with source weighting |
| Cost | Forbes, Sports Business Journal, comparable deals | Estimated ranges with confidence levels |

## 3. Scoring Method

Every variable is normalized to a 0 to 100 scale with min-max normalization. Finish position is
inverted so first place scores highest. YouTube views are log-transformed first to keep a few
very large values from dominating. Win and playoff flags are scaled to 0 or 100.

Each sponsor-race score is the weighted sum of the normalized variables. Season total is the sum
of the weekly scores across all 36 races. Efficiency is the season total divided by the estimated
cost in millions.

## 4. Assumptions and Limitations

| Limitation | Impact | Handling |
|------------|--------|----------|
| Cost figures are estimates | Efficiency ranks could shift with true costs | Tested with low, mid, high ranges |
| Social metrics captured at one point | Values drift over time | Collected in a consistent window |
| Activation and hospitality not measured | Understates full sponsor value | Noted as out of scope |
| Single season | May not generalize | Framed as a 2024 analysis |

## 5. Results

### 5.1 Visibility Ranking

|   Rank | Sponsor     |   Total Visibility |
|-------:|:------------|-------------------:|
|      1 | FedEx       |             1210.8 |
|      2 | NAPA        |             1044.9 |
|      3 | Ally        |              915.2 |
|      4 | McDonald's  |              902.5 |
|      5 | Busch Light |              884   |

### 5.2 Efficiency Ranking (points per $M, mid-cost estimate)

|   Rank | Sponsor     |   Points per $M |   Cost ($M) |
|-------:|:------------|----------------:|------------:|
|      1 | Busch Light |            76.9 |        11.5 |
|      2 | FedEx       |            65.4 |        18.5 |
|      3 | McDonald's  |            64.5 |        14   |
|      4 | Ally        |            57.2 |        16   |
|      5 | NAPA        |            48.6 |        21.5 |

The two tables tell different stories. FedEx wins on total visibility, but the smaller-budget
sponsors move up sharply once cost is taken into account, which is why Busch Light leads on
efficiency. Both views are reported so decision-makers can weigh reach against value.

## 6. Sensitivity

The model was tested under four weight configurations (baseline, performance heavy, media heavy,
and equal weights) and under low, mid, and high cost estimates. Results are in
`sensitivity_analysis.md`. The weight test moved the visibility ranking by at most
0 position(s), and the cost test moved the efficiency ranking
by at most 1 position(s).

## 7. Files

| File | Description |
|------|-------------|
| rankings.csv | Final visibility and efficiency rankings |
| efficiency_rankings.csv | Detailed efficiency table |
| cost_estimates.csv | Cost research table |
| cost_documentation.md | Cost sources and confidence |
| sensitivity_analysis.md | Weight sensitivity results |
| validation_report.md | Model validation from Step 2 |
| visibility_scoring_model.ipynb | Scoring model code |
| cost_estimates.ipynb | Cost, efficiency, and sensitivity code |
