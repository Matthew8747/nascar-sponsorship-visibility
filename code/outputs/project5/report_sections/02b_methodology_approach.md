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
