"""Figures and tables from the spreading cases and the hopper sweep (issue 502).

    python figures.py OUT_DIR            # reads OUT_DIR/cases.json (collect.py) and OUT_DIR/hopper/*.json

Writes into OUT_DIR: tool_feed.png (heat maps over tool x feed), layers.png (layer by layer), sweeps.png (layer
thickness, speed, gap, dose, powder, contact set), hopper.png (the vibration sweep), and tables.md.
All values are simulated (DEM, Chrono DEM-Engine at real particle size).
"""
import glob
import json
import math
import os
import sys

import numpy as np

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

INK, INK2, GRID, SURF = "#191919", "#666666", "#e6e6e6", "#ffffff"
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
SEQ = ["#cce3fd", "#b6d5f8", "#9dc8f7", "#84b9f3", "#6aabf1", "#519ced", "#338ced", "#257de0", "#2370cd",
       "#1b64be", "#1757ac", "#0f4a96", "#0e3d7e"]
CMAP = LinearSegmentedColormap.from_list("seq", SEQ)
TOOLS = ["cord", "steel", "rubber", "brush", "roller"]
FEEDS = ["sheet", "pile", "doser", "chamber", "two-sided"]
TOOL_LABEL = {"cord": "silicone cord", "steel": "steel blade", "rubber": "rubber blade", "brush": "brush",
              "roller": "roller (counter-rotating)"}
FEED_LABEL = {"sheet": "hopper sheet", "pile": "pile", "doser": "doser line", "chamber": "dose chamber",
              "two-sided": "two-sided"}
METRICS = [("fill", "solid laid ÷ layer step", "{:.2f}"),
           ("coverage", "coverage by fresh powder", "{:.0%}"),
           ("holes_D50", "area in holes wider than D50", "{:.0%}"),
           ("Sa_um", "surface roughness Sa (µm)", "{:.0f}"),
           ("coverage_L1", "layer 1 coverage (bare plate)", "{:.0%}")]
LOWER_IS_BETTER = ("holes_D50", "Sa_um")
LATE = 4          # the "late" means: the last 4 layers (7-10 of 10); runs with fewer than 6 layers use layers 3 on


def style(ax):
    ax.set_facecolor(SURF)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#bdbdbd")
    ax.tick_params(colors=INK2, labelsize=8)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)


def load_cases(out):
    p = os.path.join(out, "cases.json")
    rows = json.load(open(p)) if os.path.exists(p) else []
    return {r["config"]["name"]: r for r in rows}


def late_layers(r):
    L = r.get("layers") or []
    return L[-LATE:] if len(L) >= 6 else ([d for d in L if d["layer"] >= 2] or L)


def steady(r, key):
    """The late mean of a per-layer metric (see LATE); "fill" is the solid laid per layer over the layer step (the
    bed's packing once the surface keeps a steady depth below the land); "coverage_L1" is layer 1's coverage."""
    if not r or not r.get("layers"):
        return None
    L = r["layers"]
    if key == "coverage_L1":
        return L[0].get("coverage")
    dz_um = r["config"].get("dz", 30e-6) * 1e6
    vals = [(d.get("solid_um") / dz_um if key == "fill" else d.get(key)) for d in late_layers(r)
            if d.get("solid_um" if key == "fill" else key) is not None]
    vals = [v for v in vals if not (isinstance(v, float) and math.isnan(v))]
    return float(np.mean(vals)) if vals else None


def nlayers(r):
    return r["summary"].get("n_layers", 0)


