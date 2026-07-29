# Industry Perception Comparison

Generated: 2026-07-25 20:13

## How to read this

This is the manual sanity check. It puts the model ranking next to what we would expect from
each team's on-track season, and notes anywhere the two disagree.

## Model ranking vs expectation

| Rank | Model says | Expected from performance | Match? |
|------|-----------|---------------------------|--------|
| 1 | FedEx (Denny Hamlin) | High. 3 wins and 943 laps led, the most of any tracked team. | Yes |
| 2 | NAPA (Chase Elliott) | High. Best average finish (11.7) and strong, steady media coverage. | Yes |
| 3 | Ally (Alex Bowman) | Middle. 1 win but only 67 laps led, so mostly mid-pack running. | Yes |
| 4 | McDonald's (Bubba Wallace) | Lower. No wins and the weakest average finish (15.3). | Yes |
| 5 | Busch Light (Ross Chastain) | Middle to lower. 1 win and 311 laps led, so a touch low at #5. | Mostly |

## Notes

- The top two, FedEx and NAPA, line up with race performance. FedEx wins on volume of strong
  runs (wins plus laps led), NAPA on consistency and news coverage. Both make sense.
- The one mild surprise is Busch Light at #5. Ross Chastain won a race and led 311 laps, more
  than Ally or McDonald's, yet ranks last. The reason is the weighting: media coverage is 30%
  of the score and social another 20%, and Busch Light drew less news and social attention per
  race than the others. Performance alone would put them higher, but the model is built to
  reward exposure, not just track results, so this is expected behaviour rather than an error.
- No team that clearly underperformed on track ranks near the top, and no strong team ranks at
  the bottom. The ordering passes the smell test.

## Action items

- [x] Fill in actual model rankings
- [x] Compare to expectation from season knowledge
- [x] Document the one discrepancy (Busch Light) and explain it
- [ ] Revisit weights in Step 3 sensitivity analysis to see how much the Busch Light position moves
