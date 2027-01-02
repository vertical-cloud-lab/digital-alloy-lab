#!/usr/bin/env python3
"""Every-step video (issue 476), chapter 6, v2: testing and commissioning.

FT-1 as it stands on 2026-12-18 (V2.md): the scan controller board and its Jan 12 bench gate, the 208 V circuit and
the chiller, the cross-flow nozzle and the once-through argon, the BYU-built screw piston with three build modules,
and PR 508's pass marks. v2.1 (V21.md) follows the Dec 18 buys and the Dec 19 review (shop/rubber-duck-dec18.md at
es.BASE21): no RTC4 card, the Kentek dump on tap water (loop R), S2's two setups left open to Dec 30, the planned 1.5°
head tilt, and the review's middle-case dates and return windows. Beats it changed carry "v21". Writes storyboard.json and the chapter's
drawn stills (assets/*.png) from the repo's own files, so the numbers on screen trace to them:

- the base (es.BASE): ftctl's limits and commissioning defaults (control/ftctl/config.py, commission.py), the purge
  table (out/purge.csv), the rung programs (process/out/*.npz, process_window.json), the scan controller's simulations
  (control/scan-controller/sim/spice/out/summary.json) and board (kicad/*.kicad_pcb), budget-35k/out/order-now-cap.csv,
  the v4 assembly video's hold points (video/v4/out/timeline.json);
- open PRs at their pinned heads (es.OPEN_PRS, read with es.pr_file): 508's pass marks (commissioning/out/marks.json
  and commission.Marks), 556's controller (control/xy2-100/README.md), 563's return windows (shop/returns.csv), 562's
  build modules (build-modules/README.md), 500's power (install/out/power.json), 561's audit (assumptions-audit/out/
  ranked.csv), 505's procedures, 510's ftctl;
- sim_v2.py -> sim-v2.json: ftctl's simulated runs on PR 510's and PR 562's ftctl (holds, the stroke-load and drift
  checks, the module checks) and the two PRs' pass marks and settings, dumped from their code.

    /tmp/venv/bin/python desktop-lpbf/fast-track/video/every-step/ch6/build_storyboard.py            # json + assets
    /tmp/venv/bin/python desktop-lpbf/fast-track/video/every-step/ch6/build_storyboard.py --no-assets
    /tmp/venv/bin/python desktop-lpbf/fast-track/video/every-step/ch6/build_storyboard.py --sim      # rerun sim_v2.py
"""
from __future__ import annotations

import argparse
import contextlib
import csv
import datetime as dt
import inspect
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
REL = "desktop-lpbf/fast-track/video/every-step/ch6"
sys.path.insert(0, str(HERE.parent))
import es  # noqa: E402

# colors: the video's dark theme (es.py) and the dataviz reference palette's dark categorical and status steps,
# validated on #0d1117 (validate_palette.js: slots 1-3 pass every check)
BG, PANEL, FG, DIM, GRID = "#0d1117", "#161b22", "#e6edf3", "#8b949e", "#30363d"
C1, C2, C3 = "#338ced", "#e76624", "#00a888"
GOOD, WARN, SERIOUS, CRIT = "#0aac23", "#fbb315", "#f18a59", "#dc3c3d"


def rx(src, pat, grp=1):
    """A regex group in a text or a file; fails loudly if the file no longer says it."""
    text = src if isinstance(src, str) else Path(src).read_text()
    m = re.search(pat, text, re.S)
    assert m, f"not found: {pat}"
    return m.group(grp)


def num(src, pat, grp=1):
    return float(rx(src, pat, grp).replace(",", ""))


MON = {"Dec": (2026, 12), "Jan": (2027, 1), "Feb": (2027, 2)}


def day(s):
    m, d = s.split()
    y, mo = MON[m]
    return dt.date(y, mo, int(d))


def span(s):
    """'Jan 27 - Feb 4', 'Jan 17-22', 'Jan 13' -> (first, last) dates."""
    s = s.strip()
    m = re.match(r"(\w{3}) (\d+)\s*-\s*(\w{3}) (\d+)", s)
    if m:
        return day(f"{m[1]} {m[2]}"), day(f"{m[3]} {m[4]}")
    m = re.match(r"(\w{3}) (\d+)\s*-\s*(\d+)", s)
    if m:
        return day(f"{m[1]} {m[2]}"), day(f"{m[1]} {m[3]}")
    m = re.match(r"(\w{3}) (\d+)", s)
    return day(f"{m[1]} {m[2]}"), day(f"{m[1]} {m[2]}")


# ------------------------------------------------------------------------------------------------ inputs
def load_inputs(root: Path) -> dict:
    ft = root / "desktop-lpbf/fast-track"
    d: dict = {}
    with open(ft / "out/purge.csv") as f:
        d["purge"] = {int(r["target_ppm"]): r for r in csv.DictReader(f)}

    # the base's ftctl: limits and commissioning defaults, read from the code itself
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(ft / "control"))
    from ftctl import commission, config, faults  # noqa: E402
    cfg = config.Config()
    d["cfg"], d["config"], d["commission"] = cfg, config, commission
    d["n_faults"] = len(faults.Code)
    d["sig"] = {f.__name__: {k: v.default for k, v in inspect.signature(f).parameters.items()
                             if v.default is not inspect._empty}
                for f in (commission.focus_ladder, commission.hot_piston_test, commission.dose_calibration,
                          commission.dose_spread_test, commission.chain_proof_test)}
    d["layer_g"] = commission.layer_mass_g()
    d["ladder"] = [commission.ladder_layer(index=i, y=(i - 2) * d["sig"]["focus_ladder"]["pitch"]).segs[0].tolist()
                   for i in range(len(d["sig"]["focus_ladder"]["dz_mm"]))]
    d["pm"] = {t: config.perfect_mixing_minutes(cfg.gas, t) for t in (1000, 500, 100)}

    import numpy as np

    def meta(name):
        z = np.load(ft / "process/out" / name, allow_pickle=True)
        m = z["meta"]
        return json.loads(str(m.item() if m.shape == () else m))
    d["rung1"], d["rung2"], d["build"] = (meta("rung1_bare_plate.npz"), meta("rung2_single_tracks.npz"),
                                          meta("build_first_coupons_15mm.npz"))
    d["pw"] = json.load(open(ft / "process/out/process_window.json"))

    tl = json.load(open(ft / "video/v4/out/timeline.json"))
    d["v4len"] = {int(k): float(v["length_s"]) for k, v in tl.items()}
    d["v4hold"] = {e["id"]: (int(k), float(e["t0"]), float(e["t1"])) for k, v in tl.items() for e in v["ev"]
                   if e.get("kind") == "check"}

    # the scan controller board (PR 555, merged): its simulations and its test points
    sc = ft / "control/scan-controller"
    d["spice"] = json.load(open(sc / "sim/spice/out/summary.json"))
    d["n_tp"] = len(re.findall(r'property "Reference" "TP\d+"', (sc / "kicad/scan-controller.kicad_pcb").read_text()))
    d["phb"] = (ft / "control/custom-pcbs/README.md").read_text()

    # budget-35k: what was bought Dec 18 (the instruments commissioning can use), what is on the Jan 4 list, and what
    # waits; read at BASE21, after the Dec 18 buys (v2 read the worktree's pre-Dec 18 "buy now" plan)
    d["cap"] = {r["id"]: r for r in csv.DictReader(open(es.base_file("desktop-lpbf/fast-track/budget-35k/out/order-now-cap.csv")))}
    d["jan4"], d["jan4_note"] = {}, {}
    for r in csv.DictReader(open(es.base_file("desktop-lpbf/fast-track/shop/out/jan4.csv"))):
        k = r["row"].split(" (")[0]
        d["jan4"][k] = d["jan4"].get(k, 0.0) + float(r["price_each_usd"] or 0) * float(r["qty"] or 0)
        d["jan4_note"].setdefault(k, r["note"])

    # open PRs at their pinned heads
    d["marks"] = json.load(open(es.pr_file(508, "desktop-lpbf/fast-track/commissioning/out/marks.json")))
    d["xy"] = es.pr_file(556, "desktop-lpbf/fast-track/control/xy2-100/README.md").read_text()
    d["xyp"] = es.pr_file(556, "desktop-lpbf/fast-track/control/xy2-100/PROTOCOL.md").read_text()
    d["xyl"] = es.pr_file(556, "desktop-lpbf/fast-track/control/xy2-100/firmware/pico/limits_default.h").read_text()
    d["ret"] = {r["id"]: r for r in csv.DictReader(open(es.pr_file(563, "desktop-lpbf/fast-track/shop/returns.csv")))}
    d["bm"] = es.pr_file(562, "desktop-lpbf/fast-track/build-modules/README.md").read_text()
    d["power"] = json.load(open(es.pr_file(500, "desktop-lpbf/fast-track/install/out/power.json")))
    d["pl"] = es.pr_file(500, "desktop-lpbf/fast-track/install/safety-pl.md").read_text()
    d["cw"] = es.pr_file(500, "desktop-lpbf/fast-track/install/chilled-water.md").read_text()
    d["ranked"] = list(csv.DictReader(open(es.pr_file(561, "desktop-lpbf/fast-track/assumptions-audit/out/ranked.csv"))))
    d["audit"] = es.pr_file(561, "desktop-lpbf/fast-track/assumptions-audit/README.md").read_text()
    d["c508"] = es.pr_file(508, "desktop-lpbf/fast-track/commissioning/README.md").read_text()
    d["sop"] = es.pr_file(505, "desktop-lpbf/fast-track/procedures/README.md").read_text()
    d["v2md"] = (HERE.parent / "V2.md").read_text()
    # v2.1 (issue 476): the Dec 19 review on PR 294's branch at BASE21 ("the review"; its middle case and windows)
    d["rev"] = es.base_file("desktop-lpbf/fast-track/shop/rubber-duck-dec18.md").read_text()
    sim = json.load(open(HERE / "sim-v2.json"))
    d["sim"], d["mk"], d["f510"] = sim, sim["facts508"]["marks"], sim["facts510"]
    return d


# ------------------------------------------------------------------------------------------------ helpers
def fmt(x, nd=1):
    s = f"{x:.{nd}f}"
    return s.rstrip("0").rstrip(".") if "." in s else s


def usd(x):
    return f"${float(x):,.0f}" if float(x) >= 100 else f"${float(x):,.2f}"


def buy(d, k, used=False):
    """Where budget row k stands after the Dec 18 buys: bought (and when), on the Jan 4 list, or later."""
    r = d["cap"][k]
    if r["bought"]:
        when = dt.date.fromisoformat(r["bought"])
        return f"bought {when:%b} {when.day}{', used' if used else ''}, {usd(float(r['paid_usd']))}"
    if k in d["jan4"]:
        return f"on the Jan 4 list, {usd(d['jan4'][k])}"
    return f"later, {usd(float(r['cost_order_rows']))}"


def rung2_class(P, v, hot=False):
    """process/README.md §2.2: rung 2 (25 °C) continuous except 155 W at >= 1.25 m/s and 205 W at 2.5 m/s (too
    shallow); keyhole at 255 W/0.62, 305 W <= 0.94, 355 W <= 1.25 m/s. Rung 3 (200 °C): only 155 W at 2.5 m/s too
    shallow, the same keyhole corner."""
    if (P == 255 and v <= 0.62) or (P == 305 and v <= 0.94) or (P == 355 and v <= 1.25):
        return "K"
    if hot:
        return "S" if (P == 155 and v >= 2.5) else "C"
    return "S" if (P == 155 and v >= 1.25) or (P == 205 and v >= 2.5) else "C"


def dates(d):
    """The calendar the chapter works to, every date read from its file."""
    r, bm, xy = d["ret"], d["bm"], d["xy"]
    out = {
        "bench": span(rx(xy, r"\*\*Bench work:\*\* about (Jan \d+-\d+)")),
        "gate": span(rx(xy, r"bench\s+gate on \*\*(Jan \d+)\*\*")),
        "rtc4_test": span(rx(r["L5b"]["test_date"], r"(Dec \d+)")),
        "rtc4_keep": span(rx(r["L5b"]["test_date"], r"keep or return (Jan \d+)")),
        "head_test": span(rx(r["L3"]["test_date"], r"(Dec \d+)")),
        "laser_unbox": span(rx(r["L1"]["test_date"], r"unbox (Dec \d+)")),
        "laser_emit": span(rx(r["L1"]["test_date"], r"emission about (Jan \d+)")),
        "argon": span(rx(r["G5"]["test_date"], r"argon (Jan \d+)")),
        "tracks": span(rx(bm, r"first tracks \(about (Jan \d+)\)")),
        "coupons": span(rx(bm, r"coupons \(about (Jan \d+-\d+)\)")),
        "vbars": span(rx(bm, r"First vertical bars: about (Jan \d+ - Feb \d+)")),
        "fbars": span(re.sub(r"\s+", " ", rx(bm, r"first flat bars about (Feb\s+\d+-\d+)"))),
    }
    for k in ("L1", "L3", "L5b", "G5"):
        out["win_" + k] = span(rx(r[k]["window"], r"closes (\w{3} \d+\s*-\s*(?:\w{3} )?\d+)"))
    out["closure"] = span(rx(d["v2md"], r"the (Dec \d+ - Jan \d+) closure"))
    # v2.1: the review (section 1's middle case, model; sections 7-9's windows). No RTC4 was bought, and the first
    # coupons and every state move to the middle case; PR 562's bar dates predate it and aren't re-dated anywhere.
    rv = d["rev"]
    mid = re.search(r"\| \*\*middle: placed Tue Jan 5, middle leads\*\* \| \*\*\w{3} (\w{3} \d+)\*\* \| \*\*\w{3} "
                    r"(\w{3} \d+)\*\* \| \*\*\w{3} (\w{3} \d+)\*\* \| \*\*\w{3} (\w{3} \d+)\*\*", rv)
    out["s1"], out["s2"], out["tracks"], out["coupons"] = (span(mid.group(i)) for i in range(1, 5))
    hw = re.search(r"the head's eBay window closes \*\*(Jan \d+-\d+)\*\* \(in hand (Dec \d+-\d+)\)", rv)
    out["win_L3"], out["head_lands"] = span(hw.group(1)), span(hw.group(2))
    out["win_L1"] = span(rx(rv, r"the laser's OCO guarantee runs out \*\*(Jan \d+-\d+)\*\*"))
    out["win_L1_late"] = rx(rv, r"OCO's 30 days close Jan \d+-\d+, or (about Feb \d+) if it lands Mon Jan 4")
    out["gate"] = span(rx(rv, r"A30's bench gate is (Jan \d+)"))
    out["lashup"] = span(rx(rv, r"Finish by Fri (Jan \d+)\."))
    g5 = re.search(r"\| (Dec \d+-\d+) \| G5 \|[^\n]*?\| (Jan \d+-\d+) \|", rv)
    out["g5_lands"], out["win_G5"] = span(g5.group(1)), span(g5.group(2))
    l1 = re.search(r"\| (Dec \d+-\d+), or Mon (Jan \d+)[^|]*\| L1 \|", rv)
    out["laser_lands"], out["laser_lands_late"] = span(l1.group(1)), span(l1.group(2))
    zb = re.search(r"\| (Dec \d+-\d+) \| M1d \|[^\n]*?\| about (Jan \d+-\d+);", rv)
    out["zaber_lands"], out["win_M1d"] = span(zb.group(1)), span(zb.group(2))
    out["zaber_accept"] = span(rx(rv, r"Accept it by Fri (Jan \d+)"))
    out["zaber_latest"] = span(rx(rv, r"Wed (Jan \d+) at the latest"))
    out["zaber_return"] = span(rx(rv, r"open any return by Fri (Jan \d+)"))
    out["cool"] = span(rx(rv, r"\| chiller and booster commissioned \(section 5\) \| (Jan \d+-\d+) \|"))
    out["s2_decide"] = span(rx(rv, r"\*\*By Wed (Dec \d+) \(Sterling and the commissioning lead\):\*\* first settle "
                               r"which S2 setup stands"))
    # no argon can flow before G1b (the regulator and rotameter, on the Jan 4 list) lands; PR 563's "argon Jan 7"
    # predates the review
    out["argon"] = span(rx(rv, r"the gas panel waits until (Jan \d+)"))
    return out


def md(day_):
    return f"{day_:%b} {day_.day}"


