"""make_figs.py <metrics dir> <results dir>: three PNGs (<= 300 kB each)."""
import json, glob, csv, pathlib, sys
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
M, R = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
D = {json.load(open(f))["task"]: json.load(open(f)) for f in glob.glob(str(M / "*.json"))}
C = {"base": "#1f1f1f", "G1": "#d55e00", "G2": "#0072b2", "G1G2": "#cc79a7", "ref": "#999999"}
spec = [("base_door_dif_20", "baseline (door vent, diffuser, 20)", "#1f1f1f", "-"), ("G2_door_bare_20_co150", "G2 bare inlet", "#0072b2", "-"),
        ("G1_none_dif_20_co150", "G1 no door vent", "#d55e00", "-"), ("G1G2_none_bare_20_co150", "G1+G2", "#cc79a7", "-"),
        ("base_door_dif_10", "Gflow half flow", "#1f1f1f", "--"), ("G2_door_bare_10_co150", "G2, half flow", "#0072b2", "--"),
        ("G1_none_dif_10_co150", "G1, half flow", "#d55e00", "--"), ("G1G2_none_bare_10_co150", "G1+G2, half flow", "#cc79a7", "--")]
fig, axs = plt.subplots(1, 2, figsize=(11, 4.3), constrained_layout=True)
for ax, key, ttl in ((axs[0], "box", "Box average"), (axs[1], "bed3mm", "Bed, 3 mm over the plate")):
    for t, lab, c, ls in spec:
        if t in D:
            s = D[t]["series"][key]; ax.semilogy(np.array(s["t"]) / 60, np.maximum(s["ppm"], 1), color=c, ls=ls, lw=1.6, label=lab)
    ax.axhline(1000, color="#bbb", lw=.8, ls=":"); ax.axhline(100, color="#bbb", lw=.8, ls=":")
    ax.set_xlabel("minutes of purge"); ax.set_ylabel("O2 (ppm)"); ax.set_ylim(2, 3e5); ax.set_xlim(0, 25); ax.set_title(ttl, loc="left")
axs[0].plot([145.1 / 60, 304.2 / 60], [1000, 100], "k^", ms=7, label="issue 503 LES baseline"); axs[0].legend(fontsize=7)
fig.savefig(R / "gas_purge_curves.png", dpi=110); plt.close(fig)
# bars: time to 100 ppm, 20 and 10 L/min
fig, ax = plt.subplots(figsize=(8, 4), constrained_layout=True)
names = [("base", "baseline"), ("G2", "G2 bare"), ("G1", "G1 no vent"), ("G1G2", "G1+G2")]
tk = {20: ["base_door_dif_20", "G2_door_bare_20_co150", "G1_none_dif_20_co150", "G1G2_none_bare_20_co150"],
      10: ["base_door_dif_10", "G2_door_bare_10_co150", "G1_none_dif_10_co150", "G1G2_none_bare_10_co150"]}
w = .2
for i, (lpm, c) in enumerate(((20, "#257de0"), (10, "#f2a600"))):
    for j, t in enumerate(tk[lpm]):
        if t not in D: continue
        for k, (lvl, hatch) in enumerate(((1000, ""), (100, "//"))):
            b = D[t]["box"]; v = b.get(f"t{lvl}_s") or b.get(f"t{lvl}_s_extrap")
            if v: ax.bar(j + (i * 2 + k - 1.5) * w, v / 60, w, color=c, hatch=hatch, edgecolor="white")
ax.set_xticks(range(4)); ax.set_xticklabels([n[1] for n in names]); ax.set_ylabel("minutes (box average)")
ax.bar(0, 0, color="#257de0", label="20 L/min"); ax.bar(0, 0, color="#f2a600", label="10 L/min"); ax.bar(0, 0, color="#999", label="1000 ppm"); ax.bar(0, 0, color="#999", hatch="//", label="100 ppm"); ax.legend(fontsize=8)
ax.set_title("Time to 1000 and 100 ppm, 2^3 factorial (door-vent runs; G1 = no vent)", loc="left", fontsize=10)
fig.savefig(R / "gas_factorial_bars.png", dpi=110); plt.close(fig)
# G3
rows = list(csv.DictReader(open(R / "g3_floor.csv")))
fig, ax = plt.subplots(figsize=(7, 4), constrained_layout=True)
dps = [5, 0, -0.5, -1, -2]
for gap, c in (("none", "#257de0"), ("1 um whole seam", "#00b894"), ("3 um whole seam", "#f2a600"), ("30 um x 20 mm defect", "#d55e00"), ("30 um whole seam", "#cc79a7")):
    y = [float(r["box_O2_ppm"]) for dp in dps for r in rows if r["Q_lpm"] == "27.0" and r["gap"] == gap and float(r["dp_mbar"]) == dp]
    ax.semilogy(range(5), y, "o-", color=c, label=gap)
ax.set_xticks(range(5)); ax.set_xticklabels(["+5\n(valve)", "0", "-0.5", "-1", "-2"]); ax.set_xlabel("box gauge pressure (mbar)")
ax.set_ylabel("steady O2 at the exhaust (ppm), 27 L/min"); ax.axhline(100, color="#bbb", ls=":"); ax.legend(fontsize=7); ax.set_title("G3: floor vs box pressure (0-D model)", loc="left")
fig.savefig(R / "gas_g3_floor.png", dpi=110); plt.close(fig)
