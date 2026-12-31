"""FT-1's scan programs before and after Dec 31: what the scan controller refuses, the parts, the build time, and
each program drawn on its plate with the keep-out (audit 7 C-03).

    python desktop-lpbf/fast-track/process/before_after.py     # about 5 min; needs git (the "before" programs)

"Before" is the programs at commit cea0178b, the base of this branch (Dec 11 and Nov 27 generators). "After" is
out/ (keep-out 30 mm, keepout.KEEPOUT_MM) and out/at-keepout-15/ (the same generators at 15 mm). Every program goes
through check_programs.check: the controller's list checks under the built-in limits block (and, for T3, under the
block for a board measured with JP2 fitted), as stored and as the supervisor hands it over, with RTC delays and
with sky-writing; the controller's back-reflection rules; and the keep-out.

Writes out/before_after.json, out/before_after.md (the table), img/programs-coupons.png, img/programs-rungs.png
and img/programs-t3.png.

Build time is scan_program's model (layer_time and build_schedule: RTC-style delays, no sky-writing), the same one
as out/build_times.csv: the round bed's recoat with the X-LSM100B spreading at 40 mm/s over a 10 mm build, the T3
bed's with the X-LSM150B at 40 mm/s over its 11 mm. The controller's own list time with sky-writing (render of
every list) is given beside it for the programs it accepts.
"""
from __future__ import annotations

import io
import json
import math
import pathlib
import subprocess
import sys
import tempfile
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_programs as CP  # noqa: E402  (puts ../control on the path)
import scan_program as SPG  # noqa: E402
from keepout import AXIS, KEEPOUT_ABOVE_W, KEEPOUT_MM  # noqa: E402
from ftctl.scanprog import load_npz  # noqa: E402

OUT, IMG = HERE / "out", HERE / "img"
BASE = "cea0178b"                       # this branch's base: the programs as they were before Dec 31
REPO_PATH = "desktop-lpbf/fast-track/process/out/"
K15 = OUT / "at-keepout-15"

# (key, label, bed, before file at BASE or None, after file at 30 mm, after file at 15 mm, role)
PROGRAMS = [
    ("coupons", "Coupons", "d40", "build_first_coupons_15mm.npz", OUT / "build_first_coupons_15mm.npz",
     K15 / "build_first_coupons_15mm.npz", "run"),
    ("rung1", "Rung 1 (bare plate)", "d40", "rung1_bare_plate.npz", OUT / "rung1_bare_plate.npz",
     K15 / "rung1_bare_plate.npz", "run"),
    ("rung2", "Rung 2 (single tracks)", "d40", "rung2_single_tracks.npz", OUT / "rung2_single_tracks.npz",
     K15 / "rung2_single_tracks.npz", "run"),
    ("rung1_over300W", "Rung 1, lines above 300 W", "d40", None, OUT / "rung1_bare_plate_over300W.npz",
     K15 / "rung1_bare_plate_over300W.npz", "over300"),
    ("rung2_over300W", "Rung 2, lines above 300 W", "d40", None, OUT / "rung2_single_tracks_over300W.npz",
     K15 / "rung2_single_tracks_over300W.npz", "over300"),
    ("t3", "T3 tensile bars", "t3", "build_t3_three_bars_11mm.npz", OUT / "build_t3_two_bars_11mm.npz",
     K15 / "build_t3_three_bars_11mm.npz", "run"),
]
BUILD_MM = {"d40": 10.0, "t3": 11.0}


def before_file(name: str, tmp: pathlib.Path) -> pathlib.Path:
    """The program as committed at BASE, written to tmp (git show)."""
    blob = subprocess.run(["git", "show", f"{BASE}:{REPO_PATH}{name}"], cwd=HERE, check=True,
                          capture_output=True).stdout
    p = tmp / name
    p.write_bytes(blob)
    return p


# ---------------------------------------------------------------------------------------------------- build time
_T3_RECOAT = None


def t3_recoat_s() -> float:
    """The T3 bed's recoat a layer: optics_t3's model, X-LSM150B at 1000 mm/s2 spreading at 40 mm/s."""
    global _T3_RECOAT
    if _T3_RECOAT is None:
        import optics_t3 as OT                                  # CadQuery import (ft_model), so only when needed
        st = SPG.Stage(OT.X_LSM150B["name"], OT.X_LSM150B["v_max"], 1000.0)
        rc = SPG.recoat_time(SPG.Recoat(stroke=OT.T3["park"][1] - OT.T3["park"][0], v_spread=40.0), st,
                             SPG.PSETS["nominal"].layer)
        _T3_RECOAT = float(rc["t_recoat"])
    return _T3_RECOAT


