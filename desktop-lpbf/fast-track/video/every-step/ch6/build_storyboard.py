#!/usr/bin/env python3
"""Every-step video (issue 476), chapter 6: testing and commissioning.

Writes storyboard.json and the chapter's drawn stills (assets/*.png) from the repo's own files, so the numbers on
screen trace to them:

- the schedule model's tasks and milestones: desktop-lpbf/fast-track/out/schedule.csv (fast_track.py);
- the purge table: desktop-lpbf/fast-track/out/purge.csv;
- ftctl's limits and commissioning defaults, imported from desktop-lpbf/fast-track/control/ftctl/config.py and
  commission.py (no bytecode is written into that folder);
- the rung 1 and rung 2 programs and the first coupon build: desktop-lpbf/fast-track/process/out/*.npz (their
  JSON meta) and process_window.json;
- the earlier assembly video's hold points and close-ups: desktop-lpbf/fast-track/video/v4/out/timeline.json.

Numbers that live only in a README (the interlock model's counts, the back-reflection study's watts, Edison's
checks) are written here with the file and section they come from; README.md in this folder lists every source.

    /tmp/venv/bin/python desktop-lpbf/fast-track/video/every-step/ch6/build_storyboard.py            # json + assets
    /tmp/venv/bin/python desktop-lpbf/fast-track/video/every-step/ch6/build_storyboard.py --no-assets
"""
from __future__ import annotations

import argparse
import contextlib
import csv
import inspect
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REL = "desktop-lpbf/fast-track/video/every-step/ch6"
ES_DIR = "/home/runner/work/digital-alloy-lab/digital-alloy-lab/desktop-lpbf/fast-track/video/every-step"

# colors: the video's dark theme (es.py) and the dataviz reference palette's dark categorical and status steps,
# validated on #0d1117 (validate_palette.js: slots 1-3 pass every check)
BG, PANEL, FG, DIM, GRID = "#0d1117", "#161b22", "#e6edf3", "#8b949e", "#30363d"
C1, C2, C3 = "#338ced", "#e76624", "#00a888"
GOOD, WARN, SERIOUS, CRIT = "#0aac23", "#fbb315", "#f18a59", "#dc3c3d"


# ------------------------------------------------------------------------------------------------ inputs
def load_inputs(root: Path) -> dict:
    ft = root / "desktop-lpbf/fast-track"
    d: dict = {}

    # schedule model (working days), FT-1 with both stages on one purchase order
    alt = "FT-1 purge-box LPBF (stages on one PO)"
    sched = {}
    with open(ft / "out/schedule.csv") as f:
        for r in csv.DictReader(f):
            if r["alternative"] == alt:
                sched[r["task"]] = tuple(float(r[k]) for k in ("start_low_d", "start_high_d", "finish_low_d",
                                                                 "finish_high_d"))
    d["sched"], d["alt"] = sched, alt

    with open(ft / "out/purge.csv") as f:
        d["purge"] = {int(r["target_ppm"]): r for r in csv.DictReader(f)}

    # ftctl: limits and commissioning defaults, read from the code itself
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(ft / "control"))
    from ftctl import commission, config, faults  # noqa: E402
    cfg = config.Config()
    d["cfg"], d["config"], d["commission"] = cfg, config, commission
    d["n_faults"] = len(faults.Code)          # issue 493: counted from faults.py, not typed in
    d["sig"] = {f.__name__: {k: v.default for k, v in inspect.signature(f).parameters.items()
                             if v.default is not inspect._empty}
                for f in (commission.focus_ladder, commission.hot_piston_test, commission.dose_calibration,
                          commission.dose_spread_test, commission.chain_proof_test)}
    d["layer_g"] = commission.layer_mass_g()
    d["ladder"] = [commission.ladder_layer(index=i, y=(i - 2) * d["sig"]["focus_ladder"]["pitch"]).segs[0].tolist()
                   for i in range(len(d["sig"]["focus_ladder"]["dz_mm"]))]
    d["pm"] = {t: config.perfect_mixing_minutes(cfg.gas, t) for t in (1000, 500, 100)}

    # process: programs and the melt-pool model's starting sets
    import numpy as np
    def meta(name):
        z = np.load(ft / "process/out" / name, allow_pickle=True)
        m = z["meta"]
        return json.loads(str(m.item() if m.shape == () else m))
    d["rung1"], d["rung2"], d["build"] = (meta("rung1_bare_plate.npz"), meta("rung2_single_tracks.npz"),
                                          meta("build_first_coupons_15mm.npz"))
    d["pw"] = json.load(open(ft / "process/out/process_window.json"))

    # the earlier assembly video (v4): hold points and the close-ups at the ends of chapters 5 and 6
    tl = json.load(open(ft / "video/v4/out/timeline.json"))
    d["v4len"] = {int(k): float(v["length_s"]) for k, v in tl.items()}
    d["v4hold"] = {e["id"]: (int(k), float(e["t0"]), float(e["t1"])) for k, v in tl.items() for e in v["ev"]
                   if e.get("kind") == "check"}
    return d


# ------------------------------------------------------------------------------------------------ helpers
def fmt(x, nd=1):
    s = f"{x:.{nd}f}"
    return s.rstrip("0").rstrip(".") if "." in s else s


def days(t):
    return f"{fmt(t[2], 0)}–{fmt(t[3], 0)}"


def water_dT(P_W, flow_Lpm=2.0, rho=0.998, cp=4184.0):
    """Calorimetric check: temperature rise of the dump's water (K) for P watts, P = m_dot c dT."""
    return P_W / (flow_Lpm / 60.0 * rho * cp)


def rung2_class(P, v, hot=False):
    """process/README.md §2.2: rung 2 (25 °C) continuous except 155 W at >= 1.25 m/s and 205 W at 2.5 m/s (too
    shallow); keyhole at 255 W/0.62, 305 W <= 0.94, 355 W <= 1.25 m/s. Rung 3 (200 °C): only 155 W at 2.5 m/s too
    shallow, the same keyhole corner."""
    if (P == 255 and v <= 0.62) or (P == 305 and v <= 0.94) or (P == 355 and v <= 1.25):
        return "K"
    if hot:
        return "S" if (P == 155 and v >= 2.5) else "C"
    return "S" if (P == 155 and v >= 1.25) or (P == 205 and v >= 2.5) else "C"


