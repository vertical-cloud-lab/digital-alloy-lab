"""Figures for the field, interference and shielding models (issue 551).

Every figure comes in two variants: img/<name>.png for the README and img/video/<name>.png at 1920 x 1080 px with no
text under 24 pt. Colors: the dataviz skill's reference palette (validated: categorical slots in fixed order, text in
text inks, recessive grid). Run after shielding.py, interference.py and capacitance2d.py:

    python3 plots.py
"""
from __future__ import annotations

import json
import math
import pathlib

import matplotlib
import matplotlib.ticker

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import BoundaryNorm, ListedColormap  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"
IMG = HERE / "img"
VID = IMG / "video"

SLOTS = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]   # blue, orange, aqua, yellow, magenta, green
MARKERS = ["o", "s", "D", "^", "v", "P"]
TEXT, TEXT2, GRID, BASE, BAND = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#f4f4f4"
SEQ = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#257de0", "#1b64be", "#1757ac", "#0e3d7e"]   # blue 100..700


def sizes(video):
    if video:
        return dict(fig=(19.2, 10.8), dpi=100, base=24, title=40, label=26, lw=3.0, ms=11, ref=2.2, grid=1.0)
    return dict(fig=(11.0, 6.2), dpi=150, base=10, title=13, label=11, lw=1.6, ms=6, ref=1.1, grid=0.6)


def setup(video):
    s = sizes(video)
    plt.rcParams.update({
        "font.size": s["base"], "axes.titlesize": s["label"], "axes.labelsize": s["label"],
        "xtick.labelsize": s["base"], "ytick.labelsize": s["base"], "legend.fontsize": s["base"],
        "figure.titlesize": s["title"], "text.color": TEXT, "axes.labelcolor": TEXT, "xtick.color": TEXT2,
        "ytick.color": TEXT2, "axes.edgecolor": BASE, "axes.linewidth": 0.8 if not video else 1.4,
        "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
        "grid.linewidth": s["grid"], "grid.linestyle": "-", "axes.axisbelow": True, "legend.frameon": False,
        "font.family": "DejaVu Sans", "axes.titlelocation": "left", "axes.titleweight": "bold",
        "axes.titlecolor": TEXT, "savefig.facecolor": "white", "figure.facecolor": "white",
    })
    return s


def save(fig, name, video):
    path = (VID if video else IMG) / f"{name}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    s = sizes(video)
    if video:
        fig.savefig(path, dpi=s["dpi"])        # exact 1920 x 1080: no bbox_inches
    else:
        fig.savefig(path, dpi=s["dpi"], bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)
    print("wrote", path.relative_to(HERE))


def ref_line(ax, y=None, x=None, text="", s=None, where="right", va="bottom"):
    kw = dict(color=TEXT2, lw=s["ref"], ls=(0, (5, 3)), zorder=2)
    if y is not None:
        ax.axhline(y, **kw)
        xt = 0.995 if where == "right" else 0.005
        ax.text(xt, y, " " + text + " ", transform=ax.get_yaxis_transform(), ha=where, va=va, color=TEXT2,
                fontsize=s["base"])
    else:
        ax.axvline(x, **kw)
        ax.text(x, 0.99, " " + text, transform=ax.get_xaxis_transform(), ha="left", va="top", color=TEXT2,
                fontsize=s["base"])


# ------------------------------------------------------------------------------------------------
# 1. Shielding effectiveness vs frequency, three field types, six enclosure options
# ------------------------------------------------------------------------------------------------
SE_OPTIONS = [("metal_al_nogasket", "1a  Hammond 1590D + hood, as built"), ("metal_steel", "1b  Steel DIN box, 1 mm"),
              ("plastic_can", "2   Plastic DIN housing + steel can"), ("print_protopasta", "3a  Proto-pasta PLA print"),
              ("print_graphene", "3b  Graphene PLA print"), ("print_electrifi", "3c  Electrifi print")]
BANDS = [(50, 200, "60 Hz"), (6.5e4, 1.5e5, "SMPS"), (1.6e6, 6.5e6, "2 MHz"), (3e7, 3e8, "VHF")]