def build_time(path: pathlib.Path, bed: str) -> dict:
    """scan_program's timing of every layer, and the build time over BUILD_MM[bed] with that bed's recoat: for the
    program as stored, and as the supervisor hands it over (backref.inward_program turns each hatch vector that runs
    away from the lens axis, which takes a jump back between lines that a stored back-and-forth hatch didn't)."""
    from ftctl import backref
    from ftctl.config import Config
    segs, kinds, pidx, ptr, meta = SPG.load_build(path)
    parts = [SPG.Part(**p) for p in meta["parts"]]
    psets = {k: SPG.ParamSet(**v) for k, v in meta["psets"].items()}
    tm = SPG.Timing(**meta["timing"])
    cfg = Config().for_bed(bed)
    turned, n_turned = backref.inward_program(load_npz(path), backref.axis_xy(cfg.scan), cfg.backref.min_angle_deg)
    n_layers = len(ptr) - 1

    def lists(sg, kd, pi, pt):
        return np.array([SPG.layer_time(sg[pt[k]:pt[k + 1]], kd[pt[k]:pt[k + 1]], pi[pt[k]:pt[k + 1]], parts, psets,
                                        tm)["t_list"] for k in range(n_layers)])
    t_list = lists(segs, kinds, pidx, ptr)
    t_hand = t_list if n_turned == 0 else lists(turned.segs, turned.kind, turned.part, turned.layer_ptr)
    out = dict(layers=int(n_layers), parts=len(parts), hatch_vectors_turned=int(n_turned),
               list_s_mean=float(t_list.mean()), list_s_total=float(t_list.sum()),
               list_s_mean_handed_over=float(t_hand.mean()), list_s_total_handed_over=float(t_hand.sum()))
    if n_layers > 1:
        layer_mm = psets[parts[0].pset].layer
        n = min(n_layers, int(round(BUILD_MM[bed] / layer_mm)))
        rec = (SPG.recoat_time(SPG.Recoat(v_spread=40.0), SPG.X_LSM100B, layer_mm)["t_recoat"] if bed == "d40"
               else t3_recoat_s())
        out.update(build_mm=BUILD_MM[bed], build_layers=n, recoat_s=float(rec),
                   build_h=float((t_list[:n].sum() + n * rec) / 3600.0),
                   build_h_handed_over=float((t_hand[:n].sum() + n * rec) / 3600.0))
    return out


# ---------------------------------------------------------------------------------------------------- checks
def check_row(path: pathlib.Path, bed: str, keepout_mm: float, role: str) -> dict:
    prog = load_npz(path)
    res = {}
    for board, dwell in (("built-in", None),) + ((("JP2 fitted 0.43 s", CP.JP2_FITTED_S),) if bed == "t3" else ()):
        r = CP.check(prog, bed, dwell, keepout_mm=keepout_mm)
        if role == "over300":
            r.update(CP.power_alone(prog, bed, r, board_dwell_s=dwell, keepout_mm=keepout_mm))
        res[board] = r
    return res


def refusals(r: dict) -> str:
    """'RUN_SLOW 212, MARK_SHORT 4' over the four forms (the worst form's count for each rule), or 'none'."""
    worst = {}
    for f in CP.FORMS:
        for rule, n in r[f]["by_rule"].items():
            worst[rule] = max(worst.get(rule, 0), n)
    s = ", ".join(f"{k} {v}" for k, v in sorted(worst.items(), key=lambda kv: -kv[1]))
    extra = []
    if r["backref_rules"]["layers_refused"]:
        extra.append(f"back-reflection rules {r['backref_rules']['layers_refused']}")
    if r["keepout"]["layers_inside"]:
        extra.append(f"inside the keep-out {r['keepout']['layers_inside']}")
    return "; ".join(x for x in [s] + extra if x) or "none"


# ---------------------------------------------------------------------------------------------------- drawing
HATCH, CONTOUR, INSIDE = "#257de0", "#00b894", "#dc3c3d"   # dataviz palette slots 1 and 3, and status critical
INK, INK2, GRID = "#191919", "#666666", "#c8c8c8"


