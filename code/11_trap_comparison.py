"""Figure S7: GEM measured on gold trap A and trap B (Tekran 2537X) over the whole cruise.

Input : data/own/data_Tekran.csv (valid ambient samples, flag_valid == 1)
Output: figures/figS_traps.pdf/.png; prints the A-B statistics quoted in Text S1.
A-B difference: each trap-A sample minus the mean of the two adjacent trap-B samples
(only when both neighbours are within 20 minutes).
"""
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.dates as mdates

root = Path(__file__).resolve().parents[1]
d = pd.read_csv(root / "data/own/data_Tekran.csv", sep=";")
d = d[d.flag_valid == 1].copy()
d["t"] = pd.to_datetime(d.Date + " " + d.Time, format="%y.%m.%d %H:%M:%S")
d["gem"] = pd.to_numeric(d["ng/m3"])
d = d.sort_values("t").reset_index(drop=True)

# A minus the mean of the neighbouring B samples
prev, nxt = d.shift(1), d.shift(-1)
ok = (d.C == "A") & (prev.C == "B") & (nxt.C == "B") \
     & ((d.t - prev.t) <= pd.Timedelta("20min")) & ((nxt.t - d.t) <= pd.Timedelta("20min"))
diff = pd.Series((d.gem - 0.5 * (prev.gem + nxt.gem))[ok].values, index=d.t[ok])

def stats(s, name):
    q = s.quantile([.25, .5, .75])
    print(f"{name}: n={len(s)}, median={q[.5]:+.3f}, IQR {q[.25]:+.3f} to {q[.75]:+.3f}, mean={s.mean():+.3f} ng/m3")
print("samples per trap:", d.C.value_counts().to_dict())
for tr in "AB":
    print(f"trap {tr}: median {d.gem[d.C == tr].median():.3f}")
stats(diff, "A-B whole cruise")
stats(diff["2024-09-11":"2024-09-17"], "A-B 11-17 Sep")
stats(diff["2024-09-01":"2024-09-10"], "A-B 1-10 Sep")

plt.rcParams.update({"font.size": 12})
fig, ax = plt.subplots(figsize=(12, 4.5))
col = {"A": "tab:blue", "B": "tab:orange"}
ev0, ev1, ev2 = pd.Timestamp("2024-09-11 06:00"), pd.Timestamp("2024-09-13"), pd.Timestamp("2024-09-17 12:00")
for tr in "AB":
    s = d[d.C == tr]
    ax.plot(s.t, s.gem, ".", ms=2.5, color=col[tr], label=f"trap {tr}", alpha=0.8)
ax.axvspan(ev0, ev1, color="gold", alpha=0.35, zorder=0, lw=0)
ax.axvspan(ev1, ev2, color="gold", alpha=0.12, zorder=0, lw=0)
ax.set_ylabel("GEM (ng m$^{-3}$)"); ax.set_ylim(0.8, 1.7)
ax.legend(loc="upper right", markerscale=4, frameon=False)
ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
out = root / "figures"
fig.savefig(out / "figS_traps.png", dpi=300, bbox_inches="tight"); fig.savefig(out / "figS_traps.pdf", bbox_inches="tight")
print("written figures/figS_traps")