def fig_shielding(video):
    s = setup(video)
    sw = json.loads((OUT / "shielding_sweep.json").read_text())
    f = np.array(sw["f_Hz"])
    fig, axs = plt.subplots(1, 3, figsize=s["fig"], sharey=True)
    titles = {"H": "Magnetic near field", "E": "Electric near field (0.1 m)", "plane": "Plane wave"}
    for ax, fld in zip(axs, ("H", "E", "plane")):
        for b_i, (lo, hi, lab) in enumerate(BANDS):
            ax.axvspan(lo, hi, color=BAND, zorder=0, lw=0)
            yl = 121 + (11 if (video and b_i % 2) else 0)        # staggered in the video variant
            ax.text(math.sqrt(lo * hi), yl, lab, ha="center", va="bottom", color=TEXT2, fontsize=s["base"],
                    clip_on=False)
        for i, (key, lab) in enumerate(SE_OPTIONS):
            y = np.clip(np.array(sw[key][fld]), 0, 120)
            ax.plot(f, y, color=SLOTS[i], lw=s["lw"], label=lab, zorder=3)
        ax.set_xscale("log")
        ax.set_xlim(10, 1e9)
        ax.set_ylim(0, 120)
        ax.set_xticks([1e2, 1e4, 1e6, 1e8])
        ax.set_xticklabels(["100 Hz", "10 kHz", "1 MHz", "100 MHz"])
        ax.set_title(titles[fld], pad=(88 if video else 22))
        ax.set_xlabel("Frequency")
    axs[0].set_ylabel("Shielding effectiveness, dB (model)")
    h, lab = axs[0].get_legend_handles_labels()
    fig.legend(h, lab, loc="lower center", ncol=2 if video else 3, bbox_to_anchor=(0.5, 0.0), handlelength=2.0,
               columnspacing=2.0)
    fig.suptitle("Enclosure options: shielding with the connector cutouts and seams as open slots (model; capped at "
                 "120 dB)" if not video else "Enclosure shielding (model)", x=0.01, ha="left")
    fig.subplots_adjust(left=0.07, right=0.985, top=0.78 if video else 0.82, bottom=0.36 if video else 0.24,
                        wspace=0.08)
    save(fig, "shielding_se_vs_frequency", video)


# ------------------------------------------------------------------------------------------------
# 2. Margin to each victim's threshold at the four candidate positions
# ------------------------------------------------------------------------------------------------
VICTIMS = [("board", "analog_board", "0-10 V output loop (board)"), ("board", "permit_rc", "Permit RC nodes (board)"),
           ("board", "wd_rc", "Watchdog RC node (board)"), ("board", "clock", "Clock legs (board)"),
           ("board", "gate_logic", "Gate, logic side (board)"), ("board", "gate_board", "Gate, laser side (board)"),
           ("cables", "xy2_dm", "XY2-100 pair, differential"), ("cables", "xy2_cm", "XY2-100, common mode"),
           ("cables", "laser_analog_dm", "Laser AOUT/AGND pair")]


def fig_margins(video):
    s = setup(video)
    res = json.loads((OUT / "interference.json").read_text())["positions"]
    keys = ["P1", "P2", "P3", "P4"]
    names = {"P1": "P1 cabinet, rail B", "P2": "P2 cabinet, by rail D", "P3": "P3 bench (PC's place)",
             "P4": "P4 gantry, by the head"}
    fig, ax = plt.subplots(figsize=s["fig"])
    yy = np.arange(len(VICTIMS))[::-1]
    allv = []
    for i, (grp, vk, lab) in enumerate(VICTIMS):
        vals = []
        for pk in keys:
            r = res[pk][grp][vk]
            vals.append(r["margin_dB_open"] if grp == "board" else r["margin_dB_unshielded"])
        allv += vals
        ax.plot([min(vals), max(vals)], [yy[i]] * 2, color=GRID, lw=s["lw"] * 2.5, zorder=1, solid_capstyle="round")
        for j, v in enumerate(vals):
            ax.plot(v, yy[i], marker=MARKERS[j], color=SLOTS[j], ms=s["ms"], ls="none", zorder=3,
                    markeredgecolor="white", markeredgewidth=1.0 if not video else 1.6)
    ax.set_yticks(yy)
    ax.set_yticklabels([v[2] for v in VICTIMS], color=TEXT)
    ax.grid(axis="y", visible=False)
    ax.set_xlim(0, 5 * math.ceil(max(allv) / 5) + 5)
    ax.set_xlabel("Margin below threshold, dB (simulated)" if video else
                  "Margin below the victim's threshold, dB (simulated; board: no enclosure, cables: unshielded)")
    ref_line(ax, x=0, text="threshold", s=s)
    hl = [Line2D([], [], marker=MARKERS[j], color=SLOTS[j], ls="none", ms=s["ms"], label=names[k])
          for j, k in enumerate(keys)]
    ax.legend(handles=hl, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2 if video else 4, handletextpad=0.3,
              columnspacing=1.6)
    lo, hi = 5 * math.floor(min(allv) / 5), 5 * math.ceil(max(allv) / 5)
    fig.suptitle(f"Magnetic pickup is {lo}-{hi} dB under every threshold at every position (simulated)" if not video
                 else "Magnetic pickup vs threshold (simulated)", x=0.01, ha="left")
    fig.subplots_adjust(left=0.30 if video else 0.24, right=0.97, top=0.76 if video else 0.84,
                        bottom=0.12 if video else 0.11)
    save(fig, "interference_margins", video)