# ------------------------------------------------------------------------------------------------ assets
def draw_assets(d: dict, out: Path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import patches
    import numpy as np

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 21, "text.color": FG, "axes.labelcolor": FG,
                         "xtick.color": FG, "ytick.color": FG, "axes.edgecolor": GRID, "axes.facecolor": BG,
                         "figure.facecolor": BG, "savefig.facecolor": BG})
    out.mkdir(parents=True, exist_ok=True)

    def fig(w=1300, h=880):
        return plt.figure(figsize=(w / 100, h / 100), dpi=100)

    def canvas(f):
        ax = f.add_axes([0, 0, 1, 1])
        ax.set_xlim(0, f.get_figwidth() * 100)
        ax.set_ylim(f.get_figheight() * 100, 0)
        ax.axis("off")
        return ax

    def save(f, name):
        f.savefig(out / name, dpi=100)
        plt.close(f)

    def box(ax, x, y, w, h, text, ec=C1, fc=PANEL, size=21, bold=False, color=FG):
        ax.add_patch(patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=10", fc=fc, ec=ec,
                                            lw=2.5))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=size, color=color,
                weight="bold" if bold else "normal", linespacing=1.25)

    def arrow(ax, x0, y0, x1, y1, color=DIM):
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", color=color, lw=2.5,
                                                                      mutation_scale=24))

    def style(ax):
        ax.grid(True, color=GRID, lw=1)
        ax.set_axisbelow(True)
        for s in ax.spines.values():
            s.set_color(GRID)
        ax.tick_params(labelsize=20, length=0, pad=8)

    # 1. the ladder -------------------------------------------------------------------------------------------
    f = fig()
    ax = canvas(f)
    steps = [("S1", "optics bench", ["guide laser only", "laser, head, card", "field on a target"]),
             ("S2", "box round the beam", ["first emission", "power, focus, field", "interlocks, Class 1"]),
             ("FT-0", "gas and heat", ["purge, 200 °C", "rung 1: bare plate", "rungs 2–3: a layer"]),
             ("FT-1", "piston, recoater", ["dose and spread", "rung 4: coupons"])]
    gates = [None, "LSO, laser circuit", "EHS: argon,\nthen powder", "stages in,\nFT-0 works"]
    w, gx, x0 = 296, 18, 26
    for i, (name, sub, lines) in enumerate(steps):
        x, top = x0 + i * (w + gx), 560 - i * 128
        ax.add_patch(patches.FancyBboxPatch((x, top), w, 850 - top, boxstyle="round,pad=0,rounding_size=10",
                                            fc=PANEL, ec=C1, lw=2.5))
        ax.text(x + 18, top + 14, name, fontsize=32, weight="bold", va="top")
        ax.text(x + 18, top + 66, sub, fontsize=20, color=DIM, va="top")
        for j, ln in enumerate(lines):
            ax.text(x + 18, top + 114 + j * 40, ln, fontsize=21, va="top")
        if gates[i]:
            ax.plot([x + 26], [top - 52], marker="D", ms=18, color=C2)
            ax.text(x + 50, top - 52, gates[i], fontsize=20, color=FG, va="center", linespacing=1.1)
    ax.plot([40], [44], marker="D", ms=16, color=C2)
    ax.text(62, 44, "a gate: people sign off first", fontsize=20, va="center")
    ax.text(1270, 44, "FT-1T3 (three bars): out of scope", fontsize=20, color=DIM, va="center", ha="right")
    save(f, "ladder.png")

    # 2. the schedule (full width) ------------------------------------------------------------------------------
    s = d["sched"]
    rows = [("LSO: registration, SOP", "LSO registration and SOP"),
            ("EHS review (Al powder)", "EHS review (Al powder)"),
            ("the laser's 208/240 V circuit", "208/240 V circuit for the laser"),
            ("bench check: laser, scan head", "bench check of laser + scan head"),
            ("assemble the mechanism", "assemble mechanism in the box"),
            ("purge and heat commissioning", "purge and heat commissioning"),
            ("interlock commissioning", "interlock commissioning"),
            ("FIRST TRACKS", "FIRST TRACKS"),
            ("powder layers: dose, spread, pads", "powder layers: dose, spread, pads"),
            ("FIRST COUPONS", "FIRST COUPONS")]
    f = fig(1840, 880)
    ax = f.add_axes([0.235, 0.15, 0.745, 0.74])
    for k, (lab, key) in enumerate(rows):
        sl, sh, fl, fh = s[key]
        ax.barh(k - 0.2, max(fl - sl, 0.25), left=sl, height=0.36, color=C1)
        ax.barh(k + 0.2, max(fh - sh, 0.25), left=sh, height=0.36, color=C2)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows], fontsize=21)
    for t in ax.get_yticklabels():
        if t.get_text().isupper() or t.get_text().startswith("FIRST"):
            t.set_weight("bold")
    ax.invert_yaxis()
    ax.set_xlim(0, 60)
    ax.set_xlabel("working days from day 0", fontsize=21, color=DIM)
    style(ax)
    ax.grid(False, axis="y")
    h1 = patches.Patch(color=C1, label="early: every task at its shortest")
    h2 = patches.Patch(color=C2, label="late: every task at its longest")
    ax.legend(handles=[h1, h2], loc="lower right", fontsize=20, frameon=False, labelcolor=FG)
    f.text(0.235, 0.02, "fast_track.py → out/schedule.csv, FT-1 with both stages on one PO (model; task lengths "
                        "are estimates)", fontsize=19, color=DIM)
    save(f, "schedule.png")

    # 3. the interlock chain ----------------------------------------------------------------------------------
    f = fig()
    ax = canvas(f)
    ax.text(40, 48, "on each of two channels, in series", fontsize=21, color=DIM, va="center")
    names = ["E-stop", "lid\nswitch", "beam-tube\nswitch", "key", "2 thermo-\nstats, 75 °C"]
    bw, bx = 214, [40, 286, 532, 778, 1024]
    for i, n in enumerate(names):
        box(ax, bx[i], 90, bw, 118, n)
        if i:
            arrow(ax, bx[i - 1] + bw + 2, 149, bx[i] - 2, 149)
    arrow(ax, 1131, 210, 760, 318)
    box(ax, 450, 320, 400, 120, "safety relay\n(two channels)", ec=C2, bold=True, size=23)
    box(ax, 60, 330, 280, 100, "SAFETY RESET\n(manual)", ec=DIM)
    arrow(ax, 342, 380, 448, 380)
    outs = [(40, "laser interlock\nloop 1"), (340, "laser interlock\nloop 2"), (640, "stops the scan\ncard's list"),
            (940, "Pi input:\nSAFETY_OK")]
    for x, t in outs:
        box(ax, x, 560, 280, 118, t, ec=C3)
        arrow(ax, 650, 442, x + 140, 558)
    ax.text(650, 748, "outputs drop in ≤ 15 ms · the laser is off in < 500 ms", fontsize=21, ha="center")
    ax.text(650, 800, "software can only request emission", fontsize=21, ha="center", color=DIM)
    save(f, "chain.png")

    # 4. the drop-timing criterion ----------------------------------------------------------------------------
    f = fig()
    ax = f.add_axes([0.05, 0.16, 0.9, 0.66])
    lv = {"lid switch": 3.0, "relay outputs": 1.8, "laser PS Active": 0.6}
    for name, y0 in lv.items():
        ax.text(-95, y0 + 0.62, name, fontsize=21, va="bottom")
    ax.plot([-100, 0, 0, 700], [3.5, 3.5, 3.0, 3.0], color=C1, lw=3.5)
    ax.plot([-100, 15, 15, 700], [2.3, 2.3, 1.8, 1.8], color=C1, lw=3.5)
    ax.plot([-100, 0], [1.1, 1.1], color=C1, lw=3.5)
    ax.add_patch(patches.Rectangle((0, 0.55), 500, 0.6, fc=GOOD, alpha=0.30, ec="none"))
    ax.add_patch(patches.Rectangle((500, 0.55), 200, 0.6, fc=CRIT, alpha=0.30, ec="none"))
    ax.text(250, 0.85, "✓ pass: drops in here", fontsize=21, ha="center", va="center")
    ax.text(600, 0.85, "✗ fail", fontsize=21, ha="center", va="center")
    ax.text(30, 2.05, "≤ 15 ms", fontsize=20, color=DIM, va="center")
    ax.axvline(0, color=DIM, lw=1.5, ls=":")
    ax.set_xlim(-100, 700)
    ax.set_ylim(0.3, 4.2)
    ax.set_yticks([])
    ax.set_xlabel("milliseconds after the lid opens", fontsize=21, color=DIM)
    style(ax)
    ax.grid(False)
    f.text(0.05, 0.9, "the criterion, not a measurement: laser supply on, emission off", fontsize=21, color=DIM)
    save(f, "drop-timing.png")

    # 5. the calorimetric check ---------------------------------------------------------------------------------
    f = fig()
    ax = f.add_axes([0.1, 0.15, 0.85, 0.66])
    P = np.linspace(0, 400, 200)
    ax.plot(P, water_dT(P), color=C1, lw=3.5)
    for p in (40, 100, 200, 300, 400):
        ax.plot(p, water_dT(p), "o", ms=13, color=C1, mec=BG, mew=2.5)
        ax.annotate(f"{p} W: {water_dT(p):.2f} K", (p, water_dT(p)), xytext=(-12, 16), textcoords="offset points",
                    ha="right" if p > 50 else "left", fontsize=20)
    ax.set_xlim(0, 420)
    ax.set_ylim(0, 3.3)
    ax.set_xlabel("laser power into the dump (W)", fontsize=21, color=DIM)
    ax.set_ylabel("water temperature rise (K)", fontsize=21, color=DIM)
    style(ax)
    f.text(0.1, 0.9, "P = flow × heat capacity × rise, water at 2 L/min (model, computed here)", fontsize=21)
    f.text(0.1, 0.03, "flow from cooling/README.md §2.7 (dump 2 L/min); the probes' accuracy is not set (gap)",
           fontsize=19, color=DIM)
    save(f, "calorimetry.png")

    # 6. the focus ladder (from commission.ladder_layer) -------------------------------------------------------
    cfg = d["cfg"]
    sig = d["sig"]["focus_ladder"]
    f = fig()
    a1 = f.add_axes([0.04, 0.1, 0.46, 0.78])
    a1.add_patch(patches.Rectangle((-40, -40), 80, 80, fc=PANEL, ec=DIM, lw=2))
    a1.add_patch(patches.Circle((0, 0), cfg.scan_field.d_mm if False else d["config"].FIELDS[("S2", None)].d_mm / 2,
                                fc="none", ec=DIM, lw=2, ls="--"))
    ax_y = cfg.scan.y_offset_mm
    a1.add_patch(patches.Circle((0, ax_y), cfg.backref.r_min_mm, fc=CRIT, alpha=0.25, ec=CRIT, lw=2))
    a1.plot([0], [ax_y], marker="+", ms=26, mew=3.5, color=FG)
    a1.text(0, ax_y - 19.5, f"lens axis, {fmt(cfg.backref.r_min_mm, 0)} mm keep-out", ha="center", fontsize=20)
    a1.add_patch(patches.Rectangle((6, -5), 9, 10, fc="none", ec=C1, lw=3))
    a1.text(-36, 33, "80 mm target plate", fontsize=20, color=DIM)
    a1.text(-36, 24, "S2 field Ø62.1 (dashed)", fontsize=20, color=DIM)
    a1.set_xlim(-46, 46)
    a1.set_ylim(-54, 42)
    a1.set_aspect("equal")
    a1.axis("off")
    a2 = f.add_axes([0.53, 0.1, 0.45, 0.78])
    for (xa, ya, xb, yb), dz in zip(d["ladder"], sig["dz_mm"]):
        a2.annotate("", xy=(xb, yb), xytext=(xa, ya), arrowprops=dict(arrowstyle="-|>", color=C1, lw=5,
                                                                    mutation_scale=28))
        a2.text(xa + 0.4, ya, f"{dz:+.1f} mm", va="center", fontsize=21)
    a2.text(8, 4.6, f"{fmt(sig['P_W'], 0)} W, {fmt(sig['v_mm_s'], 0)} mm/s", fontsize=21)
    a2.text(8, -4.9, "marked toward the axis side", fontsize=20, color=DIM)
    a2.text(16.6, 3.7, "plate\nheight", fontsize=20, color=DIM, ha="right")
    a2.set_xlim(6.5, 17)
    a2.set_ylim(-5.6, 5.6)
    a2.set_aspect("equal")
    a2.axis("off")
    a2.add_patch(patches.Rectangle((6.6, -5.5), 10.3, 11, fc="none", ec=C1, lw=2))
    save(f, "focus-ladder.png")

    # 7. the head tilt's sign check (schematic) ----------------------------------------------------------------
    f = fig()
    ax = canvas(f)
    ax.plot([80, 1220], [760, 760], color=FG, lw=4)
    ax.text(90, 800, "plate", fontsize=21, color=DIM)
    ax.add_patch(patches.Rectangle((470, 520), 420, 240, fc=PANEL, ec=DIM, lw=2))
    ax.text(680, 650, "block, 50 mm", fontsize=21, color=DIM, ha="center")
    ax.plot([470, 890], [520, 520], color=FG, lw=4)
    ax.text(480, 498, "card on the block", fontsize=21, color=DIM)
    rays = [(C1, "-", 0.0, "level head"), (GOOD, "--", 1.0, "tilted the right way"), (CRIT, ":", -1.0, "wrong sign")]
    for col, ls, k, lab in rays:
        xs, xe = 560 + 40 * k, 760 + 120 * k        # where the ray crosses the card and the plate (exaggerated)
        x_top = xs - (xe - xs) * (520 - 90) / 240
        ax.plot([x_top, xe], [90, 760], color=col, lw=3.5, ls=ls)
        ax.plot([xs], [520], "o", ms=14, color=col)
        ax.plot([xe], [760], "o", ms=14, color=col)
    ax.text(960, 300, "offset between the two spots:", fontsize=21)
    ax.text(960, 350, "level: d", fontsize=21, color=FG)
    ax.text(960, 400, "right way: d + 0.87 mm", fontsize=21, color=FG)
    ax.text(960, 450, "wrong sign: shrinks", fontsize=21, color=FG)
    for i, (col, ls, k, lab) in enumerate(rays):
        ax.plot([930, 950], [350 + 50 * i, 350 + 50 * i], color=col, lw=4, ls=ls)
    ax.text(60, 50, "guide beam only · one galvo command, never re-aimed · not to scale", fontsize=20, color=DIM)
    save(f, "tilt-sign.png")

    # 8. the first purge ---------------------------------------------------------------------------------------
    g = cfg.gas
    f = fig()
    ax = f.add_axes([0.12, 0.13, 0.84, 0.72])
    t = np.linspace(0, 20, 400)
    C = lambda tt, m: g.air_o2_ppm * np.exp(-g.purge_flow_Lpm * tt / (m * g.box_volume_L))
    # issue 493: the CFD through the low diffuser is the expected purge; perfect mixing is the slow end (the 2-5x
    # band that came before the CFD is gone)
    ax.semilogy(t, C(t, 1), color=C1, lw=3.5, label=f"the slow end: perfect mixing, {fmt(g.box_volume_L)} L at "
                                                    f"{fmt(g.purge_flow_Lpm, 0)} L/min (model)")
    ax.plot([3.1, 4.9], [1000, 100], "D", ms=15, color=C2, mec=BG, mew=2,
            label="expected: the CFD with the low diffuser (model)")
    for y, lab in ((g.o2_start_ppm, "1000 ppm: a layer may start"), (500, "500: a stall here → gasket"),
                   (100, "100 ppm")):
        ax.axhline(y, color=DIM, lw=1.5, ls="--")
        ax.text(14.7, y * 1.12, lab, ha="right", fontsize=20, color=FG)
    ax.axvline(15, color=WARN, lw=2, ls=":")
    ax.text(15.3, 2.2e4, "over 15 min:\nsoap-test\nthe seals", fontsize=20, color=FG)
    ax.set_xlim(0, 20)
    ax.set_ylim(40, 3e5)
    ax.set_xlabel("minutes from the start of the purge", fontsize=21, color=DIM)
    ax.set_ylabel("box O2 (ppm)", fontsize=21, color=DIM)
    style(ax)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.2), fontsize=19, frameon=False, labelcolor=FG, ncol=1)
    save(f, "purge.png")

    # 9. rung 1: the bare-plate matrix with the model's widths -------------------------------------------------
    pw = {(r["A"], r["P"], r["v"]): r["W_um"] for r in d["pw"]["recommended"]["bare 6061 plate, 25 C"]["rows"]}
    lines = d["rung1"]["parts"]
    idx = {}
    for i, p in enumerate(lines):
        P_, v_ = p["pset"].split("_")[:2]
        idx.setdefault((float(P_[:-1]), float(v_[:-2])), []).append(i + 1)
    Ps, vs = [50.0, 100.0, 200.0, 300.0, 400.0], [0.25, 0.5, 1.0, 2.0]
    f = fig()
    ax = canvas(f)
    cx0, cy0, cw, chh = 190, 120, 268, 138
    for j, v in enumerate(vs):
        ax.text(cx0 + j * cw + cw / 2, cy0 - 26, f"{fmt(v, 2)} m/s", ha="center", fontsize=21)
    for i, Pw in enumerate(Ps):
        ax.text(cx0 - 20, cy0 + i * chh + chh / 2, f"{fmt(Pw, 0)} W", ha="right", va="center", fontsize=21)
        for j, v in enumerate(vs):
            x, y = cx0 + j * cw, cy0 + i * chh
            ln = idx.get((Pw, v))
            if not ln:
                continue
            lo, hi = pw.get((0.1, Pw, v)), pw.get((0.2, Pw, v))
            ec = WARN if (lo is not None and lo < 1) else C1
            ax.add_patch(patches.FancyBboxPatch((x + 6, y + 6), cw - 12, chh - 12,
                                                boxstyle="round,pad=0,rounding_size=8", fc=PANEL, ec=ec, lw=2.5))
            top = "lines " + ", ".join(map(str, ln)) if len(ln) > 1 else f"line {ln[0]}"
            ax.text(x + cw / 2, y + 44, top, ha="center", va="center", fontsize=21)
            bot = ("back-reflection check" if lo is None else
                   (f"{lo:.0f}–{hi:.0f} µm" if lo >= 1 else f"⚠ 0–{hi:.0f} µm"))
            ax.text(x + cw / 2, y + 94, bot, ha="center", va="center", fontsize=20,
                    color=FG if lo is None or lo >= 1 else WARN)
    ax.text(40, 850, "width predicted at absorptivity 0.1–0.2 (model) · ⚠ may not melt", fontsize=20, color=DIM)
    save(f, "rung1.png")

    # 10. rungs 2 and 3: the predicted classes -----------------------------------------------------------------
    P2 = sorted({float(p["pset"].split("_")[0][:-1]) for p in d["rung2"]["parts"]})
    v2 = sorted({float(p["pset"].split("_")[1][:-2]) for p in d["rung2"]["parts"]})
    col = {"C": GOOD, "S": WARN, "K": SERIOUS}
    f = fig()
    ax = canvas(f)
    cw2, ch2 = 100, 104
    for gi, (hot, title) in enumerate(((False, "rung 2 · 25 °C"), (True, "rung 3 · 200 °C"))):
        gx0, gy0 = 150 + gi * 610, 150
        ax.text(gx0 + 2.5 * cw2, gy0 - 82, title, ha="center", fontsize=24, weight="bold")
        for j, v in enumerate(v2):
            ax.text(gx0 + j * cw2 + cw2 / 2, gy0 - 22, fmt(v, 2), ha="center", fontsize=19)
        for i, Pw in enumerate(P2):
            if gi == 0:
                ax.text(gx0 - 16, gy0 + i * ch2 + ch2 / 2, f"{fmt(Pw, 0)} W", ha="right", va="center", fontsize=20)
            for j, v in enumerate(v2):
                c = rung2_class(Pw, v, hot)
                ax.add_patch(patches.FancyBboxPatch((gx0 + j * cw2 + 4, gy0 + i * ch2 + 4), cw2 - 8, ch2 - 8,
                                                    boxstyle="round,pad=0,rounding_size=6", fc=col[c], ec="none"))
                ax.text(gx0 + j * cw2 + cw2 / 2, gy0 + i * ch2 + ch2 / 2, c, ha="center", va="center",
                        fontsize=26, weight="bold", color=BG)
        ax.text(gx0 + 2.5 * cw2, gy0 + 5 * ch2 + 30, "speed (m/s)", ha="center", fontsize=20, color=DIM)
    for k, (c, lab) in enumerate((("C", "continuous"), ("S", "too shallow"), ("K", "keyhole"))):
        x = 150 + k * 380
        ax.add_patch(patches.FancyBboxPatch((x, 770), 56, 56, boxstyle="round,pad=0,rounding_size=6",
                                            fc=col[c], ec="none"))
        ax.text(x + 28, 798, c, ha="center", va="center", fontsize=24, weight="bold", color=BG)
        ax.text(x + 72, 798, lab, va="center", fontsize=21)
    ax.text(40, 860, "the melt-pool model's prediction (process/README.md §2.2), not data", fontsize=19, color=DIM,
            va="bottom")
    save(f, "rung2.png")

    # 11. the first coupon build -------------------------------------------------------------------------------
    b = d["build"]
    ps = b["psets"]
    f = fig()
    ax = f.add_axes([0.03, 0.05, 0.52, 0.9])
    ax.add_patch(patches.Circle((0, 0), 39.8 / 2, fc=PANEL, ec=DIM, lw=2.5))
    ax.add_patch(patches.Circle((0, 0), 15, fc="none", ec=DIM, lw=2, ls="--"))
    ax.add_patch(patches.Circle((0, ax_y), cfg.backref.r_min_mm, fc=CRIT, alpha=0.22, ec=CRIT, lw=2))
    ax.plot([0], [ax_y], marker="+", ms=24, mew=3.5, color=FG)
    ax.text(0, ax_y - 4.5, "lens axis", ha="center", fontsize=20)
    for p in b["parts"]:
        colr = {"nominal": C1, "wide": C2, "slow": C3}[p["pset"]]
        ax.add_patch(patches.Rectangle((p["cx"] - p["sx"] / 2, p["cy"] - p["sy"] / 2), p["sx"], p["sy"], fc=colr,
                                       alpha=0.85, ec=BG, lw=2))
        ax.text(p["cx"], p["cy"], p["name"], ha="center", va="center", fontsize=24, weight="bold", color=BG)
    ax.annotate("", xy=(-22, 14), xytext=(-22, 4), arrowprops=dict(arrowstyle="-|>", color=FG, lw=2.5,
                                                                   mutation_scale=22))
    ax.text(-23.5, 9, "gas", ha="right", va="center", fontsize=20)
    ax.annotate("", xy=(10, -22), xytext=(0, -22), arrowprops=dict(arrowstyle="-|>", color=FG, lw=2.5,
                                                                   mutation_scale=22))
    ax.text(11, -22, "recoat", va="center", fontsize=20)
    ax.set_xlim(-30, 30)
    ax.set_ylim(-48, 24)
    ax.set_aspect("equal")
    ax.axis("off")
    tx = f.add_axes([0.57, 0.05, 0.41, 0.9])
    tx.axis("off")
    n = ps["nominal"]
    txt = [(C1, "A, d, e: the starting set"),
           (None, f"{fmt(n['P_hatch'], 0)} W, {fmt(n['v_hatch'] / 1000, 2)} m/s,"),
           (None, f"hatch {fmt(n['hatch'], 2)} mm, {fmt(n['rot_deg'], 0)}° a layer"),
           (C2, f"B: hatch {fmt(ps['wide']['hatch'], 2)} mm"),
           (C3, f"C: {fmt(ps['slow']['v_hatch'] / 1000, 2)} m/s"),
           (None, f"contour {fmt(n['P_contour'], 0)} W, {fmt(n['v_contour'] / 1000, 2)} m/s"),
           (None, f"layers {fmt(n['layer'] * 1000, 0)} µm · Ø30 build area"),
           (None, "red: the 15 mm keep-out")]
    for i, (c, s_) in enumerate(txt):
        y = 0.92 - i * 0.105
        if c:
            tx.add_patch(patches.Rectangle((0.0, y - 0.03), 0.06, 0.06, color=c, transform=tx.transAxes))
        tx.text(0.09 if c else 0.0, y, s_, transform=tx.transAxes, fontsize=21, va="center",
                color=FG if c or i < 7 else DIM)
    save(f, "coupons.png")

    # 12. the dose calibration's blank sheet -------------------------------------------------------------------
    sg = d["sig"]["dose_calibration"]
    lg = d["layer_g"]
    f = fig()
    ax = f.add_axes([0.11, 0.14, 0.85, 0.7])
    for p in sg["pulses"]:
        ax.axvline(p, color=GRID, lw=2)
        ax.text(p, 0.152, f"{fmt(p, 2)} s", ha="center", fontsize=19)
    ax.axvspan(0.10, 0.12, color=C3, alpha=0.25, lw=0)
    ax.text(0.123, 0.128, "DEM: about 0.11 s\nfor the base lot (model)", fontsize=20)
    ax.axhline(sg["target_layers"] * lg, color=C1, lw=3)
    ax.text(0.27, sg["target_layers"] * lg + 0.004, f"target: 2 layers, {sg['target_layers'] * lg:.3f} g",
            ha="right", fontsize=20)
    ax.axhline(lg, color=DIM, lw=2, ls="--")
    ax.text(0.27, lg + 0.004, f"1 layer, {lg:.3f} g", ha="right", fontsize=20, color=DIM)
    ax.plot([-0.008, 0.008], [sg["free_flow_layers"] * lg] * 2, color=C2, lw=5)
    ax.text(0.012, sg["free_flow_layers"] * lg - 0.012, f"no pulse: under {sg['free_flow_layers'] * lg:.3f} g",
            fontsize=20, color=FG)
    ax.set_xlim(-0.015, 0.275)
    ax.set_ylim(0, 0.145)
    ax.set_xlabel("vibrator pulse (s), 3 strokes each", fontsize=21, color=DIM)
    ax.set_ylabel("dose in the cup (g)", fontsize=21, color=DIM)
    style(ax)
    ax.grid(False)
    f.text(0.11, 0.92, "blank sheet: no data yet; every weighed stroke becomes one point", fontsize=21)
    save(f, "dose.png")

    # 13. the plate-block decay test ---------------------------------------------------------------------------
    f = fig()
    ax = f.add_axes([0.11, 0.14, 0.85, 0.7])
    tt = np.linspace(0, 600, 300)
    for G, lab, c in ((0.9, "lumped model", C1), (0.67, "thermal FE", C2)):
        tau = cfg.thermal.plate_JK / (G + cfg.thermal.plate_loss_WK)
        ax.plot(tt, 20 * np.exp(-tt / tau), color=c, lw=3.5)
        ax.text(tt[-1] - 8, 20 * np.exp(-tt[-1] / tau) + 0.7, f"G {fmt(G, 2)} W/K ({lab}): τ {tau:.0f} s",
                ha="right", fontsize=20)
    ax.set_xlim(0, 600)
    ax.set_ylim(0, 21)
    ax.set_xlabel("seconds after the step", fontsize=21, color=DIM)
    ax.set_ylabel("plate above the block (K)", fontsize=21, color=DIM)
    style(ax)
    f.text(0.11, 0.92, "τ = 105 J/K ÷ (G + 0.03 W/K): the curves are the models, not data", fontsize=21)
    save(f, "decay.png")


