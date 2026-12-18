# F1 Performance Analytics (2015-2026)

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
