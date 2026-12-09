"""Three sub-size E8 bars a build on the full machine (issue #338, 2026-12-09): the cross-flow over a wider flat module.

Design study only. The CFD case is cfd_cases.py's `base` (the chamber, slots, flows and screened "fix" layout of the model as
it is), or its `wide140` (the 140 mm inlet slot); this script only samples it. The build plate is flush with the floor and the
case's floor is flat, so a wider module changes nothing in the gas volume (B3's plate and plug, like the round modules' port
insert, are flush with the floor of the rectangular port): the same solution serves every plate width, and the layout of the bars
on the plate is a choice of where to sample.

What it samples, 1, 3 and 10 mm above the powder (horizontal speed) and on the floor (bed shear):
  - the Ø75 (today's L75), the control against gas-flow.md's fix200;
  - two-bar B as in tensile-bars.md: the 112 x 34 plate and its two 104 x 13 blanks, 2 mm apart;
  - three bars, blanks 104 x 13 with gaps g = 2, 3, 4, 5 mm and 3 mm to the plate's edge, so plates 112 x (45 + 2g);
    each layout centered on the module's axis (shift 0) and moved 5 mm toward the inlet (+y);
  - the speed along the flow at x = 0 and x = +-50 across the widest plate.
Gas flows in -y: the inlet slot is on the back wall (+y), the outlet in the floor by the door (-y). So the downstream
bar is the one at -y.

Run (after cfd_cases.py and run_case.sh have solved the case; see cfd_post.py's docstring for the fine-mesh commands):
    /tmp/venv/bin/python desktop-lpbf/analysis/tensile/three_bars_cfd.py /tmp/cfd/base            # coarse
    /tmp/venv/bin/python desktop-lpbf/analysis/tensile/three_bars_cfd.py --suffix=_fine /tmp/cfd/base_fine
Writes analysis/out/tensile/three_bars_cfd{suffix}.json and .md, and three_bars_cfd_planes{suffix}.png. Any case of
cfd_cases.py can be sampled (wide140 too): the header of each case in the .md says what the case was run with, read from its
case_meta.json (inlet slot, flows, upper slot, the recess under the cover slide and the gas knife).

The re-run on the lid stack of 2026-12-09 (Ø88 lid bore and drawer opening, the knife moved out; make_case.py reads them from
the model), with the upper slot as the first runs of that day had it (z 114-118, one window: the model now draws it at z 110-114
with two ribs, so CFD_UPPER_Z and CFD_UPPER_RIBS put it back), one case at a time:
    export CFD_UPPER_Z=114,118 CFD_UPPER_RIBS=0
    /tmp/venv/bin/python desktop-lpbf/analysis/tensile/cfd_cases.py --case base --res coarse --iters 800 --out /tmp/cfd2/base
    desktop-lpbf/analysis/cfd/run_case.sh /tmp/cfd2/base
    /tmp/venv/bin/python desktop-lpbf/analysis/tensile/cfd_cases.py --case base --res fine --iters 600 --out /tmp/cfd2/base_fine
    desktop-lpbf/analysis/cfd/run_case.sh /tmp/cfd2/base_fine map /tmp/cfd2/base
    (the same for --case wide140, to /tmp/cfd2/wide140 and /tmp/cfd2/wide140_fine)
    /tmp/venv/bin/python desktop-lpbf/analysis/tensile/three_bars_cfd.py --suffix=_lid88 /tmp/cfd2/base
    /tmp/venv/bin/python desktop-lpbf/analysis/tensile/three_bars_cfd.py --suffix=_lid88_fine /tmp/cfd2/base_fine
    /tmp/venv/bin/python desktop-lpbf/analysis/tensile/three_bars_cfd.py --suffix=_lid88_wide140 /tmp/cfd2/wide140
    /tmp/venv/bin/python desktop-lpbf/analysis/tensile/three_bars_cfd.py --suffix=_lid88_wide140_fine /tmp/cfd2/wide140_fine
    /tmp/venv/bin/python desktop-lpbf/analysis/tensile/b3_full_machine_cfd.py       # old against new: b3_full_machine_cfd.md
The upper slot as the model draws it (z 110-114 with two ribs), on the same lid stack: make_case.py's defaults, so
`unset CFD_UPPER_Z CFD_UPPER_RIBS` first, then `base` to /tmp/cfd3/drawn and /tmp/cfd3/drawn_fine as above, sampled with
--suffix=_lid88_drawn and --suffix=_lid88_drawn_fine (the full commands are in b3_full_machine_cfd.py's docstring).
"""
from __future__ import annotations

