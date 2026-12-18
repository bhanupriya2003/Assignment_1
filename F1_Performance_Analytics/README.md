# F1 Performance Analytics (2015-2026)

**Name:** Bhanu Priya
**Roll Number:** 065019
**Programme:** PGDM-BDA, FORE School of Management (DBMS group project "Formula 1 Performance Analytics")

## Project description

The project studies Formula 1 performance across 12 seasons (2015-2026), 256 Grands Prix and 5,207 driver entries, using the F1DB open dataset. The race data was loaded into MongoDB and analysed with aggregation pipelines (`$match`, `$group`, `$cond`, `$lookup`, `$project`, `$sort`). Each pipeline answers a business question, and a Python script reproduces the numbers so every result can be checked.

## My analysis

| Analysis | Question | Method |
| --- | --- | --- |
| [BP1: driver performance](REPORT_BP1_Driver_Performance.md) | Who scored the most, and are wins enough to judge a driver? | Points, points per start, top-10 rate and DNF rate per driver, then a season-by-season and era comparison of the top two |
| [BP3: qualifying to race conversion](REPORT_BP3_Qualifying_to_Race.md) | How well do front-row starters convert grid position into results? | Win rate, podium rate, classified share and average finish for each grid slot, with a significance test on pole against second place |

![BP3 dashboard](dashboard/qualifying_to_race_dashboard.png)

## My inference

**Driver performance (BP1)**
1. Hamilton (3,725.5 points) leads Verstappen (3,622.5) by 103.0 points even though Verstappen has more wins (76 to 73). Hamilton scores more often: 235 top-10 finishes against 214, and 12 retirements against 32. Inference: consistency and reliability can outweigh a higher win count.
2. The lead is an era effect. Hamilton is +1,130 points in 2015-2020 and Verstappen is +1,027 in 2021-2026. Inference: the career total shows who had the faster car at each time, so it should not be read as a ranking of driver skill.
3. Both drivers score about 14 points per start, 1.5 times the next best driver. Inference: scoring over this period is concentrated in two drivers.

**Qualifying to race conversion (BP3)**
1. Pole wins 55.3% of races against 23.4% for second place, a significant difference (p < 0.001). Inference: pole more than doubles the chance of a win, but 45% of poles are still lost.
2. 78.5% of races (201 of 256) were won from the front row, and 88.3% from the top three. Inference: qualifying is the strongest single predictor of a win, and the advantage fades quickly after fourth.
3. Front-row starters finish classified more often (92.5% and 94.9%) than midfield starters (78% to 86% from 11th to 20th). Inference: part of the front-row advantage is reliability and clean air, not only speed.
4. Pole conversion ranges from 38.1% (2019) to 66.7% (2025). Inference: the 55.3% average hides seasons where one car dominated.

**Data quality finding:** the supplied podium pipeline counted retirements as podiums (null sorts below every number in MongoDB), which inflates pole's podium rate to 89.4% from the correct 82.0%. The pipelines in this folder fix it.

**Overall:** results are descriptive. Driver results mix skill with car performance, and grid position mixes qualifying with car speed, so neither shows cause and effect. The conclusion for decision-makers is to judge drivers on points per start, top-10 rate and reliability, and to judge races on qualifying position together with reliability.

## Reports and files

MongoDB aggregation pipelines, a Python replication and written analysis of Formula 1 results across 256 Grands Prix and 5,207 driver entries. Part of the DBMS group project "Formula 1 Performance Analytics" (FORE School of Management, PGDM-BDA).

| Report | Question | Headline |
| --- | --- | --- |
| [BP1: driver performance](REPORT_BP1_Driver_Performance.md) | Who scored the most, and are wins enough to judge a driver? | Hamilton leads Verstappen by 103.0 points with fewer wins; the lead is an early-era effect |
| [BP3: qualifying to race conversion](REPORT_BP3_Qualifying_to_Race.md) | How well do front-row starters convert grid position? | Pole wins 55.3%; 78.5% of races are won from P1 or P2 |

![BP3 dashboard](dashboard/qualifying_to_race_dashboard.png)

## Contents

| Path | What it is |
| --- | --- |
| `REPORT_BP1_Driver_Performance.md`, `REPORT_BP3_Qualifying_to_Race.md` | The two reports |
| `pipelines/` | MongoDB aggregation pipelines (`bp1_*`, `bp3_*`), one JSON file each |
| `analysis_bp1.py`, `analysis_bp3.py` | Reproduce every number and chart from the CSV |
| `data/` | f1db exports: race results, races, drivers |
| `results/` | Output tables (CSV, JSON) |
| `charts/` | Charts used in the reports |
| `dashboard/` | BP3 dashboard image and the original BP1 slide chart |

## Run

```bash
pip install pandas scipy matplotlib
python3 analysis_bp1.py
python3 analysis_bp3.py
```

## Use the pipelines in MongoDB

Import `data/f1db-races-race-results.csv` into a collection (for example `race_results`) with `gridPositionNumber`, `positionNumber` and `points` as numbers. In Compass, open the Aggregations tab, switch to Text mode and paste a file from `pipelines/`. The BP1 pipeline also needs `data/f1db-drivers.csv` imported as `drivers`.

The pipelines were checked by reproducing their logic in Python. They were not run against a live MongoDB.

## Data and licence

Data: F1DB (f1db.com), v2026.23.0, licensed CC BY 4.0. Credit F1DB if you reuse it. The files in `data/` are the 2015-2026 extracts used in this project.
