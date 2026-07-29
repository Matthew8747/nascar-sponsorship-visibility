
# Hypotheses for Visibility Scoring Model

## Priority 1: Core Model Components

### H1: Performance-Visibility Relationship
**Hypothesis:** Each position improvement (e.g., P10 to P5) increases visibility by approximately X%.
**Evidence:** Scatter plot shows clear negative trend; correlation = [value]
**Model implication:** Finish position should be weighted at ~40% of total score

### H2: Win Bonus Effect
**Hypothesis:** Race wins generate [X]x more visibility than top-5 non-wins
**Evidence:** Win multiplier calculated as [value]x
**Model implication:** Add discrete bonus for wins (not just position weight)

## Priority 2: Modifiers and Adjustments

### H3: Playoff Multiplier
**Hypothesis:** Playoff races generate [X]% more visibility than regular season
**Evidence:** Comparison shows [playoff_vis] vs [regular_vis]
**Model implication:** Apply 1.[X] multiplier to playoff race scores

### H4: Channel Weighting
**Hypothesis:** Reddit mentions are [more/less] predictable from performance than YouTube
**Evidence:** R-squared values: Reddit = [value], YouTube = [value]
**Model implication:** Weight Reddit at [X]%, YouTube at [Y]%

## Priority 3: Sponsor-Specific Factors

### H5: Team Tier Effect
**Hypothesis:** Top-tier team sponsors receive [X]% baseline visibility regardless of results
**Evidence:** Bottom-performing races for top teams still show high visibility
**Model implication:** Consider baseline offset for team tier

## Hypotheses to Test in Project 4

1. [ ] H1: Performance-visibility relationship (linear regression)
2. [ ] H2: Win bonus quantification
3. [ ] H3: Playoff multiplier validation
4. [ ] H4: Channel weight optimization
5. [ ] H5: Team tier baseline (if data supports)
