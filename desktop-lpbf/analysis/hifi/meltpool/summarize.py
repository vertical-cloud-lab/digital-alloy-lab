"""Summary table and figure for the issue 503 laserbeamFoam matrix (simulated), from meltpool_summary.csv and
et_compare.csv (post_meltpool.py, compare_et.py).

Flags per track (all simulated):
  LOF   lack of fusion: fused less than 10 um into the substrate, or the longest unbroken fused run is under half the track
  TANG  Tang's sum (H/W)^2 + (t/D)^2 > 1 at the fast track's 0.10 mm hatch and 30 um layer, with D = the fused depth
        below the substrate's top + the 30 um layer (Tang et al. 2017 measure D from the top surface)
  HUMP  the pool is longer than pi times its width (Plateau-Rayleigh), with the track broken or humped (run < 0.75)
  LONG  the pool is longer than half the 0.9 mm track, so it never reached a steady length in this domain
  KH    a vapor depression deeper than 25 um below the substrate's top

    python summarize.py out/       # writes matrix.md, flags.csv, compare.png
"""
from __future__ import annotations

import csv
import math
import pathlib
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

TEXT, TEXT2, GRID = "#191919", "#666666", "#e4e4e4"
S = ["#257de0", "#f47230", "#00b894"]
ALLOYS = ["AlSi10Mg", "6061", "7075", "2024", "AlMg5083", "1100", "AlCe", "AlFe"]
HATCH, LAYER = 100.0, 30.0


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def main(out):
    out = pathlib.Path(out)
    rows = {r["case"]: r for r in csv.DictReader(open(out / "meltpool_summary.csv"))}
    et = {r["case"]: r for r in csv.DictReader(open(out / "et_compare.csv"))}
    flags = []
    for name, r in rows.items():
        if not name.startswith("m-"):
            continue
        W, D, L = f(r.get("width_um")), f(r.get("depth_below_sub_um")), f(r.get("pool_length_um"))
        run, kh = f(r.get("longest_run_frac")), f(r.get("keyhole_depth_um"))
        e = et.get(name, {})
        fl = []
        if r.get("done") != "True":
            fl.append("CUT")
        if D is not None and (D < 10 or (run is not None and run < 0.5)):
            fl.append("LOF")
        tang = (HATCH / W) ** 2 + (LAYER / (D + LAYER)) ** 2 if W and D is not None else None
        if tang is not None and tang > 1:
            fl.append("TANG")
        if W and L and L / W > math.pi and run is not None and run < 0.75:
            fl.append("HUMP")
        if L and L > 450:
            fl.append("LONG")
        if kh and kh > 25:
            fl.append("KH")
        flags.append(dict(case=name, alloy=r["alloy"], laser_W=round(float(r["P_bed_W"]) / 0.87), P_bed_W=float(r["P_bed_W"]),
                          v_m_s=float(r["v_m_s"]), spot_um=int(float(r["spot_um"])), A_sim=f(r.get("A_sim")), W_um=W,
                          D_sub_um=D, L_um=L, LW=(L / W if W and L else None), keyhole_um=kh, run=run,
                          continuity=f(r.get("continuity")), pores=f(r.get("pore_cells_mid")), tang=tang,
                          W_ET=f(e.get("W_ET")), D_ET=f(e.get("D_ET")), A_fit=f(e.get("A_fit")), flags=" ".join(fl) or "ok"))
    keys = list(flags[0])
    fmt = lambda v: "" if v is None else (f"{v:.4g}" if isinstance(v, float) else str(v))
    with open(out / "flags.csv", "w") as fh:
        fh.write(",".join(keys) + "\n")
        for r in flags:
            fh.write(",".join(fmt(r[k]) for k in keys) + "\n")
    # markdown matrix: alloy rows; laser power x spot columns; cell = W / D_sub (um) and flags
    cols = [(Lw, s) for Lw in (200, 300, 400) for s in (76, 110, 150)]
    by = {(r["alloy"], r["laser_W"], r["spot_um"]): r for r in flags}
    md = ["| Alloy | " + " | ".join(f"{Lw} W, {s} µm" for Lw, s in cols) + " |",
          "|---|" + "---|" * len(cols)]
    for a in ALLOYS:
        cells = []
        for Lw, s in cols:
            r = by.get((a, Lw, s))
            if not r:
                cells.append("–"); continue
            txt = f"{r['W_um']:.0f} / {r['D_sub_um']:.0f}" if r["W_um"] is not None else "–"
            fl = r["flags"].replace("ok", "").strip()
            cells.append(txt + (f" **{fl}**" if fl else ""))
        md.append(f"| {a} | " + " | ".join(cells) + " |")
    (out / "matrix.md").write_text("\n".join(md) + "\n")
    # figure: simulated against Eagar-Tsai at A = 0.20, and the absorbed share
    plt.rcParams.update({"font.size": 9, "text.color": TEXT, "axes.labelcolor": TEXT, "xtick.color": TEXT2,
                         "ytick.color": TEXT2, "axes.edgecolor": TEXT2})
    fig, axs = plt.subplots(1, 3, figsize=(13, 4.0))
    for k, Lw in enumerate((200, 300, 400)):
        sel = [r for r in flags if r["laser_W"] == Lw and r["W_um"] is not None]
        lab = f"{Lw} W laser ({sel[0]['P_bed_W']:.0f} W at the bed, {sel[0]['v_m_s']:.2f} m/s)" if sel else None
        axs[0].plot([r["W_ET"] for r in sel], [r["W_um"] for r in sel], "o", ms=5, mfc=S[k], mec="white", mew=0.8, label=lab)
        axs[1].plot([r["D_ET"] for r in sel], [r["D_sub_um"] for r in sel], "o", ms=5, mfc=S[k], mec="white", mew=0.8, label=lab)
        for j, s in enumerate((76, 110, 150)):
            ss = [r for r in sel if r["spot_um"] == s and r["A_sim"] is not None]
            axs[2].plot([s + (k - 1) * 6 for _ in ss], [r["A_sim"] for r in ss], "o", ms=5, mfc=S[k], mec="white", mew=0.8,
                        label=lab if j == 0 else None)
    for ax, lim, lab in ((axs[0], (60, 220), "width"), (axs[1], (0, 100), "depth")):
        ax.plot(lim, lim, color=TEXT2, lw=0.8, ls=(0, (4, 3)))
        ax.text(lim[1] * 0.97, lim[1] * 0.99, "equal", ha="right", va="top", fontsize=7, color=TEXT2)
        ax.set_xlim(lim); ax.set_ylim(lim)
        ax.set_xlabel(f"Eagar–Tsai {lab}, A = 0.20 (model, µm)")
    axs[0].set_ylabel("laserbeamFoam fused width (simulated, µm)")
    axs[1].set_ylabel("fused depth below the substrate's top\n(simulated, µm)")
    axs[0].set_title("Width", fontsize=10, loc="left"); axs[1].set_title("Depth", fontsize=10, loc="left")
    axs[2].axhline(0.20, color=TEXT2, lw=0.8, ls=(0, (4, 3)))
    axs[2].text(158, 0.203, "A = 0.20 (repo, fitted)", fontsize=7, color=TEXT2, ha="right", va="bottom")
    axs[2].set_xticks((76, 110, 150)); axs[2].set_xlabel("spot, 1/e² diameter (µm)")
    axs[2].set_ylabel("absorbed share A (simulated)"); axs[2].set_ylim(0.0, 0.26)
    axs[2].set_title("Absorbed share from the ray tracer", fontsize=10, loc="left")
    for ax in axs:
        ax.grid(True, color=GRID, lw=0.6); ax.set_axisbelow(True)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
    axs[0].legend(frameon=False, fontsize=7, loc="upper left")
    fig.text(0.01, 0.01, "8 alloys × 3 lasers × 3 spots at 209 J/m on a 200 °C plate, 5 µm cells.", fontsize=7, color=TEXT2)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(out / "compare.png", dpi=130)
    n = {}
    for r in flags:
        for fl in r["flags"].split():
            n[fl] = n.get(fl, 0) + 1
    print("flag counts:", n)
    print("\n".join(md))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "out")