def seg_dist(segs: np.ndarray, a=AXIS) -> np.ndarray:
    """Shortest distance from the point a to each segment (n, 4)."""
    p0, p1 = segs[:, :2], segs[:, 2:]
    d = p1 - p0
    L2 = np.maximum((d ** 2).sum(1), 1e-18)
    t = np.clip(((np.asarray(a) - p0) * d).sum(1) / L2, 0.0, 1.0)
    q = p0 + t[:, None] * d
    return np.hypot(q[:, 0] - a[0], q[:, 1] - a[1])


def draw_bed(ax, bed: str, meta: dict):
    import matplotlib.patches as mp
    if bed == "d40":
        ax.add_patch(mp.Circle((0, 0), SPG.PLATE_R, fc="#f4f4f4", ec="#9c9c9c", lw=0.8, zorder=0))
        ax.add_patch(mp.Circle((0, 0), SPG.USABLE_R, fc="none", ec=GRID, lw=0.7, ls=(0, (4, 3)), zorder=0.5))
        for a in SPG.SCREW_ANG:
            c = (SPG.SCREW_R * math.cos(math.radians(a)), SPG.SCREW_R * math.sin(math.radians(a)))
            ax.add_patch(mp.Circle(c, SPG.SCREW_HEAD_R, fc="#dcdcdc", ec="#9c9c9c", lw=0.6, zorder=0.6))
    else:
        w, h = meta.get("plate", (120.0, 50.0))[:2] if isinstance(meta.get("plate"), (list, tuple)) else (120.0, 50.0)
        cx, cy = meta.get("plate_c", (0.0, 8.5))[:2] if isinstance(meta.get("plate_c"), (list, tuple)) else (0.0, 8.5)
        ax.add_patch(mp.Rectangle((cx - w / 2, cy - h / 2), w, h, fc="#f4f4f4", ec="#9c9c9c", lw=0.8, zorder=0))


def draw_keepout(ax, keepout_mm: float, xlim, ylim, label=True):
    """The panel's keep-out shaded and dashed; the other one (15 or 30 mm) dotted, for reference."""
    import matplotlib.patches as mp
    other = 15.0 if keepout_mm > 15.0 else KEEPOUT_MM
    ax.add_patch(mp.Circle(AXIS, keepout_mm, fc=INSIDE, alpha=0.07, ec="none", zorder=0.7))
    ax.add_patch(mp.Circle(AXIS, keepout_mm, fc="none", ec=INSIDE, lw=1.0, ls=(0, (5, 3)), zorder=3))
    ax.add_patch(mp.Circle(AXIS, other, fc="none", ec=INK2, lw=0.8, ls=(0, (1, 2)), zorder=3))
    ax.plot([AXIS[0]], [AXIS[1]], marker="+", ms=9, mew=1.4, color=INK, zorder=4)
    x0 = xlim[0] + 0.02 * (xlim[1] - xlim[0])
    ax.text(x0, ylim[0] + 0.035 * (ylim[1] - ylim[0]),
            f"shaded: the {keepout_mm:g} mm keep-out\ndotted: {other:g} mm", fontsize=6.5, color=INK, va="bottom",
            zorder=5)
    if label:
        ax.annotate("lens axis", AXIS, xytext=(6, 2), textcoords="offset points", fontsize=7, color=INK,
                    va="center")


def draw_layer(ax, path: pathlib.Path, keepout_mm: float, k: int = 0, lw=0.35):
    from matplotlib.collections import LineCollection
    prog = load_npz(path)
    L = prog.layer(k)
    hot = (L.power_W > KEEPOUT_ABOVE_W) & (seg_dist(L.segs) < keepout_mm - 1e-9)
    for sel, col, z in ((~hot) & (L.kind == 0), HATCH, 2), ((~hot) & (L.kind == 1), CONTOUR, 2.2), (hot, INSIDE, 2.4):
        if sel.any():
            ax.add_collection(LineCollection(L.segs[sel].reshape(-1, 2, 2), colors=col, linewidths=lw, zorder=z,
                                             capstyle="butt"))
    return prog, L, int(hot.sum())


def finish(ax, xlim, ylim, title, sub):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    n = sub.count("\n") + 1
    ax.set_title(title, fontsize=8.5, color=INK, loc="left", pad=6 + 9.5 * n)
    ax.text(0, 1.012, sub, transform=ax.transAxes, fontsize=7, color=INK2, va="bottom", ha="left",
            linespacing=1.25)
    ax.tick_params(labelsize=6.5, colors=INK2, length=2)
    for s in ax.spines.values():
        s.set_color(GRID)
        s.set_linewidth(0.6)


