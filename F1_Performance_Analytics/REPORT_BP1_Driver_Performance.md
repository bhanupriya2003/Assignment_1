# BP1: driver performance, 2015-2026

**Lewis Hamilton leads Max Verstappen by 103.0 Grand Prix points (3,725.5 to 3,622.5) despite fewer wins, but the lead comes entirely from the first six seasons: Hamilton is +1,130 in 2015-2020 and Verstappen is +1,027 since 2021.**

The analysis covers 256 Grands Prix and 5,207 driver entries from the f1db export (`data/f1db-races-race-results.csv`). Every number below is reproduced by `analysis_bp1.py`, and matches the presentation slide.

## 1. Question and method

**Business question:** which drivers delivered the most scoring over 2015-2026, and is a win count a good enough measure of driver performance?

| Metric | Definition |
| --- | --- |
| GP points | Sum of `points` in the race-results file |
| Starts | Number of result rows for the driver (entries) |
| Points per start | GP points divided by starts |
| Top-10 rate | Classified finishes at position 10 or better, divided by starts |
| DNF rate | Rows with `positionText = "DNF"`, divided by starts. Disqualifications, non-starts and non-classified (NC) are not counted |

The MongoDB pipeline is `pipelines/bp1_driver_performance.json`. Its `$and` guard on `positionNumber` keeps null finishes out of the podium and top-10 counts: in MongoDB, null sorts below every number, so `$lte` alone would count retirements.

## 2. Results

![Top 10 drivers by points](charts/bp1_01_top10_points.png)

| Driver | Starts | GP points | Wins | Podiums | Points per start | Top-10 rate | DNF rate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Lewis Hamilton | 255 | 3,725.5 | 73 | 139 | 14.61 | 92.2% | 4.7% |
| Max Verstappen | 256 | 3,622.5 | 76 | 141 | 14.15 | 83.6% | 12.5% |
| Charles Leclerc | 196 | 1,816.0 | 9 | 56 | 9.27 | 77.6% | 11.7% |
| Valtteri Bottas | 232 | 1,598.0 | 10 | 61 | 6.89 | 54.7% | 13.8% |
| Lando Norris | 175 | 1,595.0 | 14 | 51 | 9.11 | 80.0% | 6.9% |
| Sebastian Vettel | 161 | 1,480.0 | 14 | 56 | 9.19 | 69.6% | 9.3% |
| Sergio Perez | 230 | 1,397.0 | 6 | 35 | 6.07 | 65.7% | 10.0% |
| Carlos Sainz Jr | 255 | 1,268.5 | 4 | 29 | 4.97 | 60.4% | 15.7% |
| George Russell | 175 | 1,213.0 | 8 | 33 | 6.93 | 60.0% | 9.7% |
| Daniel Ricciardo | 188 | 1,052.0 | 5 | 24 | 5.60 | 56.4% | 14.4% |

## 3. Findings and inference

**1. Two drivers are far ahead of the rest.** Hamilton and Verstappen each score about 14 points per start, about 1.5 times the next best (Leclerc, 9.27). Hamilton's total is more than double the third-placed driver's (3,725.5 against 1,816.0). Inference: over this window, scoring at the top is concentrated in two drivers.

**2. Wins alone rank the top two the wrong way round.** Verstappen has 76 wins to Hamilton's 73 and two more podiums (141 to 139), yet 103.0 fewer points. Hamilton has 21 more top-10 finishes (235 to 214) on one fewer start. Inference: a driver who scores in nearly every race accumulates more than one who wins slightly more but scores less often.

**3. Reliability explains much of the consistency gap.** Verstappen retired (DNF) 32 times against Hamilton's 12, a DNF rate of 12.5% against 4.7%. Across the top ten, points per start correlates with top-10 rate at 0.90 and with DNF rate at -0.57. Inference: finishing in the points matters more for scoring than winning rate, but with 10 drivers this is a descriptive pattern and not a strong statistical claim.

![Points per start vs DNF rate](charts/bp1_03_ppstart_vs_dnf.png)

**4. The overall lead is an era effect.** Hamilton outscored Verstappen in every season from 2015 to 2020, and Verstappen has outscored him in each season since 2021.

| Period | Hamilton | Verstappen | Hamilton minus Verstappen |
| --- | ---: | ---: | ---: |
| 2015-2020 | 2,292.0 | 1,162.0 | +1,130.0 |
| 2021-2026 | 1,433.5 | 2,460.5 | -1,027.0 |
| Total | 3,725.5 | 3,622.5 | +103.0 |

![Points by season](charts/bp1_02_points_by_season.png)

Verstappen started in 2015 at a junior team (`toro-rosso`) while Hamilton was at `mercedes` for all of 2015-2024, then `ferrari` from 2025. Inference: the career total reflects when each driver had a front-running car, so the 103-point gap should not be read as a ranking of driver skill.

## 4. Limitations

- Results are descriptive and combine driver execution with car performance and reliability; they do not isolate driver skill.
- The race-results file is used as given. Points systems changed over the period, so totals across seasons are not like-for-like.
- Different starts (Leclerc 196, Vettel 161) affect totals; points per start corrects for this but not for team strength.
- A DNF here is a recorded retirement and includes mechanical failures outside the driver's control.
- Pipelines in this folder were rebuilt from the dataset to reproduce the slide figures. They were not run against a live MongoDB.

## 5. Recommendations

1. Evaluate drivers on points per start, top-10 rate and DNF rate next to wins.
2. Compare drivers inside the same season or team before drawing conclusions about skill.
3. Extend this analysis with team-mate comparisons, which control for the car.
