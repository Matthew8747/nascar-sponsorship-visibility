
# Visibility Score: Weighting Rationale

## Overall Philosophy

The weighting scheme prioritizes **on-track performance and media exposure** because:

1. On-track results determine visibility opportunity (better finishes = more camera time)
2. Traditional media still reaches the largest audience for NASCAR content
3. Social engagement, while valuable, represents a subset of total audience

## Why expert-judgment (hybrid) weights, not statistical weights?

Our EDA found only **weak linear correlations** between finish position and downstream
visibility in the 2024 sample (|r| <= 0.11), and laps led was the strongest single on-track
signal (r = 0.245 with news coverage, p < 0.001). With no labelled "true visibility" outcome
and weak/noisy correlations, regression-derived weights would be unstable and hard to defend.
We therefore use a **transparent expert-judgment scheme** grounded in domain reasoning and
the relative ordering the EDA did show, then stress-test it via sensitivity analysis (Substep 4.3.3).

## Category Rationale

### Race Performance (40%)

*Why 40%?* Race performance is the foundation of sponsorship value: a sponsor on a winning car
gets far more exposure than one mid-pack. It is the outcome sponsors actually report to executives.

**Variable breakdown:**
- **Finish position (70%)**: The primary outcome metric (wins, top-5s, top-10s).
- **Laps led (30%)**: Captures race dominance and was the strongest EDA signal; a car that leads 100 laps but finishes 5th still earned substantial TV time.

### Media Coverage (30%)

*Why 30%?* Traditional media (ESPN, NBC Sports, NASCAR.com) still reaches the largest total audience.

**Variable breakdown:**
- **Weighted mentions (100%)**: Source-quality weighting; an ESPN mention outweighs a local blog.

### Social Engagement (20%)

*Why 20%?* Social media captures engaged fans - a valuable but smaller audience than passive TV viewers.

**Variable breakdown:**
- **Reddit mentions (50%)**: Largest dedicated fan community; volume proxy for conversation.
- **YouTube sponsor views (50%)**: Visual brand exposure in the 18-34 demographic.

### Special Events (10%)

*Why 10%?* Wins and playoff races generate disproportionate spikes the linear core under-counts.

**Variable breakdown:**
- **Wins (60%)**: A win generates 3-5x normal visibility.
- **Playoffs (40%)**: Higher stakes and viewership.

## Design Decisions

### Why not equal weights?

Equal weights (14.3% each) would treat a Reddit mention as equally important as a race win and
ignore the hierarchy of performance vs. social.

### Why not data-driven weights from regression?

Would require a labelled visibility outcome (none exists), be sensitive to the small/noisy sample,
and be harder to explain to stakeholders. The hybrid approach is transparent and defensible.

## Sensitivity Testing

Alternative configurations to be tested in Substep 4.3.3:
- Higher performance weight (50/25/15/10)
- Higher media weight (30/40/20/10)
- Equal category weights (25/25/25/25)

If rankings shift materially under alternatives, we flag the sensitivity in the methodology.