# ------------------------------------------------------------------------------------------------
# 3. Transient common mode on the XY2-100 cable: braid and bonding vs separation
# ------------------------------------------------------------------------------------------------
def fig_transient(video):
    s = setup(video)
    d = json.loads((OUT / "capacitance2d.json").read_text())
    cases = d["cases"]
    scen = [("eft", "EFT 2 kV / 5 ns")] + ([] if video else [("contactor", "Contactor arc 500 V / 50 ns")])
    lifts = [(0, "on the grounded frame"), (40, "40 mm above the frame")]
    fig, axs = plt.subplots(len(scen), 2, figsize=s["fig"], sharex=True, sharey=True, squeeze=False)
    series = [("Vcm_360_V", True, "Braid, 360-degree bond"), ("Vcm_pigtail_V", True, "Braid, 50 mm pigtail"),
              ("Vcm_unshielded_lumped_V", False, "No braid, short cable (4.7 nF holds it)"),
              ("Vcm_unshielded_local_V", False, "No braid, far from the 4.7 nF (bound)")]
    for r_i, (sk, slab) in enumerate(scen):
        for c_i, (lift, llab) in enumerate(lifts):
            ax = axs[r_i][c_i]
            for j, (field, sh, lab) in enumerate(series):
                xs, ys = [], []
                for c in cases:
                    if c["lift_mm"] == lift and c["shielded"] == sh:
                        row = next(r for r in c["scenarios"] if r["key"] == sk)
                        xs.append(c["gap_mm"])
                        ys.append(max(row[field], 1e-4))
                ax.plot(xs, ys, color=SLOTS[j], lw=s["lw"], marker=MARKERS[j], ms=s["ms"], label=lab, zorder=3,
                        markeredgecolor="white", markeredgewidth=0.8 if not video else 1.4)
            ax.set_yscale("log")
            ax.set_ylim(1e-4, 3e3)
            ax.set_yticks([1e-4, 1e-2, 1, 1e2])
            ax.set_yticklabels(["0.1 mV", "10 mV", "1 V", "100 V"])     # no superscripts (video text >= 24 pt)
            ax.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
            ax.set_xticks([0, 20, 50, 100])
            if c_i == 0:
                ref_line(ax, y=7.0, text="RS-422 common-mode limit, 7 V", s=s, where="right")
            else:
                ax.axhline(7.0, color=TEXT2, lw=s["ref"], ls=(0, (5, 3)), zorder=2)
            ax.set_title(f"{slab}, {llab}" if not video else f"Cables {llab}", pad=8)
            if r_i == len(scen) - 1:
                ax.set_xlabel("Gap to the aggressor cable, mm" if video else
                              "Gap between the XY2-100 cable and the aggressor cable, mm")
            if c_i == 0:
                ax.set_ylabel("Peak common mode, V")
    h, lab = axs[0][0].get_legend_handles_labels()
    fig.legend(h, lab, loc="lower center", ncol=2, bbox_to_anchor=(0.5, 0.0), columnspacing=2.0)
    fig.suptitle("XY2-100 cable beside a line carrying a fast transient, 1 m side by side (2D field solve + lumped "
                 "model; floor 0.1 mV)" if not video else "EFT burst onto the XY2-100 cable (model)", x=0.01, ha="left")
    fig.subplots_adjust(left=0.09 if video else 0.08, right=0.985, top=0.83 if video else 0.88,
                        bottom=0.30 if video else 0.17, hspace=0.32, wspace=0.06)
    save(fig, "transient_common_mode", video)