def mspan(t):
    a, b = t
    if a == b:
        return md(a)
    return f"{md(a)}–{b.day}" if a.month == b.month else f"{md(a)} – {md(b)}"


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
    for old in ("schedule.png",):                       # v1's, replaced by calendar.png
        (out / old).unlink(missing_ok=True)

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

    D = dates(d)

    # 1. the ladder (v2: the bench gate first, three modules last) -------------------------------------------
    f = fig()
    ax = canvas(f)
    steps = [("Bench", "scan board", ["Pico 2 frames", "watchdogs", f"gate {md(D['gate'][0])}"]),
             ("S1", "optics bench", ["guide laser only", "field on a target"]),
             ("S2", "the closed box", ["interlocks", "power, focus", "grid, Class 1"]),
             ("FT-0", "gas and heat", ["leak, purge", "heat to 200 °C", "rungs 1–3, pads"]),
             ("FT-1", "screw piston", ["modules, dose", "spread, holds", "rung 4: coupons"]),
             ("Bars", "tall Ø40, T3", ["vertical bars", "flat bars"])]
    gates = [None, None, "LSO, 208 V", "EHS: argon,\nthen powder", "module ID", "a swap"]
    w, gx, x0 = 200, 13, 18
    for i, (name, sub, lines) in enumerate(steps):
        x, top = x0 + i * (w + gx), 600 - i * 92
        ax.add_patch(patches.FancyBboxPatch((x, top), w, 850 - top, boxstyle="round,pad=0,rounding_size=10",
                                            fc=PANEL, ec=C3 if i == 0 else C1, lw=2.5))
        ax.text(x + 12, top + 14, name, fontsize=27, weight="bold", va="top")
        ax.text(x + 12, top + 58, sub, fontsize=16, color=DIM, va="top")
        for j, ln in enumerate(lines):
            ax.text(x + 12, top + 96 + j * 34, ln, fontsize=16.5, va="top")
        if gates[i]:
            ax.plot([x + 22], [top - 44], marker="D", ms=16, color=C2)
            ax.text(x + 42, top - 44, gates[i], fontsize=18, color=FG, va="center", linespacing=1.1)
    ax.plot([40], [44], marker="D", ms=16, color=C2)
    ax.text(62, 44, "a gate: people or ftctl sign off first", fontsize=20, va="center")
    ax.text(1270, 44, "each rung starts when the one below works", fontsize=20, color=DIM, va="center", ha="right")
    save(f, "ladder.png")

    # 2. the calendar: checks against the return windows (full width) ---------------------------------------
    t0 = dt.date(2026, 12, 21)
    X = lambda dd: (dd - t0).days
    rows = [("scan head lands: ±15 V check", D["head_lands"], D["win_L3"], C1),
            ("scan board: bench, then gate", D["bench"], None, C3),
            ("head driven from the board", (D["gate"][0], D["lashup"][0]), D["win_L3"], C1),
            ("O₂ analyzer: room air, argon", (D["g5_lands"][0], D["argon"][0]), D["win_G5"], C1),
            ("used Zaber: accept by Jan 8", (D["zaber_lands"][0], D["zaber_accept"][0]), D["win_M1d"], C1),
            ("laser lands → S2 full power", (D["laser_lands"][0], D["s2"][0]), D["win_L1"], C1),
            ("S1 checks, guide laser", D["s1"], None, C2),
            ("FT-0 first tracks, shallow Ø40", D["tracks"], None, C2),
            ("FT-1 first coupons", D["coupons"], None, C2)]
    f = fig(1840, 880)
    ax = f.add_axes([0.29, 0.14, 0.69, 0.76])
    c0, c1 = D["closure"]
    ax.axvspan(X(c0) - 0.5, X(c1) + 0.5, color=GRID, alpha=0.6, lw=0)
    ax.text((X(c0) + X(c1)) / 2, -0.75, "BYU closed", ha="center", fontsize=19, color=DIM)
    for k, (lab, act, win, col) in enumerate(rows):
        a, b = act
        if a == b:
            ax.plot(X(a), k, "D", ms=17, color=col, mec=BG, mew=2)
        else:
            ax.barh(k, X(b) - X(a) + 1, left=X(a) - 0.5, height=0.42, color=col)
        if win:
            ax.barh(k, X(win[1]) - X(win[0]) + 1, left=X(win[0]) - 0.5, height=0.42, color=CRIT, alpha=0.35,
                    hatch="//", edgecolor=CRIT, lw=0)
            ax.text(X(win[1]) + 0.8, k, "window closes", va="center", fontsize=17, color=FG)
    g = D["gate"][0]
    ax.axvline(X(g), color=C3, lw=2.5, ls="--")
    ax.text(X(g) + 0.4, -0.75, f"bench gate, {md(g)}", fontsize=19, color=FG)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows], fontsize=20)
    ax.invert_yaxis()
    ticks = [t0 + dt.timedelta(days=7 * i) for i in range(9)]
    ax.set_xticks([X(t) for t in ticks])
    ax.set_xticklabels([md(t) for t in ticks], fontsize=19)
    ax.set_xlim(-1, X(dt.date(2027, 2, 17)))
    ax.set_ylim(len(rows) - 0.4, -1.2)
    style(ax)
    ax.grid(False, axis="y")
    f.text(0.02, 0.03, "dates: the Dec 19 review (§1 middle case and G1b's argon, model; §7-9 windows), PR 556 "
           "(bench); all estimates", fontsize=19, color=DIM)
    save(f, "calendar.png")

    # 3. the interlock chain, with PR 510's per-contact inputs ------------------------------------------------
    f = fig()
    ax = canvas(f)
    ax.text(40, 40, "on each of two channels, in series", fontsize=21, color=DIM, va="center")
    names = ["E-stop", "lid\nswitch", "beam-tube\nswitch", "key", "2 thermo-\nstats, 75 °C"]
    bw, bx = 214, [40, 286, 532, 778, 1024]
    for i, n in enumerate(names):
        box(ax, bx[i], 74, bw, 112, n)
        if i:
            arrow(ax, bx[i - 1] + bw + 2, 130, bx[i] - 2, 130)
    for i in range(4):
        ax.plot([bx[i] + bw / 2, bx[i] + bw / 2], [188, 226], color=C3, lw=2, ls=":")
    ax.text(40, 252, "open PR 510: each contact also on its own input, so ftctl names the one that opened",
            fontsize=19, color=C3, va="center")
    arrow(ax, 1131, 190, 760, 318)
    box(ax, 450, 320, 400, 120, "safety relay\n(two channels)", ec=C2, bold=True, size=23)
    box(ax, 60, 330, 280, 100, "SAFETY RESET\n(manual)", ec=DIM)
    arrow(ax, 342, 380, 448, 380)
    outs = [(40, "laser interlock\nloop 1"), (340, "laser interlock\nloop 2"), (640, "the scan\ncontroller's gate"),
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

    # 5. the calorimetric check, from PR 508's marks.json ------------------------------------------------------
    cal = d["marks"]["calorimeter"]
    f = fig()
    ax = f.add_axes([0.1, 0.15, 0.85, 0.64])
    P = np.linspace(0, 420, 200)
    ax.plot(P, P / cal["mcp_W_per_K"], color=C1, lw=3.5)
    zb = d["mk"]["zero_band_K"]
    ax.axhspan(0, zb, color=WARN, alpha=0.35, lw=0)
    ax.text(415, zb + 0.04, f"the zero must hold to ±{fmt(zb, 2)} K", ha="right", fontsize=19, color=FG)
    for r in cal["rows"]:
        ax.plot(r["P_W"], r["dT_K"], "o", ms=13, color=C1, mec=BG, mew=2.5)
        ax.annotate(f"{fmt(r['P_W'], 0)} W: {r['dT_K']:.2f} K, ±{r['u_rel_catch'] * 100:.0f} %",
                    (r["P_W"], r["dT_K"]), xytext=(16, -30) if r["P_W"] < 300 else (-16, 14),
                    textcoords="offset points", ha="left" if r["P_W"] < 300 else "right", fontsize=19)
    ax.set_xlim(0, 420)
    ax.set_ylim(0, 3.3)
    ax.set_xlabel("laser power into the dump (W)", fontsize=21, color=DIM)
    ax.set_ylabel("water temperature rise (K)", fontsize=21, color=DIM)
    style(ax)
    f.text(0.1, 0.9, f"P = ṁ·c·ΔT: {fmt(cal['mcp_W_per_K'], 2)} W/K at {fmt(cal['flow_Lpm'], 0)} L/min "
                     "(model, open PR 508)", fontsize=21)
    f.text(0.1, 0.84, "±: 1σ on P, flow by a timed catch", fontsize=19, color=DIM)
    f.text(0.1, 0.03, "the two type T probes in series opposition on one input", fontsize=19, color=DIM)
    save(f, "calorimetry.png")

    # 6. the focus ladder (from commission.ladder_layer) -------------------------------------------------------
    cfg = d["cfg"]
    sig = d["sig"]["focus_ladder"]
    f = fig()
    a1 = f.add_axes([0.04, 0.1, 0.46, 0.78])
    a1.add_patch(patches.Rectangle((-40, -40), 80, 80, fc=PANEL, ec=DIM, lw=2))
    a1.add_patch(patches.Circle((0, 0), d["config"].FIELDS[("S2", None)].d_mm / 2, fc="none", ec=DIM, lw=2, ls="--"))
    ax_y = cfg.scan.y_offset_mm
    a1.add_patch(patches.Circle((0, ax_y), cfg.backref.r_min_mm, fc=CRIT, alpha=0.25, ec=CRIT, lw=2))
    a1.plot([0], [ax_y], marker="+", ms=26, mew=3.5, color=FG)
    a1.text(0, ax_y - 19.5, f"lens axis, {fmt(cfg.backref.r_min_mm, 0)} mm keep-out", ha="center", fontsize=20)
    a1.add_patch(patches.Rectangle((6, -5), 9, 10, fc="none", ec=C1, lw=3))
    a1.text(-36, 33, "80 mm target plate", fontsize=20, color=DIM)
    a1.text(-36, 24, f"S2 field Ø{fmt(d['config'].FIELDS[('S2', None)].d_mm)} (dashed)", fontsize=20, color=DIM)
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
        xs, xe = 560 + 40 * k, 760 + 120 * k
        x_top = xs - (xe - xs) * (520 - 90) / 240
        ax.plot([x_top, xe], [90, 760], color=col, lw=3.5, ls=ls)
        ax.plot([xs], [520], "o", ms=14, color=col)
        ax.plot([xe], [760], "o", ms=14, color=col)
    ax.text(960, 300, "offset between the two spots:", fontsize=21)
    ax.text(960, 350, "level: d", fontsize=21, color=FG)
    ax.text(960, 400, "right way: d + 1.31 mm at 1.5°", fontsize=21, color=FG)
    ax.text(960, 450, "wrong sign: shrinks", fontsize=21, color=FG)
    for i, (col, ls, k, lab) in enumerate(rays):
        ax.plot([930, 950], [350 + 50 * i, 350 + 50 * i], color=col, lw=4, ls=ls)
    ax.text(60, 50, "guide beam only · one galvo command, never re-aimed · not to scale", fontsize=20, color=DIM)
    save(f, "tilt-sign.png")

    # 7b. v2.1: S2's power steps, two setups on the table until Dec 30 (the review, section 6) -------------------
    f = fig()
    ax = canvas(f)
    ax.text(40, 50, "S2's power steps: two setups, settled by Wed Dec 30", fontsize=27, weight="bold")
    ax.text(40, 92, "the review §6 (What to do 5); this chapter doesn't pick", fontsize=20, color=DIM)
    TG = {"source": GOOD, "model": C1, "estimate": WARN, "gap": CRIT}
    cols = [("Parked on a lens (the review)", [
                ("−12 mm lens at h ≈ 120 mm", "model"),
                ("target 137 mm or more below the lens", "model"),
                ("window and slide out for the power steps", "source"),
                ("lens centered ±0.5 mm on the guide beam", "model"),
                ("the collimator to confirm: 5 mm", "gap"),
                ("ftctl needs a parked-beam mode", "gap"),
                ("dump reads 0.5-4 % low", "model")]),
            ("Circling, no lens (PR 505, PR 508)", [
                ("Ø10 circle, 5 mm off the dump's center", "source"),
                ("window and cover slide in", "source"),
                ("dump reads 9-12 % low", "model"),
                ("150 W/cm² check: not done", "gap"),
                ("PR 508: about 32 loops in one 1 s gate", "source"),
                ("06d's rule: gates of 50 ms or less", "source")])]
    for k, (ttl, rows_) in enumerate(cols):
        x0 = 40 + k * 620
        ax.add_patch(patches.FancyBboxPatch((x0, 130), 590, 470, boxstyle="round,pad=0,rounding_size=12",
                                            fc=PANEL, ec=DIM, lw=2))
        ax.text(x0 + 24, 172, ttl, fontsize=20, weight="bold")
        for i, (txt, tg) in enumerate(rows_):
            ax.text(x0 + 24, 228 + i * 52, "• " + txt, fontsize=17.5, color=TG[tg])
    both = [("Both: tap water, 2.84 L/min or more above 200 W, a 20 psi regulator", "source"),
            ("Both: a flow switch at about 3 L/min; water warms about 2.0 K at 400 W", "model"),
            ("Both: a 5-10 W burn on thermal paper, under 1 s, before 50 W", "source"),
            ("Both: ftctl's S2 field, Ø62.1, comes from the old EKSMA's Ø66.3 mouth", "gap")]
    for i, (txt, tg) in enumerate(both):
        ax.text(40, 652 + i * 46, txt, fontsize=18.5, color=TG[tg])
    ax.text(1260, 858, "source  model  estimate  gap: green, blue, amber, red", fontsize=17, color=DIM, ha="right")
    save(f, "s2-setup.png")

    # 8. the first purge ---------------------------------------------------------------------------------------
    g = cfg.gas
    pr = d["purge"]
    f = fig()
    ax = f.add_axes([0.12, 0.13, 0.84, 0.70])
    t = np.linspace(0, 20, 400)
    C = lambda tt, m: g.air_o2_ppm * np.exp(-g.purge_flow_Lpm * tt / (m * g.box_volume_L))
    ax.semilogy(t, C(t, 1), color=C1, lw=3.5, label=f"the slow end: perfect mixing, {fmt(g.box_volume_L)} L at "
                                                    f"{fmt(g.purge_flow_Lpm, 0)} L/min (model)")
    ax.plot([float(pr[k]["real_min_low"]) for k in (1000, 500, 100)], [1000, 500, 100], "D", ms=15, color=C2,
            mec=BG, mew=2, label="expected: the CFD with the low diffuser, box average (model)")
    for y, lab in ((g.o2_start_ppm, "1000 ppm: a layer may start"), (500, "500: a stall here → gasket"),
                   (100, "100 ppm")):
        ax.axhline(y, color=DIM, lw=1.5, ls="--")
        ax.text(14.7, y * 1.12, lab, ha="right", fontsize=20, color=FG)
    ax.axvline(15, color=WARN, lw=2, ls=":")
    ax.text(15.3, 2.2e4, "over 15 min:\nsoap-test\nthe seals", fontsize=20, color=FG)
    ax.set_xlim(0, 20)
    ax.set_ylim(40, 3e5)
    ax.set_xlabel("minutes from the start of the purge", fontsize=21, color=DIM)
    ax.set_ylabel("box O₂ (ppm)", fontsize=21, color=DIM)
    style(ax)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.2), fontsize=19, frameon=False, labelcolor=FG, ncol=1)
    save(f, "purge.png")

    # 9. rung 1: the bare-plate matrix with PR 508's widths ----------------------------------------------------
    r1 = {(r["P_W"], r["v_m_s"]): r for r in d["marks"]["rung1"]["rows"]}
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
            row = r1.get((Pw, v))
            lo, hi = (row["W_um_A0.1"], row["W_um_A0.2"]) if row else (None, None)
            ec = WARN if (lo is not None and lo < 1) else C1
            ax.add_patch(patches.FancyBboxPatch((x + 6, y + 6), cw - 12, chh - 12,
                                                boxstyle="round,pad=0,rounding_size=8", fc=PANEL, ec=ec, lw=2.5))
            top = "lines " + ", ".join(map(str, ln)) if len(ln) > 1 else f"line {ln[0]}"
            ax.text(x + cw / 2, y + 44, top, ha="center", va="center", fontsize=21)
            bot = ("back-reflection check" if Pw == 50 else
                   (f"{lo:.0f}–{hi:.0f} µm" if lo >= 1 else f"⚠ 0–{hi:.0f} µm"))
            ax.text(x + cw / 2, y + 94, bot, ha="center", va="center", fontsize=20,
                    color=FG if Pw == 50 or lo >= 1 else WARN)
    ax.text(40, 850, "width at absorptivity 0.1–0.2 (model, open PR 508) · ⚠ may not melt", fontsize=20, color=DIM)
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

    # 12. the dose calibration's blank sheet, with PR 508's balance --------------------------------------------
    sg = d["sig"]["dose_calibration"]
    lg = d["layer_g"]
    ds = d["marks"]["dose"]
    f = fig()
    ax = f.add_axes([0.11, 0.14, 0.85, 0.7])
    for p in sg["pulses"]:
        ax.axvline(p, color=GRID, lw=2)
        ax.text(p, 0.152, f"{fmt(p, 2)} s", ha="center", fontsize=19)
    ax.axvspan(0.10, 0.12, color=C3, alpha=0.25, lw=0)
    ax.text(0.123, 0.128, "DEM: about 0.11 s\nfor the base lot (model)", fontsize=20)
    tg = sg["target_layers"] * lg
    ax.axhspan(tg - ds["sigma_g"], tg + ds["sigma_g"], color=C1, alpha=0.25, lw=0)
    ax.axhline(tg, color=C1, lw=3)
    ax.text(0.27, tg + 0.004, f"target: 2 layers, {tg:.3f} g (band: the balance's 1σ)", ha="right", fontsize=19)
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

    # 13. the plate-block decay test: the models against the audit's conductance ------------------------------
    th = cfg.thermal
    f = fig()
    ax = f.add_axes([0.11, 0.14, 0.85, 0.7])
    tt = np.linspace(0, 600, 300)
    for G, lab, c in ((0.67, "thermal FE", C2), (0.9, "lumped model", C1), (1.5, "audit, low", C3),
                      (3.0, "audit, high", C3)):
        tau = th.plate_JK / (G + th.plate_loss_WK)
        ax.plot(tt, 20 * np.exp(-tt / tau), color=c, lw=3.5, ls="-" if G < 1 else "--",
                label=f"G {fmt(G, 2)} W/K, {lab}: τ {tau:.0f} s")
    ax.legend(loc="upper right", fontsize=19, frameon=False, labelcolor=FG)
    ax.set_xlim(0, 600)
    ax.set_ylim(0, 21)
    ax.set_xlabel("seconds after the step", fontsize=21, color=DIM)
    ax.set_ylabel("plate above the block (K)", fontsize=21, color=DIM)
    style(ax)
    f.text(0.11, 0.92, f"τ = {fmt(th.plate_JK, 0)} J/K ÷ (G + {fmt(th.plate_loss_WK, 2)} W/K): models, not data",
           fontsize=21)
    save(f, "decay.png")

    # 14. the module ID resistors (open PR 562) --------------------------------------------------------------
    mods = d["sim"]["pr562"]["modules"]
    tol = d["sim"]["pr562"]["id_tolerance"]
    names = {"d40": "shallow Ø40", "d25": "Ø25 sleeve", "t3": "T3", "v40": "tall Ø40"}
    f = fig()
    ax = f.add_axes([0.1, 0.15, 0.85, 0.66])
    supply, pull = 3.3, 10000.0
    vv = lambda R: supply * R / (pull + R)
    for i, k in enumerate(("d40", "d25", "t3", "v40")):
        m = mods[k]
        lo, hi = vv(m["id_ohm"] * (1 - tol)), vv(m["id_ohm"] * (1 + tol))
        ax.barh(i, hi - lo, left=lo, height=0.5, color=C1 if k != "d25" else DIM, alpha=0.5)
        ax.plot(m["id_volts"], i, "D", ms=16, color=C1 if k != "d25" else DIM, mec=BG, mew=2)
        ax.text(hi + 0.05, i, f"{names[k]}: {m['id_ohm'] / 1000:g} kΩ → {m['id_volts']:.3f} V", va="center",
                fontsize=20)
    ax.axvline(supply, color=CRIT, lw=2.5, ls="--")
    ax.text(supply - 0.05, 3.55, "open plug:\n3.3 V", ha="right", fontsize=19, color=FG)
    ax.set_yticks([])
    ax.set_xlim(0, 3.45)
    ax.set_ylim(3.9, -0.6)
    ax.set_xlabel("volts ftctl reads on the module's plug (10 kΩ pull-up from 3.3 V)", fontsize=20, color=DIM)
    style(ax)
    ax.grid(False, axis="y")
    f.text(0.1, 0.9, f"each module's ID resistor, matched within ±{tol * 100:.0f} % (model, open PR 562)",
           fontsize=21)
    f.text(0.1, 0.84, "anything else: MODULE_MISMATCH before the purge; nothing moves or heats", fontsize=19,
           color=DIM)
    save(f, "module-ids.png")

    # 15. three simulated holds (open PR 510) -----------------------------------------------------------------
    runs = d["sim"]["pr510"]
    lab = {"hold": "lid opened at layer 3", "bind": "screw piston binds", "slip": "recoater slips 20 steps"}
    f = fig()
    ax = f.add_axes([0.06, 0.2, 0.9, 0.56])
    cols = {"start": DIM, "build": C1, "held": CRIT, "finish": GRID}
    for i, (k, r) in enumerate(runs.items()):
        st = [e for e in r["events"] if e["kind"] == "state"]
        t_ready = r["times_s"]["startup_s"]
        h = r["holds"][0]
        t_end = r["times_s"]["startup_s"] + r["times_s"]["build_s"]
        segs = [(0, t_ready, "start"), (t_ready, h["t_start"], "build"), (h["t_start"], h["t_end"], "held"),
                (h["t_end"], t_end, "build")]
        for a, b_, c in segs:
            ax.barh(i, (b_ - a) / 60, left=a / 60, height=0.5, color=cols[c])
        ax.text(h["t_start"] / 60, i + 0.42, f"{h['code']}: held {h['s'] / 60:.0f} min, then resumed",
                fontsize=18, color=FG, va="top")
        ax.text(-0.3, i, lab[k], ha="right", va="center", fontsize=19)
    ax.set_yticks([])
    ax.set_xlim(min(r["times_s"]["startup_s"] for r in runs.values()) / 60 - 2,
                max(r["times_s"]["startup_s"] + r["times_s"]["build_s"] for r in runs.values()) / 60 + 1.5)
    ax.set_ylim(2.9, -0.6)
    ax.set_xlabel("minutes from the start of the purge (8 synthetic layers)", fontsize=20, color=DIM)
    style(ax)
    ax.grid(False, axis="y")
    for j, (c, t_) in enumerate((("start", "purge, heat, home"), ("build", "layers"), ("held", "held"))):
        ax.add_patch(patches.Rectangle((0.0 + j * 0.36, 1.05), 0.03, 0.06, color=cols[c], transform=ax.transAxes,
                                       clip_on=False))
        ax.text(0.04 + j * 0.36, 1.08, t_, transform=ax.transAxes, fontsize=19, va="center")
    f.text(0.06, 0.92, "ftctl's simulation, FT-1 as bought, holds on (open PR 510)", fontsize=21)
    f.subplots_adjust(left=0.3)
    ax.set_position([0.3, 0.2, 0.66, 0.56])
    save(f, "holds.png")

    # 16. the single-layer pads (open PR 508) -----------------------------------------------------------------
    pads = d["marks"]["pads"]["rows"]
    f = fig()
    ax = f.add_axes([0.11, 0.24, 0.85, 0.58])
    lim = d["mk"]["pad_tang"]
    for i, p in enumerate(pads):
        c = GOOD if p["tang"] <= lim else CRIT
        ax.bar(i, p["tang"], color=c, width=0.62)
        ax.text(i, p["tang"] + 0.02, f"{p['tang']:.2f}", ha="center", fontsize=19, va="bottom")
    ax.axhline(lim, color=WARN, lw=2.5, ls="--")
    ax.set_xticks(range(len(pads)))
    ax.set_xticklabels([f"{p['pad']}\n{fmt(p['P_W'], 0)} W\n{fmt(p['v_m_s'], 2)} m/s\n{fmt(p['hatch_mm'], 2)} mm"
                        for p in pads], fontsize=17)
    ax.set_ylim(0, 0.95)
    ax.set_ylabel("Tang's lack-of-fusion number", fontsize=20, color=DIM)
    style(ax)
    ax.grid(False, axis="x")
    f.text(0.11, 0.9, f"six 5 × 5 mm pads, AlSi10Mg at 200 °C, A {d['marks']['pads']['A']} (model, open PR 508)",
           fontsize=21)
    f.text(0.11, 0.85, f"dashed: the lack-of-fusion limit, {fmt(lim, 1)}; red: over it", fontsize=19, color=DIM)
    save(f, "pads.png")