def legend(fig, y=0.005):
    from matplotlib.lines import Line2D
    h = [Line2D([], [], color=HATCH, lw=1.6, label="hatch"), Line2D([], [], color=CONTOUR, lw=1.6, label="contour"),
         Line2D([], [], color=INSIDE, lw=1.6, label=f"a mark above {KEEPOUT_ABOVE_W:g} W inside the panel's keep-out"),
         Line2D([], [], color=INSIDE, lw=1.0, ls=(0, (5, 3)), label="the panel's keep-out"),
         Line2D([], [], color=INK2, lw=0.8, ls=(0, (1, 2)), label="the other (15 mm is the controller's r_min_mm)"),
         Line2D([], [], color=GRID, lw=0.8, ls=(0, (4, 3)), label="Ø30 build area")]
    fig.legend(handles=h, loc="lower center", ncol=3, fontsize=7.5, frameon=False, bbox_to_anchor=(0.5, y))


def status(rec: dict, board="built-in") -> str:
    r = rec[board]
    if r.get("power_alone") is not None and not r["passes"]:
        return "refused for POWER alone" if r["power_alone"] else "refused: " + refusals(r)
    return "passes" if r["passes"] else "refused: " + refusals(r)


def figures(res: dict, files: dict):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "DejaVu Sans"})
    xl, yl = (-21.5, 21.5), (-32.0, 21.0)
    K = {"before": KEEPOUT_MM, "after30": KEEPOUT_MM, "after15": 15.0}

    # coupons, layer 1
    fig, axs = plt.subplots(1, 3, figsize=(15.0, 7.6))
    fig.subplots_adjust(left=0.045, right=0.995, top=0.79, bottom=0.12, wspace=0.14)
    for ax, which in zip(axs, ("before", "after30", "after15")):
        p = files["coupons"][which]
        prog, L, hot = draw_layer(ax, p, K[which])
        draw_bed(ax, "d40", prog.meta)
        draw_keepout(ax, K[which], xl, yl, label=True)
        n = len(prog.meta["parts"])
        head = {"before": f"Before ({BASE}): {n} coupons", "after30": f"After, {KEEPOUT_MM:g} mm keep-out: {n} coupons",
                "after15": f"After, at a 15 mm keep-out: {n} coupons"}[which]
        sub = f"layer 1: {len(L)} vectors\n{status(res['coupons'][which])}"
        sub += f"\n{hot} marks inside {K[which]:g} mm" if hot else "\nno mark inside the keep-out"
        for q in prog.meta["parts"]:
            ax.text(q["cx"], q["cy"] + q["sy"] / 2 + 0.6, q["name"].replace("coupon ", ""), fontsize=6.5, color=INK,
                    ha="center", va="bottom", zorder=5)
        finish(ax, xl, yl, head, sub)
        ax.set_xlabel("x (mm), +x recoat", fontsize=7, color=INK2)
    axs[0].set_ylabel("y (mm), gas flows +y", fontsize=7, color=INK2)
    legend(fig)
    fig.suptitle("FT-1's first coupons: layer 1 as the scan controller gets it", fontsize=11, color=INK, x=0.01,
                 y=0.985, ha="left")
    fig.savefig(IMG / "programs-coupons.png", dpi=150)
    plt.close(fig)

    # rungs: before, after (the same lines at 30 and 15 mm), and the lines above 300 W
    fig, axs = plt.subplots(2, 3, figsize=(15.0, 14.6))
    fig.subplots_adjust(left=0.035, right=0.995, top=0.90, bottom=0.06, wspace=0.14, hspace=0.30)
    for row, (key, over) in enumerate((("rung1", "rung1_over300W"), ("rung2", "rung2_over300W"))):
        for col, (k2, which) in enumerate(((key, "before"), (key, "after30"), (over, "after30"))):
            ax = axs[row, col]
            p = files[k2][which]
            prog, L, hot = draw_layer(ax, p, K[which], lw=1.1)
            draw_bed(ax, "d40", prog.meta)
            draw_keepout(ax, K[which], xl, yl, label=(col == 0))
            for i in range(len(L)):
                x0, y0, x1, y1 = L.segs[i]
                far = (x0, y0) if abs(x0) > abs(x1) else (x1, y1)
                ax.text(far[0] + (0.4 if far[0] > 0 else -0.4), far[1], f"{L.power_W[i]:.0f}", fontsize=5,
                        color=INK2, ha="left" if far[0] > 0 else "right", va="center", zorder=5)
            lab = dict(PROGRAMS_BY_KEY[k2])["label"]
            head = {0: f"{lab}, before ({BASE}): {len(L)} lines", 1: f"{lab}, after: {len(L)} lines",
                    2: f"{lab}: {len(L)} lines in their own file"}[col]
            if col == 1:
                a15 = files[key]["after15"]
                same = ("the same lines at a 15 mm keep-out" if np.array_equal(load_npz(a15).segs, prog.segs) else
                        "different lines at 15 mm")
                sub = f"{status(res[k2][which])}; {same}"
            elif col == 2:
                sub = f"{status(res[k2][which])}; nothing runs it by default (decision 16)"
            else:
                sub = status(res[k2][which])
            sub += f"\nlabels: W; {hot} lines inside {K[which]:g} mm" if hot else "\nlabels: W; no line inside the keep-out"
            finish(ax, xl, yl, head, sub)
    legend(fig, y=0.008)
    fig.suptitle("Rungs 1 and 2: each line runs along x toward x = 0, beyond the keep-out", fontsize=11, color=INK,
                 x=0.01, y=0.99, ha="left")
    fig.savefig(IMG / "programs-rungs.png", dpi=140)
    plt.close(fig)

    # T3, layer 1
    xl3, yl3 = (-62.0, 62.0), (-33.0, 38.0)
    fig, axs = plt.subplots(3, 1, figsize=(10.0, 18.0))
    fig.subplots_adjust(left=0.07, right=0.99, top=0.93, bottom=0.06, hspace=0.42)
    for ax, which in zip(axs, ("before", "after30", "after15")):
        p = files["t3"][which]
        prog, L, hot = draw_layer(ax, p, K[which], lw=0.25)
        draw_bed(ax, "t3", prog.meta)
        draw_keepout(ax, K[which], xl3, yl3, label=True)
        n = len(prog.meta["parts"])
        head = {"before": f"Before ({BASE}): {n} bars", "after30": f"After, {KEEPOUT_MM:g} mm keep-out: {n} bars",
                "after15": f"After, at a 15 mm keep-out: {n} bars"}[which]
        st = status(res["t3"][which])
        st2 = status(res["t3"][which], "JP2 fitted 0.43 s")
        sub = f"layer 1: {len(L)} vectors\nbuilt-in block (board JP2 open): {st}\nboard JP2 fitted (0.43 s): {st2}"
        sub += f"\n{hot} marks inside {K[which]:g} mm" if hot else "\nno mark inside the keep-out"
        finish(ax, xl3, yl3, head, sub)
        ax.set_ylabel("y (mm)", fontsize=7, color=INK2)
    axs[-1].set_xlabel("x (mm), +x recoat", fontsize=7, color=INK2)
    legend(fig, y=0.008)
    fig.suptitle("T3: 104 x 13 mm tensile-bar blanks, layer 1", fontsize=11, color=INK, x=0.01, y=0.99, ha="left")
    fig.savefig(IMG / "programs-t3.png", dpi=130)
    plt.close(fig)


