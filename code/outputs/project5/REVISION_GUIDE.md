# NASCAR Sponsor Visibility Project: Revision Guide

Stage-by-stage walkthrough of how the whole project was done, with the numbers and decisions you need to defend it.

## 0. The whole thing in four sentences

You measured how much exposure five NASCAR sponsors got in 2024, combined race results, social media, and news into one 0 to 100 visibility score, divided by estimated cost to get value per dollar, and stress tested it so the ranking holds up. FedEx wins on raw exposure, Busch Light wins on value. You recommend FedEx overall, Busch Light if budget is tight. Everything is documented so it survives scrutiny.

## The five sponsors

| Sponsor | Driver | Team |
|---|---|---|
| FedEx | Denny Hamlin | Joe Gibbs Racing |
| NAPA | Chase Elliott | Hendrick Motorsports |
| Ally | Alex Bowman | Hendrick Motorsports |
| McDonald's | Bubba Wallace | 23XI Racing |
| Busch Light | Ross Chastain | Trackhouse Racing |

# Project 2: Data Collection and Cleaning

Goal: build one clean table, master_dataset.csv = 180 rows (5 sponsors times 36 races), 22 columns.

## Race results
Source: Kaggle 2024 Cup Series dataset, cross-checked against Racing Reference. Pulled finish position and laps led per car per race. Bug fixed: the first pass read team from the per-race sponsor text field, which produced 357 bogus teams. Fix: use the Team Owner field (20 real owners) with an owner to team-name map.

## Reddit (r/NASCAR): the deviation story
The brief said use PRAW (the official API). It failed twice.
1. PRAW / official API: Reddit's 2023 to 2025 API changes rate-limit and 403 unauthenticated historical search, so a season-wide pull was impossible.
2. RSS / Atom fallback (kept as an audit trail): reachable without auth and proved the search terms worked, but returns only title, author, date, and link. No score, no comments, capped near 25 results per query. Produced 425 raw posts, only 43 inside 2024, covering 22 of 36 races.
3. PullPush archive API (the one that shipped): community successor to Pushshift, supports exact epoch date windows and returns real score and comment counts. Restored every required column with real values.
Lesson to quote: documented the deviation, kept the failed attempts as an audit trail, chose reproducibility over a broken instruction.

## YouTube: the data-quality catch
First pass searched per race and saved 354 videos. Two silent bugs found in audit:
- Off-year contamination: YouTube relevance ignores the year in the query. The raw file had a 2019 Daytona reel with 12.3M views, and 139 of 354 videos were published outside 2024 (some in 2025 to 2026, after the season). That reel alone inflated Daytona views by about 50 percent.
- Tagging too narrow: matched driver surname against the title only. Official titles are generic (2024 Daytona 500 Highlights), so only 17 of 354 videos got tagged and 164 of 180 rows came out as zeros.
Fixes: keep a video only if published in a per-race window (race day minus 1 to race day plus 30) so 176 were kept across all 36 races; and match title AND description across several signal types. The later log transform tames the remaining skew.

## News coverage: the deviation story
The brief wanted 180 manual incognito Google searches, hand-logged. You automated it via Google News RSS, keeping the exact protocol: same query template, race-week plus 7-day window, first-10-results rule, Primary / Secondary / Passing classification, and source-tier table. Honest limitation: RSS gives headline, publisher, and date only, no article body, so Secondary could not be judged as written; an operational rule was used instead. Tier weighting: Tier 1 (ESPN, NASCAR.com) = 3, Tier 2 = 2, Tier 3 = 1, giving news_weighted_mentions. Reason to deviate: reproducibility, since 180 manual searches drift with personalization and fatigue.

## Merge
Joined race, Reddit, YouTube, and news on a merge_key (race number plus sponsor) into 180 rows with zero missing values for the tracked sponsors.

# Project 3: Exploratory Data Analysis

Goal: understand the data before modelling.
- Correlation analysis: at the individual-race level the links are weak. Finish position vs Reddit 0.04, vs YouTube -0.01, vs news -0.10, none significant. The strongest single signal is laps led: r = 0.245 with news (p < 0.001) and 0.16 with YouTube (p < 0.05).
- Takeaway that shaped Project 4: correlations this weak cannot support regression-based weights, which justified expert-judgment weights.
- Multicollinearity: three near-duplicate pairs (r above 0.9): reddit_total_score with engagement_per_mention (0.96), youtube_sponsor_views with view_share (0.91), news_total with news_weighted (0.99). Keep one from each pair.

# Project 4: The Scoring Model

## Stage 1: Design (EDA.ipynb)
Variable selection used three tests: relevance, independence, reliability. Kept 5 core variables plus 2 event flags, and dropped the 5 redundant or volatile ones using the real multicollinearity numbers.

Final 7 variables and effective weights:

