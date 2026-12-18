# BP3: qualifying-to-race conversion, 2015-2026

**Pole position wins 55.3% of races, but a front-row start is worth far more than the pole itself: 78.5% of all races were won from P1 or P2, and grid advantage falls off sharply after fourth.**

The analysis covers 256 Grands Prix and 5,207 driver entries from the f1db results export (`data/f1db-races-race-results.csv`). It was run on the grid slots 1 to 20 that the MongoDB pipelines select. Every figure below is reproduced by `analysis_bp3.py`, and the dashboard (`dashboard/qualifying_to_race_dashboard.png`) matches it.

![Dashboard](dashboard/qualifying_to_race_dashboard.png)

## Key numbers

| Measure | Value |
| --- | ---: |
| Races analysed | 256 |
| Pole win rate (141 of 255 starts) | 55.3% |
| Second-place win rate (60 of 256 starts) | 23.4% |
| Races won from P1 or P2 | 78.5% (201 of 256) |
| Races won from the top three | 88.3% (226 of 256) |
| Largest recovery | +19 (Verstappen, 2026 Sao Paulo, 21st to 2nd) |

## 1. Question, data and method

**Business question:** how effectively do front-row starters convert a qualifying position into a race result?


| Item | Value |
| --- | --- |
| Source file | `f1db-races-race-results.csv`, one document per driver per race |
| Seasons and races | 2015 to 2026, 256 races |
| Driver entries | 5,207 |
| Entries analysed | 4,994 (`gridPositionNumber` between 1 and 20) |
| Entries excluded | 213: 147 with no grid number (pit-lane starts) and 66 beyond slot 20 |
| Classified finish | `positionNumber` is not null. Retirements, disqualifications and non-starts have null |
| Win | `positionNumber = 1` |
| Podium | classified and `positionNumber <= 3` |

Pipelines for the four dashboard metrics are in `pipelines/bp3_*.json`. "Starts" are grid-slot starts, so P1 has 255 and not 256: in the 2021 round 5 race the qualifying pole-sitter (Leclerc) had no grid number, and in 2022 round 21 the pole-sitter (Magnussen) started 8th after a penalty. Grid position is used throughout, not qualifying position.

## 2. Results by grid position

| Grid | Starts | Classified | Win rate | Podium rate | Avg finish |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 255 | 236 | 55.3% | 82.0% | 1.97 |
| 2 | 256 | 243 | 23.4% | 71.5% | 3.26 |
| 3 | 256 | 234 | 9.8% | 53.5% | 4.06 |
| 4 | 256 | 231 | 3.9% | 36.3% | 4.48 |
| 5 | 256 | 223 | 1.6% | 17.6% | 5.89 |
| 6 | 256 | 228 | 2.0% | 12.5% | 6.45 |
| 7 | 253 | 229 | 0.4% | 7.5% | 7.66 |
| 8 | 255 | 212 | 0.4% | 2.7% | 8.38 |
| 9 | 256 | 216 | 0.4% | 2.0% | 8.86 |
| 10 | 253 | 213 | 1.6% | 3.2% | 9.72 |

Slots 11 to 20 are in `results/grid_position_summary.csv`. None wins more than 2 races in 12 seasons (14th has 2, 17th and 19th have 1 each; the rest have none).

![Win and podium rate by grid](charts/bp3_01_win_podium_by_grid.png)

## 3. Findings and inference

**1. Pole is a clear but not decisive advantage.** Pole converts to a win 55.3% of the time (141 of 255; 95% interval 49.2% to 61.3%) against 23.4% from P2 (60 of 256; 18.7% to 29.0%). The gap is statistically significant (chi-square 53.0, p < 0.001). Inference: pole more than doubles the win chance relative to second, but 45% of poles are still lost.

**2. Winning is concentrated at the front.** 201 of 256 races (78.5%) were won from P1 or P2, and 226 (88.3%) from the top three. Only 16 winners started below fifth. The median winning grid slot is 1. Inference: qualifying matters more than race-day recovery for the win, and the probability drops by about half at each step from P1 to P3.