PROGRAMS_BY_KEY = {p[0]: [("label", p[1])] for p in PROGRAMS}


# ---------------------------------------------------------------------------------------------------- table
def by_rule(r: dict, form: str) -> str:
    """'RUN_SLOW 294, MARK_SHORT 4' (layers refused, by the first rule each fails), or 'none'."""
    d = r[form]["by_rule"]
    return ", ".join(f"{k} {v}" for k, v in sorted(d.items(), key=lambda kv: -kv[1])) or "none"


def table(res: dict, times: dict) -> str:
    """The before-and-after table: the forms the supervisor sends (the layer as handed over, after
    backref.inward_program), with RTC-style delays (as it runs today) and with sky-writing (the program's setting,
    once the supervisor passes it to the driver)."""
    lines = ["| Program | Version | Parts | Refused layers, RTC delays | Refused layers, sky-writing | Keep-out | "
             "Build time | Controller list time (sky-writing) |",
             "|---|---|---|---|---|---|---|---|"]
    for key, label, bed, bf, a30, a15, role in PROGRAMS:
        for which, name in (("before", f"before ({BASE})"), ("after30", f"after, {KEEPOUT_MM:g} mm"),
                            ("after15", "after, 15 mm")):
            if which not in res[key]:
                continue
            for board, r in res[key][which].items():
                t = times[key][which]
                unit = "lines" if key.startswith("rung") else "bars" if key == "t3" else "coupons"
                ko = ("clear" if not r["keepout"]["layers_inside"] else
                      f"{r['keepout']['layers_inside']} of {r['layers']} layers inside {r['keepout_mm']:g} mm")
                if r["backref_rules"]["layers_refused"]:
                    ko += f"; back-reflection rules refuse {r['backref_rules']['layers_refused']}"
                if "build_h" in t:
                    bt = f"{t['build_h_handed_over']:.2f} h ({t['build_mm']:g} mm)"
                    if abs(t["build_h_handed_over"] - t["build_h"]) > 0.005:
                        bt += f"; {t['build_h']:.2f} h as stored"
                else:
                    bt = f"{t['list_s_total_handed_over']:.2f} s (one layer)"
                ls = r["handed_over/sky"]["list_s"]
                lst = (f"{ls / max(r['layers'], 1):.2f} s a layer" if ls is not None and r["layers"] > 1 else
                       f"{ls:.2f} s" if ls is not None else "(refused)")
                rtc, sky = by_rule(r, "handed_over/rtc"), by_rule(r, "handed_over/sky")
                if role == "over300":
                    tag = (" (POWER alone, as it must be: nothing runs this file by default)" if r.get("power_alone")
                           else " (MORE THAN POWER)")
                    rtc, sky = rtc + tag, sky
                b = "" if board == "built-in" else f", {board}"
                lines.append(f"| {label}{b} | {name} | {t['parts']} {unit} | {rtc} | {sky} | {ko} | {bt} | {lst} |")
    return "\n".join(lines) + "\n"


