# WO-03 numerical regression

The read-only verifier independently parsed the authorized local workbook and checked all 50 baseline observations, 200 repeat/method case comparisons, and 48 aggregate rows across bank and overall partitions. It recomputed case-level ADP, sum ratios, positive-ratio geometric means and inclusion counts, distribution statistics and classification counts. The workbook is screened out of GitHub publication, so workbook-to-derived verification requires authorized local access. The published author-generated data and results support the downstream checks.

| Result | Repeat 1 | Repeat 2 |
|---|---:|---:|
| V2 external summed area reduction | 23.53% | 23.52% |
| V2 external area wins | 39/50 | 39/50 |
| Gross positive / regressions / net area | 272,941 / 4,370 / 268,571 | 272,835 / 4,370 / 268,465 |
| Top-three share of gross area savings | 59.24% | 59.26% |
| V2 external summed ADP ratio | 0.863 | 0.863 |
| V2 external geometric-mean ADP ratio | 1.065 | 1.066 |
| V2 external lower area/higher delay | 38/50 | 38/50 |
| V2 against V1 summed area reduction | 22.6% | 22.6% |
| V2 against R10.0 summed area reduction | 14.4% | 14.4% |
| V2 against R10.0 summed runtime ratio | 2.20 | 2.14 |

The remaining V2 external area/delay quadrants contain 1 lower/lower, 1 higher/lower and 10 higher/higher cases in each repeat. Baseline totals independently reproduce Stage 1 area/delay/ADP/runtime-ms 651944 / 1053 / 40702637 / 14223.781 and Stage 2 489440 / 982 / 26774412 / 13377.097. Each positive-ratio geometric mean uses 25 observations per stage or 50 overall.

The 400 matched observations agree with the canonical archive on stage/repeat/case/method, measured weighted area, circuit delay and synthesis time, and recorded status. Extracted PDF text matches all 50 course-table rows and all 100 four-method rows, including limits and displayed values. The archived exhaustive check is 100/100 for V2. The other matched solvers have evaluator evidence. Baseline runtime comparisons remain descriptive.

The original report verifier rechecked separate historical cohorts and calculations, including 50 cases per repeat in the older three-method comparison, the 50-case first-repeat R8.6 factorial and R9.1 comparisons, and 100 case-repeat observations per R10.1 policy. The two earlier integration snapshots use separate 50-case comparisons. Timing evidence retains the 168/168 development, 55/56 four-bank validation and 28/28 post-freeze groups. The latter two groups comprise 72 generated networks and 12 repeated controls. Seed 711413, case 003, still has delay 28 at target 27. The documented generating witness reaches 27.

[Full-precision regression data and historical verifier output](WO03_VALIDATION.json).
