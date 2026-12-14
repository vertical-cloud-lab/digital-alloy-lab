"""Build time against part volume for the LPBF parts in parts.csv, with DED, wire-arc and EB-PBF parts
from comparators.csv for comparison.

    python desktop-lpbf/large-format/largest-lpbf-parts/fit_and_plot.py

Writes, next to this script:
  fit.json                     the log-log fit of build time against melted volume, and per-laser rates
  build-time-vs-volume.png     the plot (one panel)

Melted volume per build = part volume x parts per build. Part volume is the stated volume, or mass / density
(the density column says which alloy value was used; those volumes are estimates and parts.csv labels them).
Only LPBF builds marked fit_use = yes, whose time and volume are both known, enter the fit. Builds marked
fit_use = macro (Hochschule Mittweida's LPBF-XXL: one 8 kW laser, 0.5-2 mm layers) are drawn as open circles
and kept out of the fit, because their layers are 10-30 times thicker than conventional LPBF.
"""

import csv
import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent

# Reference palette (dataviz skill): first three categorical slots only, since a scatter puts every pair on
# screen together; marker shape carries the same identity so color is never the only cue.
SURFACE = "#ffffff"
INK = "#191919"
INK2 = "#666666"
GRID = "#e7e7e7"
AXIS = "#c2c2c2"
C_LPBF = "#257de0"   # slot 1, blue
C_DED = "#f47230"    # slot 2, orange
C_WAAM = "#00b894"   # slot 3, aqua
C_OTHER = "#8c8c8c"  # neutral gray for cold spray and anything else

# Label placement, in points from the marker, picked after looking at the render so labels don't collide:
# id -> (dx, dy, ha, va, draw a leader line)
LABEL_PLACE = {
    "leap71-eplus3d-200kn-thruster": (7, 3, "left", "bottom", False),
    "sintavia-nxg-shrouded-impeller-174kg": (7, -3, "left", "top", False),
    "ornl-excavator-arm": (-7, 0, "right", "center", False),
    "nwpu-blt-c919-wing-spar-flange": (7, 0, "left", "center", False),
    "aml3d-keppel-panama-chock": (-7, 0, "right", "center", False),
    "liverpool-in625-plate-1-laser": (-20, 40, "right", "bottom", True),
}


def num(x):
    try:
        v = float(str(x).replace(",", "").strip())
        return v if math.isfinite(v) else None
    except (TypeError, ValueError):
        return None


def read(name):
    path = HERE / name
    if not path.exists():
        return []
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def melted_volume(row):
    v = num(row.get("part_volume_cm3"))
    n = num(row.get("parts_per_build")) or 1
    return None if v is None else v * n


def fit_loglog(xs, ys):
    x, y = np.log10(xs), np.log10(ys)
    b, a = np.polyfit(x, y, 1)
    pred = a + b * x
    ss_res = float(((y - pred) ** 2).sum())
    ss_tot = float(((y - y.mean()) ** 2).sum())
    r2 = 1 - ss_res / ss_tot if ss_tot > 0 else float("nan")
    # 95 % interval on the slope (t with n-2 dof, normal approximation when n is large)
    n = len(x)
    se = math.sqrt(ss_res / (n - 2) / float(((x - x.mean()) ** 2).sum())) if n > 2 else float("nan")
    return {"slope": float(b), "intercept_log10_h": float(a), "r2": r2, "n": n, "slope_se": se,
            "resid_sd_log10": math.sqrt(ss_res / (n - 2)) if n > 2 else float("nan")}