# ------------------------------------------------------------------------------------------------ beats
def build(d: dict) -> dict:
    cfg, sig = d["cfg"], d["sig"]
    g, th, las, br = cfg.gas, cfg.thermal, cfg.laser, cfg.backref
    mk, f510, sim = d["mk"], d["f510"], d["sim"]
    D = dates(d)
    beats: list[dict] = []
    A = f"{REL}/assets"
    IMG = "desktop-lpbf/fast-track/img"
    SC = "desktop-lpbf/fast-track/control/scan-controller"
    CFD = "desktop-lpbf/fast-track/analysis/out/cfd"
    V4 = "desktop-lpbf/fast-track/video/v4/out/chapters"

    def B(section, heading, say, visual, facts=(), gap="", min_s=None, prs=(), v21=None):
        b = {"id": f"6.{len(beats) + 1:04d}", "section": section, "heading": heading, "say": " ".join(say.split()),
             "visual": visual, "facts": [dict(zip(("k", "v", "tag"), f)) if len(f) == 3 else {"k": f[0], "v": f[1]}
                                         for f in facts], "gap": gap}
        if prs:
            b["prs"] = sorted(set(prs))
        if min_s:
            b["min_s"] = min_s
        if v21:                                     # v2.1 (issue 476): "changed" or "new", a blue badge
            b["v21"] = v21
        for fct in b["facts"]:
            if re.search(r"\d", str(fct["v"])) and "tag" not in fct:
                print(f"UNTAGGED {b['id']}: {fct}", file=sys.stderr)
        beats.append(b)

    def img(name, caption=None, full=False, repo=False):
        v = {"type": "image", "path": name if repo else f"{A}/{name}"}
        assert (ROOT / v["path"]).exists(), v["path"]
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

    # numbers used in the narration ------------------------------------------------------------------------
    floor_W = las.p_max_W * las.min_setpoint_pct / 100
    tau_hi = th.plate_JK / (0.67 + th.plate_loss_WK)
    tau_lo = th.plate_JK / (0.9 + th.plate_loss_WK)
    tau_a = (th.plate_JK / (3.0 + th.plate_loss_WK), th.plate_JK / (1.5 + th.plate_loss_WK))
    fl, dc, ds, cp = (sig[k] for k in ("focus_ladder", "dose_calibration", "dose_spread_test", "chain_proof_test"))
    lg = d["layer_g"]
    n1, n2 = len(d["rung1"]["parts"]), len(d["rung2"]["parts"])
    nom = d["build"]["psets"]["nominal"]
    cube = d["pw"]["recommended"]["cubes, 200 C, 30 um"]
    v4c5, v4c6 = d["v4len"][5], d["v4len"][6]
    cap, ret, xy, xyp, bm = d["cap"], d["ret"], d["xy"], d["xyp"], d["bm"]
    sp = d["spice"]
    wd_f, wd_h = sp["watchdogs"]["frame_lost_stream_to_gate_low"], sp["watchdogs"]["firmware_hang_to_gate_low"]
    eye = sp["rs422"]["eye_height_5m_worst"]
    ca = d["power"]["circuit_a"]
    leak = d["power"]["leakage"]
    cal = d["marks"]["calorimeter"]
    cal40 = next(r for r in cal["rows"] if r["P_W"] == 40.0)
    cal400 = next(r for r in cal["rows"] if r["P_W"] == 400.0)
    slide = {r["loss"]: r for r in d["marks"]["slide"]["rows"]}
    fld = d["marks"]["field"]
    mods = sim["pr562"]["modules"]
    runs562 = sim["pr562"]["runs"]
    hold_run, bind_run, slip_run = (sim["pr510"][k] for k in ("hold", "bind", "slip"))
    hd = f510["hold"]
    rh, scr, stk = f510["rehome"], f510["screw"], f510["stroke"]
    n_t = (int(rx(xy, r"\((\d+) tests\)")), int(rx(xy, r"\((\d+) tests, simulated\)")),
           int(rx(xy, r"`tests/test_xy2.py` \((\d+) tests\)")))
    pmax = int(rx(d["xyl"], r"power_max (\d+)"))
    pc_usd = num(xy, r"\$([\d.]+) OptiPlex\)")
    h_marks = rx(xy, r"\*\*First guide-beam marks\*\* \| \*\*(\d+-\d+)\*\*")
    tap = (rx(bm, r"at least (\d+) Hz on a floor under (\d+) µm/s", 1), rx(bm, r"at least (\d+) Hz on a floor under (\d+) µm/s", 2))
    tap_more = re.findall(r"(\d+) Hz under (\d+) µm/s", bm)
    flush_res = rx(bm, r"A stroke leaves ([\d.]+) % of the old gas")
    swap_min = rx(bm, r"Each takes about (\d+) min, plus the purge")
    cw_fill = rx(d["cw"], r"Run\s+(\d+ seconds and read the volume: [\d.]+ L is [\d.]+ L/min)")
    cw_pass = num(d["cw"], r"Pass: ([\d.]+) L/min or more")
    cw_ipg = num(d["cw"], r"IPG's\s+minimum is ([\d.]+)")
    cw_bar = rx(d["cw"], r"front-panel gauge reads ([\d.]+) bar")
    rank = {r["id"]: r for r in d["ranked"]}
    phb_tps = rx(d["phb"], r"stops toggling GP22 for ([\d.]+-[\d.]+) s")
    phb_quiet = rx(d["phb"], r"goes quiet for ([\d.]+) s during a move")
    phb_open = len(re.findall(r"\n(\d+)\. \*\*", d["phb"].split("### Open design checks", 1)[1].split("\n## ", 1)[0]))

    # ---------------------------------------------------------------------------------------------- overview
    sec = "Overview"
    B(sec, "", f"""Chapter 6: testing and commissioning, in the order it happens, from the scan controller's bench
      gate on {md(D['gate'][0])} to the first coupons and the first tensile bars. For each check: what is done, with
      which instrument, its pass mark, and what to do on a fail.""",
      {"type": "title", "text": "6 · Testing and commissioning",
       "sub": "The bench gate to the first bars: each check, its instrument, its pass mark, its fail action"},
      min_s=6)
    B(sec, "The ladder the checks climb", """The checks climb a ladder: the scan controller board on the bench, then
      S1, the optics bench with the guide laser only, and S2, the box closed around the beam. FT-0 adds gas and heat,
      FT-1 the screw piston, and last come the two bar modules.""",
      img("ladder.png"),
      [("States", "bench → S1 → S2 → FT-0 → FT-1", "source"),
       ("Rungs", "1 bare plate · 2–3 one layer · pads · 4 coupons", "source"),
       ("Modules", "shallow Ø40, tall Ø40, T3", "source"), ("Gates", "people, or ftctl, sign off between states")],
      prs=[556, 562])
    B(sec, "What changed since the first version", """Much has changed since the first version. A scan controller board
      replaces the scan card's Windows PC, and a BYU-built screw piston carries three build modules. Open pull requests
      now set most pass marks, add holds and draft the procedures; each beat that rests on one says so.""",
      lst("Since v1, for commissioning", [("Scan path", "Pico 2 board; no RTC4 bought (fallback)", "source"),
                                          ("Piston", "BYU screw drive, three modules", "source"),
                                          ("Laser circuit", f"{fmt(ca['circuit']['v'], 0)} V, "
                                                            f"{fmt(ca['circuit']['breaker_a'], 0)} A two-pole", "source"),
                                          ("Cooling", "loop R: laser chiller; dump on tap water", "source"),
                                          ("Gas", "cross-flow nozzle; once-through argon", "source"),
                                          ("Pass marks", "17 checks set by open PR 508", "source"),
                                          ("ftctl", "holds, stroke and drift checks (PR 510)", "source"),
                                          ("Procedures", "drafts: SOP, alignment, training (PR 505)", "source")]),
      [("Open PRs read", "508, 556, 562, 510, 500, 563, 505, 561", "source"),
       ("v2.1", "the Dec 18 buys and the Dec 19 review", "source")], prs=[508, 556, 562, 510, 500, 505], v21="changed")
    B(sec, "Nothing here is measured yet", """Nothing in this chapter has been measured yet, and nothing has been
      reviewed by the LSO or EHS. Each pass mark comes from a file, from a model such as ftctl's simulation, or from
      judgment, and its tag says which. Red means nobody has set it.""",
      lst("How each number is tagged", [("read from a file, datasheet or manual", "source", "source"),
                                        ("computed by a script: ftctl, CFD, SPICE, marks.py", "model", "model"),
                                        ("judgment, an allowance or a mock value", "estimate", "estimate"),
                                        ("not set, not written, or not designed yet", "gap", "gap")]),
      [("Runs on real hardware", "0", "source"), ("LSO, EHS reviews", "none yet", "source"),
       ("Pass marks", "open PR 508, in commission.Marks", "source")], prs=[508])
    B(sec, "Commissioning inside the return windows", f"""Here is the calendar, all estimates, in the review's middle
      case. Several used parts can go back within 30 days, so their tests come first. The scan head is powered the day
      it lands, and driven from the board on the bench by {md(D['lashup'][0])}, after the board's gate on
      {md(D['gate'][0])}. S1's checks come {md(D['s1'][0])}, full power into the dump {md(D['s2'][0])}, inside the
      laser's window, first tracks {md(D['tracks'][0])}, and the first coupons {md(D['coupons'][0])}.""",
      img("calendar.png", full=True), min_s=12, prs=[556, 563], v21="changed")
    B(sec, "One rule: power only in the closed box", """One rule covers every step. Anything that fires the laser above
      the guide laser runs in the closed, interlocked box. With the box open, only the red guide laser may shine, and
      ftctl has no mode that emits with a guard open.""", img(f"{IMG}/cad-s2.png", "S2: the box closed round the beam", repo=True),
      [("Box open", "guide laser only", "source"), ("Service or bypass mode", "none in ftctl", "source"),
       ("ftctl setpoint floor", f"{fmt(las.min_setpoint_pct, 0)} % = {fmt(floor_W, 0)} W", "source"),
       ("Procedures", "drafts until the LSO signs", "source")], prs=[505])
    # ---------------------------------------------------------------------------------------------- people
    sec = "People gates"
    B(sec, "The laser safety officer", """The first gates are people. The LSO registers the laser before any
      emission, answers the procedures' open questions, and authorizes the named commissioning team, in writing,
      for each alignment step. The LSO also decides which measurement will accept the closed machine as Class 1.""",
      img(f"{IMG}/cad-safety-door.png", "the NOTICE sign at the strip doors", repo=True),
      [("Releases", "S2's first emission", "source"), ("Questions", "LSO-L4, L5, L7 before S2", "source"),
       ("Training", "alignment steps A1–A16, in writing", "source"), ("Registered", "not yet", "gap")],
      "Not done yet: the laser's registration and the LSO's answers", prs=[505])
    B(sec, "EHS: argon, then powder", """EHS has approved the lab's aluminum work, so the request asks them to confirm it
      covers this machine: the dust hazard analysis, the argon and the room O2 monitor. No argon flows until EHS clears
      the alarm and the cylinder.""",
      img(f"{IMG}/video-room-safety.png", "the room with the safety kit", repo=True),
      [("First argon", f"{mspan(D['argon'])}, when G1b lands", "model"),
       ("Hazard analysis", "drafted, PR 505's 08b", "source"),
       ("Room O₂ monitor", buy(d, "S4"), "source"),
       ("Code", "NFPA 660 (2025), ch. 7 and 22", "source")],
      "Open with EHS: confirming the lab's aluminum approval covers FT-1", prs=[505, 563], v21="changed")
    B(sec, "The laser's 208 volt circuit", f"""The laser gets its own circuit. Facilities walked the room on December
      17: a new {fmt(ca['circuit']['v'], 0)} volt circuit on a {fmt(ca['circuit']['breaker_a'], 0)} amp two-pole
      breaker, with a lockable disconnect. Measure the receptacle unloaded and at full power: {fmt(ca['circuit']['v'],
      0)} volts is only {fmt(ca['voltage']['label_min_margin_pct'], 0)} percent over the laser's minimum.""",
      img(f"{IMG}/lo-laser.png", "the used 400 W laser: 200–240 V, 10 A on its label", repo=True),
      [("Circuit", f"{fmt(ca['circuit']['v'], 0)} V, {fmt(ca['circuit']['breaker_a'], 0)} A two-pole", "source"),
       ("Over the laser's minimum", f"{fmt(ca['voltage']['label_min_margin_pct'], 0)} %", "model"),
       ("Laser draws", f"{fmt(ca['current_a']['typical'])} A typical", "estimate"),
       ("Under 200 V", "ask IPG; a buck-boost", "source"), ("Base README says", "15 A; PR 500 is newer", "source"),
       ("PR 563 says", "220 V: PR 500's 208 V wins", "source")], prs=[500, 563])
    B(sec, "Written procedures, in draft", """Before the first emission, the procedures exist and the people are
      trained. An open pull request drafts them: receiving, the operating SOP, service, training records, alignment,
      signs, lockout, nine powder-handling steps, the filter change and the incident plan. All are drafts until the
      LSO and EHS sign them.""",
      img(f"{IMG}/cad-safety-inside.png", "inside the strip doors: eyewear, first aid, lockout", repo=True),
      [("Drafted", "SOP, service, training, alignment", "source"), ("Powder", "07a–07i, nine steps", "source"),
       ("Forms", "training, alignment, receiving logs", "source"), ("Signed", "none yet", "gap")],
      "Drafts only: no firing above the guide laser on their strength", prs=[505])
    B(sec, "The people gates, and when each closes", """Here is every people gate. Purchasing first: the December 18
      buys are done, and the January 4 list places the rest. Then the LSO and the laser's circuit, before full power.
      EHS's argon rules before the first purge, and the powder sign-off before rung 2.""",
      table("Gates", ["Gate", "Releases", "Close by"],
            [["Purchasing: Dec 18 buys done; the Jan 4 list", "the rest of the parts", "Jan 4–5"],
             ["Facilities: the 208 V circuit", "the laser's power-on", "before the laser"],
             ["LSO: registration, answers, training", "S2's full power", md(D["s2"][0])],
             ["EHS: O₂ alarm, argon, the cylinder", "the first argon", md(D["argon"][0])],
             ["EHS: hazard analysis, powder SOPs", "the first powder (rung 2)", md(D["tracks"][0])],
             ["the industrial hygienist: a 4th cylinder", "three T3 bars a build", "later"]],
            ["source", "source", "model", "model", "model", "source"], full=True), min_s=8,
      prs=[500, 505, 562, 563], v21="changed")

    # ---------------------------------------------------------------------------------------------- bench gate
    sec = "The scan controller and the bench gate"
    B(sec, "The scan path: Pi, board, head", """The scan path has changed. ftctl runs on the Raspberry Pi, and a board
      built around a Pico 2 speaks the head's XY2-100 protocol and gates the laser. No RTC4 card was bought, so only
      the board can drive the head. It must pass a bench gate first; if it misses, a used RTC4 and a PC come
      then.""",
      img(f"{SC}/kicad/renders/hero-iso.png", "the scan controller board, as routed (KiCad)", repo=True),
      [("Board", "Pico 2 on the scan controller PCB", "source"), ("Link", "XY2-100: 20-bit frames, 100 kHz", "source"),
       ("RTC4", "not bought (review §8)", "source"), ("RTC4 and PC", "only if the gate fails", "source")],
      prs=[556], v21="changed")
    B(sec, "The board in its box", """The board lives in a cast aluminum box that BYU cuts and bends, on the bench
      next to the head. Before any test, check the box: the board on its standoffs, the cable glands tight, and the
      head's cable within its five meters.""",
      img(f"{SC}/enclosure/img/enclosure-inside.png", "the Hammond 1590D, lid off", repo=True),
      [("Box", "Hammond 1590D, BYU-made cutouts", "source"), ("Head cable", "up to 5 m", "source"),
       ("Board's hottest, 25 °C air", "56.7 °C", "model"), ("Field margin", "at least 32 dB", "model")])
    B(sec, "What the simulations already checked", f"""The board has been checked in simulation only. When the
      frames stop, the gate drops in {wd_f['min']:.0f} to {wd_f['max']:.0f} microseconds. When the firmware hangs
      but frames still run, the heartbeat one-shot drops it in {wd_h['min']:.1f} to {wd_h['max']:.1f} milliseconds.
      The bench tests have to show both on the real board.""",
      img(f"{SC}/sim/spice/img/video/gate_frames_stop.png", "SPICE: the frames stop, the gate drops", repo=True),
      [("Frames stop → gate low", f"{wd_f['min']:.0f}–{wd_f['max']:.0f} µs", "model"),
       ("Firmware hangs → gate low", f"{wd_h['min']:.1f}–{wd_h['max']:.1f} ms", "model"),
       ("Requirement FW-2", "within 30 µs", "source"), ("Simulated, typical", "32 µs: over FW-2", "model")],
      "The requirement and the board disagree: 30 µs asked, 27–38 µs simulated")
    B(sec, "The head's link over the cable", f"""The link to the head is differential, and SPICE says it works over
      five meters of cable with the weakest driver: the eye stays {fmt(eye['value'])} volts open, {fmt(eye['margin_x'])}
      times the receiver's threshold. On the bench, a logic analyzer checks the same frames.""",
      img(f"{SC}/sim/spice/img/video/rs422_eyes.png", "SPICE: RS-422 eyes at 2, 3.5 and 5 m", repo=True),
      [("Eye height, 5 m, worst", f"{fmt(eye['value'])} V", "model"), ("Over threshold", f"{fmt(eye['margin_x'])} ×", "model"),
       ("Instrument", "24 MHz 8-channel logic analyzer", "source"), ("Decoder", "sigrok, PulseView", "source")])
    B(sec, "Bring-up on the bench, step by step", """Bring-up runs with the guide beam only. Flash the firmware and read
      the frames on the logic analyzer. Command small moves: the spot should move a few millimeters, not jump to the
      edge. Then find the head's status bits, and calibrate the power output with a meter.""",
      img(f"{SC}/kicad/renders/schematic/03_mcu_06_logic-test-points.png", "the logic test points (schematic)",
          repo=True),
      [("Test points", f"{d['n_tp']} on the routed board", "source"), ("First marks", f"{h_marks} h", "estimate"),
       ("Status bits", "PowerOK, TempOK, PosAck", "source"), ("Move check", "±1000 counts ≈ ±2.7 mm", "source"),
       ("Light", "guide beam only", "source")], prs=[556], v21="changed")
    B(sec, "The firmware's tests, so far in software", f"""The firmware already has {sum(n_t)} tests, none on hardware:
      {n_t[0]} hold its C core to the Python reference frame by frame, {n_t[2]} test the driver, and {n_t[1]} run the
      frame generator in an emulator. It also refuses any list above a power ceiling or below a speed floor.""",
      lst("Open PR 556: the firmware", [("C core vs Python reference", f"{n_t[0]} tests", "source"),
                                        ("PIO in an emulator", f"{n_t[1]} tests", "source"),
                                        ("Driver and fake controller", f"{n_t[2]} tests", "source"),
                                        ("Power ceiling", f"{pmax} of 65535 = {pmax / 65535 * 100:.0f} %", "source"),
                                        ("Speed floor", "about 100 mm/s", "source"),
                                        ("Host watchdog", "250 ms", "source"),
                                        ("Limits written", "only with the SERVICE jumper", "source")]),
      [("On hardware", "0 tests", "source")], prs=[556])
    B(sec, "Three watchdog tests", """Then the tests that matter most for safety. With the chain open and a scope on
      the gate, pull the USB cable, pull the power, and stall the firmware. Each time the gate must drop, and stay
      down until a person resets the permit.""",
      img(f"{SC}/sim/spice/img/video/gate_watchdog_summary.png", "both watchdogs at every corner (SPICE)", repo=True),
      [("Tests", "pull USB, pull power, stall", "source"), ("Instrument", "scope on the gate, chain open", "source"),
       ("Pass if", "the gate drops each time", "source"), ("Hang → gate low", f"{wd_h['min']:.1f}–{wd_h['max']:.1f} ms",
                                                            "model"),
       ("Numeric limit at the gate", "none set", "gap")],
      "Not set: a numeric pass mark for the watchdog tests at the bench gate", prs=[556])
    B(sec, "The used head, tested in its window", f"""No RTC4 card was bought, so the board is the only thing that
      can drive the used head, and its eBay window closes {mspan(D['win_L3'])}. Test it in two steps. The day it lands,
      {mspan(D['head_lands'])}, check its power pins by continuity and, if the lab has a bench supply, power it at
      plus and minus 15 volts with a half amp limit and see the servos hold. The day the board passes its gate, drive
      the head from it on a bench lash-up, finished by Friday {md(D['lashup'][0])}.""",
      img(f"{IMG}/lo-head.png", "the 2003 hurrySCAN 25 head, used, bought Dec 18", repo=True),
      [("Lands", f"{mspan(D['head_lands'])}: continuity, ±15 V at 0.5 A", "source"),
       ("Lash-up", "DIN rail, 2 × HDR-150-15, Q2, a 5-15P cord", "source"),
       ("Driven by", f"Fri {md(D['lashup'][0])}", "source"),
       ("Window closes", mspan(D["win_L3"]), "model"),
       ("RTC4, PC", "none bought: only the board drives it", "source")],
      "Not recorded: whether the lab has a ±15 V bench supply that limits at 0.5 A (review §8)", v21="changed")
    B(sec, f"The {md(D['gate'][0])} bench gate", f"""The review names no number for the gate, so it is PR 556's own,
      less the RTC4 copy. With no card to copy, the board passes if its frames decode cleanly with sigrok's XY2-100
      decoder on a logic analyzer, a command of plus or minus 1,000 moves the spot about 2.7 millimeters, it reads the
      head's status bits, it traces the calibration grid with the guide beam, and it drops the gate on all three
      watchdog tests. If it misses, buy a used RTC4, about a week away, and use CAEDM's PC or a refurbished one.""",
      table(f"The gate, {md(D['gate'][0])}: PR 556's checks, less the RTC4 copy", ["Test", "Pass", "Read with"],
            [["frames, parity, SYNC", "decode cleanly", "sigrok's XY2-100 decoder"],
             ["GOTO (+1000, 0), then (−1000, 0)", "spot moves about ±2.7 mm", "the guide beam"],
             ["the head's STATUS bits", "PowerOK, TempOK, PosAck read", "head_status"],
             ["the calibration grid", "traced on the target", "the guide beam"],
             ["pull USB", "the gate drops", "a scope on the gate"],
             ["pull power", "the gate drops", "a scope on the gate"],
             ["stall the firmware", "the gate drops", "a scope on the gate"],
             ["on a miss: a used RTC4", "about $340-400, about a week", "review §8"],
             ["and a PC", f"CAEDM's, or ${pc_usd:,.2f}", "budget-35k"]],
            ["source"] * 9),
      [("The mark", "PR 556's checks, less the RTC4 copy", "source"),
       ("The review's own", "\"passes its bench gate\": no number", "source"),
       ("On a miss", "used RTC4, about $340-400, a week", "source"),
       ("PC", f"CAEDM's, or ${pc_usd:,.2f} OptiPlex", "source"),
       ("Then", f"the head from the board by Fri {md(D['lashup'][0])}", "source")],
      "No RTC4 capture to compare: the encoding comes from the ±1000 move, the parity from the decoder",
      min_s=12, prs=[556], v21="changed")
    B(sec, "The piston and hopper board's bench checks", f"""The second board drives the screw piston and the hopper's
      vibrator. On the bench, its stroke current is read with a Hall sensor, and its watchdog is tested: if the Pi goes
      quiet for {phb_quiet} seconds during a move, the firmware stops the piston.""",
      img("desktop-lpbf/fast-track/control/custom-pcbs/img/phb-block.png", "the piston and hopper board (block "
          "diagram)", repo=True),
      [("Pi silent during a move", f"{phb_quiet} s: piston stops", "source"),
       ("Supervisor reset", f"{phb_tps} s", "source"), ("Stroke current", "a Hall sensor on the bench", "source"),
       ("Design checks open", f"{phb_open}", "source")])

    # ---------------------------------------------------------------------------------------------- S1
    sec = "S1 · arrival, no emission"
    B(sec, "The laser arrives: the no-emission check", f"""The laser's incoming test is chapter 1's. It lands
      {mspan(D['laser_lands'])}, or on January {D['laser_lands_late'][0].day}, as a 100 pound parcel, and its window
      closes {mspan(D['win_L1'])}, {D['win_L1_late']} if it lands in January. Commissioning carries straight on: read
      its status, alarms, hours and fault log over the serial port, and confirm the red guide laser shows through the
      collimator. No emission until the LSO registers it.""", img(f"{IMG}/lo-laser.png", "the used 400 W laser",
                                                                    repo=True),
      [("Instrument", f"Pi on RS-232, {las.baud:,} baud", "source"), ("Reads", "firmware, serial, hours, STA"),
       ("Lands", f"{mspan(D['laser_lands'])}, or {md(D['laser_lands_late'][0])}", "source"),
       ("Window closes", f"{mspan(D['win_L1'])} ({D['win_L1_late']} if Jan 4)", "model"),
       ("Fail", "return it inside the window")], prs=[505], v21="changed")
    B(sec, "The laser's interface, measured", """This 2015 unit was built for EOS, with its own connector strip, so its
      pins are measured, not assumed. Unpowered first: which interlock pins pair up, and that the two loops share no
      conductor. Then powered, key off: the voltages on the interlock and the status outputs.""",
      lst("What IPG's guide says to look for", [("Interlock", "2 loops, < 500 ms", "source"),
                                                ("Gate", "5–24 V, ≤ 50 kHz", "source"),
                                                ("Analog power", "1–10 V = 10–100 %", "source"),
                                                ("Serial", "RS-232, 57,600 8N1", "source"),
                                                ("Status outputs", "24 V, 100 mA", "source"),
                                                ("Back reflection", "STA bit 3", "source"),
                                                ("Mains", "200–240 V, 10 A", "source")]),
      [("Instrument", "multimeter, then a scope"), ("Order", "unpowered → key off → serial")],
      "Unknown until measured: this unit's pins, and whether it has an analog power input")
    B(sec, "Inrush and earth leakage, measured", f"""Before the laser is powered, close the cabinet's breakers one at a time
      with a peak-hold clamp meter on the line, and read the earth leakage with a leakage clamp. The model expects
      {fmt(leak['total_ma'])} milliamps, under the {fmt(leak['touch_limit'][0])} milliamp limit. The laser's own
      figures are measured at its first power-up.""",
      img(f"{IMG}/lo-train.png", "the laser, the fiber and the head", repo=True),
      [("Cabinet leakage", f"{fmt(leak['total_ma'])} mA", "model"),
       ("Touch-current limit", f"{fmt(leak['touch_limit'][0])} mA", "source"),
       ("Instrument", "peak-hold clamp, leakage clamp"), ("Laser inrush, leakage", "not published", "gap"),
       ("Over 3.5 mA", "ask the electrician", "source")],
      "Not published: the laser's inrush and leakage; measured at its first power-up", prs=[500])
    B(sec, "The 2003 scan head on the bench", f"""The scan head came with no manual, and it lands
      {mspan(D['head_lands'])}. Check its power pins by continuity against the maker's sheet, then power it from a
      bench supply limited to half an amp. Before any beam, the controller must read the head's power and temperature
      bits as good.""", img(f"{IMG}/lo-head.png", "the hurrySCAN 25 head", repo=True),
      [("Pins", "−15 V: 1, 2, 6 · 0 V: 3, 7, 8 · +15 V: 4, 5, 9", "source"),
       ("Supply", "±15 V, limit 0.5 A first", "source"), ("Pass if", "PowerOK and TempOK"),
       ("Input lens", "set to infinity"), ("Instrument", "multimeter, bench supply")], prs=[556], v21="changed")
    B(sec, "S1: the guide laser over the field", f"""S1 uses the red guide laser only. The controller steers the spot over
      a printed grid at the powder plane. It passes when a 40 millimeter square is within
      {fmt(mk['s1_scale_tol'] * 100, 0)} percent in scale, each point within {fmt(mk['s1_residual_mm'])} millimeters of
      its best fit, and the lens axis within {fmt(mk['s1_axis_tol_mm'], 0)} millimeters of where it is drawn.""",
      img(f"{IMG}/cad-s1.png", "S1: target at the powder plane", repo=True),
      [("Light", "guide laser only"), ("Scale", f"±{fmt(mk['s1_scale_tol'] * 100, 0)} %", "estimate"),
       ("Each point", f"±{fmt(mk['s1_residual_mm'])} mm of its fit", "estimate"),
       ("Lens axis", f"±{fmt(mk['s1_axis_tol_mm'], 0)} mm of (0, −30)", "estimate"),
       ("Over {0} mm".format(fmt(mk["s1_axis_fix_mm"], 0)), "fix the head's mount first", "estimate"),
       ("Instrument", "printed 1 mm grid, loupe or phone", "source")], prs=[508])
    B(sec, "A faint guide spot is expected", """Expect the guide spot to be faint: the scanner's gold-looking mirror
      reflects red poorly, and the dichroic sends most visible light out the back. Find it with a camera or a sensitive
      card, never the main laser. If the guide won't light with the loops open, ask IPG and the LSO.""",
      lst("Finding the guide spot", [("The X mirror looks gold", "reflects red poorly"),
                                     ("The 1000 nm short-pass dichroic", "visible light out the back", "source"),
                                     ("Find it with", "a camera, or a sensitive card"),
                                     ("Never", "switch to the main laser"),
                                     ("No guide light, loops open", "ask IPG and the LSO")]),
      [("Source", "safety-equipment.md §2, step 3", "source")],
      "Open with the LSO: how to run S1 if the guide laser needs the loops made")
    B(sec, "S1 hold point: the frame, and a tap test", f"""S1 ends at a hold point with nothing energized: the frame
      square, every joint tight. Then tap-test the frame with the head on. The 60 hertz rule is gone: the first
      head-to-bed mode must reach {tap[0]} hertz on a quiet floor, and more on a livelier one.""",
      hold("S1-335", "v4's hold point S1-335"),
      [("Diagonals", "within 1 mm", "estimate"), ("First mode, as drawn", "33.7 Hz", "model"),
       ("Pass, quiet floor", f"≥ {tap[0]} Hz under {tap[1]} µm/s", "model"),
       (f"Pass, {tap_more[0][1]} µm/s floor", f"≥ {tap_more[0][0]} Hz", "model"), ("Also", "no mode within 15 % of a fan or pump", "estimate")],
      prs=[562])

    # ---------------------------------------------------------------------------------------------- S2 interlocks
    sec = "S2 · earth and interlocks"
    B(sec, "Protective earth before any mains", f"""S2 starts with protective earth, before any mains is landed. A
      four-wire ohmmeter measures from the earth bar to the frame, the box, its door and every metal assembly: each
      bond {fmt(mk['bond_ohm'])} ohms or less. Anodized joints and hinges don't count.""", hold("S2-102", "v4's hold point S2-102"),
      [("Instrument", "4-wire ohmmeter, at least 0.2 A", "source"), ("Points", "frame, box, door, cabinet"),
       ("Pass if", f"≤ {fmt(mk['bond_ohm'])} Ω each", "source"), ("Bonding kit", buy(d, "S17"), "source"),
       ("Electrician's review", "before first power", "source")], prs=[508, 500], v21="changed")
    B(sec, "The chain being proven", """Here is what gets proven next. The E-stop, the lid, the beam tube, the key and
      two thermostats sit in series on two channels into a safety relay, whose outputs are the laser's two interlock
      loops and the controller's gate. On one open branch, each contact also has its own input.""", img("chain.png"),
      [("Relay", "two channels, manual reset"), ("Outputs drop", "≤ 15 ms", "source"), ("Laser off", "< 500 ms", "source"),
       ("Lid, tube, E-stop", "performance level C", "model"), ("Key", "performance level B", "model")],
      prs=[510, 500])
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
    B(sec, "Dead test: each device opens the chain", f"""Now the real chain, with the laser unable to emit. Open each device
      alone and watch the relay drop, and only that device's input. Warm each 75 degree thermostat in place with hot
      air: the chain must open before the probe reads {fmt(mk['stat_in_place_C'], 0)}, and stay open until the
      reset.""", img("chain.png"),
      [("Devices", "E-stop, key, lid, beam tube, thermostats", "source"),
       ("Thermostats, bench", f"open at {fmt(mk['stat_open_C'][0], 0)}–{fmt(mk['stat_open_C'][1], 0)} °C", "source"),
       ("In place", f"chain opens before {fmt(mk['stat_in_place_C'], 0)} °C", "estimate"),
       ("Stop heating at", f"{fmt(mk['stat_abort_C'], 0)} °C: replace it", "estimate"),
       ("Pass if", "each opens it; no restart without RESET")], prs=[508, 510])
    B(sec, "Timing the drop", """Then time it. With a scope on the laser's power-supply-active output, start the
      laser's supply but keep emission off, and open the lid, then the beam tube. The supply must drop within 500
      milliseconds. The lab's own digitizer waits, so a department scope is borrowed for this.""",
      img("drop-timing.png"),
      [("Instrument", "a borrowed scope on PS Active", "source"), ("State", "LASER START, emission off"),
       ("Pass if", "drops in < 500 ms", "source"), ("If PS Active doesn't drop", "time the relay's outputs"),
       ("Lab digitizer", f"later, {usd(cap['MON8']['cost_order_rows'])}", "source")])
    B(sec, "Safe states for gas and heat", f"""The same day, prove the safe states that don't involve the laser. A bump
      test of the room O2 monitor must close both argon valves through its relay, within
      {fmt(f510['signatures']['room_o2_bump_test']['timeout'], 0)} seconds, with no software. The E-stop must drop the
      heater contactor, and if the Pi's link drops, the heaters go off.""",
      lst("Hardware that acts without ftctl", [("Room O₂ alarm", f"{fmt(g.room_alarm_pct)} %: both argon valves shut",
                                                "source"),
                                               ("Bump test passes within", f"{fmt(f510['signatures']['room_o2_bump_test']['timeout'], 0)} s",
                                                "estimate"),
                                               ("E-stop", "drops the heater contactor"),
                                               ("Limit controller", f"{fmt(th.limit_C, 0)} °C: heaters off", "estimate"),
                                               ("Bump-test kit", f"later, {usd(cap['S23']['cost_order_rows'])}", "source")]),
      [("Monitor", buy(d, "S4"), "source"),
       ("In hand", "{} (middle), {} (high)".format(*re.search(r"in hand (Jan \d+) middle, (Jan \d+) high",
                                                              d["jan4_note"]["S4"]).groups()), "model"),
       ("Its return", "90 days, unopened", "source")],
      "Open: the bump-test kit is a later line; who bump-tests the monitor until then", prs=[510, 563], v21="changed")
    B(sec, "The scan signals, key off", """With the key still off, connect the controller's gate and analog lines to the
      laser and run a test list. On the scope, check the levels and the delays. At a reset of the Pico, the analog
      output must clamp to near zero.""",
      lst("On the scope", [("Gate", "5–24 V", "source"),
                           ("Analog power", "0–10 V, 16-bit DAC", "source"),
                           ("DAC update", "3.33 µs into each frame", "model"),
                           ("At an MCU reset", f"≤ {sp['analog_output']['mcu_reset_clamped_level_worst']['value']:.0f} mV",
                            "model"),
                           ("Full scale", "about 9.970 V at code 65535", "model")]),
      [("Instrument", "a borrowed scope"), ("Pass if", "levels and delays match the list")], prs=[556])
    B(sec, "Every day: the chain proof test", """From now on this runs before every day's work. With the laser off, ftctl
      prompts the operator to open the E-stop, the key, the lid and the beam tube one at a time, checks that the chain
      opens each time, and waits for the reset.""", img("chain.png"),
      [("Function", "commission.chain_proof_test"),
       ("Devices", ", ".join(x.replace("_", " ") for x in cp["devices"])),
       ("Prompt timeout", f"{fmt(cp['timeout'], 0)} s", "source"), ("When", "daily, laser off"),
       ("Monthly", "each contact's own input too (PR 510)", "source")], prs=[510])
    B(sec, "The LSO signs off; eyewear on", """The LSO signs off the chain before any process emission. Until the Class 1
      check passes, everyone in the room wears the laser eyewear while S2 runs. It is a backup: it holds the collimated
      beam only up to 98 watts, so the beam never leaves the box.""",
      img(f"{IMG}/cad-safety-inside.png", "eyewear, inside the strip doors", repo=True),
      [("Eyewear", "OD 7+ at 1070 nm", "source"), ("OD needed at 400 W", "5.3", "source"),
       ("Damage rating", "98 W, collimated", "source"), ("LSO sign-off", "not yet", "gap")],
      "Not agreed yet: the LSO's acceptance of the closed box for first light")

    # ---------------------------------------------------------------------------------------------- S2 power
    sec = "S2 · first emission and power"
    s2 = d["config"].FIELDS[("S2", None)]
    B(sec, "S2: into the Kentek dump", f"""S2 is the box closed around the beam, with Kentek's water-cooled dump
      under the window. A beam parked on it at the focus would break its 150 watts per square centimeter, so the
      beam has to be spread: on a minus 12 millimeter lens about 120 millimeters above the focal plane, with the
      target 137 millimeters or more below the lens for a 26 millimeter spot, or by circling it. ftctl's S2 field,
      {fmt(s2.d_mm, 0)} millimeters across, still comes from the old EKSMA's mouth. At every power-up, ftctl reads
      the laser's STA word, and won't arm if the back-reflection bit is set.""",
      img("desktop-lpbf/fast-track/video/every-step/ch3/assets/dump-stack.png", "if S2 parks the beam: the Kentek under its lens (chapter 3's card)", repo=True),
      [("Dump", "Kentek ABD-2CNP, bought Dec 18 (L9)", "source"),
       ("Its limit", "under 150 W/cm² on a 2 in. target", "source"),
       ("Lens, if parked", "h ≈ 120; target ≥ 137 mm below", "model"),
       ("Spot at 400 W", "26.6 mm at 140 mm: 144 W/cm²", "model"),
       ("S2 field", f"Ø{fmt(s2.d_mm)} mm: the EKSMA's Ø66.3 mouth", "source"),
       ("Won't arm if", "STA bit 3 is set", "source")],
      "To redo for the Kentek: ftctl's S2 field, still set by the EKSMA's Ø66.3 mouth", v21="changed")
    B(sec, "S2's power steps: parked or circling", f"""How S2 spreads the beam isn't settled. The review parks it on
      the lens, with the window and cover slide out for the power steps, the lens centered within half a millimeter
      on the guide beam, the collimator confirmed as 5 millimeters, and a parked-beam mode in ftctl. Pull requests 505
      and 508 circle it instead, with no lens and the window and slide in, but nobody has checked Kentek's limit of 150 watts per
      square centimeter for that circle, and PR 508 runs it in one gate of about a second, against the 50
      milliseconds that rule zero-six-D allows. It is
      settled by Wednesday {md(D['s2_decide'][0])}; this chapter doesn't pick.""",
      img("s2-setup.png"),
      [("Parked", "lens, window and slide out; reads 0.5-4 % low", "model"),
       ("Circling", "no lens, window in; reads 9-12 % low", "model"),
       ("Circling's 150 W/cm²", "not checked", "gap"),
       ("Gate length", "PR 508 about 1 s; 06d: 50 ms", "source"),
       ("Settled by", f"Wed {md(D['s2_decide'][0])} (review §6)", "source")],
      f"Not settled until Wed {md(D['s2_decide'][0])}: parked beam on the lens, or PR 505's and PR 508's circling "
      "beam", prs=[505, 508], v21="new")
    B(sec, "First emission, at the 40 watt floor", f"""The first emission is low power, straight into the dump, box closed:
      ftctl's floor, {fmt(floor_W, 0)} watts. Before 50 watts, a 5 to 10 watt burn of under a second on thermal paper
      shows where the beam lands. Then 10, 25 and 50 percent, watching the STA word and the dump's water. Full power
      comes, in the middle case, about {md(D['s2'][0])}, inside the laser's window, and only after the LSO signs.""",
      img(f"{IMG}/cad-s2.png", "S2", repo=True),
      [("Power", f"{fmt(floor_W, 0)} W, the {fmt(las.min_setpoint_pct, 0)} % floor", "source"),
       ("Burn check", "5-10 W, under 1 s, thermal paper", "source"),
       ("Then", "10, 25, 50 %", "source"), ("Pass if", "emission, no fault bits"),
       ("S2 full power", f"{md(D['s2'][0])} (middle case)", "model"),
       ("Window closes", mspan(D["win_L1"]), "model")],
      "Not sent yet: the back-reflection questions to IPG, with the serial (review §6, item 13)", prs=[505],
      v21="changed")
    B(sec, "The calorimetric power check", f"""Now measure what the laser delivers. Tap water runs through the dump,
      at 2.84 liters a minute or more above 200 watts, timed into a bucket, and two type T probes in series opposition
      read its rise: about 2.0 kelvin at 400 watts, the review's figure. Pull request 508's marks assume 2 liters a
      minute, where it is {cal400['dT_K']:.2f}. Either way the zero must hold to {fmt(mk['zero_band_K'], 2)} kelvin,
      and the reading runs 9 to 12 percent low with the cover slide in.""", img("calorimetry.png"),
      [("Zero drift", f"≤ ±{fmt(mk['zero_band_K'], 2)} K in 5 min", "model"),
       ("Probe offset, raw", f"≤ ±{fmt(mk['probe_offset_K'])} K", "estimate"),
       ("100 % setpoint", f"≥ {fmt(mk['full_power_min_W'], 0)} W", "estimate"),
       ("Repeats", f"±{fmt(mk['repeat_rel'] * 100, 0)} % or ±{fmt(mk['repeat_abs_W'], 0)} W", "estimate"),
       ("Flow", "≥ 2.84 L/min above 200 W, timed catch", "source"),
       ("Reads low", "9-12 % slide in; 0.5-4 % out", "model")],
      "PR 508's calorimetry assumes 2 L/min; the Kentek wants 2.84 L/min or more above 200 W", prs=[508],
      v21="changed")
    B(sec, "The power ladder sets ftctl's table", f"""Step the setpoint up in 10 percent steps, then back down through 75,
      50 and 25, holding each at least {fmt(mk['hold_min_s'], 0)} seconds. The result replaces ftctl's straight-line
      table. For the monthly check, the two open branches disagree: 300 watts within 5 percent, or three powers within
      10.""",
      lst("The ladder (open PR 508)", [("Up", "10 → 100 % in 10 % steps", "estimate"),
                                       ("Down", "75, 50, 25 %", "estimate"),
                                       ("Hold", f"≥ max({fmt(mk['hold_min_s'], 0)} s, 5τ + 60 s)", "model"),
                                       ("Average", f"the last {fmt(mk['average_s'], 0)} s", "estimate"),
                                       ("Table", "must rise monotonically", "estimate"),
                                       ("Monthly, PR 508", "300 W within ±5 %", "model"),
                                       ("Monthly, PR 510", "100, 200, 350 W within 10 %", "estimate")]),
      [("Replaces", f"{fmt(las.calibration[0][1], 0)}–{fmt(las.calibration[-1][1], 0)} W, assumed", "estimate"),
       ("The two PRs", "disagree: a finding", "source")], prs=[508, 510])
    B(sec, "Step responses into the dump", f"""A fast photodiode at the dump's mouth times how the laser follows its
      inputs. The gate must rise in {fmt(mk['gate_rise_s'] * 1e6, 0)} microseconds and still modulate
      {fmt(mk['gate_mod_50k'] * 100, 0)} percent at 50 kilohertz; the analog input must step in
      {fmt(mk['analog_rise_s'] * 1e6, 0)}. This also shows whether the unit has a usable analog input.""",
      lst("Step responses (open PR 508, check 6)",
          [("Gate, 10–90 %", f"≤ {fmt(mk['gate_rise_s'] * 1e6, 0)} µs", "source"),
           ("Gate at 50 kHz", f"≥ {fmt(mk['gate_mod_50k'] * 100, 0)} % modulation", "source"),
           ("Analog, 10–90 %", f"≤ {fmt(mk['analog_rise_s'] * 1e6, 0)} µs", "source"),
           ("Instrument", "fast photodiode kit, $496 option", "source"),
           ("Scope", "borrowed; the digitizer waits", "source")]),
      [("Basis", "IPG's interface guide", "source")], prs=[508])
    B(sec, "Cooling: loop R, commissioned before S2", f"""Cooling is loop R now: a chiller and a booster pump for the
      laser and the head, and tap water for the dump. The chiller isn't bought; Cloudray's CW-6000DN was ruled out on
      December 18. Commission the loop before S2's interlocks, about {mspan(D['cool'])}: fill it with distilled
      water, run the booster and chiller with the laser's line on gauges, and check that the interlock drops each
      way. If a CW-5200 is bought, log the water for 30 minutes at 400 watts at S2; past 24 degrees, order a
      CW-6000.""",
      lst("Commissioning loop R (the review §5, What to do 5)", [
          ("Fill", "distilled water", "source"),
          ("Run", "booster and chiller, the laser's line on gauges", "source"),
          ("Relief valve", "35 psi (2.4 bar)", "source"),
          ("Laser inlet and outlet", "IPG: 1.5-3.5 bar", "source"),
          ("Rotameter, laser line", "IPG: ≥ 3.5 L/min", "source"),
          ("Booster unplugged, chiller off", "WATER_OK drops", "source"),
          ("Chiller's alarm lead out", "the booster stops", "source"),
          ("Head's branch", "about 1 L/min, timed fill", "source"),
          ("If a CW-5200", "log 30 min at 400 W; > 24 °C: CW-6000", "source")]),
      [("Chiller", "not bought; CW-6000DN ruled out Dec 18", "source"),
       ("Commissioned", mspan(D["cool"]), "estimate"),
       ("Dump", "on tap water, not this loop", "source"),
       ("Dew point margin", f"{fmt(f510['cooling']['dew_margin_K'], 0)} K; sensor later", "source")],
      "Not bought: the chiller (a Boss CW-6000 if its 110 V draw fits, else a CW-5200; review §5)", prs=[510],
      v21="changed")
    B(sec, "The Class 1 check with the LSO", """Last at S2, the LSO measures every seam and window of the closed box
      with the laser at full power. This check makes the machine Class 1 in operation, and ends the eyewear rule.
      Which meter, which positions and what limit are the LSO's to set; nobody has set them yet.""",
      img(f"{IMG}/cad-s2.png", "every seam and window, at full power", repo=True),
      [("Power", f"full, {fmt(las.p_max_W, 0)} W", "source"), ("Measured", "every seam and window"),
       ("Meter, positions, limit", "the LSO's to set", "gap"), ("After it passes", "no eyewear in operation")],
      "Open with the LSO: the meter, the positions and the limit for the Class 1 check")

    # ---------------------------------------------------------------------------------------------- S2 optics
    sec = "S2 · focus, field, back reflection"
    B(sec, "Why back reflection has its own checks", """Aluminum is shiny at 1070 nanometers. A polished plate at
      focus, square to the beam, would send most of the beam back toward the fiber. So the lens axis sits 30
      millimeters off the plate, plates are meant to be bead-blasted, and ftctl refuses risky marks. Until the head is
      tilted, single tracks and pads also stay 30 millimeters or more from the lens axis. Commissioning checks those
      protections before trusting them.""",
      img("desktop-lpbf/analysis/optics/back-reflection/img/design_steps.png",
          "the worst return, as each change is added (model)", repo=True),
      [("Polished, square, at focus", "309–357 W of 400 W", "model"), ("Lens axis offset", "30 mm", "source"),
       ("Worst left, 400 W", "4.65 W core, 18 W cladding", "model"),
       ("Until tilted", "lines ≥ 30 mm from the axis: ≤ 0.9 W", "model"), ("Measured", "none", "gap")],
      "No blast cabinet on any list: the MK-05 discs likely come machined, not bead-blasted (review §3)",
      v21="changed")
    B(sec, "First light: the focus ladder", f"""The ladders need a plate at the powder plane: the anodized target on
      metal standoffs, never the printed stand. First light is a focus ladder: five lines at {fmt(fl['P_W'], 0)} watts
      and {fmt(fl['v_mm_s'], 0)} millimeters a second, each at a height from 1 millimeter low to 1 high. The narrowest
      line marks the focus.""",
      img("focus-ladder.png"),
      [("Power, speed", f"{fmt(fl['P_W'], 0)} W, {fmt(fl['v_mm_s'], 0)} mm/s", "source"),
       ("Lines", f"{len(fl['dz_mm'])} × 5 mm, {fmt(fl['pitch'])} mm apart", "source"),
       ("Heights", f"{fl['dz_mm'][0]:+.0f} to {fl['dz_mm'][-1]:+.0f} mm, 0.5 steps", "source"),
       ("Pass if", "5 lines, no back-reflection bit", "estimate"), ("Widths", "by microscope", "estimate"),
       ("A tilted plate", "lean it away: 10° toward returns 217–225 W", "model")])
    B(sec, "The burned grid and its acceptance", f"""Then burn a calibration grid: {mk['grid_n']} by {mk['grid_n']}
      crosses, {fmt(mk['grid_pitch_mm'], 0)} millimeters apart, leaving out those in the keep-out. After correction, a
      check grid must land within {fmt(mk['grid_max_um'], 0)} micrometers, {fmt(mk['grid_rms_um'], 0)} RMS. The
      controller's branch asks 30 RMS and 75 at any point, so the two open branches disagree.""",
      lst("Burned grid (open PR 508, check 7)",
          [("Grid", f"{mk['grid_n']} × {mk['grid_n']} at {fmt(mk['grid_pitch_mm'], 0)} mm, ±20 mm", "source"),
           ("In the keep-out, left out", f"{len(fld['grid_points_in_keepout'])} points", "model"),
           ("After correction, PR 508", f"±{fmt(mk['grid_max_um'], 0)} µm, RMS ≤ {fmt(mk['grid_rms_um'], 0)} µm",
            "estimate"),
           ("After correction, PR 556", "RMS ≤ 30 µm, ≤ 75 µm anywhere", "estimate"),
           ("correXion's own, scaled", f"{fmt(fld['correxion_um_at_f'])} µm", "model"),
           ("Then", "recompute the scan fields", "source")]),
      [("Measured with", "flatbed scanner at 2400 dpi, or a CMM", "source"),
       ("PR 508 vs PR 556", "disagree: a finding", "source")], prs=[508, 556])
    B(sec, "Measure the field's lean", """Next, measure how the beam leans across the field: burn the same crosses at two
      plate heights 2 millimeters apart, at 10 and 30 millimeters from the center. The lean sets the keep-out around
      the lens axis; at the lowest expected lean it needs 15.1 millimeters, a hair over ftctl's 15.""",
      lst("The lean, k (study §5.4, process §6)", [("Crosses at two heights", "2 mm apart", "source"),
                                                   ("At S2, from the center", "10 and 30 mm", "source"),
                                                   ("Expected k", "0.58–0.86", "model"),
                                                   ("Keep-out needed: 17.5 mm ÷ 2k", "15.1 mm at 0.58", "model"),
                                                   ("ftctl's keep-out now", f"{fmt(br.r_min_mm, 0)} mm", "source")]),
      [("Fail", "widen the keep-out in config")])
    B(sec, "The galvos' drift over a build", f"""The galvos date from 2003. A reference cross on the plate's margin,
      at the start and the end of each build, shows any drift. Up to {fmt(mk['drift_pass_mm'], 2)} millimeters passes.
      Up to {fmt(mk['drift_fail_mm'])}, the build stands and the head is checked. Beyond that, the build fails and the
      head is out of service.""",
      lst("Drift (open PR 508, check 8)", [("Pass", f"≤ {fmt(mk['drift_pass_mm'], 2)} mm", "model"),
                                           ("Build stands, head checked", f"{fmt(mk['drift_pass_mm'], 2)}–{fmt(mk['drift_fail_mm'])} mm",
                                            "model"),
                                           ("Build fails", f"> {fmt(mk['drift_fail_mm'])} mm", "model"),
                                           ("Datasheet, 8 h", f"0.6 mrad = {fmt(fld['drift_8h_mm'], 2)} mm", "source"),
                                           ("Tracking error, datasheet", "0.50 ms", "source")]),
      [("Needs", "a witness insert, or the layer camera", "gap")],
      "Not designed: a witness insert for the per-build cross (the layer camera is a later line)", prs=[508])
    B(sec, "The head tilt's sign, before it is used", """The head tilt is a planned part now: 1.5 degrees, turned
      about the bed, fitted by FT-0 in the box, about January 26. Before it is used, check its sign with the guide
      beam: mark the spot on a card on the plate and on one 50 millimeters higher. Tilted the right way, the offset
      grows by 1.31 millimeters at 1.5 degrees. A spot about 6 millimeters toward plus y means it turned about its
      seat. The wrong sign returns 10 to 12 watts into the core at one degree.""", img("tilt-sign.png"),
      [("Card raised", "50 mm", "source"), ("Right way", "+1.31 mm at 1.5° (50 × tan 1.5°)", "model"),
       ("About its seat", "spot about 6 mm toward +y", "source"),
       ("Wrong sign", "10-12 W core at 1°", "model"),
       ("Pivot", "about the bed: 0.24 mm toward −y at 1°", "model"),
       ("Fitted", "by FT-0 in the box, about Jan 26", "source")],
      "Not drawn: the 1.5° tilt's mount (the review §2, What to do 6: a CAD run by about Jan 26)", prs=[505],
      v21="changed")
    B(sec, "The back-reflection test, then the ramp", """Now the test Edison ranked first: lines at 50 watts on a
      bead-blasted plate, off the field's center, while ftctl watches the back-reflection bit. If it stays clear, ramp
      the power up. If it ever trips, stop and work out the geometry before resetting.""",
      lst("Edison's rank 1 check (README §3.2 item 6)", [("Lines", "50 W, bead-blasted plate", "source"),
                                                         ("Head", "30 mm in front of the plate's center", "source"),
                                                         ("Watch", "STA bit 3, 5 times a second", "source"),
                                                         ("Bit clear", "ramp the power, step by step"),
                                                         ("Bit set", "stop; return_model.py before reset", "source"),
                                                         ("Cap, bare_max_W", "off; 50 W proposed", "estimate")]),
      [("Pass if", "STA bit 3 never set", "source"), ("Ramp steps", "not set", "gap"),
       ("Blasted plate", "may not exist: no blast cabinet", "gap")],
      "Not set: the ramp's steps; and the blasted plate may not exist (MK-05 likely machined, review §3)",
      v21="changed")
    B(sec, "ftctl's back-reflection limits", """These are the limits ftctl enforces on every recipe and every layer:
      nothing within 15 millimeters of the lens axis, no mark slower than 100 millimeters a second, and every hatch
      line turned toward the axis. The controller's firmware adds its own speed floor and power ceiling.""",
      table("config.BackReflection, backref.py and the controller", ["Rule", "Setting", "Why"],
            [["keep-out about the lens axis", f"{fmt(br.r_min_mm, 0)} mm", "near the axis the plate faces the lens"],
             ["no parked or crawling beam", f"≥ {fmt(br.min_speed_mm_s, 0)} mm/s", "a still keyhole: 40–150 W"],
             ["hatch toward the axis", f"≥ {fmt(br.min_angle_deg, 0)}° from outward", "pool return 29 → 4.1 W"],
             ["arming", "refused with STA bit 3 set", "a laser that saw a return"],
             ["while scanning", "STA polled at 5 Hz", "stops on bit 3"],
             ["firmware speed floor", "about 100 mm/s", "the same rule, in hardware"],
             ["firmware power ceiling", f"{pmax / 65535 * 100:.0f} % of full scale", "refuses, never clamps"]],
            ["source", "estimate", "model", "source", "source", "source", "source"], full=True), min_s=8, prs=[556])

    # ---------------------------------------------------------------------------------------------- FT-0 gas
    sec = "FT-0 · gas and oxygen"
    B(sec, "FT-0 hold point: gas before powder", """FT-0 brings gas and heat, and starts with a hold point. The gas
      lines are leak-checked, the O2 analyzer spanned, the heater cutout proven, and a hot test run with no powder.
      EHS approves the exhaust and the powder handling before the first tracks.""",
      hold("FT-0-285", "v4's hold point FT-0-285"),
      [("Tools", "soap solution, span gas, manometer"), ("Before", "the first tracks"),
       ("EHS approves", "the exhaust, the powder handling")])
    B(sec, "The box's leak and pressure-decay test", f"""Leak-check the gas panel on the bench, then the box at low
      pressure: its door starts lifting off the gasket at about 22 millibar. One open branch fills the closed box to
      plus {fmt(f510['signatures']['leak_test']['start_mbar'], 0)} millibar and shuts the argon: over ten minutes it may
      lose {fmt(f510['LEAK_MAX_DECAY_MBAR'], 0)} millibar. Another branch's mark is seven times looser.""",
      img(f"{IMG}/cad-ft-0.png", "FT-0", repo=True),
      [("PR 510", f"+{fmt(f510['signatures']['leak_test']['start_mbar'], 0)} mbar, ≤ "
                  f"{fmt(f510['LEAK_MAX_DECAY_MBAR'], 0)} mbar in {fmt(f510['signatures']['leak_test']['hold_s'] / 60, 0)} min",
        "estimate"),
       ("Monthly", f"≤ {fmt(f510['LEAK_TREND'])} × the first month's", "estimate"),
       ("PR 506", "≥ 83 s from +5 to +3 in. w.c.", "estimate"),
       ("Door lifts from", "about +22 mbar", "model"), ("Gauge", "a handheld manometer", "source")],
      "Open: PR 506's and PR 510's leak marks are 7× apart (audit GAS-09)", prs=[510, 506, 561])
    B(sec, "Span the trace O₂ analyzer", f"""FT-1 as bought has one O2 sensor, the trace analyzer. Span it with 500 ppm
      gas, then time a step from argon both ways: {fmt(mk['t90_max_s'], 0)} seconds or less. Its sample flow must reach
      {fmt(mk['sample_Lpm'][0])} to {fmt(mk['sample_Lpm'][1])} liters a minute at the box's 5 millibar, or the sample
      pump is bought.""",
      lst("The trace analyzer (open PR 508, check 9)",
          [("Range", f"0–{fmt(g.analyzer_range_ppm, 0)} ppm", "source"),
           ("System t90, both ways", f"≤ {fmt(mk['t90_max_s'], 0)} s", "estimate"),
           ("Over", f"{fmt(mk['t90_fix_s'], 0)} s: fix before FT-0", "estimate"),
           ("Sample flow", f"{fmt(mk['sample_Lpm'][0])}–{fmt(mk['sample_Lpm'][1])} L/min", "source"),
           ("Span gas", "500 ppm O₂ in N₂", "source"),
           ("Analyzer", buy(d, "G5", used=True), "source"),
           ("Sample pump", f"later, {usd(cap['G8']['cost_order_rows'])}, if needed", "source"),
           ("Percent transmitter", f"later, {usd(cap['G6']['cost_order_rows'])}", "source")]),
      [("Instrument", "span gas, 0–5 SCFH rotameter", "source")], prs=[508, 517], v21="changed")
    pr = d["purge"]
    B(sec, "The first purge", f"""The first purge is a measurement. Argon at {fmt(g.purge_flow_Lpm, 0)} liters a minute
      enters low through a diffuser and leaves by a vent at the top. The CFD reaches 1000 ppm in about
      {pr[1000]['real_min_low']} minutes in the box, and 3.4 at the exhaust. The audit calls that stale, so this log
      settles it.""",
      img(f"{CFD}/purge_sections_v2.png", "CFD: the box's O₂ in section as the argon fills it", repo=True),
      [("Flow", f"{fmt(g.purge_flow_Lpm, 0)} L/min", "source"), ("Box gas", f"{fmt(g.box_volume_L)} L", "source"),
       ("To 1000 ppm, box, CFD", f"{pr[1000]['real_min_low']} min", "model"),
       ("At the exhaust, CFD", "3.4 min", "model"), ("Perfect mixing", f"{pr[1000]['ideal_min']} min", "model"),
       ("Audit", f"stale; rank {rank['GAS-02']['rank']}", "source")], prs=[561])
    B(sec, "The purge: pass and fail", """The purge passes when the box is under 1000 ppm, the level a layer may start
      at. Record the times to 500 and 100 ppm too. Over 15 minutes, soap-test the seals. If it stalls above about
      500, change the gasket first. The plan's earlier 13 to 31 minutes is gone.""",
      img("purge.png"),
      [("Pass", f"< {fmt(g.o2_start_ppm, 0)} ppm", "source"), ("Record", "times to 500 and 100 ppm", "source"),
       ("Over 15 min", "soap-test the seals", "source"),
       ("Not done in", f"{fmt(g.purge_timeout_s / 60, 0)} min: O2_TIMEOUT", "source"),
       ("Leak floor, at the purge flow", f"{fmt(g.floor_ppm, 0)} ppm", "estimate")])
    B(sec, "The cross-flow nozzle and collector", f"""The cross-flow sweeps fume off the 40 millimeter plate: a slot
      nozzle on one side, a collector on the other, at {fmt(g.build_flow_Lpm, 0)} liters a minute. Measured 3
      millimeters up, the mean must sit within {fmt(mk['crossflow_band'] * 100, 0)} percent of the CFD's
      {fmt(mk['crossflow_cfd_m_s'], 1)} meters a second, and a ten-minute blow test must move no powder.""",
      img(f"{CFD}/cross_jet_section.png", "CFD: the jet over the bed, in section", repo=True),
      [("Flow", f"{fmt(g.build_flow_Lpm, 0)} L/min", "source"),
       ("Mean at 3 mm", f"{fmt(mk['crossflow_cfd_m_s'] * (1 - mk['crossflow_band']), 2)}–"
                        f"{fmt(mk['crossflow_cfd_m_s'] * (1 + mk['crossflow_band']), 2)} m/s", "estimate"),
       ("No point under", f"{fmt(mk['crossflow_low_share'] * 100, 0)} % of the mean", "estimate"),
       ("Blow test", "10 min, no powder moved", "estimate"),
       ("Instrument", "pitot tube and micromanometer: unpriced", "gap")],
      "Not priced: the micromanometer or anemometer for the cross-flow check", prs=[508])
    B(sec, "Once-through argon from the cylinder", """The argon runs once through, from one cylinder; the recirculating
      loop waits. Set the regulator and the rotameter, and log what each step uses. The 40 millimeter module gets two
      to four builds a cylinder. Three T3 bars at 86 liters a minute need about two, and EHS allows no manifold yet.""",
      img(f"{CFD}/ft1t3_speed_3mm.png", "CFD: the T3's gas speed 3 mm over the bed", repo=True),
      [("Purge, build, idle", f"{fmt(g.purge_flow_Lpm, 0)}, {fmt(g.build_flow_Lpm, 0)}, {fmt(g.idle_flow_Lpm, 0)} L/min",
        "source"),
       ("Regulator and rotameter", buy(d, "G1b"), "source"),
       ("Ø40", "2–4 builds a cylinder", "model"), ("T3", "86 L/min, about 2 cylinders a build", "model"),
       ("Audit rank", f"{rank['GAS-12']['rank']}: the T3's flow", "source")],
      "Open with EHS: a second cylinder on a manifold for the T3", prs=[561, 562], v21="changed")
    B(sec, "The vent, and safe to open", f"""Commission the end of a build too, on the empty box. With the plate under
      {fmt(th.open_plate_C, 0)} °C, the argon stops and air comes in slowly through the inlet filter. Without the
      percent sensor, ftctl times the vent, and a person checks the room's O2 monitor before opening.""",
      img(f"{IMG}/cad-door-open-ft-1.png", "safe to open", repo=True),
      [("Plate before venting", f"< {fmt(th.open_plate_C, 0)} °C", "estimate"),
       ("Vent flow", f"{fmt(g.vent_flow_Lpm, 0)} L/min", "estimate"),
       ("Open at", f"≥ {fmt(g.open_o2_ppm / 1e4)} % O₂", "source"), ("As bought", "a timed vent", "source")],
      prs=[562])

    # ---------------------------------------------------------------------------------------------- FT-0 heat
    sec = "FT-0 · heat"
    B(sec, "Thermocouples before any heat", f"""Before the heaters run, check every thermocouple. Each must read within
      its class in ice water and in boiling water, which boils at {d['marks']['thermocouples']['boiling_C_at_P']:.1f}
      °C here. A warm fingertip must move only its own channel, the right way, and a pulled lead must raise the open
      thermocouple fault.""",
      img(f"{IMG}/cad-section-ft-1.png", "the plate, the block and the window ring", repo=True),
      [("Fixed points", f"0 °C and {d['marks']['thermocouples']['boiling_C_at_P']:.1f} °C", "model"),
       ("Type K, standard", "±2.2 °C", "source"), ("Warm tip", f"its own channel, +{fmt(mk['warm_rise_K'], 0)} K",
                                                    "estimate"),
       ("Open lead", "TC_OPEN fault"), ("At 200 °C", f"plate, block, limit within ±{fmt(mk['hot_agree_K'], 0)} K",
                                       "estimate")], prs=[508])
    B(sec, "Prove the heater cutout", f"""The heaters have a limit that doesn't need the computer: a separate controller
      on its own thermocouple opens a contactor at {fmt(th.limit_C, 0)} °C and latches. To prove it, set it to
      {fmt(mk['cutout_test_C'], 0)} °C and heat: it must trip at {fmt(mk['cutout_test_C'], 0)} plus or minus
      {fmt(mk['cutout_tol_K'], 0)}, latch, and need a manual reset. A second person restores the setting.""",
      lst("Heater protection (open PR 508, check 12)",
          [("Limit controller, own TC", f"{fmt(th.limit_C, 0)} °C, latching", "estimate"),
           ("Test setting", f"{fmt(mk['cutout_test_C'], 0)} °C", "estimate"),
           ("Trips at", f"{fmt(mk['cutout_test_C'], 0)} ± {fmt(mk['cutout_tol_K'], 0)} °C", "estimate"),
           ("Plate never above", f"{fmt(mk['cutout_plate_max_C'], 0)} °C in the test", "estimate"),
           ("ftctl's own limit", f"{fmt(th.soft_limit_C, 0)} °C, also tripped", "estimate"),
           ("After", f"{fmt(th.limit_C, 0)} °C restored, read back by a 2nd person", "source")]),
      [("Instrument", "clamp meter on the heater supply")], prs=[508])
    B(sec, "First heat, in three steps", f"""Now the first heat, with no powder, logging O2 throughout. Step to 100, 150,
      then {fmt(th.setpoint_C, 0)} °C, holding 10, 10 and 30 minutes once each is ready. At each step the plate, the
      block and the limit controller agree within 5 degrees, and the box air stays under 45.""",
      img(f"{IMG}/cad-section-ft-0.png", "the heated well", repo=True),
      [("Steps", f"100, 150, {fmt(th.setpoint_C, 0)} °C", "estimate"), ("Holds", "10, 10, 30 min", "estimate"),
       ("Ready", f"± {fmt(th.ready_band_K, 0)} K for {fmt(th.ready_hold_s, 0)} s", "source"),
       ("Box air", f"< {fmt(th.box_air_hold_C, 0)} °C", "source"), ("Window ring", f"< {fmt(th.window_warn_C, 0)} °C",
                                                                   "estimate")], prs=[508])
    B(sec, "Measure how the plate sheds heat", f"""While it's hot, measure the number the build time hangs on. Hold the
      block at 200 °C, push the plate 20 degrees above it, and fit how fast it falls back. ftctl's models expect a
      time constant of {tau_lo:.0f} to {tau_hi:.0f} seconds; the audit's conductance makes it {tau_a[0]:.0f} to
      {tau_a[1]:.0f}. This settles a real disagreement.""", img("decay.png"),
      [("Step", "plate 20 K over the block", "source"),
       ("τ", f"{fmt(th.plate_JK, 0)} J/K ÷ (G + {fmt(th.plate_loss_WK, 2)} W/K)", "source"),
       ("Models", f"{tau_lo:.0f}–{tau_hi:.0f} s", "model"), ("Audit", f"G 1.5–3 W/K: {tau_a[0]:.0f}–{tau_a[1]:.0f} s",
                                                                 "model"),
       ("Dwell and build time", "scale with it", "model")], prs=[561, 508])
    B(sec, "Cover-slide fouling at full power", f"""Edison's fifth risk is the cover slide fouling with fume. Scan a
      hatch at full power on aluminum under argon for five minutes, then measure what the slide still passes. Keep the
      loss under {fmt(mk['slide_keep'] * 100, 0)} percent; at {fmt(mk['slide_retire'] * 100, 0)} percent the focus moves
      {slide[0.02]['dz_mm']} millimeters and the peak drops by a quarter, so retire it.""",
      lst("The cover slide (open PR 508, check 13)",
          [("Keep", f"loss < {fmt(mk['slide_keep'] * 100, 0)} %", "model"),
           ("Clean and re-measure", f"{fmt(mk['slide_keep'] * 100, 0)}–{fmt(mk['slide_retire'] * 100, 0)} %", "model"),
           ("Retire", f"≥ {fmt(mk['slide_retire'] * 100, 0)} %", "model"),
           (f"At {fmt(mk['slide_retire'] * 100, 0)} %", f"focus +{slide[0.02]['dz_mm']} mm, peak × {slide[0.02]['peak_irradiance']}",
            "model"),
           ("Window ring: warn, stop", f"{fmt(th.window_warn_C, 0)}, {fmt(th.window_fault_C, 0)} °C", "estimate")]),
      [("The 5 min test", f"must show < {fmt(mk['slide_keep'] * 100, 0)} %", "model")], prs=[508])

    # ---------------------------------------------------------------------------------------------- rung 1
    sec = "FT-0 · rung 1, bare plate"
    B(sec, "Rung 1: laser, scanner, interlocks together", f"""Rung 1 is the first time the laser, the scanner and the
      interlocks work together on real metal. {n1} tracks go on bare, bead-blasted 6061 at room temperature, in the
      closed box under argon: two lines at 50 watts as the back-reflection check, then 100 to 400 watts at four
      speeds. There's no powder yet.""", img("rung1.png"),
      [("Plate", "bead-blasted 6061 disc", "source"), ("Temperature", "25 °C", "source"),
       ("Lines", f"{n1} × 10 mm, 1.5 mm apart", "source"), ("Matrix", "4 powers × 4 speeds", "source"),
       ("Until tilted", "above 50 W: the back half, y ≥ 0", "source"),
       ("Gate", "argon approved; powder not needed")],
      "Not re-laid yet: rungs 1-3 sit within r 14 mm of the center; until the tilt, lines above 50 W go on y ≥ 0",
      v21="changed")
    B(sec, "Rung 1: pass and fail", f"""The rung passes when the lines sit where the program put them, within
      {fmt(mk['rung1_center_tol_mm'])} millimeters, the back-reflection bit stayed clear, the widths rise with power,
      and one absorptivity fits every melted line: an RMS log error of {fmt(mk['rung1_rms_log'], 2)} or less, with the
      absorptivity between {fmt(mk['rung1_A'][0], 2)} and {fmt(mk['rung1_A'][1])}.""",
      lst("Rung 1 (open PR 508, check 14)", [("Lines", f"where programmed, ±{fmt(mk['rung1_center_tol_mm'])} mm",
                                               "estimate"),
                                              ("STA bit 3", "never set"),
                                              ("Widths", "rise with power", "estimate"),
                                              ("One absorptivity fits", f"RMS log error ≤ {fmt(mk['rung1_rms_log'], 2)}",
                                               "estimate"),
                                              ("Absorptivity", f"{fmt(mk['rung1_A'][0], 2)}–{fmt(mk['rung1_A'][1])}",
                                               "estimate"),
                                              ("Fail, no marks", "re-check the power and the focus")]),
      [("Widths by", "microscope with a reticle"), ("Depths", "sectioned at BYU's metallography lab")],
      prs=[508])
    r13 = rank["LAS-13"]
    B(sec, "The riskiest number: absorptivity", f"""That fit matters more than anything else here. The audit ranks the
      melt-pool model's absorptivity first of all its numbers: the model uses {r13['value'].split(' ')[0]}, a recompute
      says about 0.35, and the window flips to keyhole near 0.27. Rung 1 and the first cubes, sectioned, settle it
      before the coupons' parameters are trusted.""",
      img("rung2.png"),
      [("Audit rank", f"{r13['rank']} of {len(d['ranked'])}", "source"), ("Model's value", r13["value"], "source"),
       ("Recompute", "0.35 (0.25–0.50)", "model"), ("Keyhole flips at", "0.27", "model"),
       ("Settled by", "rung 1, then the first cubes", "source")], prs=[561])

    # ---------------------------------------------------------------------------------------------- rungs 2-3, pads
    sec = "FT-0 · rungs 2–3, one layer, pads"
    B(sec, "Gate: powder enters the lab", """Before rung 2, powder enters the lab, and that needs its own sign-off.
      The dust hazard analysis is approved, the Class D extinguisher mounted, and the powder procedures in place.
      Powder is handled in a glove bag; the glovebox waits. Each lot's record starts here.""",
      img(f"{IMG}/cad-safety-inside.png", "the powder kit", repo=True),
      [("Powder", "20–63 µm, O ≤ 0.10 %", "source"), ("Extinguisher", "Class D"),
       ("Handled in", "a glove bag now", "source"), ("Procedures", "PR 505's 07a–07i", "source")],
      "Open with the fire code official: whether a field evaluation is needed before powder", prs=[505])
    B(sec, "Rung 2: one hand-spread layer", f"""Rung 2 spreads one 50 micrometer layer by hand with the spreader bar on
      the 40 millimeter disc. Dry the powder in a vacuum oven first: for aluminum, water matters more than O2. The
      program lays {n2} tracks, each 9 millimeters long, at five powers and five speeds.""",
      clip(5, v4c5, v4c5 + 18.4, "v4's FT-0 close-up: rung 2 (CAD animation)"),
      [("Layer", "50 µm, by hand", "source"), ("Tracks", f"{n2} × 9 mm, 1.1 mm apart", "source"),
       ("Powers", "155–355 W", "source"), ("Speeds", "0.62–2.5 m/s", "source"),
       ("Until tilted", "≥ 30 mm from the lens axis (y ≥ 0)", "source"), ("List time", "0.32 s", "model")],
      "Not re-laid yet: the rung programs cross the plate's front half; until the tilt, keep lines on y ≥ 0",
      v21="changed")
    B(sec, "Rungs 2 and 3: what the model expects", """The melt-pool model expects most of the grid to give
      continuous tracks. The low-power, fast corner should be too shallow to bond, and the high-power, slow corner
      should go into keyhole mode. Rung 3 repeats the grid at 200 °C, where pools grow about a quarter. Its widths and
      depths re-fit the absorptivity.""", img("rung2.png"),
      [("Model", "Eagar–Tsai, absorptivity 0.20", "model"), ("Too shallow, 25 °C", "155 W ≥ 1.25 m/s; 205 W, 2.5",
                                                            "model"),
       ("Keyhole", "255 W, 0.62; 305 ≤ 0.94; 355 ≤ 1.25", "model"), ("At 200 °C", "pools about 25 % larger", "model")])
    B(sec, "Measuring the tracks", """Widths are read from above under a microscope, and depths need each track cut,
      polished, etched and measured in section, at BYU's metallography lab. The layer camera is a later line, so no
      layer is imaged now: every judgment comes from the parts themselves.""",
      img(f"{IMG}/cad-camera-view-ft-1.png", "the layer camera's view (a later line)", repo=True),
      [("Width", "microscope, reticle", "source"), ("Depth", "polished section, Keller's reagent", "source"),
       ("Where", "BYU metallography", "source"), ("Layer camera", "later", "source")], prs=[508])
    pads = d["marks"]["pads"]["rows"]
    B(sec, "Single-layer pads", f"""Between tracks and coupons come single-layer pads: six 5 by 5 millimeter squares
      at the cube set and its neighbors. Each must be continuous over {fmt(mk['pad_cover'] * 100, 0)} percent of its
      area, with no balling, and bonded. In section, Tang's lack-of-fusion number must be {fmt(mk['pad_tang'], 1)} or
      less; the model already expects the widest hatch to fail.""", img("pads.png"),
      [("Pads", f"{len(pads)} × 5 × 5 mm", "source"), ("Covered", f"≥ {fmt(mk['pad_cover'] * 100, 0)} %", "estimate"),
       ("Tang", f"≤ {fmt(mk['pad_tang'], 1)}", "source"),
       ("Expected to fail", ", ".join(p["pad"] for p in pads if p["tang"] > mk["pad_tang"]), "model"),
       ("Layer", f"{fmt(d['marks']['pads']['layer_um'], 0)} µm", "source")], prs=[508])

    # ---------------------------------------------------------------------------------------------- FT-1
    sec = "FT-1 · screw piston and modules"
    B(sec, "FT-1 hold point: motion without powder", """FT-1 adds the screw piston under the box and the hopper on the
      recoater. Its hold point moves both axes with no powder, checking the limits, the home and the cable travel.
      The two open branches disagree on where the screw drive homes, up or down, so check before the first home.""", hold("FT-1-136", "v4's hold point FT-1-136 (the old stage; the screw drive replaces it)"),
      [("Screw drive", f"{fmt(sim['pr562']['drives']['byu-screw'], 0)} mm of travel", "source"),
       ("Homes", "up (PR 562) or down (PR 510)", "source"), ("Recoater", "used X-LSM150A", "source"),
       ("Lost-step check", "every 5 layers", "source")],
      "Disagree: PR 562 homes the drive up, PR 510 down; whichever merges second reconciles them", prs=[562, 510])
    B(sec, "The screw piston and its stroke", f"""The BYU-built screw drive sits under the bench, and one module at a
      time rides on it. The tall module needs the full {fmt(mods['v40']['stroke_mm'], 0)} millimeter stroke; the
      shallow ones, {fmt(mods['d40']['stroke_mm'], 0)}. Commissioning runs each module's full stroke cold, then hot,
      and reads the scale against the pulses all the way.""",
      img("pr562-section.png"),
      [("Stroke, tall Ø40", f"{fmt(mods['v40']['stroke_mm'], 0)} mm", "source"),
       ("Stroke, shallow Ø40, T3", f"{fmt(mods['d40']['stroke_mm'], 0)} mm", "source"),
       ("Thrust", f"{fmt(scr['thrust_N'], 0)} N", "model"), ("Scale", f"{scr['scale_count_um']:.2f} µm a count", "source"),
       ("Bench opening", "141 × 117 mm", "source")], prs=[562, 510])
    B(sec, "The stroke-load check", f"""A screw can't stall gently, so ftctl watches the scale instead: if it lags the
      pulses by {fmt(scr['warn_um'], 0)} micrometers it warns, and at {fmt(scr['stop_um'], 0)} it stops, about 200
      newtons. In the simulation, a piston that binds at layer 4 holds the build at layer
      {bind_run['holds'][0]['layer']} for {bind_run['holds'][0]['s'] / 60:.0f} minutes, until a person clears the gap.""",
      img("holds.png"),
      [("Warn", f"{fmt(scr['warn_um'], 0)} µm behind, about 80 N", "estimate"),
       ("Stop", f"{fmt(scr['stop_um'], 0)} µm behind, about 200 N", "estimate"),
       ("Start-up stroke", f"at {fmt(stk['check_current'] * 100, 0)} % current: no stall", "estimate"),
       ("Seal drag, assumed", rx(rank["STR-18"]["value"], r"drag ([\d–-]+ N)").replace("-", "–"), "estimate"),
       ("Audit, backlash and drag", f"rank {rank['STR-18']['rank']}", "source")], prs=[510, 561])
    B(sec, "Three modules, one plug each", f"""Each module carries an ID resistor in its plug, and ftctl reads it
      before the purge. The shallow 40 reads {mods['d40']['id_volts']:.2f} volts, the T3 {mods['t3']['id_volts']:.2f},
      and the tall 40 {mods['v40']['id_volts']:.2f}. Commission each module by plugging it in and reading its voltage
      against its window.""",
      img("module-ids.png"),
      [("Shallow Ø40", f"{mods['d40']['id_ohm'] / 1000:g} kΩ → {mods['d40']['id_volts']:.3f} V", "model"),
       ("T3", f"{mods['t3']['id_ohm'] / 1000:g} kΩ → {mods['t3']['id_volts']:.3f} V", "model"),
       ("Tall Ø40", f"{mods['v40']['id_ohm'] / 1000:g} kΩ → {mods['v40']['id_volts']:.3f} V", "model"),
       ("Match within", f"±{sim['pr562']['id_tolerance'] * 100:.0f} %", "source"), ("Open plug", "3.3 V: refused", "source")],
      prs=[562])
    mm = runs562
    B(sec, "MODULE_MISMATCH: the wrong module refused", """Then prove the refusal. In ftctl's simulation, a recipe for
      the T3 with the shallow 40 plugged in stops before the purge, and so do an empty plug, a recipe taller than the
      module, and a tall-module recipe hotter than its seals. Nothing moves or heats. On the machine, try each once.""",
      table("ftctl's simulation (open PR 562): before the purge", ["Case", "ftctl says"],
            [["T3 recipe, shallow Ø40 in", "{} is in; the recipe is for the {}".format(*re.match(
                r"the (.+?) \(.*?is in the machine; the recipe is for the (\S+)", mm["wrong_module"]["fault"]["message"]).groups())],
             ["nothing plugged in", mm["unplugged"]["fault"]["message"]],
             ["510 layers on the shallow Ø40", "{} mm tall; the module builds at most {} mm".format(*re.search(
                r"is ([\d.]+) mm tall.*?at most ([\d.]+) mm", mm["too_tall"]["fault"]["message"]).groups())],
             ["tall Ø40 at 250 °C", "well at {} °C; its FKM seals allow {} °C".format(*re.search(
                r"well at (\d+) C; its FKM seals.*?allow (\d+) C", mm["seal_limit"]["fault"]["message"]).groups())]],
            ["model"] * 4, full=True), min_s=8, prs=[562])
    v40 = runs562["v40_start"]
    B(sec, "The tall module's own checks", f"""The tall module has two checks of its own. Its seals limit the well to
      {fmt(mods['v40']['max_setpoint_C'], 0)} °C. And after a swap, its tube holds air under the plate, so once the box
      is under {fmt(v40['deadleg_below_pct'], 1)} percent O2, ftctl strokes the bare plate
      {mods['v40']['deadleg_strokes']} times to flush it: {v40['times_s']['deadleg_s']:.0f} seconds in the simulation.
      The first swap's O2 check shows whether that works.""",
      img("pr562-iso.png"),
      [("Seal limit", f"{fmt(mods['v40']['max_setpoint_C'], 0)} °C", "source"),
       ("Flush", f"{mods['v40']['deadleg_strokes']} strokes below {fmt(v40['deadleg_below_pct'], 1)} % O₂", "source"),
       ("Simulated flush", f"{v40['times_s']['deadleg_s']:.0f} s", "model"),
       ("Each stroke leaves", f"{flush_res} % of the old gas", "model"),
       ("Pass if", "under 1000 ppm before the first layer", "source"), ("Swap", f"about {swap_min} min, cold", "estimate")],
      prs=[562])
    sl = slip_run["holds"][0]
    B(sec, "The recoater's drift check", f"""The used recoater stage has no encoder, so a lost step goes unseen. Every
      {rh['every_layers']} layers, ftctl drives it to its home sensor and reads what it lost; over
      {fmt(rh['stop_um'], 0)} micrometers, the blade has hit something and the build holds. At commissioning, set its
      current to the lowest that loses nothing in 50 strokes.""", img("holds.png"),
      [("Check", f"every {rh['every_layers']} layers", "estimate"), ("Warn, stop", f"{fmt(rh['warn_um'])}, "
                                                                                 f"{fmt(rh['stop_um'], 0)} µm", "estimate"),
       ("Run current", f"{fmt(rh['run_current'] * 100, 0)} % until set", "estimate"),
       ("Simulated slip", f"held at layer {sl['layer']}, {sl['s'] / 60:.0f} min", "model"),
       ("Set by", "50 strokes, nothing lost", "estimate")], prs=[510])
    B(sec, "Dose calibration, for each lot", f"""Before any layers, set the dose on the bench with the lot to be used:
      three strokes at each of six pulse lengths, each weighed in the overflow cup. The balance reads 2 milligrams,
      checked with a 100 milligram weight. The pulse that gives two layers' worth, {dc['target_layers'] * lg:.1f}
      grams, goes into ftctl's settings.""", img("dose.png"),
      [("Pulses", ", ".join(fmt(p, 2) for p in dc["pulses"]) + f" s, × {dc['repeats']}", "source"),
       ("One layer, Ø40, 30 µm", f"{lg:.3f} g", "model"),
       ("Target", f"{dc['target_layers'] * lg:.3f} g", "source"),
       ("Balance", f"2 mg 1σ: ±{d['marks']['dose']['u_rel_target'] * 100:.0f} % at the target", "model"),
       ("Check weight", "100 mg reads 0.100 ± 0.003 g", "estimate")], prs=[508])
    B(sec, "Does the lot run free?", f"""The strokes with no pulse also show whether the lot pours through the slit on
      its own. Over half a layer's worth, {dc['free_flow_layers'] * lg * 1000:.0f} milligrams, and the pulse can't
      control the dose, so the backup shutter goes in. The model says the base aluminum lot is fine, and 316L steel
      runs free.""",
      img(f"{IMG}/hopper_413_section.png", "the hopper's slit, before and after the re-cut, and the shutter",
          repo=True),
      [("No-pulse limit", f"{dc['free_flow_layers'] * lg:.3f} g", "source"), ("Over it", "fit the shutter"),
       ("316L", "about 4.5 layers a stroke", "model")])
    B(sec, "Dose and spread: 20 cycles", f"""Then confirm it with {ds['cycles']} full dose-and-spread cycles, lowering
      the plate one layer each time and weighing what reaches the overflow cup. The coefficient of variation must be
      under {fmt(ds['cv_limit'] * 100, 0)} percent. With no layer camera, each layer is photographed by hand under
      raking light.""",
      clip(6, v4c6 + 19.2, v4c6 + 42.2, "v4's FT-1 close-up: a fresh layer (CAD animation)"),
      [("Cycles", f"{ds['cycles']}", "source"), ("Pass if", f"CV < {fmt(ds['cv_limit'] * 100, 0)} %", "source"),
       ("A true 15 % reads", f"{d['marks']['dose']['cv_measured_at_limit'] * 100:.1f} %", "model"),
       ("Photos", "by hand, raking light", "estimate"), ("Fail", "re-run the calibration")], prs=[508])
    h = hold_run["holds"][0]
    B(sec, "A fault can now hold a build", """Until now every fault ended the build. On one open branch, ftctl can hold
      instead: the beam and the axes stop, the argon idles, and the heaters stay on while the box is inert, until a
      person clears the cause and resumes. Holds stay off until the LSO and EHS review them.""", img("holds.png"),
      [("Holds", "off until reviewed", "source"), ("Holdable codes", f"{len(hd['codes'])}", "source"),
       ("Still stop the build", "room O₂, overheat, stray beam, back reflection", "source"),
       ("Longest hold", f"{fmt(hd['timeout_s'] / 3600, 0)} h", "estimate"),
       ("Simulated lid hold", f"{h['s'] / 60:.0f} min, resumed in {h['resume_s']:.0f} s", "model")], prs=[510])

    # ---------------------------------------------------------------------------------------------- rung 4 and on
    sec = "FT-1 · rung 4, coupons, then bars"
    B(sec, "Rung 4: the first coupon build", f"""Rung 4 is the first multi-layer build, on the shallow 40 millimeter
      module: three 10 millimeter cubes and two 5 millimeter cubes, in AlSi10Mg. The starting set is
      {fmt(nom['P_hatch'], 0)} watts at {fmt(nom['v_hatch'] / 1000, 2)} meters a second with a {fmt(nom['hatch'], 1)}
      millimeter hatch, turned {fmt(nom['rot_deg'], 0)} degrees each layer. One cube tries a wider hatch, one a slower
      speed.""", img("coupons.png"),
      [("Hatch", f"{fmt(nom['P_hatch'], 0)} W, {fmt(nom['v_hatch'] / 1000, 2)} m/s, {fmt(nom['hatch'], 2)} mm",
        "model"), ("Contour", f"{fmt(nom['P_contour'], 0)} W, {fmt(nom['v_contour'] / 1000, 1)} m/s", "model"),
       ("Layers", f"{fmt(nom['layer'] * 1000, 0)} µm", "source"), ("Energy", f"{fmt(cube['Ev_J_mm3'], 0)} J/mm³",
                                                                   "model"),
       ("Date", f"{md(D['coupons'][0])} (middle case)", "model")], prs=[562], v21="changed")
    B(sec, "Checks before the first layer", """Before anything moves, ftctl reads the module's ID, checks the whole
      recipe against the module, the scan field and the back-reflection rules, and turns the hatch toward the lens
      axis. Then it purges, heats, homes the axes hot, and waits for the operator to reset the chain and start the
      laser's supply.""", img(f"{IMG}/cad-ft-1.png", "FT-1", repo=True),
      [("First", "MODULE_MISMATCH check"), ("Checked", "before the purge; each layer as released"),
       ("Axes", "homed hot"), ("Arm", "SAFETY RESET, LASER START, then EMON")], prs=[562])
    B(sec, "What ftctl watches every layer", f"""During the build, these limits are checked at every poll. Any of the
      {d['n_faults']} fault codes on the base ends in the same safe stop, or, with holds on, a hold: the list stopped,
      emission off, the axes halted where they are, and the argon kept flowing unless the room's O2 is low.""",
      lst("Checked at every poll (control §1.1, §1.2)",
          [("A layer may start, O₂", f"< {fmt(g.o2_start_ppm, 0)} ppm", "source"),
           ("A running layer aborts, O₂", f"> {fmt(g.o2_trip_ppm, 0)} ppm", "estimate"),
           ("Plate: dwell until under", f"{fmt(th.setpoint_C + th.dwell_band_K, 0)} °C", "estimate"),
           ("Box air: hold, stop", f"{fmt(th.box_air_hold_C, 0)}, {fmt(th.box_air_fault_C, 0)} °C", "source"),
           ("Window ring: warn, stop", f"{fmt(th.window_warn_C, 0)}, {fmt(th.window_fault_C, 0)} °C", "estimate"),
           ("Beam tube, stray beam", f"{fmt(th.beam_tube_fault_C, 0)} °C", "estimate"),
           ("STA word, head status", "5 Hz", "source"),
           ("Screw piston: scale lag", f"stop at {fmt(scr['stop_um'], 0)} µm", "estimate"),
           ("Recoater drift", f"stop at {fmt(rh['stop_um'], 0)} µm", "estimate")], full=True), min_s=9, prs=[510])
    B(sec, "The simulated build: the yardstick", """ftctl's simulation of a 2 millimeter build gives the first real one
      a yardstick: purge to 1000 ppm in under 4 minutes, ready at 17, then 67 layers in 34 minutes, cooling and
      venting. About two hours from start to safe-to-open. Every real number gets logged against these.""",
      img("desktop-lpbf/fast-track/control/img/sim-build-2mm.png", "python -m ftctl plot --height 2 (model)",
          repo=True),
      [("Purge to 1000 ppm", "3.6 min", "model"), ("Ready", "17.2 min", "model"), ("67 layers", "34 min", "model"),
       ("Start to safe-to-open", "1.95 h", "model"), ("Argon", "1.0 m³", "model")])
    B(sec, "Judging the coupons", f"""The coupons are judged on the three nominal cubes. Each must reach
      {fmt(mk['rel_density_min'] * 100, 1)} percent of {fmt(mk['rho_ref_g_cm3'], 2)} grams per cubic centimeter by
      Archimedes' method. Then cube A is sectioned: at most {fmt(mk['section_porosity_max'] * 100, 1)} percent porosity
      above its first 0.3 millimeters, and no cracks. The wider hatch and the slower speed are scored, not judged.""",
      img(f"{IMG}/cad-ft-1-bed-d40.png", "FT-1 with the Ø40 bed", repo=True),
      [("Density", f"≥ {fmt(mk['rel_density_min'] * 100, 1)} % of {fmt(mk['rho_ref_g_cm3'], 2)} g/cm³", "source"),
       ("Section, cube A", f"≤ {fmt(mk['section_porosity_max'] * 100, 1)} % porosity, no cracks", "source"),
       ("Balance", "0.1 mg analytical, borrowed", "source"),
       ("Weighing error, 10 mm cube", f"{d['marks']['archimedes']['rows'][1]['u_rel_0.1mg'] * 100:.2f} %", "model"),
       ("Date", f"{md(D['coupons'][0])} (middle case)", "model")], prs=[508, 562], v21="changed")
    B(sec, "Then the tall module: vertical bars", f"""With the coupons' parameters, the tall module goes in by hand,
      cold. Its own checks come first: the plug names it, the seal limit holds the well to
      {fmt(mods['v40']['max_setpoint_C'], 0)} °C, and the first swap's O2 check tests the flush. Then three vertical
      tensile bars, after the first coupons.""",
      img("pr562-section.png"),
      [("Module", "tall Ø40", "source"), ("Build height", f"up to {fmt(mods['v40']['build_mm'], 0)} mm", "source"),
       ("Bars", "three vertical sub-size E8", "source"),
       ("Date", "after Feb 8's coupons: not re-dated", "gap"),
       ("Swap, then", "the O₂ check", "source")], prs=[562], v21="changed")
    B(sec, "Then the T3: flat bars", f"""Then the T3 module, for flat bars, after the vertical ones. It needs its own
      nozzle, collector and hopper, and its 86 liter a minute gas line, commissioned with the same cross-flow and O2
      checks as the 40. On one cylinder it builds one bar at a time; three a build wait for the industrial hygienist.""",
      img(f"{CFD}/ft1t3_speed_3mm.png", "CFD: the T3's cross-flow, 3 mm over the bed", repo=True),
      [("Module", "T3, flat bars", "source"), ("Gas", "86 L/min", "source"),
       ("Date", "after the vertical bars: not re-dated", "gap"),
       ("Bars a build", "one, on one cylinder", "source"), ("Three a build", "the hygienist's OK", "gap")],
      "Open with the industrial hygienist: a fourth cylinder on a header for three T3 bars a build", prs=[562, 561],
      v21="changed")

    # ---------------------------------------------------------------------------------------------- wrap-up
    sec = "Wrap-up"
    risky = [("LAS-13", "absorptivity, melt-pool model", lambda v, u: v, "rung 1, the first cubes"),
             ("GAS-12", "the T3's cross-flow", lambda v, u: f"{v} L/min", "the T3's gas line"),
             ("GAS-14", "bed shear vs powder pick-up", lambda v, u: f"{v.split(' ')[0]} {u}", "the blow test"),
             ("STR-18", "piston backlash and seal drag", lambda v, u: "drag " + rx(v, r"drag ([\d-]+ N)"),
              "the hot stroke"),
             ("GAS-09", "the box's leak mark", lambda v, u: "PR 506 vs PR 510", "the leak test"),
             ("GAS-02", "purge time to 1000 ppm", lambda v, u: f"{v} {u}", "the first purge's log"),
             ("CTL-21", "plate-to-block conductance", lambda v, u: f"{v.split(' ')[0]} {u} (Ø40)", "the decay test")]
    rows = []
    for k, lab, val, by in risky:
        r = rank[k]
        rows.append([r["rank"], lab, val(r["value"], r["units"]).replace("-", "–"), by])
    B(sec, "The riskiest numbers commissioning settles", """The assumptions audit ranks every load-bearing number by
      what happens if it's wrong. These are the ones commissioning measures first: the absorptivity, the T3's gas
      flow and its pull on the powder, the piston's drag, the box's leak mark, the purge time and the plate's
      conductance.""",
      table("Open PR 561: what commissioning must confirm", ["Rank", "Assumption", "Value", "Settled by"], rows,
            ["source"] * len(rows), full=True), min_s=9, prs=[561])
    B(sec, "The gaps still open", """These are the gaps still open in this chapter. Most of v1's missing pass marks
      now have one from an open pull request; what's left are people's decisions, a few instruments nobody has
      priced, and two branches that disagree.""",
      lst("Still open in chapter 6", [("LSO: registration, Class 1 check, eyewear rule", "LSO", "gap"),
                                      ("EHS: the lab approval, a T3 manifold, the 4th cylinder", "EHS", "gap"),
                                      ("Watchdog tests: a numeric mark at the gate", "not set", "gap"),
                                      ("Box leak: PR 506 vs PR 510, 7× apart", "disagree", "gap"),
                                      ("Burned grid: PR 508 vs PR 556", "disagree", "gap"),
                                      ("Screw drive's home: up or down", "disagree", "gap"),
                                      ("Cross-flow instrument", "not priced", "gap"),
                                      ("Back-reflection ramp's steps", "not set", "gap"),
                                      ("A witness insert for the drift cross", "not designed", "gap")], full=True),
      min_s=10, prs=[508, 556, 510, 506, 562])
    B(sec, "Gaps v2.1 added", f"""Version 2.1 adds these. How S2 spreads the beam is settled by December
      {D['s2_decide'][0].day}, and ftctl's S2 field is still the old dump's. The chiller isn't bought. The head tilt's
      mount isn't drawn, the rung programs aren't re-laid for it, and the blasted plate may not exist. With no RTC4,
      the head's encoding comes from the move test, and the bar dates wait for a new plan.""",
      lst("Open since the Dec 18 buys and the Dec 19 review", [
          ("S2: parked beam on a lens, or circling", f"by {md(D['s2_decide'][0])}", "gap"),
          ("ftctl's S2 field, Ø62.1: from the EKSMA's mouth", "redo", "gap"),
          ("Chiller and booster for loop R", "not bought", "gap"),
          ("Head tilt's mount, 1.5° about the bed", "not drawn", "gap"),
          ("Rungs 1-3 re-laid for y ≥ 0", "not yet", "gap"),
          ("A blasted MK-05 plate: no blast cabinet", "may not exist", "gap"),
          ("A ±15 V bench supply for the head", "not recorded", "gap"),
          ("Encoding and parity, no RTC4 capture", "move test", "gap"),
          ("Vertical and flat bars", "not re-dated", "gap")], full=True),
      min_s=12, prs=[505, 508, 556], v21="new")
    B(sec, "", """That's commissioning, from the scan controller's bench gate to the first coupons and bars. Chapter 7
      runs the first full build on the shallow module, from loading the powder to taking the coupons off the disc.""",
      {"type": "title", "text": "Next: 7 · Operation", "sub": "The first build, bars in both orientations, and module "
                                                                "swaps"}, min_s=5)

    return {"chapter": 6, "title": "Testing and commissioning", "beats": beats}


