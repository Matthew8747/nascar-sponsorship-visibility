# Sensitivity Analysis Results

Generated: 2026-07-28 20:28

## Summary

The visibility scoring model was tested under four weight configurations to see whether the
sponsor rankings depend on the weighting choice.

| Scenario | Performance | Media | Social | Events |
|----------|-------------|-------|--------|--------|
| Baseline | 40% | 30% | 20% | 10% |
| Performance Heavy | 50% | 25% | 15% | 10% |
| Media Heavy | 30% | 40% | 20% | 10% |
| Equal Weights | 25% | 25% | 25% | 25% |

## Rank Stability

| sponsor     |   min_rank |   max_rank |   rank_range |
|:------------|-----------:|-----------:|-------------:|
| Ally        |          3 |          3 |            0 |
| Busch Light |          5 |          5 |            0 |
| FedEx       |          1 |          1 |            0 |
| McDonald's  |          4 |          4 |            0 |
| NAPA        |          2 |          2 |            0 |

## Weight Impact vs Baseline

| scenario          |   total_rank_changes |   max_rank_change |   sponsors_affected |
|:------------------|---------------------:|------------------:|--------------------:|
| performance_heavy |                    0 |                 0 |                   0 |
| media_heavy       |                    0 |                 0 |                   0 |
| equal_weights     |                    0 |                 0 |                   0 |

## Conclusion

The model is robust. Rankings are stable across the weight configurations tested. The relative visibility of sponsors does not depend on reasonable weighting choices, so the conclusions can be defended to stakeholders.

## Recommendations

1. Use the baseline weights (40/30/20/10) for the headline analysis.
2. Report the stability finding alongside the rankings so the reader knows they were stress tested.
3. If a stakeholder has a strong view on weighting, show the ranking under that scenario too.