| Category | Weight | Variables (effective weight) |
|---|---|---|
| Race performance | 40% | Finish position (28%), laps led (12%) |
| Media coverage | 30% | News weighted mentions (30%) |
| Social engagement | 20% | Reddit mentions (10%), YouTube views (10%) |
| Special events | 10% | Win flag (6%), playoff flag (4%) |

Normalization: min-max to 0 to 100. Finish position inverted so first place scores 100. YouTube views log(x+1) before scaling to tame the heavy tail. Binary flags map to 0 or 100. Scope is season-wide, so min and max span the whole dataset and a perfect performance always equals 100.

Aggregation: sum the weekly scores into a season total, which rewards total exposure across all 36 races. Theoretical maximum is 100 times 36 = 3,600.

Weighting basis to defend: expert judgment, not regression, because correlations were weak and there is no labelled visibility outcome to fit against.

## Stage 2: Implementation and Validation (visibility_scoring_model.ipynb)
Modular functions: normalize_min_max, normalize_log_scale, normalize_binary, calculate_visibility_score, calculate_season_totals. A verify_scoring_formula function walks one row by hand and confirms it equals the stored score, which is the audit trail for any number.

Validation, three kinds:
- Directional (season level, across the 5 sponsors): better average finish r = -0.53, more wins r = 0.87, more laps led r = 0.94. All pass.
- Event: wins score above non-wins, playoffs above regular races, top-5 above bottom-20. All pass.
- Anomaly: one low-severity flag (Ally has high week-to-week variance). No overflow or negative scores.

Season totals: FedEx 1210.8, NAPA 1044.9, Ally 915.2, McDonald's 902.5, Busch Light 884.0.

## Stage 3: Cost, Efficiency, Sensitivity (cost_estimates.ipynb)
Cost estimates (confidential in reality, so ranges plus confidence): FedEx 18.5M, NAPA 21.5M, Ally 16M, McDonald's 14M, Busch Light 11.5M.

Efficiency = visibility divided by cost in millions: Busch Light 76.9, FedEx 65.4, McDonald's 64.5, Ally 57.2, NAPA 48.6. Cost flips the ranking, which is the headline insight.

Sensitivity, the robustness proof:
- Weights: four configs (baseline 40/30/20/10, performance-heavy 50/25/15/10, media-heavy 30/40/20/10, equal 25/25/25/25). Every sponsor kept its exact rank (range 0).
- Cost: low, mid, and high estimates moved efficiency by at most one position. Busch Light stayed first, NAPA stayed last.

# Project 5: Recommendations, Report, Presentation

## Stage 1: Recommendations (reccomendations_1.ipynb)
Multi-criteria screen scored visibility 40, efficiency 40, consistency 20 (standard deviation of the weekly score, inverted). Took the top 3 by visibility and top 3 by efficiency. Overlap: top-3 visibility (FedEx, NAPA, Ally) intersect top-3 efficiency (Busch Light, FedEx, McDonald's) equals FedEx only. Selections: Primary FedEx (the only overlap), Secondary Busch Light (value), Alternative NAPA (premium exposure). Not recommended: Ally (no standout) and McDonald's (no wins, low exposure). Produced 3 recommendation briefs plus 3 scenarios (max visibility to FedEx, max efficiency to Busch Light, balanced to FedEx via lowest combined rank).

## Stage 2: Final Report (summary.ipynb)
Uses the SCQA structure (Situation, Complication, Question, Answer) from Minto's Pyramid Principle, so decision-makers get the answer first. Sections: executive summary, methodology (data, model, validation, limitations), findings (EDA, visibility, efficiency, sensitivity), recommendations, appendices. Output: final_report.md plus a polished Word report with six charts.

## Stage 3: Presentation (presentation.ipynb)
A 10-slide arc following the 3-slides-per-5-minutes rule, about 13 minutes. Uses action titles that state the takeaway, not the topic. Presentation-quality charts at 200 DPI with the recommended sponsor highlighted, speaker notes as the script, and an anticipated-questions document.

# The six numbers to memorize

| Fact | Number |
|---|---|
| Dataset | 5 sponsors times 36 races = 180 rows |
| Visibility leader | FedEx, 1,211 |
| Value leader | Busch Light, 76.9 pts/$M |
| Weight split | 40 / 30 / 20 / 10 |
| Weight robustness | rank change 0 across 4 configs |
| Reach vs value gap | FedEx about 37% more exposure, Busch Light about 18% better value |

# The three attacks a reviewer will make, and your answers

1. Weak correlations, is the model meaningful? Correct at the race level, which is exactly why the weights are expert judgment not regression. At the season level it validates strongly (r 0.53 to 0.94) and the ranking is weight-invariant.
2. Made-up costs. Estimates with stated confidence. The efficiency order held across the full low-to-high cost range, so conclusions do not depend on exact figures.
3. You ignored the brief (PRAW, manual news). Every deviation is documented with a reason, the failed attempts are kept as an audit trail, and the brief's protocol was preserved. Reproducibility over a broken instruction.