def write_table(res: dict, times: dict) -> str:
    md = table(res, times)
    (OUT / "before_after.md").write_text(
        "# FT-1's scan programs before and after Dec 31\n\n"
        "Written by [`process/before_after.py`](../before_after.py). Refused layers are counted by the first rule "
        "each layer fails, on the layer as the supervisor hands it over (`backref.inward_program`), under the "
        "built-in limits block (300 W, 100 mm/s, 67.77 ms gate-on with the board taken as JP2 open) unless the row "
        "says JP2 fitted. The as-stored forms are in `before_after.json`. Build time: scan_program's model, "
        "no dwell, on the layers as handed over, with the time as stored beside it where the supervisor's turn "
        "changes it (the docstring).\n\n" + md)
    return md


def main() -> int:
    if "--table-only" in sys.argv:                              # rebuild the table from before_after.json
        d = json.loads((OUT / "before_after.json").read_text())
        print(write_table(d["checks"], d["times"]))
        return 0
    t0 = time.time()
    res, files, times = {}, {}, {}
    with tempfile.TemporaryDirectory() as td:
        tmp = pathlib.Path(td)
        for key, label, bed, bf, a30, a15, role in PROGRAMS:
            files[key], res[key], times[key] = {}, {}, {}
            todo = []
            if bf is not None:
                todo.append(("before", before_file(bf, tmp), KEEPOUT_MM))
            todo += [("after30", a30, KEEPOUT_MM), ("after15", a15, 15.0)]
            for which, p, k_mm in todo:
                files[key][which] = p
                res[key][which] = check_row(p, bed, k_mm, role)
                times[key][which] = build_time(p, bed)
                print(f"{label} {which}: " + "; ".join(f"{b}: {status(res[key][which], b)}"
                                                      for b in res[key][which]) +
                      f"; {times[key][which].get('build_h', 0):.2f} h ({time.time() - t0:.0f} s)", flush=True)
        figures(res, files)
    md = write_table(res, times)
    slim = {k: {w: {b: {f: r[f] for f in CP.FORMS} | {x: r[x] for x in ("layers", "vectors", "keepout", "keepout_mm",
                                                                    "backref_rules", "passes", "board")}
                        | ({"power_alone": r["power_alone"]} if "power_alone" in r else {})
                        for b, r in v.items()} for w, v in d.items()} for k, d in res.items()}
    (OUT / "before_after.json").write_text(json.dumps(dict(base=BASE, keepout_mm=KEEPOUT_MM, checks=slim,
                                                           times=times), indent=1) + "\n")
    print(md)
    print(f"done in {time.time() - t0:.0f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