import importlib.util
import json
import math
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parents[0] / "out" / "tensile"
spec = importlib.util.spec_from_file_location("tensile_cfd_post", HERE / "cfd_post.py")
TP = importlib.util.module_from_spec(spec)
sys.modules["tensile_cfd_post"] = TP
spec.loader.exec_module(TP)
PB = TP.PB
import matplotlib.pyplot as plt  # noqa: E402  (post.py has set the Agg backend)

BAR_L, BAR_W, EDGE = 104.0, 13.0, 3.0
GAPS = (2.0, 3.0, 4.0, 5.0)
SHIFTS = (0.0, 5.0)              # layout moved toward the inlet (+y), mm
U_OK = 2.5


def three_bar_layout(gap, shift=0.0):
    """Plate (x0, x1, y0, y1) and the three blanks, downstream (-y) first."""
    w = 3 * BAR_W + 2 * gap + 2 * EDGE
    y0 = -w / 2 + shift
    plate = (-56.0, 56.0, y0, y0 + w)
    bars = []
    for i in range(3):
        b0 = y0 + EDGE + i * (BAR_W + gap)
        bars.append((-BAR_L / 2, BAR_L / 2, b0, b0 + BAR_W))
    return plate, bars


def region(rects):
    pts = lambda z: TP.union(*[TP.rect(*r, z) for r in rects])                         # noqa: E731
    inside = lambda x, y: np.any([(x > r[0]) & (x < r[1]) & (y > r[2]) & (y < r[3]) for r in rects], axis=0)   # noqa: E731
    return pts, inside


def stats_block(cs, rects):
    pts, inside = region(rects)
    r = {f"z{z:g}": TP.speed_stats(cs, pts(z)) for z in (1.0, 3.0, 10.0)}
    r["bed_shear"] = TP.floor_shear(cs, inside)
    return r


def eq_d(box):
    """Diameter of the round hole that make_case.py draws as this square of the same area."""
    return 2.0 * (box[1] - box[0]) / math.sqrt(math.pi)


def case_setup(cs):
    """What the case was run with, from its case_meta.json: the inlet slot, the flows, the upper slot and the lid stack (the recess
    under the cover slide and the gas knife body). Cases written before the lid stack of 2026-12-09 have the same boxes."""
    m = cs.meta
    fl, so = m["fluid"], m["solid"]
    rec, opn, kn = fl["slide recess"], fl["slide opening"], so["gas knife body"]
    return dict(case=m.get("tensile_case"), inlet_slot_mm=2 * m.get("inlet_half", 60.0), q_bed_lpm=m["q_lpm"], q_upper_lpm=m["upper_lpm"],
                upper_slot=fl.get("upper slot"), upper_slot_ribs=[b for k, b in so.items() if k.startswith("upper slot rib")],
                lid_bore=dict(eq_d_mm=eq_d(rec), box=rec), drawer_opening=dict(eq_d_mm=eq_d(opn), box=opn), gas_knife=kn)


def probe_swing(path, last=0.25):
    """How much the solution still moves from one iteration to the next: make_case.py's probes write U every 20 iterations at
    (0, 0, 3), (0, 0, 10), (0, +37.5, 3), (0, -37.5, 3) and (0, 0, 115) mm. For each, the horizontal speed's min, mean and max
    over the last quarter of the run and its value at the end (the residuals level off near 1e-3, so the fields at the last
    iteration carry this much scatter)."""
    files = sorted(pathlib.Path(path).glob("postProcessing/probes/*/U"))
    if not files:
        return {}
    pos, rows = None, []
    for f in files:
        for ln in f.read_text().splitlines():
            if ln.startswith("# Probe"):
                pos = pos or []
                pos.append(tuple(1000.0 * float(v) for v in ln.split("(")[1].rstrip(")").split()))
            elif ln and not ln.startswith("#"):
                t = float(ln.split()[0])
                vec = [[float(v) for v in g.split()] for g in ln[ln.index("("):].strip()[1:-1].split(") (")]
                rows.append((t, [math.hypot(u[0], u[1]) for u in vec]))
    pos = pos[:len(rows[0][1])]
    t_end = max(t for t, _ in rows)
    tail = [(t, s) for t, s in rows if t >= (1.0 - last) * t_end]
    out = {}
    for i, p in enumerate(pos):
        s = np.array([s_[i] for _, s_ in tail])
        out["(%g, %g, %g)" % p] = dict(from_iteration=float(tail[0][0]), min=float(s.min()), mean=float(s.mean()), max=float(s.max()),
                                       end=float(tail[-1][1][i]))
    return out


