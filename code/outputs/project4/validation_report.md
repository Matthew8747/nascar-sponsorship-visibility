# Visibility Scoring Model - Validation Report

Generated: 2026-07-25 20:13

## Summary

| Check Category | Passed | Failed | Notes |
|----------------|--------|--------|-------|
| Performance Correlation | 3 | 0 | |
| Event Impact | 3 | 0 | |
| Anomaly Detection | - | 1 anomalies | |

## Detailed Results

### Performance-Visibility Correlation

- finish_visibility_correlation: PASS (r = -0.529)
- wins_visibility_correlation: PASS (r = 0.872)
- laps_visibility_correlation: PASS (r = 0.935)

### Event Impact Validation

- win_impact: PASS
- playoff_impact: PASS
- finish_impact: PASS

### Anomalies Identified

- [LOW] Ally has high score variance (CV = 0.52)

## Recommendation

Model validation PASSED. All directional checks and event validations passed, and no high-severity anomalies were found. The model is ready for ROI efficiency analysis in Step 4.3.