# ------------------------------------------------------------------------------------------------ beats
def build(d: dict) -> dict:
    cfg, sig = d["cfg"], d["sig"]
    g, th, las, br = cfg.gas, cfg.thermal, cfg.laser, cfg.backref
    s = d["sched"]
    beats: list[dict] = []
    A = f"{REL}/assets"
    IMG = "desktop-lpbf/fast-track/img"
    V4 = "desktop-lpbf/fast-track/video/v4/out/chapters"

    def B(section, heading, say, visual, facts=(), gap="", min_s=None):
        b = {"id": f"6.{len(beats) + 1:04d}", "section": section, "heading": heading, "say": " ".join(say.split()),
             "visual": visual, "facts": [dict(zip(("k", "v", "tag"), f)) if len(f) == 3 else {"k": f[0], "v": f[1]}
                                         for f in facts], "gap": gap}
        if min_s:
            b["min_s"] = min_s
        beats.append(b)

    def img(name, caption=None, full=False, repo=False):
        v = {"type": "image", "path": name if repo else f"{A}/{name}"}
        if caption:
            v["caption"] = caption
        if full:
            v["full"] = True
        return v

    def clip(ch, t0, t1, caption):
        return {"type": "clip", "path": f"{V4}/ch{ch}-720p.mp4", "t0": round(t0, 2), "t1": round(t1, 2),
                "speed": 1.0, "crop": "v4", "caption": caption}

    def hold(hid, caption):
        ch, t0, t1 = d["v4hold"][hid]
        return clip(ch, t0, t1, caption)

    def lst(title, rows, full=False):
        v = {"type": "list", "title": title,
             "rows": [dict(zip(("text", "value", "tag"), r)) if len(r) == 3 else
                      (dict(zip(("text", "value"), r)) if len(r) == 2 else {"text": r[0]}) for r in rows]}
        if full:
            v["full"] = True
        return v

    def table(title, cols, rows, tags=None, full=False):
        v = {"type": "table", "title": title, "cols": cols, "rows": rows}
        if tags:
            v["tags"] = tags
        if full:
            v["full"] = True
        return v

    # numbers used in the narration
    bench, ft_, fc_ = s["bench check of laser + scan head"], s["FIRST TRACKS"], s["FIRST COUPONS"]
    pm1000 = d["pm"][1000]
    dT400, dT40 = water_dT(400), water_dT(las.p_max_W * las.min_setpoint_pct / 100)
    floor_W = las.p_max_W * las.min_setpoint_pct / 100
    tau_hi = th.plate_JK / (0.67 + th.plate_loss_WK)
    tau_lo = th.plate_JK / (0.9 + th.plate_loss_WK)
    fl, hp, dc, ds, cp = (sig[k] for k in ("focus_ladder", "hot_piston_test", "dose_calibration",
                                           "dose_spread_test", "chain_proof_test"))
    lg = d["layer_g"]
    n1, n2 = len(d["rung1"]["parts"]), len(d["rung2"]["parts"])
    nom = d["build"]["psets"]["nominal"]
    cube = d["pw"]["recommended"]["cubes, 200 C, 30 um"]
    v4c5, v4c6 = d["v4len"][5], d["v4len"][6]

    # ---------------------------------------------------------------------------------------------- overview
    sec = "Overview"
    B(sec, "", """Chapter 6: testing and commissioning. Every check runs here in the order it happens, from the used
      laser's first power-on to FT-1's first coupons. For each one: what is tested, how, with which instrument, the
      pass mark, and what to do on a fail.""",
      {"type": "title", "text": "6 · Testing and commissioning",
       "sub": "First power-on to the first coupons: each check, its instrument, its pass mark, its fail action"},
      min_s=6)
    B(sec, "The ladder the checks climb", """The checks climb a ladder. S1 is the optics bench, with the guide
      laser only. S2 closes a box around the beam and fires into a water-cooled dump. FT-0 adds gas and heat for
      single tracks, and FT-1 adds the piston and the recoater for coupons. Each rung starts once the one below
      works.""", img("ladder.png"),
      [("States", "S1 → S2 → FT-0 → FT-1", "source"),
       ("Rungs", "1 bare plate · 2 one layer · 3 at 200 °C · 4 coupons", "source"),
       ("Gates", "people sign off between states")])
    B(sec, "What this chapter leaves to others", """Some of this belongs to other chapters. FT-1T3, the three
      tensile-bar bed, has its own commissioning after the first coupons, and is out of scope here. Wiring is
      chapter 4, the room's circuits and water are chapter 5, and a full build is chapter 7. Here they appear only
      as gates.""",
      lst("Covered elsewhere", [("FT-1T3, the three-bar bed", "out of scope"), ("Wiring, interlock harness, gas lines",
                                                                               "chapter 4"),
                                ("Circuits, chilled water, the bench", "chapter 5"),
                                ("One full build, start to finish", "chapter 7"),
                                ("Faults and recovery in service", "chapter 8")], full=True))
    B(sec, "Nothing here is measured yet", """Nothing in this chapter has been measured. Nothing is bought, built,
      or reviewed by the LSO or EHS. Each pass mark comes from a file, from a model such as the ftctl supervisor's
      simulation, or from judgment, and its tag says which. A red gap means nobody has set it yet.""",
      lst("How each number is tagged", [("read from a file, datasheet or manual", "source", "source"),
                                        ("computed by a script: ftctl, CFD, FEA, the schedule", "model", "model"),
                                        ("judgment, an allowance or a mock value", "estimate", "estimate"),
                                        ("not set, not written, or not designed yet", "gap", "gap")]),
      [("ftctl tests", "99, all in simulation", "source"), ("Runs on real hardware", "0", "source"),
       ("LSO, EHS reviews", "none yet", "source")])
    B(sec, "When each check happens", f"""On the schedule model, the bench check of the laser and scan head ends
      between working day {fmt(bench[2], 0)} and {fmt(bench[3], 0)}. Purge, heat and interlock commissioning follow
      assembly. The first tracks come at day {fmt(ft_[2], 0)} to {fmt(ft_[3], 0)}, and the first coupons at day
      {fmt(fc_[2], 0)} to {fmt(fc_[3], 0)}. Shop hours and deliveries make that spread, not the checks.""",
      img("schedule.png", full=True), min_s=10)
    B(sec, "One rule: power only in the closed box", """One rule covers every step. Anything that fires the laser
      above the guide laser runs in the closed, interlocked box. With the box open, only the red guide laser may
      shine, and ftctl has no mode that emits with a guard open. The audit found 15 such laser steps, and all now
      run closed.""", img(f"{IMG}/cad-s2.png", "S2: the box closed round the beam", repo=True),
      [("Steps above the guide laser", "15, all in the closed box", "source"),
       ("Box open", "guide laser only", "source"), ("Service or bypass mode", "none in ftctl", "source"),
       ("ftctl setpoint floor", f"{fmt(las.min_setpoint_pct, 0)} % = {fmt(floor_W, 0)} W", "source")])
    B(sec, "Five sign-offs at every stage", """Edison's review of the assembly asks for five sign-offs at each
      stage: mechanical, dead wiring and bonding, containment with gas and cooling, guide-only alignment with the
      process laser inhibited, and last the LSO's and EHS's approval before any process trial. Every swap repeats
      the sign-offs it touched.""",
      lst("Stage exit sign-offs (Edison, fix 40)", [("a", "safe support, alignment, reachable joints, safe motion"),
                                                     ("b", "dead wiring, protective bonding, independent protection"),
                                                     ("c", "containment, airflow and O2, cooling, leak checks"),
                                                     ("d", "process laser inhibited; guide-only alignment"),
                                                     ("e", "LSO's optical commissioning; EHS's powder approval")]),
      [("Source", "Edison's review of v4's order"), ("Repeat", "after every swap"),
       ("Records", "kept with the machine")])

    # ---------------------------------------------------------------------------------------------- people
    sec = "People gates"
    B(sec, "Day 0: the laser safety officer", """The first gates are people, and they start on day 0. The LSO's
      office gets the machine's description, the beam path, the interlock list and the hazard numbers. It is asked
      for the registration form, the SOP template, the training, the eyewear, and which measurement will accept
      the closed machine as Class 1.""", img(f"{IMG}/cad-safety-door.png", "the NOTICE sign at the strip doors",
                                              repo=True),
      [("Releases", "S2's first emission", "source"), ("Close by", "end of week 2", "estimate"),
       ("Takes", "5–15 working days", "estimate"), ("Hazard numbers", "day0/lso-numbers.md", "source"),
       ("Sent", "nothing yet", "gap")],
      "Not sent yet: the LSO request (BYU's laser-safety pages need a login)")
    B(sec, "Day 0: EHS and the fire marshal", """EHS has already approved the lab's aluminum work, so the request asks
      them to confirm it covers this machine: the dust hazard analysis, the powder plan, the argon and the room O2
      monitor. No argon flows until EHS clears the O2 alarm and the cylinders. No powder enters until the hazard
      analysis and the permit are done.""", img(f"{IMG}/video-room-safety.png", "the room with the safety kit",
                                                  repo=True),
      [("First argon", "week 3", "estimate"), ("First powder", "week 4", "estimate"),
       ("Takes", "5–15 working days", "estimate"), ("Code", "NFPA 660 (2025), ch. 7 and 22", "source")],
      "Open with EHS: confirming the lab's aluminum approval covers FT-1")
    B(sec, "Day 0: the laser's own circuit", """The laser needs its own 208 or 240 volt circuit with a lockable
      disconnect, which Physical Facilities puts in; chapter 5 shows it. Here it is a gate: no emission check until
      it is in. Ask on day 0, since a work order can take three weeks.""",
      lst("What the room must give the laser", [("208 or 240 V, 2-pole, 15 A, dedicated", "circuit A", "source"),
                                                ("Laser's rating label", "200–240 V, 10 A", "source"),
                                                ("Breaker no larger than", "20 A", "source"),
                                                ("Lockable disconnect", "within reach", "source"),
                                                ("Everything else", "120 V, 20 A", "source")]),
      [("Takes", "3–15 working days", "estimate"), ("Releases", "the emission check", "source")],
      "Open with Facilities: the laser's 208/240 V circuit")
    B(sec, "Written procedures and training", """Before the first emission, the procedures exist and the people are
      trained. By the strip doors, a wall holder carries the SOP with its emergency section, the service procedure,
      and the list of authorized users. Respirator users need a fit test, with medical clearance and a yearly
      retest. None of these documents is written yet.""",
      img(f"{IMG}/cad-safety-inside.png", "inside the strip doors: eyewear, first aid, lockout", repo=True),
      [("Posted", "SOP, service procedure, user list", "source"), ("Respirators", "fit test, yearly", "source"),
       ("Template", "BYU's metal AM lab's SOP", "source"), ("Written", "none yet", "gap")],
      "Not written yet: the SOP, the service procedure and the training records")
    B(sec, "The people gates, and when each closes", """Here is every people gate. Purchasing and the laser's
      seller on day 0, so the used laser can be bought. The LSO and the laser's circuit by the end of week 2,
      before the first emission. EHS's argon rules by week 3, and the powder sign-off by week 4.""",
      table("Gates (execution plan §4.5)", ["Gate", "Releases", "Close by"],
            [["Purchasing: eBay on a card", "the used laser chain", "day 0–1"],
             ["the laser's seller: hours, cooling", "buying the laser", "day 0"],
             ["LSO: registration, SOP, eyewear, training", "S2's first emission", "end of week 2"],
             ["Facilities: the 208/240 V circuit", "the emission check", "end of week 2"],
             ["EHS: O2 alarm, argon, cylinders", "the first argon", "week 3"],
             ["EHS: hazard analysis, SOPs, AM permit", "the first powder", "week 4"],
             ["BYU's metal AM lab: SOP, analysis", "speeds up EHS", "week 1"]],
            ["estimate"] * 7, full=True), min_s=8)

    # ---------------------------------------------------------------------------------------------- S1
    sec = "S1 · arrival, no emission"
    B(sec, "The laser arrives: the no-emission check", """The used laser is checked inside its 30-day return
      window, first with no emission. Power it on, read its status, alarms, hours and fault log over the serial
      port, and confirm the red guide laser shows through the collimator. Read the rating label too, for the voltage
      and the country of manufacture.""", img(f"{IMG}/lo-laser.png", "the used 400 W laser", repo=True),
      [("Instrument", f"PC on RS-232, {las.baud:,} baud", "source"), ("Reads", "firmware, serial, hours, STA"),
       ("Takes", "about 1 day", "estimate"), ("Pass if", "no fault bits; hours, log kept"),
       ("Fail", "return it; the 200 W backup", "source")],
      "Open: powering the laser needs its 208/240 V circuit, which the plan gates only for emission")
    B(sec, "The laser's interface, measured", """This 2015 unit was built for EOS, with its own connector strip, so
      its pins are measured, not assumed. Unpowered first: which interlock pins pair up, that the two loops share
      no conductor, and their isolation to the chassis. Then powered with the key off: the voltages on the
      interlock and on the status outputs.""",
      lst("What IPG's guide says to look for", [("Interlock", "2 loops, < 500 ms", "source"),
                                                ("Gate", "5–24 V, ≤ 50 kHz", "source"),
                                                ("Analog power", "1–10 V = 10–100 %", "source"),
                                                ("Serial", "RS-232, 57,600 8N1", "source"),
                                                ("Status outputs", "24 V, 100 mA", "source"),
                                                ("Back reflection", "STA bit 3", "source"),
                                                ("Mains", "200–240 V, 10 A", "source")]),
      [("Instrument", "multimeter, then a scope"), ("Order", "unpowered → key off → serial")],
      "Unknown until measured: this unit's pins, and whether it has an analog power input")
    B(sec, "Inrush, and water before power", """At the first power-up, a peak-hold clamp meter catches the inrush,
      which IPG doesn't publish. This laser's chassis is water-cooled, so its loop runs before it does, and the
      scan head's aperture needs water too. Chapter 5 plumbs the loop; its trip tests come later here.""",
      img(f"{IMG}/lo-train.png", "the laser, the fiber and the head", repo=True),
      [("Instrument", "peak-hold clamp meter"), ("Laser inrush", "not published", "gap"),
       ("Heater supply, cold", "35 A at 115 V", "source"), ("Laser cooling", "water, 6U chassis", "source")],
      "Not computed: inrush coordination, earth leakage, the available fault current")
    B(sec, "The 2003 scan head on the bench", """The scan head came with no manual. Check its power pins by
      continuity against the maker's current sheet, then power it from a bench supply limited to half an amp, and
      raise the limit only once it behaves. Before any beam, the scan card must read the head's power and
      temperature flags as good.""", img(f"{IMG}/lo-head.png", "the hurrySCAN 25 head", repo=True),
      [("Pins", "−15 V: 1, 2, 6 · 0 V: 3, 7, 8 · +15 V: 4, 5, 9", "source"),
       ("Supply", "±15 V, limit 0.5 A first", "source"), ("Pass if", "PowerOK and TempOK"),
       ("Input lens", "set to infinity"), ("Instrument", "multimeter, bench supply")])
    B(sec, "The RTC4 card and the PC", """The used RTC4 scan card goes in the lab PC with SCANLAB's 64-bit
      driver package. ftctl's card driver has only been run against a fake library that records every call, so
      this is its first time on real hardware. Pass: the card loads, finds the head, and runs a list with the laser
      locked out.""", img(f"{IMG}/cad-s1.png", "S1: the optics bench", repo=True),
      [("Card", "used RTC4 PCIe, $400", "source"), ("Driver", "SCANLAB RTC4 package, 64-bit", "source"),
       ("ftctl's driver", "tested on a fake DLL only", "source"), ("Fail", "RTC5 + converter, or a Teensy")],
      "Never run: ftctl's RTC4 driver on a real card")
    B(sec, "S1: the guide laser over the field", """S1 is the optics bench, and it uses the red guide laser only.
      The laser's interlock loops stay open with no jumpers, so the main laser cannot emit. The card steers the guide
      spot over the anodized target at the powder plane to check the field's size and distortion, and the
      photodiode branch is aligned.""", img(f"{IMG}/cad-s1.png", "S1: target at the powder plane", repo=True),
      [("Light", "guide laser only"), ("Interlock loops", "open, no jumpers"),
       ("Target", "anodized, at the powder plane"), ("Pass if", "field size and distortion: not set", "gap")],
      "Not set: the pass mark for the field's size and distortion at S1")
    B(sec, "A faint guide spot is expected", """Expect the guide spot to be faint. The scanner's gold-looking mirror
      reflects red poorly, and the photodiode's dichroic sends most visible light out the back. Find it with a
      camera or a sensitive card, never with the main laser. If the guide laser won't light with the loops open,
      stop and ask IPG and the LSO.""",
      lst("Finding the guide spot", [("The X mirror looks gold", "reflects red poorly"),
                                     ("The 1000 nm short-pass dichroic", "visible light out the back", "source"),
                                     ("Find it with", "a camera, or a sensitive card"),
                                     ("Never", "switch to the main laser"),
                                     ("No guide light, loops open", "ask IPG and the LSO")]),
      [("Source", "safety-equipment.md §2, step 3")],
      "Open with the LSO: how to run S1 if the guide laser needs the loops made")
    B(sec, "S1 hold point: the frame, de-energized", """S1 ends at a hold point with nothing energized. The frame is
      square, level and plumb under load, and every joint is reached and tight. Then tap-test the built frame with
      the head on: the model puts its first mode at 33.7 Hz on the anchored bench, under the 60 Hz minimum.""",
      hold("S1-335", "v4's hold point S1-335"),
      [("Diagonals", "within 1 mm", "estimate"), ("Level", "0.5 mm/m", "estimate"),
       ("Tools", "tape, level, hex keys"), ("First mode, as drawn", "33.7 Hz", "model"),
       ("Minimum", "60 Hz", "source"), ("Fail", "move the fan speeds off the modes")])

    # ---------------------------------------------------------------------------------------------- S2 interlocks
    sec = "S2 · earth and interlocks"
    B(sec, "Protective earth before any mains", """S2 starts with protective earth, before any mains is landed.
      Check continuity from the cabinet's earth to the frame, the box, its door and every metal assembly. A ground
      stud is not a bond, and anodized joints and hinges don't count. A qualified electrician reviews the wiring,
      which hasn't happened yet.""", hold("S2-102", "v4's hold point S2-102"),
      [("Instrument", "multimeter"), ("Points", "frame, box, door, cabinet"),
       ("Pass if", "every bond continuous; limit not set", "gap"), ("Electrician's review", "not done", "gap")],
      "Not set: the bond resistance limit. Not done: an electrician's review")
    B(sec, "The chain being proven", """Here is what gets proven next. The E-stop, the lid switch, the beam-tube
      switch, the key and two thermostats sit in series on each of two channels into a safety relay. Its two
      outputs are the laser's two hardware interlock loops. Software can only request emission, and an opening
      chain also stops the scan card's list.""", img("chain.png"),
      [("Relay", "Omron G9SE-201"), ("Outputs drop", "≤ 15 ms", "source"), ("Laser off", "< 500 ms", "source"),
       ("Reset", "manual: SAFETY RESET"), ("Channels disagree", "latches until both open")])
    B(sec, "The chain, checked in a model", """ftctl's contact-level model checks the chain over about a million
      transitions. It never emits with a contact open, and none of 16 single faults leaves the beam on. It also
      showed why the lid has one switch: two in series hide each other's stuck contacts. This checks the design,
      not the wiring.""",
      table("python -m ftctl interlock (control README §2.2)", ["Check", "Result"],
            [["Transitions checked", "1,048,576"], ["Emission with any contact open", "0"],
             ["Outputs closed without RESET", "0"], ["Single faults leaving the beam on", "0 of 16"],
             ["Stuck contact caught by its own device", "14 of 14"],
             ["Caught on opening the lid, two lid switches", "0 of 14"],
             ["A welded relay output", "caught every time"]], ["model"] * 7),
      [("Real wiring", "proven by the tests that follow")], min_s=7)
    B(sec, "Dead test: each device opens the chain", """Now the real chain, with the laser unable to emit. Open each
      device alone, the E-stop, the key, the lid and the beam tube, and watch the relay's status input on the Pi
      drop. Close it again: nothing restarts until someone presses the reset. In a series chain, only this shows a
      stuck contact in another device.""", img("chain.png"),
      [("Devices", "E-stop, key, lid, beam tube, 4 thermostats", "source"), ("Watch", "SAFETY_OK on the Pi"),
       ("Pass if", "each opens it; no restart without RESET"), ("Fail", "find the stuck contact first")],
      "Not written: how to open each 75 °C thermostat for this test")
    B(sec, "Timing the drop", """Then time it. With a scope on the laser's power-supply-active output, start the
      laser's supply but keep emission off, and open the lid, then the beam tube. The supply must drop within 500
      ms. Don't use ftctl's arm command for this, because arm turns emission on.""", img("drop-timing.png"),
      [("Instrument", "oscilloscope on PS Active"), ("State", "LASER START, emission off"),
       ("Pass if", "drops in < 500 ms", "source"), ("If PS Active doesn't drop", "time the relay's outputs"),
       ("E-stop, key, thermostats", "beam in the dump, box shut")])
    B(sec, "Safe states for gas and heat", """The same day, prove the safe states that don't involve the laser. A
      bump test of the room O2 monitor must close both argon valves through its relay, with no software. The E-stop
      must drop the heater contactor. And if the PC loses the Pi, the Pi's own watchdog switches the heaters off
      within 5 seconds.""",
      lst("Hardware that acts without ftctl", [("Room O2 alarm", "19.5 %: both argon valves shut", "source"),
                                               ("E-stop", "drops the heater contactor"),
                                               ("Limit controller", f"{fmt(th.limit_C, 0)} °C: heaters off", "estimate"),
                                               ("PC loses the Pi", "2 s: a fault", "source"),
                                               ("Pi watchdog", "5 s: heaters, vibrator off", "source")]),
      [("Kit", "O2 bump-test kit"), ("Link test", "pull the Ethernet cable", "estimate")],
      "Open with EHS: who bump-tests the room O2 monitor, and at what height it hangs")
    B(sec, "The scan card's signals, key off", """With the key still off, connect the scan card's gate and analog
      power lines to the laser and run a test list. On the scope, check the levels and the laser delays against the
      list. A wrong level here would become a wrong power later, with the beam on.""",
      lst("On the scope", [("Gate, LASERON", "5–24 V", "source"),
                           ("Analog power, RTC4", "0–10 V, 0.4 W steps", "source"),
                           ("Laser on and off delays", "250 µs, 500 µs", "estimate"),
                           ("Layer marker", "high for each list"),
                           ("Card's own trace", "every 10 µs", "source")]),
      [("Instrument", "oscilloscope"), ("Pass if", "levels and delays match the list")])
    B(sec, "Every day: the chain proof test", f"""From now on this runs before every day's work. With the laser off,
      ftctl prompts the operator to open the E-stop, the key, the lid and the beam tube one at a time, checks the
      chain opens each time, and waits for the reset. A few minutes a day catches a stuck contact the day it
      happens.""", img("chain.png"),
      [("Function", "commission.chain_proof_test"),
       ("Devices", ", ".join(x.replace("_", " ") for x in cp["devices"])),
       ("Prompt timeout", f"{fmt(cp['timeout'], 0)} s", "source"), ("When", "daily, laser off"),
       ("Takes", "about 5 min", "estimate")])
    B(sec, "The LSO signs off; eyewear on", """The LSO signs off the chain before any process emission. Until the
      LSO's Class 1 check passes at full power, the two operators and the LSO wear the laser eyewear while S2 runs,
      and the NOTICE sign is posted at the strip doors. The eyewear is a backup: it holds the collimated beam only
      up to 98 W, so the beam never leaves the box.""",
      img(f"{IMG}/cad-safety-inside.png", "three pairs of eyewear, inside the strip doors", repo=True),
      [("Eyewear", "3 pairs, OD 7+ at 1070 nm", "source"), ("OD needed at 400 W", "5.3", "source"),
       ("Damage rating", "98 W, collimated", "source"), ("LSO sign-off", "not yet", "gap")],
      "Not agreed yet: the LSO's acceptance of the closed box for first light")

    # ---------------------------------------------------------------------------------------------- S2 power
    sec = "S2 · first emission and power"
    s2 = d["config"].FIELDS[("S2", None)]
    B(sec, "S2: into the water-cooled dump", f"""S2 is the box closed around the beam, with a water-cooled dump under
      the window at the focus. The scan card is limited to the dump's mouth, {fmt(s2.d_mm, 0)} mm across. At every
      power-up, ftctl reads the laser's STA word and logs it, and won't arm if the back-reflection bit is set.""",
      img(f"{IMG}/lo-dump.png", "the 1 kW water-cooled dump", repo=True),
      [("Dump", "1 kW, water-cooled", "source"), ("S2 field", f"Ø{fmt(s2.d_mm)} mm", "source"),
       ("Dump water", "2 L/min", "source"), ("Won't arm if", "STA bit 3 is set", "source")],
      "Ask IPG with the serial number: is back-reflection protection fitted, and when does it trip?")
    B(sec, "First emission, at the 40 W floor", f"""The first emission is S2's first step: low power, straight into
      the dump, box closed. ftctl's lowest setpoint is {fmt(las.min_setpoint_pct, 0)} percent, which is
      {fmt(floor_W, 0)} W on this laser. Watch the STA word and the dump's water. It must happen inside the laser's
      30-day return window, which the plan meets at about day 21.""",
      img(f"{IMG}/cad-s2.png", "S2", repo=True),
      [("Power", f"{fmt(floor_W, 0)} W, the {fmt(las.min_setpoint_pct, 0)} % floor", "source"),
       ("Pass if", "emission, no fault bits"), ("Return window", "30 days", "source"),
       ("Expected", "about day 21", "estimate"), ("Fail", "return it; the backup laser")])
    B(sec, "The calorimetric power check", f"""Now measure what the laser really delivers. Water runs through the
      dump past a flowmeter, with a thermocouple in a tee on each line. Power is the mass flow times water's heat
      capacity times the temperature rise. At 2 L/min, 400 W warms the water by only {dT400:.1f} K, and 40 W by
      {dT40:.1f} K.""", img("calorimetry.png"),
      [("Dump", "EKSMA 990-0820 or Standa 10BDWC01-2", "source"), ("Flowmeter", "Gems FT-110"),
       ("Probes", "2 × type T, in tees", "source"), ("Rise at 400 W", f"{dT400:.1f} K", "model"),
       ("Tolerance", "not set", "gap")],
      f"Not set: the power tolerance, and how well the probes must agree at a {dT40:.1f}–{dT400:.1f} K rise")
    cal = las.calibration
    B(sec, "The power ladder sets ftctl's table", f"""Step the setpoint up its range, measuring each step the same
      way. The result replaces ftctl's calibration table, which until then assumes a straight line from
      {fmt(cal[0][1], 0)} W at {fmt(cal[0][0], 0)} percent to {fmt(cal[-1][1], 0)} W at full. Every later power,
      from the first tracks to the coupons, rests on this table.""",
      lst("ftctl's power table (config.Laser.calibration)",
          [(f"setpoint {fmt(c_[0], 0)} %", f"{fmt(c_[1], 0)} W, assumed", "estimate") for c_ in cal] +
          [("analog input", "1–10 V = 10–100 %", "source"), ("after each cover-slide change", "re-measured")]),
      [("Steps", "not set", "gap"), ("Backup laser", "re-run at 200 W", "source")],
      "Not set: the setpoint steps and how long each is held")
    B(sec, "Step responses into the dump", """While S2 runs into the dump, a fast photodiode aimed at the dump's
      mouth times how the laser follows its inputs. The gate is pulsed at 1, 10 and 50 kHz, and the analog input
      stepped from 10 to 90 percent. This matters for closed-loop control later, and shows whether this unit has a
      usable analog input.""",
      lst("Step responses (control README §5)", [("Gate pulsed at", "1, 10, 50 kHz", "source"),
                                                 ("Analog step", "10–90 %", "source"),
                                                 ("Instrument", "fast photodiode, scope"),
                                                 ("Published reference", "50–60 µs, a bigger YLR", "source")]),
      [("Pass if", "not set", "gap")], "Not set: the response time that passes")
    B(sec, "Cooling, with the dump at full power", """With the dump taking full power, set the cooling: the loop's
      controller holds 22 °C with the building flow under 8 L/min. Then trip-test every contact in the cooling
      string. Close each branch until its flow switch opens, lift the level float, wet the leak probe, and check the
      relay drops both laser loops each time.""", img(f"{IMG}/cad-cooling-skid.png", "the cooling skid", repo=True),
      [("Loop", "22 °C", "source"), ("Building flow", "< 8 L/min", "source"),
       ("Branches", "laser 4.5, head 5, dump 2 L/min", "source"), ("Pass if", "every trip drops both loops"),
       ("Pressure test", "chapter 5")])
    B(sec, "The Class 1 check with the LSO", """Last at S2, the LSO measures every seam and window of the closed box
      with the laser at full power. This check makes the machine Class 1 in operation, and ends the eyewear rule.
      Which meter, which positions and what limit are the LSO's to set; the question is written but not sent.""",
      img(f"{IMG}/cad-s2.png", "every seam and window, at full power", repo=True),
      [("Power", f"full, {fmt(las.p_max_W, 0)} W", "source"), ("Measured", "every seam and window"),
       ("Meter, positions, limit", "not set", "gap"), ("After it passes", "no eyewear in operation")],
      "Open with the LSO: the meter, the positions and the limit for the Class 1 check")

    # ---------------------------------------------------------------------------------------------- S2 optics
    sec = "S2 · focus, field, back reflection"
    B(sec, "Why back reflection has its own checks", """Aluminum is shiny at 1070 nm. A polished plate at focus,
      square to the beam, would send about 340 W of 400 back toward the fiber. So the lens axis sits 30 mm off the
      plate, every plate is bead-blasted, and ftctl refuses risky marks. Commissioning checks those protections
      before trusting them.""",
      img("desktop-lpbf/analysis/optics/back-reflection/img/design_steps.png",
          "the worst return, as each change is added (model)", repo=True),
      [("Polished, square, at focus", "309–357 W of 400 W", "model"), ("Lens axis offset", "30 mm", "source"),
       ("Worst left, 400 W", "4.65 W core, 18 W cladding", "model"), ("Measured", "none", "gap")])
    B(sec, "A burn plate in the dump's place", """The ladders need a plate at the powder plane. With the box open and
      only the guide laser on, swap the dump for the anodized aluminum target plate on metal standoffs, with shims
      for each height. Never the printed target stand: it is for the guide laser only.""",
      img(f"{IMG}/cad-step-s1-to-s2.png", "S1 to S2", repo=True),
      [("Plate", "anodized 6061, 80 × 80 mm", "source"), ("Standoffs", "metal, with shims"),
       ("Not", "the printed stand"), ("Or", "run the ladders at FT-0, on the build plate")])
    B(sec, "First light: the focus ladder", f"""First light is a focus ladder: five {fmt(abs(d['ladder'][0][0] -
      d['ladder'][0][2]), 0)} mm lines at {fmt(fl['P_W'], 0)} W and {fmt(fl['v_mm_s'], 0)} mm/s, each at a
      different plate height, from 1 mm low to 1 mm high. Each line is marked toward the lens axis's side, so the
      melt pool's front wall leans away from the lens. The narrowest line marks the focus.""",
      img("focus-ladder.png"),
      [("Power, speed", f"{fmt(fl['P_W'], 0)} W, {fmt(fl['v_mm_s'], 0)} mm/s", "source"),
       ("Lines", f"{len(fl['dz_mm'])} × 5 mm, {fmt(fl['pitch'])} mm apart", "source"),
       ("Heights", f"{fl['dz_mm'][0]:+.0f} to {fl['dz_mm'][-1]:+.0f} mm, 0.5 steps", "source"),
       ("Pass if", "5 lines, no back-reflection bit", "estimate"), ("Widths", "by microscope", "estimate")])
    B(sec, "If the ladder plate is tilted", """If the ladder plate is tilted to stretch the range, the direction
      matters. Its normal must lean away from the lens axis. Tilted 10 degrees toward the axis, it sends over 200 W
      back into the fiber, and tilted sideways the melt pool still returns 23 W. ftctl can't see a tilt, so this
      rule lives in the procedure.""",
      img("desktop-lpbf/analysis/optics/back-reflection/img/tilted_ladder_plate.png",
          "10° toward the axis (left) and away (right)", repo=True),
      [("Toward the axis, 10°", "217–225 W into the core", "model"), ("Sideways", "23 W from the pool", "model"),
       ("Away", "3.2 W from the pool", "model"), ("Checked by", "the procedure only")])
    B(sec, "If the back-reflection bit trips", """If the back-reflection bit ever trips, stop. Write down the plate,
      the position and the power, and work out the geometry with the return model before resetting the laser. Don't
      reach for the head tilt until its direction is checked.""",
      lst("On a back-reflection alarm (study §5.5)", [("1", "safe stop: list, emission, stages"),
                                                       ("2", "note the plate, the position, the power"),
                                                       ("3", "work out the geometry: return_model.py"),
                                                       ("4", "only then reset the laser"),
                                                       ("5", "no head tilt until its sign is checked")]),
      [("Watched", "STA bit 3, 5 times a second", "source"), ("Also stops on", "Error/Ready low")])
    B(sec, "Measure the field's lean", """Next, measure how the beam leans across the field. Burn the same crosses
      at two plate heights 2 mm apart, at 10 and 30 mm from the center. The shift over the height change gives the
      lean, and the lean sets the keep-out around the lens axis. At the lowest expected lean the mirror rule asks
      for 15.1 mm, a hair over ftctl's 15, so this measurement decides it.""",
      lst("The lean, k (study §5.4, process §6)", [("Crosses at two heights", "2 mm apart", "source"),
                                                   ("At S2, from the center", "10 and 30 mm", "source"),
                                                   ("Expected k", "0.58–0.86", "model"),
                                                   ("Keep-out needed: 17.5 mm ÷ 2k", "15.1 mm at 0.58", "model"),
                                                   ("ftctl's keep-out now", f"{fmt(br.r_min_mm, 0)} mm", "source"),
                                                   ("Offset on galvo 1 instead", "18.1 mm", "model")]),
      [("Fail", "widen the keep-out in config"), ("r = 50 mm", "waits for the T3 plate")])
    B(sec, "Field calibration: the burned grid", """Then burn a calibration grid through the window and slide,
      measure it, and let SCANLAB's correction software build this head and lens's correction file. The same grid
      sets which way the axes run and where the lens axis really is, and the scan fields are recomputed from it.""",
      lst("What the grid sets", [("Correction file", "made with correXion"), ("Axis swap and flips", "config.Scan"),
                                 ("Lens axis offset", f"(0, {fmt(cfg.scan.y_offset_mm, 0)}) mm until measured",
                                  "source"),
                                 ("Then", "recompute the scan fields: ft_checks.py"),
                                 ("Target", "the 80 mm plate, or the build plate", "source")]),
      [("Grid and its error", "not set", "gap")], "Not designed yet: the grid pattern and its acceptance error")
    B(sec, "The galvos, 23 years old", """The galvos date from 2003. Burn a delay test pattern to measure their
      tracking error, which the datasheet puts at half a millisecond; a worn pair at 0.7 ms makes every layer about 5
      percent longer. From now on, a reference cross on the plate's margin at the start and end of each build shows
      any drift.""",
      lst("The 2003 galvos (process §3.3, §6)", [("Tracking error, datasheet", "0.50 ms", "source"),
                                                 ("Worn, 0.7 ms", "lists 5 % longer", "model"),
                                                 ("Reference cross", "start and end of each build"),
                                                 ("New head's drift, 8 h", "< 0.6 mrad = 0.15 mm", "source")]),
      [("Drift that fails a build", "not set", "gap")], "Not set: the drift that fails a build")
    B(sec, "Only if fitted: the head tilt's sign", """If the proposed 1 degree head tilt is ever fitted, check its
      sign with the guide beam before any power. Hold one galvo command, and mark the spot on a card on the plate
      and on the card raised 50 mm. Tilted the right way, the offset between them grows by 0.87 mm. If it shrinks,
      the sign is wrong, and the wrong sign returns 12 W into the core.""", img("tilt-sign.png"),
      [("Card raised", "50 mm", "source"), ("Right way", "+0.87 mm at 1°, +2.6 mm at 3°", "model"),
       ("Wrong sign", "12 W core at 1°; 188–313 W at 3°", "model"), ("Light", "guide beam only")],
      "Proposed, not built: the 1° head tilt")
    B(sec, "The tilt's pivot: about the bed", """The head must also turn about the bed, not about its seat. At galvo
      zero, mark the spot on a card on the nozzle's top, level and then tilted. Turned about the bed, it moves 0.24
      mm toward the nozzle side. About 6 mm toward the plate means it turned about its seat, which returns 3 W into
      the core instead of 1.1.""", img("tilt-sign.png"),
      [("At 1°, about the bed", "0.24 mm toward −y", "model"), ("About its seat", "about 6 mm toward +y", "model"),
       ("Core return, seat pivot", "3.0 W, not 1.1 W", "model"), ("Fix", "move the head toward −y")],
      "Proposed, not built: the 1° head tilt")
    B(sec, "The back-reflection test, then the ramp", """Now the test Edison ranked first. Lines at 50 W on a
      bead-blasted plate, away from the field's center, while ftctl watches the back-reflection bit. If it stays
      clear, ramp the power up step by step. ftctl can cap bare-plate layers; the study proposes 50 W for first
      light, and the cap is off by default.""",
      lst("Edison's rank 1 check (README §3.2 item 6)", [("Lines", "50 W, bead-blasted plate", "source"),
                                                         ("Where", "off the field's center"),
                                                         ("Head", "30 mm in front of the plate's center", "source"),
                                                         ("Watch", "STA bit 3, the whole time"),
                                                         ("Bit clear", "ramp the power, step by step"),
                                                         ("Cap, bare_max_W", "off; 50 W proposed", "estimate")]),
      [("Pass if", "STA bit 3 never set"), ("Collimator TCs, +10 K", "proposed", "gap"),
       ("Ramp steps", "not set", "gap")],
      "Proposed, not fitted: thermocouples on the collimator and head entrance, a return photodiode")
    B(sec, "ftctl's back-reflection limits", """These are the limits ftctl enforces, on the whole recipe before
      the purge and again on each layer as it loads. Nothing within 15 mm of the lens axis, no mark slower than 100
      mm/s, and every hatch line turned to run toward the axis. A recipe that breaks a rule is refused before
      anything moves, heats or flows.""",
      table("config.BackReflection and backref.py", ["Rule", "Setting", "Why"],
            [["keep-out about the lens axis", f"{fmt(br.r_min_mm, 0)} mm", "near the axis the plate faces the lens"],
             ["no parked or crawling beam", f"≥ {fmt(br.min_speed_mm_s, 0)} mm/s", "a still keyhole: 40–150 W"],
             ["hatch toward the axis", f"≥ {fmt(br.min_angle_deg, 0)}° from outward", "pool return 29 → 4.1 W"],
             ["arming", "refused with STA bit 3 set", "a laser that saw a return"],
             ["while scanning", "STA polled at 5 Hz", "stops on bit 3"],
             ["bare-plate power cap", "off; 50 W proposed", "every return scales with power"]],
            ["source", "estimate", "model", "source", "source", "estimate"], full=True), min_s=8)

    # ---------------------------------------------------------------------------------------------- FT-0 gas
    sec = "FT-0 · gas and oxygen"
    B(sec, "FT-0 hold point: gas before powder", """FT-0 brings gas and heat, and starts with a hold point. The gas
      lines are leak-checked, both O2 monitors calibrated, the heater cutout proven, and a hot test run with no
      powder. EHS approves the exhaust and the powder handling before the first tracks.""",
      hold("FT-0-285", "v4's hold point FT-0-285"),
      [("Tools", "leak detector, O2 calibration gas"), ("Before", "the first tracks"),
       ("EHS approves", "the exhaust, the powder handling")])
    B(sec, "Leak check: the panel, then the box", """Leak-check the gas panel on the bench first, then the assembled
      box at its working pressure, never at the regulator's maximum. The stainless box is not a pressure vessel:
      its door starts lifting off the gasket at about 22 mbar, so a relief valve set below 20 mbar protects it. The
      box runs at 5 to 10 mbar.""", img(f"{IMG}/cad-ft-0.png", "FT-0", repo=True),
      [("Box runs at", "+5–10 mbar", "source"), ("Door lifts from", "about +22 mbar", "model"),
       ("Relief", "below +20 mbar: not chosen", "gap"), ("Box pressure gauge", "not in the BOM", "gap"),
       ("Leaks found with", "soap solution")],
      "Not chosen yet: the relief valve. Not in the BOM: a box pressure gauge")
    B(sec, "Span both O2 sensors", """Two O2 sensors watch the box. The trace analyzer reads up to 10,000 ppm and
      must never sit in air; a percent-range transmitter on the exhaust covers the rest. Span both with calibration
      gas, time the trace cell's response with a step from argon, and check its sample flow: the box may not push
      enough gas through it without a pump.""",
      lst("The two O2 sensors", [("Trace analyzer", f"0–{fmt(g.analyzer_range_ppm, 0)} ppm", "source"),
                                 ("Percent transmitter, exhaust", "0–25 %", "source"),
                                 ("Trace cell's response, t90", f"{fmt(g.analyzer_t90_s, 0)} s", "estimate"),
                                 ("Analyzer wants", "0.1–1.5 psig", "source"),
                                 ("The box gives", "0.07–0.15 psig", "source"),
                                 ("Fail: add the sample pump", "$791", "source")]),
      [("Instrument", "calibration gas, flowmeter")],
      "Unknown until measured: the trace cell's response time and its sample flow")
    pr = d["purge"]
    B(sec, "The first purge", f"""The first purge is a measurement. Argon at {fmt(g.purge_flow_Lpm, 0)} L/min
      enters low through a diffuser, with the nozzle off and the plate cold, and leaves by a vent at the top of the
      door. The CFD of that layout reaches 1000 ppm in about 3 minutes, because the heavier argon fills the box from
      the floor up. Perfect mixing, {pm1000:.1f} minutes, is the slow end.""", img("purge.png"),
      [("Flow", f"{fmt(g.purge_flow_Lpm, 0)} L/min", "source"), ("Box gas", f"{fmt(g.box_volume_L)} L", "source"),
       ("Expected to 1000 ppm, CFD", f"{pr[1000]['real_min_low']} min", "model"),
       ("Expected to 100 ppm, CFD", f"≈ {pr[100]['real_min_low']} min", "model"),
       ("Slow end: perfect mixing", f"{pr[1000]['ideal_min']} min", "model")])
    B(sec, "The purge: pass and fail", """The purge passes when the box is under 1000 ppm, the level a layer may
      start at. Record the times to 500 and 100 ppm too. Over 15 minutes, soap-test the seals. If it stalls above
      about 500, change the gasket first; if it still stalls, the vacuum cube is the fallback.""",
      lst("Purge criteria", [("Pass", f"< {fmt(g.o2_start_ppm, 0)} ppm", "source"),
                             ("Record", "times to 500 and 100 ppm", "source"),
                             ("Over 15 min", "soap-test the seals", "source"),
                             ("Stalls above about 500 ppm", "change the gasket", "source"),
                             ("Still stalls", "FT-1V, the vacuum cube"),
                             ("Not done in", f"{fmt(g.purge_timeout_s / 60, 0)} min: O2_TIMEOUT", "source")]),
      [("Leak floor, at the purge flow", f"{fmt(g.floor_ppm, 0)} ppm", "estimate")])
    B(sec, "Proof the trace cell sees the box", f"""One check guards against a false pass. The trace cell's valve
      opens only once the percent sensor reads under {fmt(g.trace_open_below_pct)} percent. The purge counts as done
      only after the cell has sampled for {fmt(g.trace_settle_s, 0)} seconds and its reading has risen toward its
      range. A cell that never rises isn't seeing the box, and ftctl treats that as high O2.""",
      lst("ftctl's trace-cell rules (control §1.1)",
          [("Percent sensor under", f"{fmt(g.trace_open_below_pct)} %: valve opens", "source"),
           ("Cell samples at least", f"{fmt(g.trace_settle_s, 0)} s, 3 × t90", "estimate"),
           ("Its reading", "must rise toward its range"), ("Never rose", "O2_HIGH: not seeing the box"),
           ("Cell in air, simulated build", "0 s", "model")]))
    B(sec, "ftctl's oxygen limits", """Here are ftctl's O2 limits, from air down. The lid opens only above 19.5
      percent. The trace cell opens below 1.5 percent, and the heaters may start below 1. A layer starts below 1000
      ppm and is aborted above 1500. A hold that can't get back under 1000 within ten minutes is a fault.""",
      lst("config.Gas", [("Air", "20.9 %", "source"),
                         ("Lid may open; room alarm", f"≥ {fmt(g.open_o2_ppm / 1e4)} %", "source"),
                         ("Trace cell's valve opens", f"< {fmt(g.trace_open_below_pct)} %", "source"),
                         ("Heaters may start", f"< {fmt(g.heat_below_ppm / 1e4, 0)} %", "estimate"),
                         ("A running layer aborts", f"> {fmt(g.o2_trip_ppm, 0)} ppm", "estimate"),
                         ("A layer may start", f"< {fmt(g.o2_start_ppm, 0)} ppm", "source"),
                         ("A hold must recover within", f"{fmt(g.o2_hold_timeout_s / 60, 0)} min", "estimate"),
                         ("The purge must finish within", f"{fmt(g.purge_timeout_s / 60, 0)} min", "source"),
                         ("Leak floor at the purge flow", f"{fmt(g.floor_ppm, 0)} ppm", "estimate")], full=True),
      min_s=9)
    B(sec, "The vent, and safe to open", f"""Commission the end of a build too, on the empty box. With the plate
      under {fmt(th.open_plate_C, 0)} °C, the argon stops, the trace cell is isolated, and air comes in slowly
      through the inlet filter at about {fmt(g.vent_flow_Lpm, 0)} L/min. Only when the percent sensor reads 19.5
      percent is it safe to open. In ftctl's simulation that takes about 19 minutes.""",
      img(f"{IMG}/cad-door-open-ft-1.png", "safe to open", repo=True),
      [("Plate before venting", f"< {fmt(th.open_plate_C, 0)} °C", "estimate"),
       ("Vent flow", f"{fmt(g.vent_flow_Lpm, 0)} L/min", "estimate"),
       ("Open at", f"≥ {fmt(g.open_o2_ppm / 1e4)} % O2", "source"), ("Simulated vent", "19 min", "model")])
    B(sec, "Not planned: the gas sheet on the Ø40", """The cross-flow over the plate is drawn at 2.5 m/s, about 27
      L/min, and the CFD says it carries off nearly all the fume near the bed. Nothing in the plan measures it on
      the 40 mm bed, though. The three-bar bed gets its gas sheet checked; this one doesn't yet.""",
      img(f"{IMG}/cad-section-ft-0.png", "FT-0 in section", repo=True),
      [("Nozzle", f"45 × 4 mm slot, {fmt(g.build_flow_Lpm, 0)} L/min", "source"),
       ("Speed, 3 mm up", "2.50 m/s", "model"), ("Fume caught", "96–99 %", "model"),
       ("Shear on the bed", "0.055 Pa; pick-up 0.053", "model"), ("Measured", "not planned", "gap")],
      "Not planned: measuring the cross-flow over the Ø40 plate")

    # ---------------------------------------------------------------------------------------------- FT-0 heat
    sec = "FT-0 · heat"
    B(sec, "Thermocouples before any heat", """Before the heaters ever run, check every thermocouple: plate, block,
      window ring, beam tube and box air. Each must read room temperature with the right polarity, and a pulled lead
      must raise ftctl's open-thermocouple fault. A reversed one reads the wrong way and can run a heater away. No
      calibration procedure for them is written yet.""",
      img(f"{IMG}/cad-section-ft-1.png", "the plate, the block and the window ring", repo=True),
      [("Open lead", "TC_OPEN fault"), ("Polarity", "checked before heat"),
       ("Plate TC vs the substrate top", "+1.7 K", "model"), ("Calibration", "not written", "gap")],
      "Not written: a thermocouple calibration and polarity procedure")
    B(sec, "Prove the heater cutout", f"""The heaters have a limit that doesn't need the PC. A separate limit
      controller, on its own thermocouple, opens a contactor at {fmt(th.limit_C, 0)} °C and latches. ftctl stops at
      {fmt(th.soft_limit_C, 0)} first. Prove the cutout and the contactor's drop-out before the first hot test.""",
      lst("Heater protection (control §1.2, §2.1)",
          [("Limit controller, own TC", f"{fmt(th.limit_C, 0)} °C, latching", "estimate"),
           ("It opens", "K2, in the 24 V heater supply"),
           ("ftctl's own limit", f"{fmt(th.soft_limit_C, 0)} °C", "estimate"),
           ("PID sensor break", "its SSR turns off"), ("E-stop", "K1 drops the heater supply")]),
      [("Method", "not written", "gap")],
      f"Not written: how to prove the {fmt(th.limit_C, 0)} °C cutout without overheating the plate")
    B(sec, "First heat to 200 °C, logging O2", f"""Now the first heat, with no powder, logging O2 the whole time.
      The heaters start once the box is under 1 percent O2. The plate and block must hold {fmt(th.setpoint_C, 0)}
      °C, within {fmt(th.ready_band_K, 0)} degrees, for a full minute; the thermal model expects about six and a
      half minutes to get there. Watch the box air with the fan on: the stages are rated to 50 °C.""",
      img(f"{IMG}/cad-section-ft-0.png", "the heated well", repo=True),
      [("Ready", f"{fmt(th.setpoint_C, 0)} ± {fmt(th.ready_band_K, 0)} °C for {fmt(th.ready_hold_s, 0)} s",
        "source"), ("Warm-up", "6.5 min", "model"), ("Timeout", f"{fmt(th.heat_timeout_s / 60, 0)} min", "estimate"),
       ("Box air: hold, stop", f"{fmt(th.box_air_hold_C, 0)}, {fmt(th.box_air_fault_C, 0)} °C", "source"),
       ("Stage with the fan", "37 °C", "model")])
    B(sec, "Measure how the plate sheds heat", f"""While it's hot, measure the number the build time hangs on. Hold
      the block at 200 °C, push the plate 20 degrees above it, and fit how fast it falls back. The time constant
      gives the conductance across the plate's thin argon gap; the models expect about {tau_lo:.0f} to
      {tau_hi:.0f} seconds. The dwell between layers, and so the build time, scales with it.""", img("decay.png"),
      [("Step", "plate 20 K over the block", "source"), ("τ", "105 J/K ÷ (G + 0.03 W/K)", "source"),
       ("G", "0.67 FE, 0.9 lumped, W/K", "model"), ("Expected τ", f"{tau_lo:.0f}–{tau_hi:.0f} s", "model"),
       ("Build time, 15 mm", "1.6–4.2 h", "model")])
    B(sec, "Cover-slide fouling at full power", f"""Edison's fifth risk is the cover slide fouling with fume. Scan a
      hatch at full power on aluminum under argon for five minutes, never parking the beam. Then refit the dump
      under the window and measure what the slide still passes. In every build, the window ring's thermocouple
      warns at {fmt(th.window_warn_C, 0)} °C and stops the build at {fmt(th.window_fault_C, 0)}.""",
      lst("Edison's rank 5 check", [("Hatch at full power, under argon", "5 min", "source"),
                                    ("Never", "park the beam"),
                                    ("Then", "the dump back under the window"),
                                    ("Window ring: warn, stop",
                                     f"{fmt(th.window_warn_C, 0)}, {fmt(th.window_fault_C, 0)} °C", "estimate"),
                                    ("Thermostats in the chain", f"{fmt(th.stray_switch_C, 0)} °C", "estimate")]),
      [("Pass if", "not set", "gap")], "Not set: the transmission loss that retires a slide")

    # ---------------------------------------------------------------------------------------------- rung 1
    sec = "FT-0 · rung 1, bare plate"
    B(sec, "Rung 1: laser, scanner, interlocks together", """Rung 1 is the first time the laser, the scanner and the
      interlocks work together on real metal. Tracks go on bare, bead-blasted 6061 discs at room temperature, in the
      closed box under argon. There's no powder yet, so this rung can run while the powder approval is still in
      review.""", img(f"{IMG}/cad-ft-0.png", "FT-0", repo=True),
      [("Plate", "bead-blasted 6061 disc"), ("Temperature", "25 °C", "source"), ("Atmosphere", "argon"),
       ("Powder", "none"), ("Gate", "argon approved; powder not needed")])
    B(sec, "The rung 1 program", f"""The program has {n1} lines, each 10 mm long and 1.5 mm apart. It opens with
      two lines at 50 W as the back-reflection check, then steps through 100 to 400 W at four speeds, from a
      quarter meter a second to two. The whole list runs in under half a second.""", img("rung1.png"),
      [("Lines", f"{n1} × 10 mm, 1.5 mm apart", "source"), ("First", "2 × 50 W", "source"),
       ("Matrix", "4 powers × 4 speeds", "source"), ("List time", "0.44 s", "model"),
       ("Within", "14 mm of the center", "source")])
    B(sec, "Rung 1: pass and fail", """Measure each line's width under a microscope against the model: 70 to 117 µm
      at 200 W and half a meter a second. The weakest settings may not melt bare aluminum at all, since a flat plate
      absorbs so little. The rung passes when the lines sit where the program put them, the bit stayed clear, and
      the widths trend as predicted.""",
      lst("Rung 1 criteria", [("Lines", "where the program put them"), ("STA bit 3", "never set"),
                              ("Widths", "trend as predicted", "estimate"),
                              ("Weak settings", "may not melt at A 0.1", "model"),
                              ("Fail, no marks", "re-check the power and the focus")]),
      [("At 200 W, 0.5 m/s", "70–117 µm wide, 20–48 µm deep", "model"), ("Absorptivity", "0.1–0.2", "estimate"),
       ("Instrument", "optical microscope", "estimate")],
      "Not set: a numeric acceptance for the bare-plate widths")

    # ---------------------------------------------------------------------------------------------- rungs 2-3
    sec = "FT-0 · rungs 2–3, one layer"
    B(sec, "Gate: powder enters the lab", """Before rung 2, powder enters the lab, and that needs its own sign-off.
      The dust hazard analysis and the permit are approved, the Class D extinguisher is mounted, respirators are
      fit-tested, and powder is handled in the glovebox. FT-1's first lots set the powder specification's numbers,
      so each lot's record starts here.""", img(f"{IMG}/cad-safety-inside.png", "the powder kit", repo=True),
      [("Powder", "20–63 µm, O ≤ 0.10 %", "source"), ("Extinguisher", "Class D"),
       ("Lot record", "size, O, H, flow, density"), ("Handled in", "the glovebox")],
      "Open with the fire code official: whether a field evaluation is needed before powder")
    B(sec, "Rung 2: one hand-spread layer", f"""Rung 2 spreads one 50 µm layer by hand with the spreader bar on the
      40 mm disc, as a published single-track study did. Dry the powder in a vacuum oven first: for aluminum, water
      matters more than O2. The program lays {n2} tracks, each 9 mm long, at five powers and five speeds.""",
      clip(5, v4c5, v4c5 + 18.4, "v4's FT-0 close-up: rung 2 (CAD animation)"),
      [("Layer", "50 µm, by hand", "source"), ("Tracks", f"{n2} × 9 mm, 1.1 mm apart", "source"),
       ("Powers", "155–355 W", "source"), ("Speeds", "0.62–2.5 m/s", "source"), ("List time", "0.32 s", "model")])
    B(sec, "Rung 2: what the model expects", """The melt-pool model expects most of the grid to give continuous
      tracks. The low-power, fast corner should give a pool too shallow to bond, and the high-power, slow corner
      should go into keyhole mode. Judge each track by its continuity and regularity, then take the hatch spacing
      from the widths.""", img("rung2.png"),
      [("Model", "Eagar–Tsai, absorptivity 0.20", "model"), ("Too shallow", "155 W ≥ 1.25 m/s; 205 W, 2.5", "model"),
       ("Keyhole", "255 W, 0.62; 305 ≤ 0.94; 355 ≤ 1.25", "model"), ("Judge by", "continuity, regularity")])
    B(sec, "Rung 3: the same grid at 200 °C", """Rung 3 repeats the grid with the plate at 200 °C. The model expects
      pools about a quarter larger, so only the lowest power at the fastest speed stays too shallow. Rung 3's widths
      and depths then re-fit the model's absorptivity, and the starting set for the coupons moves with them.""",
      img("rung2.png"),
      [("Plate", "200 °C", "source"), ("Pools", "about 25 % larger", "model"),
       ("Too shallow", "155 W at 2.5 m/s only", "model"), ("Then", "re-fit the absorptivity; rerun the model")])
    B(sec, "Measuring the tracks: not planned yet", """Widths can be read from above, but depths need each track
      cut, polished and measured in section. The layer camera photographs the bed before and after each scan, but
      its capture code on the Pi isn't written. Neither the sectioning nor the measuring method is in the plan.""",
      img(f"{IMG}/cad-camera-view-ft-1.png", "the layer camera's view", repo=True),
      [("Width", "from above, microscope", "estimate"), ("Depth", "polished cross-section", "estimate"),
       ("Camera", "Pi HQ: powder, then scanned"), ("Capture code", "not written", "gap")],
      "Not in the plan: sectioning and measuring the tracks. Not written: the camera capture code")
    B(sec, "Single-layer pads", """Between single tracks and coupons come single-layer pads, hatched areas one layer
      thick. The schedule gives them three to five working days, together with the dose and spread tests. No pad
      program or pass mark is written yet.""",
      lst("Single-layer pads", [("Where", "between tracks and coupons", "source"),
                                ("What", "hatched areas, one layer thick"),
                                ("Schedule, with dose and spread", "3–5 working days", "estimate"),
                                ("Program", "not written", "gap"), ("Pass mark", "not set", "gap")]),
      [("Source", "README §3.10, schedule.csv")], "Not designed yet: the single-layer pad program and its pass mark")

    # ---------------------------------------------------------------------------------------------- FT-1 mechanism
    sec = "FT-1 · piston, dose, spread"
    mo = cfg.motion
    B(sec, "FT-1 hold point: motion without powder", """FT-1 adds the piston stage under the box and the
      hopper-blade on the recoater stage. It starts at a hold point: both stages moved with no powder, checking the
      limits, the home direction and the cable travel with the shield on, then a dry run of the dose and the
      stroke.""", hold("FT-1-136", "v4's hold point FT-1-136"),
      [("Tool", "Zaber Launcher"), ("Position error fault", "> 0.05 mm", "source"),
       ("Move overrun fault", f"{fmt(mo.move_timeout_margin_s, 0)} s past its plan", "source"),
       ("Piston travel", f"{fmt(mo.piston_travel_mm, 0)} mm", "source")])
    B(sec, "The hot piston test", f"""With the bed at 200 °C, run {hp['strokes']} full {fmt(hp['stroke_mm'], 0)} mm
      strokes, then repeat the stroke at falling motor current until the stage stalls. Thrust scales with current,
      so the lowest current that still moves gives the hot seal drag, both up and down. In the simulation, a 23 N
      drag moves at a quarter current: a four-times margin on the stage's 100 N.""",
      img(f"{IMG}/cad-under-ft-1.png", "the piston stage under the box", repo=True),
      [("Strokes", f"{hp['strokes']} × {fmt(hp['stroke_mm'], 0)} mm at 200 °C", "source"),
       ("Currents", f"{fmt(hp['currents'][0] * 100, 0)} % down to {fmt(hp['currents'][-1] * 100, 0)} %", "source"),
       ("Expected drag", "8–25 N running, 42 N breakout", "estimate"), ("Stage thrust", "100 N", "source"),
       ("Fail", "measure the bore and plate hot")])
    B(sec, "Dose calibration, for each lot", f"""Before any layers, set the dose on the bench with the powder lot to
      be used. The plate sits level with the well top, so all a stroke lets out lands in the overflow cup to be
      weighed. Three strokes at each of six pulse lengths, from none to a quarter second. The pulse that gives two
      layers' worth, {dc['target_layers'] * lg:.1f} g, goes into ftctl's settings.""", img("dose.png"),
      [("Pulses", ", ".join(fmt(p, 2) for p in dc["pulses"]) + f" s, × {dc['repeats']}", "source"),
       ("One layer, Ø40, 30 µm", f"{lg:.3f} g", "model"),
       ("Target", f"{dc['target_layers'] * lg:.3f} g", "source"),
       ("DEM, base lot", f"about {fmt(d['config'].DOSE_S['d40'], 2)} s", "model"), ("Balance", "not in the BOM", "gap")],
      "Not in the BOM: a balance that reads milligrams for the dose calibration")
    B(sec, "Does the lot run free?", f"""The strokes with no pulse answer a second question: does this lot pour
      through the slit on its own? If they let out more than half a layer's worth, {dc['free_flow_layers'] * lg *
      1000:.0f} mg, the pulse can't control the dose, and the backup shutter must be fitted. The model says the base
      aluminum lot is fine and 316L steel runs free.""",
      img(f"{IMG}/hopper_413_section.png", "the hopper's slit, before and after the re-cut, and the shutter",
          repo=True),
      [("No-pulse limit", f"{dc['free_flow_layers'] * lg:.3f} g", "source"), ("Over it", "fit the shutter"),
       ("Shutter", "not in the first order"), ("316L", "about 4.5 layers a stroke", "model")],
      "Unfilled in the repo: the DEM's dose for the base lot (control README §1.5)")
    B(sec, "Dose and spread: 20 cycles", f"""Then confirm it with {ds['cycles']} full dose-and-spread cycles,
      lowering the plate one layer each time and weighing what reaches the overflow cup. The spread of those
      weights, the coefficient of variation, must be under {fmt(ds['cv_limit'] * 100, 0)} percent. Each layer is
      also photographed under raking light, to show streaks and bare patches.""",
      clip(6, v4c6 + 19.2, v4c6 + 42.2, "v4's FT-1 close-up: a fresh layer (CAD animation)"),
      [("Cycles", f"{ds['cycles']}", "source"), ("Pass if", f"CV < {fmt(ds['cv_limit'] * 100, 0)} %", "source"),
       ("Photos", "raking light, the layer camera"), ("Fail", "re-run the calibration")])

    # ---------------------------------------------------------------------------------------------- rung 4
    sec = "FT-1 · rung 4, first coupons"
    B(sec, "Rung 4: the first coupon build", f"""Rung 4 is the first multi-layer build: three 10 mm cubes and two 5 mm
      cubes on the 40 mm plate, in AlSi10Mg first. The starting set is {fmt(nom['P_hatch'], 0)} W at
      {fmt(nom['v_hatch'] / 1000, 2)} m/s with a {fmt(nom['hatch'], 1)} mm hatch, turned {fmt(nom['rot_deg'], 0)}
      degrees each layer, and a contour at {fmt(nom['P_contour'], 0)} W. One cube tries a wider hatch, one a slower
      speed.""", img("coupons.png"),
      [("Hatch", f"{fmt(nom['P_hatch'], 0)} W, {fmt(nom['v_hatch'] / 1000, 2)} m/s, {fmt(nom['hatch'], 2)} mm",
        "model"), ("Contour", f"{fmt(nom['P_contour'], 0)} W, {fmt(nom['v_contour'] / 1000, 1)} m/s", "model"),
       ("Layers", f"{fmt(nom['layer'] * 1000, 0)} µm", "source"), ("Energy", f"{fmt(cube['Ev_J_mm3'], 0)} J/mm³",
                                                                   "model"),
       ("Pool, predicted", f"{cube['W_um']:.0f} µm wide, {cube['D_um']:.0f} µm deep", "model")])
    B(sec, "How tall, and why", """The first coupons are at least 2 to 5 mm tall. Single tracks miss what layers
      add: remelting, heat building up, residual stress and hot cracking. A published bed took about ten layers to
      settle, so the bottom of each coupon isn't representative.""",
      clip(6, v4c6, v4c6 + 19.2, "v4's FT-1 close-up: the coupon program (CAD animation)"),
      [("First size", "10 × 10 × 5 mm", "source"), ("Height", "at least 2–5 mm", "source"),
       ("Not representative", "the first ~10 layers", "source"), ("Then", "the crack-prone alloys")])
    fld = d["config"].FIELDS[("FT-1", "d40")]
    B(sec, "Checks before the first layer", """Before anything moves, ftctl checks the whole recipe against the scan
      field, the bed and the back-reflection rules, and turns the hatch toward the lens axis. Then it purges, heats,
      homes the stages hot so the piston's zero is at working temperature, and waits for the operator to reset the
      chain and start the laser's supply.""", img(f"{IMG}/cad-ft-1.png", "FT-1", repo=True),
      [("Scan field", f"Ø{fmt(fld.d_mm, 0)} mm about (0, 0)", "source"), ("Bed", f"Ø{fmt(fld.area[1])} mm",
                                                                           "source"),
       ("Checked", "before the purge; each layer as released"), ("Stages", "homed hot"),
       ("Arm", "SAFETY RESET, LASER START, then EMON")])
    B(sec, "What ftctl watches every layer", f"""During the build, these limits are checked at every poll. Any of
      the {d['n_faults']} fault codes ends in the same safe stop: the list stopped, emission off, the stages halted
      where they are, the heaters off, and the argon kept flowing unless the room's O2 is low.""",
      lst("Checked at every poll (control §1.1, §1.2)",
          [("A layer may start, O2", f"< {fmt(g.o2_start_ppm, 0)} ppm", "source"),
           ("A running layer aborts, O2", f"> {fmt(g.o2_trip_ppm, 0)} ppm", "estimate"),
           ("Plate: dwell until under", f"{fmt(th.setpoint_C + th.dwell_band_K, 0)} °C", "estimate"),
           ("Box air: hold, stop", f"{fmt(th.box_air_hold_C, 0)}, {fmt(th.box_air_fault_C, 0)} °C", "source"),
           ("Window ring: warn, stop", f"{fmt(th.window_warn_C, 0)}, {fmt(th.window_fault_C, 0)} °C", "estimate"),
           ("Beam tube, stray beam", f"{fmt(th.beam_tube_fault_C, 0)} °C", "estimate"),
           ("STA word, head status", "5 Hz", "source"), ("Stage position error", "> 0.05 mm", "source"),
           ("Pi link lost", "2 s", "source")], full=True), min_s=9)
    B(sec, "The simulated build: the yardstick", """ftctl's simulation of a 2 mm build gives the first real one a
      yardstick: purge to 1000 ppm in under 4 minutes, ready at 17, then 67 layers in 34 minutes, cooling and
      venting. About two hours from start to safe-to-open, and one cubic meter of argon. Every real number gets
      logged against these.""",
      img("desktop-lpbf/fast-track/control/img/sim-build-2mm.png", "python -m ftctl plot --height 2 (model)",
          repo=True),
      [("Purge to 1000 ppm", "3.6 min", "model"), ("Ready", "17.2 min", "model"), ("67 layers", "34 min", "model"),
       ("Start to safe-to-open", "1.95 h", "model"), ("Argon", "1.0 m³", "model")])
    B(sec, "Judging the coupons: not written yet", f"""How the first coupons pass isn't written down. The reference is
      a published study whose cubes of this size reached under 1.5 percent porosity. Density by Archimedes and CT
      appears only in a later gas test. FT-1's own exit is plain: coupons made, or an O2 log that says move to the
      vacuum cube.""", img(f"{IMG}/cad-ft-1-bed-d40.png", "FT-1 with the Ø40 bed", repo=True),
      [("Reference", "< 1.5 % porosity, published", "source"), ("Density method, limit", "not set", "gap"),
       ("Exit", "coupons made, or the O2 log asks for FT-1V"),
       ("Milestone", f"working day {fmt(fc_[2], 0)}–{fmt(fc_[3], 0)}", "model")],
      "Not designed yet: the coupons' acceptance test, its method and its limit")

    # ---------------------------------------------------------------------------------------------- wrap-up
    sec = "Wrap-up"
    B(sec, "The biggest gaps, for the reviewers", """These are the biggest gaps this chapter found. Most are pass
      marks nobody has set yet, and procedures that are named but not written. Each one is a place to comment.""",
      lst("Gaps found in chapter 6", [("Coupons: acceptance method and limit", "not set", "gap"),
                                      ("Calorimetric check: tolerance, probe accuracy", "not set", "gap"),
                                      ("Class 1 check: meter, positions, limit", "LSO", "gap"),
                                      ("Field calibration: grid and its error", "not set", "gap"),
                                      ("Heater cutout proof; thermocouple calibration", "not written", "gap"),
                                      ("Relief valve; a box pressure gauge", "not chosen", "gap"),
                                      ("A milligram balance for the dose", "not in the BOM", "gap"),
                                      ("SOP, service procedure, training", "not written", "gap"),
                                      ("No-emission check needs the laser's circuit", "not gated", "gap")],
          full=True), min_s=10)
    B(sec, "", """That's commissioning, from the first power-on to the first coupons. FT-1T3's three-bar bed comes
      next on the machine, with its own checks, outside this chapter. Chapter 7 runs one full build, from loading
      the powder to removing the part.""",
      {"type": "title", "text": "Next: 7 · Operation", "sub": "One full build, from loading powder to removing the part"},
      min_s=5)

    return {"chapter": 6, "title": "Testing and commissioning", "beats": beats}


# ------------------------------------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", default=str(HERE.parents[4]), help="repository root (default: this checkout)")
    ap.add_argument("--no-assets", action="store_true", help="write storyboard.json only")
    a = ap.parse_args()
    root = Path(a.root).resolve()
    d = load_inputs(root)
    if not a.no_assets:
        slot = contextlib.nullcontext()
        try:
            sys.path.insert(0, ES_DIR)
            from es import heavy_slot   # the runner's shared limit on heavy jobs
            slot = heavy_slot("ch6 charts")
        except Exception:
            pass
        with slot:
            draw_assets(d, root / REL / "assets")
    story = build(d)
    (root / REL / "storyboard.json").write_text(json.dumps(story, indent=1, ensure_ascii=False) + "\n")
    words = sum(len(b["say"].split()) for b in story["beats"])
    print(f"ch6: {len(story['beats'])} beats, {words} words")


if __name__ == "__main__":
    main()
