"""Reproduces every number in REPORT.md from data/f1db-races-race-results.csv.
Mirrors the MongoDB pipelines in pipelines/. Run:  python3 analysis_bp3.py  (needs pandas, scipy, matplotlib)"""
import json, math
import pandas as pd, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

r = pd.read_csv("data/f1db-races-race-results.csv")
races = pd.read_csv("data/f1db-races.csv")[["id", "year", "round", "grandPrixId"]]
g = r[(r.gridPositionNumber >= 1) & (r.gridPositionNumber <= 20)]      # same $match as the pipelines

def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z*z/n
    c = (p + z*z/(2*n)) / d; h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d
    return 100*(c-h), 100*(c+h)

rows = []
for k in range(1, 21):
    d = g[g.gridPositionNumber == k]; n = len(d)
    cls = int(d.positionNumber.notna().sum())
    wins = int((d.positionNumber == 1).sum())
    pod = int((d.positionNumber <= 3).sum())              # NaN <= 3 is False, so DNFs are NOT podiums
    pod_naive = pod + int(d.positionNumber.isna().sum())  # what MongoDB $lte gives: null < any number
    rows.append(dict(grid=k, starts=n, classified=cls, wins=wins, podiums=pod,
        win_rate=round(100*wins/n, 1), podium_rate=round(100*pod/n, 1),
        podium_rate_as_pasted=round(100*pod_naive/n, 1), classified_rate=round(100*cls/n, 1),
        dnf_or_nc_rate=round(100*(n-cls)/n, 1),
        avg_finish=round(d.positionNumber.sum()/cls, 2),
        median_finish=float(d.positionNumber.median())))
t = pd.DataFrame(rows); t.to_csv("results/bp3_grid_position_summary.csv", index=False)

p1, p2 = t.iloc[0], t.iloc[1]
z_tab = [[p1.wins, p1.starts-p1.wins], [p2.wins, p2.starts-p2.wins]]
chi2, pval, _, _ = stats.chi2_contingency(z_tab)
ci1, ci2 = wilson(p1.wins, p1.starts), wilson(p2.wins, p2.starts)

# season-by-season pole conversion
s = g[g.gridPositionNumber == 1].groupby("year").agg(starts=("raceId", "size"), wins=("positionNumber", lambda x: int((x == 1).sum())))
s["win_rate"] = (100*s.wins/s.starts).round(1); s.to_csv("results/bp3_pole_win_rate_by_season.csv")

# front-row-or-better win share & recoveries
top2_wins = int(((r.gridPositionNumber <= 2) & (r.positionNumber == 1)).sum())
top3_wins = int(((r.gridPositionNumber <= 3) & (r.positionNumber == 1)).sum())
races_total = r.raceId.nunique()
winner_grid = r[r.positionNumber == 1].gridPositionNumber
rec = r.nlargest(10, "positionsGained")[["year", "round", "driverId", "gridPositionNumber", "positionNumber", "positionsGained"]]
rec = rec.merge(races, left_on=["year", "round"], right_on=["year", "round"], how="left").drop(columns="id")
rec.to_csv("results/bp3_top10_position_recoveries.csv", index=False)
missing_pole = sorted(set(r.raceId) - set(r[r.gridPositionNumber == 1].raceId))
summary = dict(races=races_total, driver_entries=len(r), seasons=f"{r.year.min()}-{r.year.max()}",
    excluded_grid_null_or_gt20=int(len(r)-len(g)), grid_null=int(r.gridPositionNumber.isna().sum()),
    races_without_grid1_starter=[int(x) for x in missing_pole],
    pole_vs_p2_chi2=round(chi2, 1), pole_vs_p2_p=float(f"{pval:.2e}"),
    pole_win_ci95=[round(x, 1) for x in ci1], p2_win_ci95=[round(x, 1) for x in ci2],
    wins_from_p1_p2=top2_wins, share_wins_from_p1_p2=round(100*top2_wins/races_total, 1),
    wins_from_top3=top3_wins, share_wins_from_top3=round(100*top3_wins/races_total, 1),
    winners_from_outside_top5=int((winner_grid > 5).sum()), median_winner_grid=float(winner_grid.median()))
json.dump(summary, open("results/bp3_summary.json", "w"), indent=1)
print(t.to_string(index=False)); print(json.dumps(summary, indent=1)); print(s.T.to_string()); print(rec.to_string(index=False))

# ---------------- charts ----------------
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
G, B, Y = "#1f9d55", "#2563c9", "#9aa5b1"
f, ax = plt.subplots(figsize=(9, 4.4)); x = np.arange(10); w = .4; h = t.iloc[:10]
ax.bar(x-w/2, h.win_rate, w, color=G, label="Win rate"); ax.bar(x+w/2, h.podium_rate, w, color=B, label="Podium rate")
for i, (a, b) in enumerate(zip(h.win_rate, h.podium_rate)):
    ax.text(i-w/2, a+1, f"{a:.0f}", ha="center", fontsize=8); ax.text(i+w/2, b+1, f"{b:.0f}", ha="center", fontsize=8)
ax.set_xticks(x, h.grid); ax.set_xlabel("Starting grid position"); ax.set_ylabel("% of starts"); ax.legend(frameon=False)
ax.set_title("Win and podium rate by grid slot (top 10), 2015-2026", loc="left", fontweight="bold"); f.tight_layout(); f.savefig("charts/bp3_01_win_podium_by_grid.png", dpi=160)

f, ax = plt.subplots(figsize=(9, 4.4)); ax.plot(t.grid, t.avg_finish, "o-", color=B, label="Average finish (classified only)")
ax.plot(t.grid, t.grid, "--", color=Y, label="Finish = grid (no change)")
ax.set_xlabel("Starting grid position"); ax.set_ylabel("Average finishing position"); ax.legend(frameon=False); ax.set_xticks(range(1, 21))
ax.set_title("Average finish by grid slot (classified finishers only)", loc="left", fontweight="bold"); f.tight_layout(); f.savefig("charts/bp3_02_avg_finish_vs_grid.png", dpi=160)

f, ax = plt.subplots(figsize=(9, 4.4)); ax.bar(s.index.astype(str), s.win_rate, color=G)
ax.axhline(p1.win_rate, color="#555", ls="--", lw=1); ax.text(len(s)-.5, p1.win_rate+1.5, f"12-season average {p1.win_rate}%", ha="right", fontsize=9)
for i, v in enumerate(s.win_rate): ax.text(i, v+1, f"{v:.0f}", ha="center", fontsize=8)
ax.set_ylabel("Pole win rate (%)"); ax.set_ylim(0, 80)
ax.set_title("Pole-position win rate by season", loc="left", fontweight="bold"); f.tight_layout(); f.savefig("charts/bp3_03_pole_win_rate_by_season.png", dpi=160)

f, ax = plt.subplots(figsize=(9, 4.4)); ax.plot(t.grid, t.podium_rate, "o-", color=G, label="Correct (classified top 3 only)")
ax.plot(t.grid, t.podium_rate_as_pasted, "o-", color="#d1495b", label="Pasted pipeline (null counted as <= 3)")
ax.set_xlabel("Starting grid position"); ax.set_ylabel("Podium rate (%)"); ax.legend(frameon=False); ax.set_xticks(range(1, 21))
ax.set_title("Null finishing positions inflate the podium rate", loc="left", fontweight="bold"); f.tight_layout(); f.savefig("charts/bp3_04_podium_rate_null_bug.png", dpi=160)
