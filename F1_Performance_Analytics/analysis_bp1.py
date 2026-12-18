"""BP1 driver performance (2015-2026). Reproduces slide-3 numbers from data/f1db-races-race-results.csv. Run: python3 analysis_bp1.py"""
import pandas as pd, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
r = pd.read_csv("data/f1db-races-race-results.csv")
d = r.groupby("driverId").agg(starts=("raceId", "size"), gp_points=("points", "sum"),
    wins=("positionNumber", lambda s: int((s == 1).sum())), podiums=("positionNumber", lambda s: int((s <= 3).sum())),
    top10=("positionNumber", lambda s: int((s <= 10).sum())), dnf=("positionText", lambda s: int((s == "DNF").sum())))
d["points_per_start"] = (d.gp_points/d.starts).round(2); d["top10_rate_pct"] = (100*d.top10/d.starts).round(1); d["dnf_rate_pct"] = (100*d.dnf/d.starts).round(1)
top = d.sort_values("gp_points", ascending=False).head(10); top.to_csv("results/bp1_top10_drivers.csv")
print(top.to_string())
ys = r[r.driverId.isin(["lewis-hamilton", "max-verstappen"])].groupby(["year", "driverId"]).agg(
    points=("points", "sum"), wins=("positionNumber", lambda s: int((s == 1).sum())), team=("constructorId", lambda s: "/".join(sorted(set(s))))).reset_index()
ys.to_csv("results/bp1_hamilton_verstappen_by_season.csv", index=False); print(ys.to_string(index=False))
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False}); G, B = "#1f9d55", "#2563c9"
f, ax = plt.subplots(figsize=(9, 4.6)); t = top.iloc[::-1]; ax.barh(t.index.str.replace("-", " ").str.title(), t.gp_points, color=G)
for i, v in enumerate(t.gp_points): ax.text(v+30, i, f"{v:,.1f}", va="center", fontsize=9)
ax.set_xlabel("Grand Prix points, 2015-2026"); ax.set_xlim(0, 4300); ax.set_title("Top 10 drivers by Grand Prix points", loc="left", fontweight="bold"); f.tight_layout(); f.savefig("charts/bp1_01_top10_points.png", dpi=160)
f, ax = plt.subplots(figsize=(9, 4.4))
for dr, c in [("lewis-hamilton", G), ("max-verstappen", B)]:
    q = ys[ys.driverId == dr]; ax.plot(q.year, q.points, "o-", color=c, label=dr.replace("-", " ").title())
ax.set_xlabel("Season"); ax.set_ylabel("Grand Prix points"); ax.legend(frameon=False); ax.set_xticks(range(2015, 2027))
ax.set_title("Hamilton and Verstappen: points by season", loc="left", fontweight="bold"); f.tight_layout(); f.savefig("charts/bp1_02_points_by_season.png", dpi=160)
f, ax = plt.subplots(figsize=(9, 4.6)); ax.scatter(top.dnf_rate_pct, top.points_per_start, s=60, color=G)
for n, x in top.iterrows(): ax.annotate(n.split("-")[-1].title() if n != "carlos-sainz-jr" else "Sainz", (x.dnf_rate_pct, x.points_per_start), xytext=(5, 4), textcoords="offset points", fontsize=8)
ax.set_xlabel("DNF rate (% of starts)"); ax.set_ylabel("Points per start"); ax.set_title("Top 10 drivers: reliability vs scoring rate", loc="left", fontweight="bold"); f.tight_layout(); f.savefig("charts/bp1_03_ppstart_vs_dnf.png", dpi=160)

# era split: where does the career points gap come from?
ys["era"] = np.where(ys.year <= 2020, "2015-2020", "2021-2026")
era = ys.pivot_table(index="era", columns="driverId", values="points", aggfunc="sum"); era["hamilton_minus_verstappen"] = era["lewis-hamilton"] - era["max-verstappen"]
era.to_csv("results/bp1_era_split.csv"); print(era.to_string())
lead = ys.pivot(index="year", columns="driverId", values="points"); print("seasons Hamilton outscored Verstappen:", int((lead["lewis-hamilton"] > lead["max-verstappen"]).sum()), "of", len(lead))
