# NASCAR Sponsorship Visibility Analysis
## Final Report for NY Racing

Prepared by: Matthew
Date: 2026-07-29
Version: 1.0

## Table of Contents

1. Executive Summary
2. Methodology (2.1 Data Sources, 2.2 Sponsor Selection, 2.3 Scoring Model, 2.4 Validation, 2.5 Limitations)
3. Analysis Findings (3.1 EDA, 3.2 Visibility Results, 3.3 Efficiency, 3.4 Sensitivity)
4. Recommendations (4.1 Primary, 4.2 Alternative, 4.3 Scenarios, 4.4 Next Steps, 4.5 Framework)
5. Appendices

Figures referenced in this report live alongside it in `outputs/project4/` and `outputs/project5/`:
correlation_matrix_variables.png, weekly_visibility_scores.png, sponsor_dashboard.png,
efficiency_scatter.png, sensitivity_analysis.png, scenario_comparison.png.


---

# Executive Summary

## Situation

NY Racing is weighing which NASCAR Cup Series sponsors to pursue for the coming season. Five
primary sponsors are on the table, each on a different car and at a different price point.

## Complication

Sponsorship decisions in the sport are usually made on relationships and instinct. There is no
standard way to compare partners on the exposure they actually deliver, and deal values are
confidential, so a fair side-by-side comparison has not been possible.

## Question

Which of these sponsors delivers the best visibility for the money, and which should NY Racing
prioritize?

## Answer

Across 5 sponsors and 36 races, FedEx delivered the most total visibility
(1211 points) while Busch Light delivered the best value
(76.9 points per million dollars). We recommend FedEx as the
primary target because it is the only sponsor that ranks in the top three on both exposure and
value. Busch Light is the alternative when budget is the priority, and NAPA is the option when
maximum brand exposure outweighs cost.

## Scope and Approach

- Scope: 5 primary sponsors across 36 races of the 2024 season, 180 sponsor-race records.
- Method: a composite 0 to 100 visibility score combining race performance (40%), media coverage (30%), social engagement (20%), and special events (10%), then divided by estimated cost to give efficiency.

## Key Findings

1. On-track results drive the ranking. FedEx led on the strength of 3 wins and the most laps led of any tracked car, and that flowed through to media and social exposure.
2. The best value is not the biggest name. Busch Light had the lowest total visibility but the best value per dollar, because its estimated cost is the lowest in the field.
3. The ranking is robust. Under four different weightings the visibility order did not change at all, and the efficiency order held within one position across the cost range.

## Top-Line Results

| Metric | Leader | Value |
|--------|--------|-------|
| Highest visibility | FedEx | 1211 points |
| Best efficiency | Busch Light | 76.9 pts/$M |
| Visibility range | All sponsors | 884 to 1211 points |
| Efficiency range | All sponsors | 48.6 to 76.9 pts/$M |

## Recommendations in Brief

- Primary: FedEx (Denny Hamlin, Joe Gibbs Racing). Best overall, top three on both exposure and value. Estimated $18.5M.
- Alternative: Busch Light (Ross Chastain, Trackhouse Racing). Best value per dollar at the lowest cost. Estimated $11.5M.
- Premium option: NAPA (Chase Elliott, Hendrick Motorsports). Near-top exposure via the most popular driver, at the highest cost. Estimated $21.5M.

## Important Caveat

Sponsorship costs are estimates drawn from industry reporting, since exact figures are
confidential. Efficiency rankings depend on those estimates, so they were stress tested across a
low to high cost range and held up. See Section 2.5 for the full limitations.

For methodology see Section 2, for findings see Section 3, and for recommendation rationale see
Section 4.

---

# Section 2: Methodology

## 2.1 Data Sources

The analysis draws on four data categories for the 2024 NASCAR Cup Series season.

### Race Performance

| Source | Data | Collection |
|--------|------|-----------|
| Kaggle NASCAR dataset | Race results | Direct download |
| Racing Reference | Validation | Cross-check |

Fields: race name, date, driver, team, finish position, laps led. The dataset was checked against
Racing Reference, had no missing races for the tracked sponsors, and sponsor identity was assigned
from each car's primary livery.