def pr_assets(root: Path, out: Path):
    """Open PR 562's CAD renders, scaled into the picture area (1300 x 880) on the dark background."""
    from PIL import Image
    B562 = "desktop-lpbf/fast-track/build-modules/"
    for src, name in (("cad/out/section-y0.png", "pr562-section.png"), ("cad/out/iso-below.png", "pr562-iso.png")):
        im = Image.open(es.pr_file(562, B562 + src)).convert("RGB")
        im.thumbnail((1300, 880))
        can = Image.new("RGB", (1300, 880), BG)
        can.paste(im, ((1300 - im.width) // 2, (880 - im.height) // 2))
        can.save(out / name)


# ------------------------------------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", default=str(ROOT), help="repository root (default: this checkout)")
    ap.add_argument("--no-assets", action="store_true", help="write storyboard.json only")
    ap.add_argument("--sim", action="store_true", help="rerun sim_v2.py first")
    a = ap.parse_args()
    root = Path(a.root).resolve()
    if a.sim or not (HERE / "sim-v2.json").exists():
        subprocess.run([sys.executable, str(HERE / "sim_v2.py")], check=True)
    d = load_inputs(root)
    if not a.no_assets:
        with es.heavy_slot("ch6 charts"):
            draw_assets(d, root / REL / "assets")
            pr_assets(root, root / REL / "assets")
    story = build(d)
    months = {"Jan": "January", "Feb": "February", "Mar": "March", "Nov": "November", "Dec": "December"}
    for b in story["beats"]:
        if b.get("v21"):   # v2.1: Kokoro reads "Jan 12" as a name; v2's own beats keep their narration
            b["say"] = re.sub(r"\b(Jan|Feb|Mar|Nov|Dec)\b(?= \d)", lambda m: months[m.group(1)], b["say"])
    (root / REL / "storyboard.json").write_text(json.dumps(story, indent=1, ensure_ascii=False) + "\n")
    words = sum(len(b["say"].split()) for b in story["beats"])
    print(f"ch6: {len(story['beats'])} beats, {words} words")


if __name__ == "__main__":
    main()