def residuals(path, last=0.25):
    """simpleFoam's initial residuals (Ux, Uy, p, k, omega) at the last iteration, and their mean over the last quarter of the run,
    from the case's log.simpleFoam (none if the log isn't there)."""
    f = pathlib.Path(path) / "log.simpleFoam"
    if not f.exists():
        return {}
    it, rows, cur = 0, [], {}
    for ln in f.read_text().splitlines():
        if ln.startswith("Time = "):
            if cur:
                rows.append((it, cur))
            it, cur = int(float(ln.split()[2])), {}
        elif "Solving for " in ln and "Initial residual = " in ln:
            var = ln.split("Solving for ")[1].split(",")[0]
            if var in ("Ux", "Uy", "p", "k", "omega") and var not in cur:          # p's first solve of the iteration
                cur[var] = float(ln.split("Initial residual = ")[1].split(",")[0])
    if cur:
        rows.append((it, cur))
    t_end = rows[-1][0]
    tail = [r for i, r in rows if i >= (1.0 - last) * t_end]
    return dict(end=rows[-1][1], tail_mean={k: float(np.mean([r[k] for r in tail if k in r])) for k in rows[-1][1]},
                tail_from_iteration=float(next(i for i, _ in rows if i >= (1.0 - last) * t_end)))


def setup_text(s):
    up, kn, rb, op = s["upper_slot"], s["gas_knife"], s["lid_bore"], s["drawer_opening"]
    ups = (f"the upper slot at z {up[4]:g}-{up[5]:g} ({'one window' if not s['upper_slot_ribs'] else '%d ribs' % len(s['upper_slot_ribs'])}), "
           if up else "no upper slot, ")
    return (f"{s['inlet_slot_mm']:.0f} mm inlet slot, {s['q_bed_lpm']:.0f} + {s['q_upper_lpm']:.0f} L/min, the screened layout with {ups}"
            f"under the cover slide a Ø{rb['eq_d_mm']:.0f} lid bore (z {rb['box'][4]:g}-{rb['box'][5]:g}) and a Ø{op['eq_d_mm']:.0f} drawer "
            f"opening (z {op['box'][4]:g}-{op['box'][5]:g}), each drawn as a square of its area ({rb['box'][1] - rb['box'][0]:.1f} and "
            f"{op['box'][1] - op['box'][0]:.1f} mm), and the gas knife body at x {kn[0]:g} to {kn[1]:g}, y {kn[2]:g} to {kn[3]:g}, "
            f"z {kn[4]:g}-{kn[5]:g}")