def tool_feed(cases, out):
    fig, axes = plt.subplots(1, len(METRICS), figsize=(18.5, 3.6))
    for ax, (key, title, fmt) in zip(axes, METRICS):
        M = np.full((len(TOOLS), len(FEEDS)), np.nan)
        N = np.zeros_like(M)
        for i, t in enumerate(TOOLS):
            for j, f in enumerate(FEEDS):
                r = cases.get(f"m1_{t}_{f}")
                if r:
                    v = steady(r, key)
                    M[i, j] = np.nan if v is None else v
                    N[i, j] = nlayers(r)
        fin = M[np.isfinite(M)]
        lo, hi = (fin.min(), fin.max()) if fin.size else (0, 1)
        if key in LOWER_IS_BETTER:                        # darker = better everywhere
            im = ax.imshow(hi + lo - M, cmap=CMAP, vmin=lo, vmax=hi, aspect="auto")
        else:
            im = ax.imshow(M, cmap=CMAP, vmin=lo, vmax=hi, aspect="auto")
        for i in range(len(TOOLS)):
            for j in range(len(FEEDS)):
                if np.isfinite(M[i, j]):
                    dark = (M[i, j] - lo) / max(hi - lo, 1e-12)
                    dark = 1 - dark if key in LOWER_IS_BETTER else dark
                    ax.text(j, i, fmt.format(M[i, j]) + (f"\n{int(N[i, j])} L" if N[i, j] < 10 else ""),
                            ha="center", va="center", fontsize=7.5, color="#ffffff" if dark > 0.55 else INK)
                else:
                    ax.text(j, i, "–", ha="center", va="center", fontsize=8, color=INK2)
        ax.set_xticks(range(len(FEEDS)), [FEED_LABEL[f] for f in FEEDS], rotation=30, ha="right", fontsize=8)
        ax.set_yticks(range(len(TOOLS)), [TOOL_LABEL[t] for t in TOOLS] if ax is axes[0] else [""] * len(TOOLS),
                      fontsize=8)
        ax.set_title(title, fontsize=9.5, color=INK, loc="left")
        ax.tick_params(length=0, colors=INK2)
        for s in ax.spines.values():
            s.set_visible(False)
    fig.suptitle("Every tool with every feed: the mean over the last 4 of 10 layers, and layer 1 on the bare plate "
                 "(simulated, 30 µm layers, 40 mm/s, 12 mm plate section; darker is better; \"n L\": layers run so far)",
                 fontsize=9.5, color=INK2, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(os.path.join(out, "tool_feed.png"), dpi=140)
    plt.close(fig)


def layers_fig(cases, out):
    names = [f"m1_{t}_sheet" for t in TOOLS]
    fig, axes = plt.subplots(1, 3, figsize=(14, 3.4))
    for ax, (key, title) in zip(axes, (("solid_um", "solid laid per layer (µm; a 30 µm step at 0.5 is 15)"),
                                       ("coverage", "coverage by fresh powder"),
                                       ("holes_D50", "area in holes wider than D50"))):
        style(ax)
        for c, (nm, t) in zip(SERIES, zip(names, TOOLS)):
            r = cases.get(nm)
            if not r:
                continue
            L = r.get("layers") or []
            xs = [d["layer"] + 1 for d in L]
            ys = [d.get(key) for d in L]
            ax.plot(xs, ys, color=c, lw=2, marker="o", ms=4, label=TOOL_LABEL[t])
        ax.set_title(title, fontsize=9.5, color=INK, loc="left")
        ax.set_xlabel("layer", fontsize=8.5, color=INK2)
    axes[1].legend(fontsize=7.5, frameon=False, loc="lower right")
    for ax in axes[1:]:
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
    fig.suptitle("Layer by layer with the hopper's sheet (simulated, 30 µm, 40 mm/s)", fontsize=9.5, color=INK2,
                 x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(os.path.join(out, "layers.png"), dpi=140)
    plt.close(fig)


SWEEPS = [
    ("layer thickness", [("m1_cord_sheet", "cord 30 µm"), ("m1_cord_sheet_dz20", "cord 20 µm"),
                         ("m1_cord_sheet_dz15", "cord 15 µm"), ("m1_steel_sheet", "steel 30 µm"),
                         ("m1_steel_sheet_dz20", "steel 20 µm"), ("m1_steel_sheet_dz15", "steel 15 µm"),
                         ("m1_roller_sheet", "roller 30 µm"), ("m1_roller_sheet_dz20", "roller 20 µm"),
                         ("m1_roller_sheet_dz15", "roller 15 µm")]),
    ("speed and gap", [("m1_cord_sheet_v20", "cord 20 mm/s"), ("m1_cord_sheet", "cord 40 mm/s"),
                       ("m1_cord_sheet_v80", "cord 80 mm/s"), ("m1_cord_sheet_lift10", "cord +10 µm"),
                       ("m1_cord_sheet_lift20", "cord +20 µm"), ("m1_steel_sheet_v20", "steel 20 mm/s"),
                       ("m1_steel_sheet", "steel 40 mm/s"), ("m1_steel_sheet_v80", "steel 80 mm/s"),
                       ("m1_steel_sheet_lift10", "steel +10 µm"), ("m1_steel_sheet_lift20", "steel +20 µm")]),
    ("26 mm/s (the 'now' stage)", [(f"m2_{t}_sheet_v26", f"{t} 26 mm/s") for t in TOOLS] +
     [("m2_cord_chamber_v26", "cord, chamber, 26"), ("m2_steel_chamber_v26", "steel, chamber, 26")]),
    ("dose and return", [("m1_cord_sheet_dose1p5", "dose 1.5×"), ("m1_cord_sheet", "dose 2×"),
                         ("m1_cord_sheet_dose3", "dose 3×"), ("m1_cord_sheet_retsim", "return before step"),
                         ("m1_cord_sheet_dz20_retsim", "20 µm, return before step")]),
    ("powder", [("m1_cord_sheet", "spec 20–75"), ("m1_cord_sheet_c2063", "commercial 20–63")] +
     [(f"m1_cord_sheet_lot_{k}", f"lot {k}") for k in ("09pol5", "4yghtr", "9fxeqt", "abc57t", "by02uy",
                                                        "c3k0n5", "lo7ty1")]),
    ("contact set", [("m1_cord_sheet", "Γ 1, μ 0.5, μr 0.2"), ("m1_cord_sheet_g05", "Γ 0.5, μ 0.4, μr 0.1"),
                     ("m1_cord_sheet_g2", "Γ 2"), ("m1_cord_sheet_g3", "Γ 3"),
                     ("m1_cord_sheet_g1lo", "μ 0.3, μr 0.05"), ("m1_cord_sheet_g1hi", "μ 0.7, μr 0.3"),
                     ("m1_steel_sheet_g05", "steel Γ 0.5"), ("m1_steel_sheet_g2", "steel Γ 2"),
                     ("m1_cord_chamber_g05", "chamber Γ 0.5"), ("m1_cord_chamber_g2", "chamber Γ 2")]),
    ("issue 501's calibrated powder", [("x_cord_sheet_ref501", "v0 point, cord"), ("p1_cord_sheet", "v1, cord"),
                                       ("p1_steel_sheet", "v1, steel"), ("p1_cord_sheet_v26", "v1, cord 26 mm/s"),
                                       ("p1_cord_sheet_dz20", "v1, cord 20 µm"), ("p1_cord_chamber", "v1, cord, chamber"),
                                       ("p1_cord_sheet_wlo", "v1, w at 5 %"), ("p1_cord_sheet_whi", "v1, w at 95 %"),
                                       ("p1_cord_sheet_murhi", "v1, μr at 95 %")]),
]

# the full-length plates against the 12 mm section: (case, label, tool color index, line style, marker)
FULL = [("m1_cord_sheet", "cord, 12 mm section", 0, "-", "o"),
        ("fl_d40_cord_sheet", "cord, Ø40 plate", 0, "--", "s"),
        ("fl_t3_cord_sheet", "cord, T3 plate", 0, ":", "^"),
        ("m1_steel_sheet", "steel blade, 12 mm section", 1, "-", "o"),
        ("fl_d40_steel_sheet", "steel blade, Ø40 plate", 1, "--", "s"),
        ("fl_d40_cord_sheet_dz20", "cord at 20 µm, Ø40 plate", 2, "--", "D")]


def fullplate_fig(cases, out):
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.6))
    for ax, (key, title) in zip(axes, (("coverage", "coverage by fresh powder"),
                                       ("holes_D50", "area in holes wider than D50"))):
        style(ax)
        for nm, lab, ci, ls, mk in FULL:
            r = cases.get(nm)
            if not r:
                continue
            L = r.get("layers") or []
            ax.plot([d["layer"] + 1 for d in L], [d.get(key) for d in L], color=SERIES[ci], lw=2, ls=ls,
                    marker=mk, ms=5, label=lab)
        ax.set_title(title, fontsize=9.5, color=INK, loc="left")
        ax.set_xlabel("layer", fontsize=8.5, color=INK2)
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
    axes[1].legend(fontsize=7.5, frameon=False, loc="upper right")
    fig.suptitle("Full-length plates against the 12 mm section (simulated, hopper's sheet, 40 mm/s, 30 µm unless "
                 "marked; the full plates are still running)", fontsize=9.5, color=INK2, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(os.path.join(out, "fullplate.png"), dpi=140)
    plt.close(fig)


def sweeps_fig(cases, out):
    fig, axes = plt.subplots(2, len(SWEEPS), figsize=(21, 6.6), gridspec_kw=dict(hspace=0.55))
    for j, (title, items) in enumerate(SWEEPS):
        for i, (key, lab) in enumerate((("fill", "solid ÷ step"), ("coverage", "coverage"))):
            ax = axes[i, j]
            style(ax)
            xs, ys, labs = [], [], []
            for k, (nm, tl) in enumerate(items):
                r = cases.get(nm)
                v = steady(r, key) if r else None
                if v is None:
                    continue
                xs.append(k)
                ys.append(v)
                labs.append(tl + (f" ({nlayers(r)} L)" if nlayers(r) < 10 else ""))
            ax.scatter(xs, ys, s=36, color=SERIES[0], zorder=3, edgecolors=SURF, linewidths=1.2)
            ax.set_xticks(xs, labs, rotation=55, ha="right", fontsize=7)
            ax.set_title(f"{title}: {lab}", fontsize=9, color=INK, loc="left")
            if key == "coverage":
                ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
    fig.suptitle("Sweeps around the baseline (cord on the hopper's sheet, 30 µm, 40 mm/s; mean over the last 4 "
                 "layers, simulated; \"n L\": layers run so far)", fontsize=9.5, color=INK2, x=0.01, ha="left")
    fig.subplots_adjust(left=0.04, right=0.99, top=0.92, bottom=0.2, wspace=0.3)
    fig.savefig(os.path.join(out, "sweeps.png"), dpi=140)
    plt.close(fig)


def hopper_fig(out):
    import re
    rows = []
    for p in sorted(glob.glob(os.path.join(out, "hopper", "*.json"))):
        d = json.load(open(p))
        nm = d.get("name", "")
        m = re.search(r"f_hz([0-9.]+)", nm)
        d.setdefault("f_hz", float(m.group(1)) if m else None)
        m = re.search(r"a_scale([0-9.]+)", nm)
        d.setdefault("a_scale", float(m.group(1).rstrip(".")) if m else 1.0)
        rows.append(d)
    if not rows:
        return []
    fig, axes = plt.subplots(1, 2, figsize=(12, 3.8))
    for ax, hop in zip(axes, ("t3", "d40")):
        style(ax)
        for c, a_sc in zip(SERIES, (0.5, 1.0, 2.0)):
            pts = []
            for d in rows:
                if d.get("hopper") != hop or d.get("volts") != 12.0 or d.get("gamma_w", 1.0) != 1.0 or d.get("t_off"):
                    continue
                if abs((d.get("a_scale") or 1.0) - a_sc) > 1e-6:
                    continue
                f = d.get("f_hz") or 168.8
                pts.append((f, d.get("discharge_rate_late_mg_mm_s")))
            pts = sorted(p for p in pts if p[1] is not None)
            if pts:
                ax.plot([p[0] for p in pts], [p[1] for p in pts], color=c, lw=2, marker="o", ms=5,
                        label=f"{a_sc:g}× the 12 V amplitude")
                ax.annotate(f"{a_sc:g}×", (pts[-1][0], pts[-1][1]), xytext=(6, 0), textcoords="offset points",
                            fontsize=8, color=INK2, va="center")
        ax.set_xlabel("vibration frequency (Hz); 12 V runs at ~169 Hz", fontsize=8.5, color=INK2)
        ax.set_title(f"{'T3' if hop == 't3' else 'Ø40'} hopper: discharge once flowing (mg per mm of slit per s)",
                     fontsize=9, color=INK, loc="left")
    axes[0].legend(fontsize=7.5, frameon=False)
    fig.suptitle("Hopper vibration sweep, real particle size (simulated, DEME; MuJoCo's 12 V waveform time-warped "
                 "and scaled)", fontsize=9.5, color=INK2, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(os.path.join(out, "hopper.png"), dpi=140)
    plt.close(fig)
    return rows


def fmt(v, f="{:.3f}"):
    return "–" if v is None or (isinstance(v, float) and math.isnan(v)) else f.format(v)


def tables(cases, hop, out):
    L = ["# Tables (simulated: DEM at real particle size, Chrono DEM-Engine 3.2, on BYU's ORC)", "",
         "Late = the mean over the last 4 layers (layers 7–10 of 10; runs with fewer than 6 layers so far: layers 3 on, "
         "see the layers column). Layer 1 is the first stroke on the bare plate. Solid/step is the solid laid per layer "
         "over the layer step (the bed's packing once its surface keeps a steady depth below the land; a fully packed "
         "layer at 0.5 gives 0.50). Coverage and holes are seen from above (holes: wider than D50). Sa is the bed's "
         "arithmetic roughness. D50 is by volume. Dose on plate is the share of each layer's dose that ended on the "
         "plate. Fx is the tool's mean drag per meter of tool width. Thrown is the most particles above 3 mm at once. "
         "dt is the time step as a fraction of the smallest sphere's Rayleigh time.", "",
         "| Case | layers | solid/step | coverage | holes | Sa (µm) | layer 1 coverage | D50 laid/dose (µm) | "
         "dose on plate | Fx (N/m) | thrown (max) | overflow (spheres) | dt | GPU wall (h) |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for nm in sorted(cases):
        r = cases[nm]
        s = r["summary"]
        lay = late_layers(r)
        d50 = [d["D_laid_um"][1] for d in lay if d.get("D_laid_um")]
        fx = steady(r, "Fx_mean_N_per_m")
        L.append(f"| {nm} | {s['n_layers']} | {fmt(steady(r, 'fill'), '{:.2f}')} | "
                 f"{fmt(steady(r, 'coverage'), '{:.0%}')} | {fmt(steady(r, 'holes_D50'), '{:.0%}')} | "
                 f"{fmt(steady(r, 'Sa_um'), '{:.1f}')} | {fmt(steady(r, 'coverage_L1'), '{:.0%}')} | "
                 f"{fmt(float(np.nanmean(d50)) if d50 else None, '{:.1f}')}/{fmt(s.get('D50_dose_um'), '{:.1f}')} | "
                 f"{fmt(steady(r, 'dose_on_plate'), '{:.0%}')} | {fmt(abs(fx) if fx is not None else None, '{:.3f}')} | "
                 f"{s.get('thrown_max', '–')} | {s.get('overflow_total', '–')} | "
                 f"{fmt(r['config'].get('dt_fac', 0.2), '{:g}')} | {fmt((r.get('wall_s') or 0) / 3600, '{:.1f}')} |")
    if hop:
        L += ["", "## Hopper sweep", "",
              "| Case | discharged (mg/mm) | rate early (mg/mm/s) | rate once flowing (mg/mm/s) | sheet top (mm) | "
              "f (Hz) | amplitude × 12 V |", "|---|---|---|---|---|---|---|"]
        for d in hop:
            L.append(f"| {d['name']} | {fmt(d.get('discharged_mg_per_mm'), '{:.2f}')} | "
                     f"{fmt(d.get('discharge_rate_early_mg_mm_s'), '{:.1f}')} | "
                     f"{fmt(d.get('discharge_rate_late_mg_mm_s'), '{:.1f}')} | {fmt(d.get('sheet_top_mm'), '{:.2f}')} | "
                     f"{fmt(d.get('f_hz'), '{:.0f}')} | {fmt(d.get('a_scale'), '{:g}')} |")
    open(os.path.join(out, "tables.md"), "w").write("\n".join(L) + "\n")


if __name__ == "__main__":
    out = sys.argv[1]
    cases = load_cases(out)
    tool_feed(cases, out)
    layers_fig(cases, out)
    fullplate_fig(cases, out)
    sweeps_fig(cases, out)
    hop = hopper_fig(out)
    tables(cases, hop, out)
    print("figures for", len(cases), "cases and", len(hop), "hopper runs in", out)