### Social Media

| Source | Data | Tool |
|--------|------|------|
| Reddit r/NASCAR | Post mentions | PRAW API |
| YouTube | Video views and likes | YouTube Data API |

### News Coverage

News mentions were counted and weighted by source quality: tier 1 outlets such as ESPN and
NASCAR.com count for more than regional blogs. This gives the `news_weighted_mentions` variable.

### Cost Estimates

| Source | Data | Reliability |
|--------|------|-------------|
| Forbes NASCAR coverage | Sponsorship valuations | Medium-high |
| Sports Business Journal | Deal reporting | High |
| Team and sponsor releases | Partnership context | Medium |

Exact costs are confidential, so every cost figure is an estimate with a stated confidence level.

## 2.2 Sponsor Selection

Five primary sponsors were analyzed, chosen for full-season primary status, clear livery for
attribution, and a mix of team tiers.

| Sponsor | Team | Driver | Team tier |
|---------|------|--------|-----------|
| FedEx | Joe Gibbs Racing | Denny Hamlin | Top |
| NAPA | Hendrick Motorsports | Chase Elliott | Top |
| Ally | Hendrick Motorsports | Alex Bowman | Top |
| McDonald's | 23XI Racing | Bubba Wallace | Mid to top |
| Busch Light | Trackhouse Racing | Ross Chastain | Mid |

---

## 2.3 Visibility Scoring Model

The model combines seven variables in four categories into a single 0 to 100 score per
sponsor-race. It answers one question: how much visibility did this sponsor get?

| Category | Weight | Variables (effective weight) | Rationale |
|----------|--------|------------------------------|-----------|
| Race performance | 40% | Finish position (28%), laps led (12%) | On-track success drives camera time |
| Media coverage | 30% | News weighted mentions (30%) | Traditional media has the widest reach |
| Social engagement | 20% | Reddit mentions (10%), YouTube views (10%) | Active fan engagement |
| Special events | 10% | Wins (6%), playoff races (4%) | Wins and playoffs spike exposure |

Weights were set by expert judgment rather than regression. The per-race correlations between
finish position and downstream visibility were weak (see Section 3.1) and there is no labelled
"true visibility" outcome to fit against, so transparent judgment weights are more defensible than
a fragile statistical fit. The weighting was then stress tested (Section 3.4).

### Normalization

Every variable is scaled to 0 to 100 with min-max normalization. Finish position is inverted so
first place scores highest. YouTube views are log-transformed first to stop a few huge values from
dominating. Win and playoff flags map to 0 or 100.

### Score and efficiency

- Weekly score = sum of (normalized value times effective weight).
- Season total = sum of the weekly scores across all 36 races.
- Efficiency = season total divided by estimated cost in millions.

Theoretical maximum is 100 points per race times 36 races, which is
3,600 points. The observed season totals ran from 884 to
1211.

## 2.4 Validation

The model was validated three ways.

1. Face validity: do sponsors on winning, front-running cars rank higher? They do.
2. Directional checks at the season level: better average finish, more wins, and more laps led all line up with higher visibility (correlations of -0.53, 0.87, and 0.94 across the five sponsors).
3. Sensitivity: the weights and the cost estimates were both varied to test stability (Section 3.4).

---

## 2.5 Assumptions and Limitations

### Assumptions

| Assumption | Implication | Handling |
|------------|-------------|----------|
| Social metrics proxy fan engagement | Reddit and YouTube do not capture the full audience | Treated as proxies, not absolutes |
| Cost estimates are close to reality | Efficiency depends on them | Tested across a low to high range |
| 2024 patterns are representative | May not carry to other seasons | Framed as a single-season analysis |
| News search captures relevant coverage | Some mentions may be missed | Consistent method across sponsors |

### Known Limitations

1. Cost uncertainty. Exact deal values are confidential, so efficiency could shift if the true costs differ. Tested with low, mid, and high estimates; the order held within one position.
2. Proxy metrics. True visibility cannot be measured directly, so mentions, views, and finishing positions stand in for it. These are the same kinds of proxies industry platforms use.
3. Single season. The analysis covers 2024 only and should be revalidated on more seasons before a major, long-term commitment.
4. Point-in-time social data. Social metrics are a snapshot from the collection window, not live figures.
5. Activation not measured. Hospitality and business-to-business value are real parts of a deal but cannot be measured from public data, so this is a visibility analysis, not a full ROI model.

