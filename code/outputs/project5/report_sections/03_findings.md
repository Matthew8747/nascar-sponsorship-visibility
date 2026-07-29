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