def main(paths, suffix=""):
    OUT.mkdir(parents=True, exist_ok=True)
    res = {}
    cases = []
    for p in paths:
        cs = PB.Case(p)
        name = cs.meta.get("tensile_case", pathlib.Path(p).name)
        rec = dict(q_bed_lpm=cs.meta["q_lpm"], q_upper_lpm=cs.meta["upper_lpm"], cells=cs.ncells, iterations=float(cs.time),
                   mesh=cs.meta.get("res", "coarse"), pressure_drop_Pa=TP.pressure_drop(cs), setup=case_setup(cs),
                   probe_swing=probe_swing(p), residuals=residuals(p), regions={})
        pts75 = lambda z: PB.disc(37.5, z)                                                    # noqa: E731
        r75 = {f"z{z:g}": TP.speed_stats(cs, pts75(z)) for z in (1.0, 3.0, 10.0)}
        r75["bed_shear"] = TP.floor_shear(cs, lambda x, y: np.hypot(x, y) < 37.5)
        rec["regions"]["Ø75 (control)"] = r75
        two = [(-52.0, 52.0, -14.0, -1.0), (-52.0, 52.0, 1.0, 14.0)]
        rec["regions"]["B: 112 x 34 plate"] = stats_block(cs, [(-56.0, 56.0, -17.0, 17.0)])
        rec["regions"]["B: two blanks, 2 mm apart"] = stats_block(cs, two)
        rec["three"] = {}
        for g in GAPS:
            for s in SHIFTS:
                plate, bars = three_bar_layout(g, s)
                key = f"gap {g:g} mm, shift {s:+g} mm"
                d = dict(gap_mm=g, shift_mm=s, plate=plate, plate_w_mm=plate[3] - plate[2], bars=bars,
                         plate_stats=stats_block(cs, [plate]), bars_all=stats_block(cs, bars))
                for lab, b in zip(("downstream", "middle", "upstream"), bars):
                    d[lab] = stats_block(cs, [b])
                rec["three"][key] = d
        # speed along the flow (3 mm up) at x = 0 and +-50 across the widest plate's span, 1 mm steps
        ys = np.arange(32.0, -32.01, -1.0)
        prof = {}
        for x0 in (-50.0, 0.0, 50.0):
            u = cs.U(np.column_stack([np.full(ys.size, x0), ys, np.full(ys.size, 3.0)]))
            prof[f"x{x0:+g}"] = dict(y_mm=ys.tolist(), speed=[round(float(v), 4) for v in np.hypot(u[:, 0], u[:, 1])])
        rec["along_flow_3mm"] = prof
        res[name] = rec
        cases.append((name, cs))
        g4 = rec["three"]["gap 3 mm, shift +0 mm"]
        print(f"{name} ({rec['mesh']}): Ø75 {r75['z3']['mean']:.3f} ({r75['z3']['min']:.2f}-{r75['z3']['max']:.2f}); "
              f"three bars, 3 mm gaps: {g4['bars_all']['z3']['mean']:.3f} ({g4['bars_all']['z3']['min']:.2f}-"
              f"{g4['bars_all']['z3']['max']:.2f}), share {g4['bars_all']['z3']['frac_ge_2p5']:.3f}; dp {rec['pressure_drop_Pa']:.0f} Pa")
    (OUT / f"three_bars_cfd{suffix}.json").write_text(json.dumps(res, indent=1))

    L = [f"# Three bars a build on the full machine: cross-flow over the wider flat module ({' and '.join(sorted({r['mesh'] for r in res.values()}))} mesh, "
         f"{', '.join(f'`{n}`' for n in res)})", "",
         "Written by `analysis/tensile/three_bars_cfd.py` (issue #338) from the `cfd_cases.py` cases below, each on the model's "
         "chamber with the setup given under its heading. The floor is flat in every case (the module's plate and plug and the port "
         "insert are flush with it), so every plate width is sampled from the same solution. Horizontal speed (m/s) 1, 3 and 10 mm "
         "above the powder; bed shear (Pa) on the floor, against the 63 µm powder's pick-up band (0.053–0.118 Pa). Gas flows in -y; "
         "the downstream bar is the one at -y. Blanks 104 x 13 mm, 3 mm from the plate's edge.", ""]
    for name, rec in res.items():
        L += [f"## {name}: {rec['q_bed_lpm']:.0f} + {rec['q_upper_lpm']:.0f} L/min, {rec['cells']} cells, {rec['iterations']:.0f} iterations, "
              f"pressure drop {rec['pressure_drop_Pa']:.0f} Pa", "",
              f"Run with: {setup_text(rec['setup'])}.", ""]
        if rec["probe_swing"]:
            ps = rec["probe_swing"]
            first = next(iter(ps.values()))["from_iteration"]
            L += ["How far the solution still moves (horizontal speed at the probes from iteration "
                  f"{first:.0f} to the end, min–max, and at the end): " + "; ".join(
                      f"({k[1:-1]}) mm {v['min']:.2f}–{v['max']:.2f}, {v['end']:.2f}" for k, v in ps.items()) + ".", ""]
        if rec["residuals"]:
            rs = rec["residuals"]
            L += ["simpleFoam's initial residuals, mean from iteration "
                  f"{rs['tail_from_iteration']:.0f} to the end (at the end): " + ", ".join(
                      f"{k} {rs['tail_mean'][k]:.1e} ({rs['end'][k]:.1e})" for k in rs["end"]) + ".", ""]
        L += ["| Region | 3 mm mean (min–max) | share ≥ 2.5 m/s at 3 mm | 1 mm mean | 10 mm mean | bed shear mean / max |", "|---|---|---|---|---|---|"]
        for rn, r in rec["regions"].items():
            L.append(f"| {rn} | {r['z3']['mean']:.2f} ({r['z3']['min']:.2f}–{r['z3']['max']:.2f}) | {100 * r['z3']['frac_ge_2p5']:.1f} % | "
                     f"{r['z1']['mean']:.2f} | {r['z10']['mean']:.2f} | {r['bed_shear']['mean']:.3f} / {r['bed_shear']['max']:.3f} |")
        L += ["", "Three blanks, 3 mm above the powder:", "",
              "| Gap between blanks | Plate | Layout moved toward the inlet | All three: mean (min–max), share ≥ 2.5 | Downstream blank: mean (min–max), share | Middle: mean (min) | Upstream: mean (min) | Whole plate: share ≥ 2.5 | Bed shear max over the blanks / the plate |",
              "|---|---|---|---|---|---|---|---|---|"]
        for key, d in rec["three"].items():
            a, dn, md, up, pl = d["bars_all"]["z3"], d["downstream"]["z3"], d["middle"]["z3"], d["upstream"]["z3"], d["plate_stats"]["z3"]
            L.append(f"| {d['gap_mm']:g} mm | 112 × {d['plate_w_mm']:g} | {d['shift_mm']:g} mm | {a['mean']:.2f} ({a['min']:.2f}–{a['max']:.2f}), "
                     f"{100 * a['frac_ge_2p5']:.1f} % | {dn['mean']:.2f} ({dn['min']:.2f}–{dn['max']:.2f}), {100 * dn['frac_ge_2p5']:.1f} % | "
                     f"{md['mean']:.2f} ({md['min']:.2f}) | {up['mean']:.2f} ({up['min']:.2f}) | {100 * pl['frac_ge_2p5']:.1f} % | "
                     f"{d['bars_all']['bed_shear']['max']:.3f} / {d['plate_stats']['bed_shear']['max']:.3f} |")
        L += ["", "Speed along the flow, 3 mm up (y from +32, upstream, to −32, downstream; every 8 mm):", "",
              "| x | " + " | ".join(f"y {y:+.0f}" for y in rec["along_flow_3mm"]["x+0"]["y_mm"][::8]) + " |",
              "|---|" + "---|" * len(rec["along_flow_3mm"]["x+0"]["y_mm"][::8])]
        for xk, pr in rec["along_flow_3mm"].items():
            L.append(f"| {xk[1:]} | " + " | ".join(f"{v:.2f}" for v in pr["speed"][::8]) + " |")
        L.append("")
    (OUT / f"three_bars_cfd{suffix}.md").write_text("\n".join(L) + "\n")

    fig, axs = plt.subplots(1, len(cases), figsize=(7.0 * len(cases), 4.4), squeeze=False)
    for ax, (name, cs) in zip(axs[0], cases):
        x, y, S = TP.plane(cs, 3.0, cs.meta.get("ch_y", 190.0))
        im = ax.pcolormesh(x, y, S, vmin=0, vmax=4.0, cmap="viridis", shading="auto")
        ax.contour(x, y, S, levels=[U_OK], colors=["#eb6834"], linewidths=1.0)
        plate, bars = three_bar_layout(3.0)
        ax.add_patch(plt.Rectangle((plate[0], plate[2]), plate[1] - plate[0], plate[3] - plate[2], fill=False, ec="w", lw=1.0))
        for b in bars:
            ax.add_patch(plt.Rectangle((b[0], b[2]), b[1] - b[0], b[3] - b[2], fill=False, ec="#eb6834", lw=1.2))
        t = np.linspace(0, 2 * math.pi, 200)
        ax.plot(37.5 * np.cos(t), 37.5 * np.sin(t), color="w", lw=0.8, ls=":")
        ax.set_xlim(-140, 140)
        ax.set_ylim(-95, 95)
        ax.set_aspect("equal")
        s = res[name]["setup"]
        up = s["upper_slot"]
        ups = (f"upper slot z {up[4]:g}–{up[5]:g}" + (f" with {len(s['upper_slot_ribs'])} ribs" if s["upper_slot_ribs"] else "") + ", ") if up else ""
        ax.set_title(f"{name} ({s['inlet_slot_mm']:.0f} mm inlet slot, {ups}Ø{s['lid_bore']['eq_d_mm']:.0f} lid bore), {res[name]['mesh']} mesh: "
                     "horizontal speed 3 mm above the powder\nthree 104 × 13 blanks 3 mm apart on "
                     "112 × 51 (orange); 2.5 m/s contour (orange line); Ø75 dotted", fontsize=9)
        ax.set_xlabel("x (mm), recoat direction")
        ax.set_ylabel("y (mm); gas flows in −y")
    fig.colorbar(im, ax=axs[0].tolist(), label="horizontal speed (m/s)", shrink=0.8)
    fig.savefig(OUT / f"three_bars_cfd_planes{suffix}.png", dpi=130, bbox_inches="tight")
    print("wrote", OUT / f"three_bars_cfd{suffix}.md")


if __name__ == "__main__":
    _args = sys.argv[1:]
    _suffix = next((a.split("=", 1)[1] for a in _args if a.startswith("--suffix=")), "")
    main([a for a in _args if not a.startswith("--suffix=")], _suffix)