### What This Analysis Can and Cannot Tell You

| Can tell you | Cannot tell you |
|--------------|-----------------|
| Relative visibility of the five sponsors | Whether sponsorship is a good investment overall |
| Which sponsor gives the most visibility per estimated dollar | The actual, confidential deal costs |
| How race performance relates to visibility | Whether 2024 visibility predicts future seasons |
| Which events generate the most visibility | How visibility converts to sponsor sales |

---

# Section 3: Analysis Findings

## 3.1 EDA Insights

At the individual race level, the link between finishing position and downstream visibility was
weak. Finish position correlated with Reddit mentions at only 0.04, with YouTube views at -0.01,
and with news mentions at -0.10, none of them significant.

The strongest single signal was laps led, which correlated with news coverage at 0.245
(p < 0.001) and with YouTube views at 0.16 (p < 0.05). In plain terms, leading laps, not just
finishing well, is what shows up in coverage.

The exploratory work also flagged three pairs of near-duplicate variables (correlations above
0.9), which is why the model keeps only one from each pair: Reddit mentions rather than the score
cluster, sponsor-specific YouTube views rather than view share, and weighted news mentions rather
than the raw count.

See `correlation_matrix_variables.png` for the full matrix.

## 3.2 Visibility Score Results

| Rank | Sponsor | Total visibility | What drove it |
|------|---------|------------------|---------------|
| 1 | FedEx | 1211 | 3 wins and the most laps led of any tracked car |
| 2 | NAPA | 1045 | Best average finish and steady news coverage |
| 3 | Ally | 915 | Solid mid-pack running, one win |
| 4 | McDonald's | 902 | No wins, lower exposure |
| 5 | Busch Light | 884 | One win, less media and social attention |

FedEx led the field at 1211 points, about
16% ahead of NAPA. The
gap from second to fifth is narrow, so below FedEx this is a close race. See
`weekly_visibility_scores.png` and `sponsor_dashboard.png`.

## 3.3 Efficiency Analysis

| Rank | Sponsor | Visibility | Est. cost | Efficiency (pts/$M) |
|------|---------|-----------|-----------|---------------------|
| 1 | Busch Light | 884 | $11.5M | 76.9 |
| 2 | FedEx | 1211 | $18.5M | 65.4 |
| 3 | McDonald's | 902 | $14.0M | 64.5 |
| 4 | Ally | 915 | $16.0M | 57.2 |
| 5 | NAPA | 1045 | $21.5M | 48.6 |

Cost flips the story. Busch Light had the lowest total visibility but the best value at
76.9 points per million, because it is the cheapest deal in the
field. NAPA had the second-most visibility but the worst value, because it is the most expensive.
FedEx is the balance point: near the top on both. See `efficiency_scatter.png`.

## 3.4 Sensitivity Analysis

Weight sensitivity: the model was rescored under four weightings (baseline 40/30/20/10,
performance heavy 50/25/15/10, media heavy 30/40/20/10, and equal weights 25/25/25/25). Every
sponsor held the same rank in all four. The visibility order does not depend on the weighting
choice. See `sensitivity_analysis.png`.

Cost sensitivity: efficiency was recomputed with the low and high cost estimates. Ranks moved by
at most one position. Busch Light stayed the value leader and NAPA stayed last across the whole
range.

Together these say the ranking is robust and can be defended without hedging.

---

# Section 4: Recommendations

## 4.1 Primary Recommendation: FedEx

FedEx (Denny Hamlin, Joe Gibbs Racing) is the best overall sponsorship target.

Why:
1. It is the only sponsor in the top three on both visibility and efficiency, so it holds up to both the marketing and the finance view of the deal.
2. It led the field in total visibility on the back of 3 wins and the most laps led of any tracked car.
3. It still returned 65.4 points per million, second only to Busch Light, so the value case is strong.

Key metrics: visibility 1211 (rank 1), efficiency
65.4 pts/$M (rank 2), estimated cost $18.5M.