# ------------------------------------------------------------------------------------------------
# 4. Field map: a vertical slice through the cabinet and the bench at x = 490 mm
# ------------------------------------------------------------------------------------------------
def field_slice(x_mm=490.0, step=5.0):
    import interference as IF   # noqa: PLC0415
    ys = np.arange(-250.0, 480.0 + step, step)
    zs = np.arange(-300.0, 800.0 + step, step)
    Y, Z = np.meshgrid(ys, zs)
    P = np.stack([np.full(Y.size, x_mm), Y.ravel(), Z.ravel()], axis=1) / 1000.0
    inside = IF.inside_cab(P * 1000.0)
    fam = {"mains": np.zeros(Y.size), "edges": np.zeros(Y.size)}
    for src in IF.SOURCES:
        Bu = IF.source_B_at(src, P)
        Bm = np.linalg.norm(Bu, axis=1) if Bu.ndim == 2 else Bu
        for (cl, f, pk, rate) in src["comps"]:
            att = 10 ** (IF.cabinet_se_H(f) / 20)
            a = np.where(inside != bool(src["inside"]), att, 1.0)
            v = Bm * pk / a * 1e6
            if f <= 200:
                fam["mains"] += v
            elif 1e3 <= f < 2e4:
                fam["edges"] += v
    return ys, zs, {k: v.reshape(Y.shape) for k, v in fam.items()}