**3. The podium window is wider than the win window.** Podium rate is 82.0% from pole and 71.5% from P2, and is still 36.3% from P4. From P8 onwards it is 3.2% or lower. Inference: qualifying in the top four keeps a podium realistic, while outside the top seven it is rare.

**4. Reliability costs the front row less than the midfield.** 92.5% of pole starts and 94.9% of P2 starts end classified, against 77.9% to 85.5% from P11 to P20. P3 to P5 (87% to 91%) fall between. Inference: front-runners lose fewer results to retirements and first-lap incidents, so part of the front-row edge is reliability and clean air, not only speed.

**5. Average finish needs care.** Average finish is 1.97 from pole and 3.26 from P2. This average covers classified finishes only, so it excludes retirements and flatters lower grid slots (P20 averages 14.2). It should be read with the classified rate, not alone.

![Average finish](charts/bp3_02_avg_finish_vs_grid.png)

**6. Pole conversion varies a lot by season.** It ranged from 38.1% (2019) to 66.7% (2025), with 2015, 2016, 2020, 2023, 2025 and 2026 at 59% to 67%. Inference: conversion depends on how dominant the leading car is in a given year, so the 55.3% average hides distinct regimes. With 17 to 24 poles a season, single-season differences are noisy.

![Pole win rate by season](charts/bp3_03_pole_win_rate_by_season.png)

**7. Large recoveries are rare but real.** The largest net gain is +19 (Verstappen, 2026 round 20, São Paulo, 21st to 2nd). Four more recoveries reached +18. Position gained is grid minus finish, so it measures net change and not the number of overtakes.

## 4. Issue found in the supplied MongoDB code

The four pipelines you supplied are identical: each returns all metrics for every grid slot. The dashboard shows four separate charts, so `pipelines/` has one pipeline per metric.

The podium stage is `{ $lte: ["$positionNumber", 3] }`. In MongoDB's comparison order, null sorts below every number, so a retirement (null position) counts as a podium. Run as pasted, it returns an inflated podium rate:

| Grid | Podium rate as pasted | Correct |
| ---: | ---: | ---: |
| 1 | 89.4% | 82.0% |
| 2 | 76.6% | 71.5% |
| 10 | 19.0% | 3.2% |
| 20 | 23.8% | 1.7% |

The dashboard values (82.0% and 71.5%) are the correct ones, so it was not built from that stage as written. The fix, used in `pipelines/bp3_02_podium_rate_by_grid.json`, is `{ $and: [ { $ne: ["$positionNumber", null] }, { $lte: ["$positionNumber", 3] } ] }`. I checked this by reproducing the pipeline logic in `analysis_bp3.py`; I did not run it against a live MongoDB.

![Podium rate bug](charts/bp3_04_podium_rate_null_bug.png)

## 5. Limitations

- The results are descriptive. They show association between grid slot and result, not cause: faster cars both qualify higher and win more.
- Average finish uses classified finishes only (survivorship effect).
- Grid slots beyond 20 and pit-lane starts are excluded, as in the pipelines. This drops 213 entries, including the +19 recovery, which started 21st. The dashboard's "+19" is taken from the full file.
- Sprint races are not included.
- The 2026 season has 23 races in the file and is treated as complete.

## 6. Recommendations

1. Treat a front-row start as the main driver of the win probability, but plan for the 45% of poles that are not converted.
2. Weigh qualifying performance together with race reliability: front-row cars finish classified more often than midfield cars.
3. Compare conversion by season or team before using the 55.3% average as a benchmark.

## 7. Conclusions

1. Qualifying in the front row is the strongest single predictor of a win: 78.5% of races are won from P1 or P2.
2. Pole alone is worth 55.3%, so strategy, reliability and first-lap events still decide almost half of the races.
3. Podium chances fade quickly after P4, and midfield starters carry a 15% to 22% chance of not being classified.
4. For further analysis, split by era or by team to separate car performance from grid effect.