Risks: it is the priciest of the three recommendations, and its visibility leans on wins, which do
not repeat reliably. Confirm the deal value and watch early-season form.

## 4.2 Alternative Recommendation: Busch Light

Best for a budget-constrained or ROI-first decision.

Busch Light (Ross Chastain, Trackhouse Racing) returned the most visibility per dollar in the
field, 76.9 pts/$M, at the lowest estimated cost,
$11.5M. The trade-off is the lowest total exposure of the five, so
it is a value play rather than a reach play.

## 4.3 Strategic Scenarios

| Scenario | Sponsor | Visibility | Efficiency | Investment |
|----------|---------|-----------|-----------|-----------|
| A. Maximize visibility | FedEx | 1211 | 65.4 | $18.5M |
| B. Maximize efficiency | Busch Light | 884 | 76.9 | $11.5M |
| C. Balanced | FedEx | 1211 | 65.4 | $18.5M |

Choosing maximum visibility (FedEx) over maximum efficiency (Busch Light) buys about
37% more exposure,
while Busch Light delivers about
18% better value per dollar.
That gap is the decision. See `scenario_comparison.png`.

## 4.4 Next Steps

1. Immediate: shortlist FedEx and Busch Light for outreach.
2. Short term: get real cost quotes to replace the estimates before any commitment.
3. Medium term: revalidate on one or two more seasons before a long-term deal.

## 4.5 Decision Framework

The same seven-step process can be reused for any future sponsor: collect race data, gather
visibility metrics, compute the composite score, research cost estimates, compute efficiency, run
the sensitivity test, then make the recommendation.

---

# Section 5: Appendices

## Appendix A: Final Rankings

| sponsor     |   total_visibility |   visibility_rank |   cost_mid |   efficiency |   efficiency_rank |
|:------------|-------------------:|------------------:|-----------:|-------------:|------------------:|
| FedEx       |             1210.8 |                 1 |       18.5 |         65.4 |                 2 |
| NAPA        |             1044.9 |                 2 |       21.5 |         48.6 |                 5 |
| Ally        |              915.2 |                 3 |       16   |         57.2 |                 4 |
| McDonald's  |              902.5 |                 4 |       14   |         64.5 |                 3 |
| Busch Light |              884   |                 5 |       11.5 |         76.9 |                 1 |

## Appendix B: Efficiency Detail

| sponsor     | team                 | driver        |   total_visibility |   cost_mid |   efficiency |   cost_per_point |   efficiency_rank |
|:------------|:---------------------|:--------------|-------------------:|-----------:|-------------:|-----------------:|------------------:|
| Busch Light | Trackhouse Racing    | Ross Chastain |              884   |       11.5 |         76.9 |            13008 |                 1 |
| FedEx       | Joe Gibbs Racing     | Denny Hamlin  |             1210.8 |       18.5 |         65.4 |            15279 |                 2 |
| McDonald's  | 23XI Racing          | Bubba Wallace |              902.5 |       14   |         64.5 |            15513 |                 3 |
| Ally        | Hendrick Motorsports | Alex Bowman   |              915.2 |       16   |         57.2 |            17482 |                 4 |
| NAPA        | Hendrick Motorsports | Chase Elliott |             1044.9 |       21.5 |         48.6 |            20576 |                 5 |

## Appendix C: Model Weights

| Variable | Category | Effective weight |
|---|---|---|
| Finish position | Race performance | 28% |
| Laps led | Race performance | 12% |
| News weighted mentions | Media coverage | 30% |
| Reddit mentions | Social engagement | 10% |
| YouTube sponsor views | Social engagement | 10% |
| Win flag | Special events | 6% |
| Playoff flag | Special events | 4% |


## Appendix D: Code

| Notebook | Purpose |
|---|---|
| EDA.ipynb | Variable selection and scoring design |
| visibility_scoring_model.ipynb | Scoring implementation and validation |
| cost_estimates.ipynb | Cost, efficiency, and sensitivity |
| reccomendations_1.ipynb | Sponsor selection, briefs, scenarios |
| summary.ipynb | This report |


---

End of report.