def fig_fieldmap(video, cache={}):
    s = setup(video)
    if "slice" not in cache:
        cache["slice"] = field_slice()
    ys, zs, fam = cache["slice"]
    pl = json.loads((OUT / "placement.json").read_text())["positions"]
    levels = [0.01, 0.03, 0.1, 0.3, 1, 3, 10, 30, 100]
    cmap = ListedColormap(SEQ)
    cmap.set_under("#ffffff")
    cmap.set_over(SEQ[-1])
    norm = BoundaryNorm(levels, cmap.N)
    fig, axs = plt.subplots(1, 2, figsize=s["fig"], sharey=True)
    for ax, (k, lab) in zip(axs, (("mains", "60-180 Hz mains family"), ("edges", "SSR and galvo edges, 1-20 kHz"))):
        im = ax.pcolormesh(ys, zs, np.clip(fam[k], 1e-4, 1e4), cmap=cmap, norm=norm, shading="nearest",
                           rasterized=True)
        ax.add_patch(Rectangle((-180, 140), 609.6, 609.6, fill=False, ec=TEXT2, lw=s["ref"], ls="-"))
        ax.text(-170, 755, "cabinet", color=TEXT, fontsize=s["base"], va="bottom",
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
        ax.axhline(-272.6, color=TEXT2, lw=s["ref"])
        ax.text(-240, -268, "bench", color=TEXT, fontsize=s["base"], va="bottom",
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
        for pk in ("P1", "P2", "P3"):
            b = pl[pk]["box_bbox_world_mm"]
            ax.add_patch(Rectangle((b[1], b[2]), b[4] - b[1], b[5] - b[2], fill=False, ec=TEXT, lw=s["lw"] * 0.9))
            ax.text(b[1] + 4, b[5] + 6, pk, color=TEXT, fontsize=s["base"], fontweight="bold", va="bottom",
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
        ax.set_title(lab, pad=8)
        ax.set_xlabel("y, mm (front to back)")
        ax.set_aspect("equal")
        ax.grid(False)
        ax.set_xlim(ys[0], ys[-1])
        ax.set_ylim(zs[0], zs[-1])
    axs[0].set_ylabel("z, mm")
    top, bottom = (0.86, 0.12) if video else (0.88, 0.10)
    fig.subplots_adjust(left=0.08, right=0.80, top=top, bottom=bottom, wspace=0.10)
    cax = fig.add_axes([0.83, bottom + 0.06, 0.018, (top - bottom) * 0.8])
    cb = fig.colorbar(im, cax=cax, extend="both")
    cb.set_label("Peak |B|, µT (simulated, sum of sources)")
    cb.set_ticks(levels)
    cb.set_ticklabels([f"{v:g}" for v in levels])
    cb.outline.set_edgecolor(BASE)
    fig.suptitle("Magnetic field in a vertical slice through the cabinet and the bench, x = 490 mm (simulated; P4 is "
                 "off this slice)" if not video else "Magnetic field at x = 490 mm (simulated)", x=0.01, ha="left")
    save(fig, "field_map_x490", video)


# ------------------------------------------------------------------------------------------------
# 5. At P3: the worst induced noise on every victim, magnetic and electric, without and with the box / braid
# ------------------------------------------------------------------------------------------------
P3_ROWS = [("analog_board", "0-10 V stage input"), ("heartbeat", "Heartbeat line"), ("gate_logic", "Gate, logic side"),
           ("gate_board", "Gate, laser side"), ("wd_rc", "Watchdog RC nodes"), ("rs422_board", "RS-422 pairs on board"),
           ("clock", "Clock legs"), ("dwell_filter", "Dwell-fault filter"), ("permit_rc", "Permit RC nodes"),
           ("xy2_dm", "DB-25 cable, differential"), ("xy2_cm", "DB-25 cable, common mode")]


def fig_noise_p3(video):
    s = setup(video)
    sm = json.loads((OUT / "summary.json").read_text())
    nets, xy2 = sm["board_nets_P3"], sm["db25_xy2_cable_P3"]
    fig, ax = plt.subplots(figsize=s["fig"])
    yy = np.arange(len(P3_ROWS))[::-1]
    lo_all, hi_all = [], []
    for i, (k, lab) in enumerate(P3_ROWS):
        if k in nets:
            off, on, rng = nets[k]["worst_margin_dB"]["no_box"], nets[k]["worst_margin_dB"]["in_1590D"], None
        else:
            part = xy2["differential" if k == "xy2_dm" else "common_mode"]
            m, e = part["magnetic_simulated"], part["electric_model"]
            held = e.get("margin_unshielded_held_dB", e.get("margin_unshielded_dB"))
            off = min(m["margin_unshielded_dB"], e["margin_unshielded_local_bound_dB"])
            rng = (off, min(m["margin_unshielded_dB"], held))
            on = min(m["margin_braid_360_dB"], e["margin_braid_360_dB"])
        ax.plot([off, on], [yy[i]] * 2, color=GRID, lw=s["lw"] * 2.0, zorder=1, solid_capstyle="round")
        if rng:
            ax.plot(rng, [yy[i]] * 2, color=SLOTS[1], lw=s["lw"] * 2.0, alpha=0.35, zorder=2, solid_capstyle="round")
        ax.plot(off, yy[i], marker="s", color=SLOTS[1], ms=s["ms"], ls="none", zorder=3, markeredgecolor="white",
                markeredgewidth=1.6 if video else 1.0)
        ax.plot(on, yy[i], marker="o", color=SLOTS[0], ms=s["ms"], ls="none", zorder=3, markeredgecolor="white",
                markeredgewidth=1.6 if video else 1.0)
        lo_all.append(off)
        hi_all.append(on)
    ax.set_yticks(yy)
    ax.set_yticklabels([r[1] for r in P3_ROWS], color=TEXT)
    ax.grid(axis="y", visible=False)
    ax.set_xlim(10 * math.floor(min(lo_all) / 10) - 5, 10 * math.ceil(max(hi_all) / 10) + 5)
    ax.axvline(0, color=TEXT2, lw=s["ref"], ls=(0, (5, 3)), zorder=2)
    ax.text(-0.8, 0.99, "threshold ", transform=ax.get_xaxis_transform(), ha="right", va="top", color=TEXT2,
            fontsize=s["base"])
    ax.set_xlabel("Margin below threshold, dB (worst of magnetic and electric; model)")
    hl = [Line2D([], [], marker="s", color=SLOTS[1], ls="none", ms=s["ms"], label="no box, unshielded cable"),
          Line2D([], [], color=SLOTS[1], lw=s["lw"] * 2.0, alpha=0.35, label="unshielded cable: between its bounds"),
          Line2D([], [], marker="o", color=SLOTS[0], ls="none", ms=s["ms"], label="in the 1590D, braid bonded 360°")]
    ax.legend(handles=hl, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2 if video else 3, handletextpad=0.4,
              columnspacing=1.6)
    fig.suptitle("At P3 the box and a braided cable keep every net under its threshold (model)" if not video
                 else "Box and braid keep every net under threshold", x=0.01, ha="left")
    fig.subplots_adjust(left=0.27 if video else 0.22, right=0.97, top=0.76 if video else 0.84,
                        bottom=0.12 if video else 0.11)
    save(fig, "noise_p3", video)


if __name__ == "__main__":
    for video in (False, True):
        fig_shielding(video)
        fig_margins(video)
        fig_transient(video)
        fig_fieldmap(video)
        fig_noise_p3(video)