def main():
    parts = read("parts.csv")
    comps = read("comparators.csv")

    pts, mpts = [], []
    for r in parts:
        t, v = num(r.get("build_time_h")), melted_volume(r)
        use = r.get("fit_use", "").strip().lower()
        if t and v and use in ("yes", "macro"):
            lasers = num(r.get("lasers_used")) or num(r.get("lasers_machine"))
            (pts if use == "yes" else mpts).append(
                {"id": r["id"], "label": r.get("plot_label") or "", "t": t, "v": v, "lasers": lasers})

    out = {"n_points": len(pts)}
    if len(pts) >= 3:
        fit = fit_loglog(np.array([p["v"] for p in pts]), np.array([p["t"] for p in pts]))
        out["fit_build_time_vs_volume"] = fit
        rates = [p["v"] / p["t"] for p in pts]
        per_laser = [p["v"] / p["t"] / p["lasers"] for p in pts if p["lasers"]]
        out["rate_cm3_h"] = {"median": float(np.median(rates)), "min": min(rates), "max": max(rates)}
        big = [p["v"] / p["t"] for p in pts if p["v"] >= 1000]
        if big:
            out["rate_cm3_h_builds_over_1000_cm3"] = {"median": float(np.median(big)), "min": min(big),
                                                      "max": max(big), "n": len(big)}
        if per_laser:
            out["rate_per_laser_cm3_h"] = {"median": float(np.median(per_laser)), "min": min(per_laser),
                                           "max": max(per_laser), "n": len(per_laser)}
        out["points"] = [{"id": p["id"], "volume_cm3": round(p["v"], 1), "build_time_h": p["t"],
                          "rate_cm3_h": round(p["v"] / p["t"], 2), "lasers": p["lasers"]} for p in pts]

    out["macro_points_not_fitted"] = [{"id": p["id"], "volume_cm3": round(p["v"], 1), "build_time_h": p["t"],
                                       "rate_cm3_h": round(p["v"] / p["t"], 1)} for p in mpts]

    cpts = []
    for r in comps:
        t, v = num(r.get("build_time_h")), num(r.get("volume_cm3"))
        if t and v:
            cpts.append({"id": r["id"], "label": r.get("plot_label") or "", "t": t, "v": v,
                         "process": r.get("process", "")})
    out["comparator_points"] = [{"id": p["id"], "process": p["process"], "volume_cm3": round(p["v"], 1),
                                 "build_time_h": p["t"], "rate_cm3_h": round(p["v"] / p["t"], 1)} for p in cpts]
    (HERE / "fit.json").write_text(json.dumps(out, indent=1) + "\n")

    # ---- plot -------------------------------------------------------------------------------------------
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": AXIS,
                         "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2})
    fig, ax = plt.subplots(figsize=(9.0, 6.2), dpi=160)
    fig.patch.set_facecolor(SURFACE)
    ax.set_facecolor(SURFACE)
    ax.set_xscale("log")
    ax.set_yscale("log")

    allv = [p["v"] for p in pts + mpts + cpts] or [1, 1e6]
    allt = [p["t"] for p in pts + mpts + cpts] or [1, 1e3]
    xlo, xhi = 10 ** math.floor(math.log10(min(allv)) - 0.3), 10 ** math.ceil(math.log10(max(allv)) + 0.3)
    ylo, yhi = 10 ** math.floor(math.log10(min(allt)) - 0.2), 10 ** math.ceil(math.log10(max(allt)) + 0.2)
    ax.set_xlim(xlo, xhi)
    ax.set_ylim(ylo, yhi)

    # iso-rate guides: build time = volume / rate
    xs = np.logspace(math.log10(xlo), math.log10(xhi), 50)
    for rate in (1, 10, 100, 1000, 10000):
        ys = xs / rate
        ok = (ys >= ylo) & (ys <= yhi)
        if ok.sum() < 2:
            continue
        ax.plot(xs[ok], ys[ok], color=GRID, lw=1.2, zorder=1)
        # label at the upper end of the visible segment
        i = np.where(ok)[0][-1]
        ax.annotate(f"{rate:,} cm³/h", (xs[i], ys[i]), xytext=(-4, -2), textcoords="offset points",
                    ha="right", va="top", fontsize=7.5, color=INK2, rotation=0)

    style = {"LPBF": (C_LPBF, "o"), "DED": (C_DED, "^"), "WAAM": (C_WAAM, "s"), "other": (C_OTHER, "D")}

    def proc_key(p):
        s = p.upper()
        if "WAAM" in s or "WIRE ARC" in s:
            return "WAAM"
        if "DED" in s or "EBAM" in s or "RPD" in s or "LSF" in s:
            return "DED"
        return "other"

    if cpts:
        for key in ("DED", "WAAM", "other"):
            sel = [p for p in cpts if proc_key(p["process"]) == key]
            if sel:
                col, mk = style[key]
                ax.scatter([p["v"] for p in sel], [p["t"] for p in sel], s=46, marker=mk, facecolor=col,
                           edgecolor=SURFACE, linewidth=1.2, zorder=3)
    if mpts:
        ax.scatter([p["v"] for p in mpts], [p["t"] for p in mpts], s=46, marker="o", facecolor=SURFACE,
                   edgecolor=C_LPBF, linewidth=1.6, zorder=4)
    if pts:
        col, mk = style["LPBF"]
        ax.scatter([p["v"] for p in pts], [p["t"] for p in pts], s=46, marker=mk, facecolor=col,
                   edgecolor=SURFACE, linewidth=1.2, zorder=4)
    if "fit_build_time_vs_volume" in out:
        f = out["fit_build_time_vs_volume"]
        vv = np.logspace(math.log10(min(p["v"] for p in pts)), math.log10(max(p["v"] for p in pts)), 50)
        ax.plot(vv, 10 ** (f["intercept_log10_h"] + f["slope"] * np.log10(vv)), color=C_LPBF, lw=2, zorder=2)

    for p in pts + mpts + cpts:
        if p["label"]:
            dx, dy, ha, va, lead = LABEL_PLACE.get(p["id"], (6, 3, "left", "bottom", False))
            ax.annotate(p["label"], (p["v"], p["t"]), xytext=(dx, dy), textcoords="offset points", fontsize=7.5,
                        color=INK, ha=ha, va=va, zorder=5,
                        bbox={"boxstyle": "square,pad=0.15", "fc": SURFACE, "ec": "none", "alpha": 0.85},
                        arrowprops={"arrowstyle": "-", "color": INK2, "lw": 0.6, "shrinkA": 0, "shrinkB": 4}
                        if lead else None)

    # legend (identity is also carried by marker shape)
    handles = []
    labels = []
    if pts:
        handles.append(plt.Line2D([], [], ls="none", marker="o", mfc=C_LPBF, mec=SURFACE, ms=7))
        labels.append(f"LPBF build (n = {len(pts)})")
    if mpts:
        handles.append(plt.Line2D([], [], ls="none", marker="o", mfc=SURFACE, mec=C_LPBF, mew=1.6, ms=7))
        labels.append("LPBF-XXL, 8 kW, 0.5-2 mm layers (not in fit)")
    for key, name in (("DED", "Directed energy deposition (laser, blown powder)"), ("WAAM", "Wire arc (WAAM)"),
                      ("other", "Cold spray")):
        if any(proc_key(p["process"]) == key for p in cpts):
            col, mk = style[key]
            handles.append(plt.Line2D([], [], ls="none", marker=mk, mfc=col, mec=SURFACE, ms=7))
            labels.append(name)
    if "fit_build_time_vs_volume" in out:
        f = out["fit_build_time_vs_volume"]
        handles.append(plt.Line2D([], [], color=C_LPBF, lw=2))
        labels.append(f"LPBF fit: time ∝ volume^{f['slope']:.2f} (R² = {f['r2']:.2f})")
    if handles:
        leg = ax.legend(handles, labels, loc="upper left", frameon=False, fontsize=8, labelcolor=INK)

    ax.grid(True, which="major", color=GRID, lw=0.6, zorder=0)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.set_xlabel("Melted volume per build, cm³ (part volume × parts per build)")
    ax.set_ylabel("Build time, h")
    ax.set_title("Build time against melted volume: LPBF builds and large DED / wire-arc parts", color=INK,
                 fontsize=10.5, loc="left")
    fig.text(0.01, 0.005, "Sources and estimates: parts.csv and comparators.csv. Gray diagonals are constant "
             "average build rates.", fontsize=7, color=INK2)
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    fig.savefig(HERE / "build-time-vs-volume.png", facecolor=SURFACE)
    print(json.dumps({k: v for k, v in out.items() if k not in ("points", "comparator_points")}, indent=1))


if __name__ == "__main__":
    main()
