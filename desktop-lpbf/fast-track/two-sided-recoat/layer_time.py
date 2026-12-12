#!/usr/bin/env python
"""Where a layer's time goes on FT-1, and what a one-pass (two-sided) recoat would save (issue 422).

Two independent estimates:

1. By hand, from the repo's own inputs:
   - the recoat's parts from ftctl's Motion (control/ftctl/config.py: parks per bed, 40 mm/s spread, 104 mm/s
     return, 1000 mm/s2, the 30 um plate step at 5 mm/s and 0.10 s settle, the dose: the T3's 0.05 s lead, the
     Ø40's and Ø25's parked pulse and choke) timed with the supervisor's own trapezoid_time(), plus the 0.5 s of
     host overhead a layer that process/README.md section 3.3 allows;
   - the scan list at the 300 W laser's set (analysis/out/configurations: YLR-300-AC, L1v1: AlSi10Mg 258 W,
     1.25 m/s, 101 um hatch; 316L 291 W, 1.25 m/s, 72 um hatch), scaled from each build's RTC list the way
     analysis/configurations/process_model.build_times() does;
   - the plate's heat limit: a layer can't be shorter than A x E_layer / P10, where P10 is the absorbed laser heat
     that keeps the plate within +10 K, from the repo's mesh-checked thermal FE on the Ø40 and three-bar beds, with
     the block at the set point, 20 K low, or unheated (issue 388's scaling, pareto/bed-recoater/sim/thermal/out/
     thermal_scaling.json). A is the share of the laser energy the plate absorbs, 0.30 / 0.45 / 0.60.
   Layer = max(scan + recoat, heat limit). Two-sided drops the return and adds `reposition` s of moves.

2. ftctl's simulated build (control/ftctl, the supervisor and simulated machine as they are), once as written and
   once with the return stroke skipped and the spread direction swapped every layer (a subclass, below), on the
   process worker's scan programs for the three-bar build (366 layers) and the Ø40 coupons (333 of 500 layers),
   with the YLR-300-AC preset, the block at the set point or 20 K low, A 0.30 / 0.45 / 0.60. Its thermal model is
   the supervisor's lumped one with its +5 K band, not the FE's +10 K, so it shows the same mechanism by another
   route rather than the same numbers.

    python layer_time.py            # out/layer_time.csv, out/layer_time_doser.csv, out/ftctl_sim.csv, out/layer_time.md
    python layer_time.py --no-sim   # the same, reusing out/ftctl_sim.csv instead of re-running ftctl (~2 min)
"""
import csv
import json
import math
import pathlib
import sys
from dataclasses import replace

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parent                                                    # desktop-lpbf/fast-track
OUT = HERE / "out"
sys.path.insert(0, str(FT / "control"))
sys.path.insert(0, str(FT / "analysis" / "configurations"))

from ftctl.config import CHOKE_S, DOSE_S, PARKS, Config  # noqa: E402
from ftctl.supervisor import Supervisor, trapezoid_time  # noqa: E402

THERMAL = json.loads((FT.parent / "pareto" / "bed-recoater" / "sim" / "thermal" / "out" / "thermal_scaling.json")
                     .read_text())
PROCESS = FT / "analysis" / "out" / "configurations" / "process" / "process_by_laser.csv"
LASER = "L1v1"                                                      # IPG YLR-300-AC, the 300 W laser
HOST_S = 0.50                                                       # process/README.md 3.3 (estimate)
# FT-1's planned doser-line upgrade (#354, desktop-lpbf/doser-line.md: "adds ~5-7 s a layer": weigh, run the bridge,
# lay the 52 mm line in 2.6 s, run back, weigh). One-sided, the line can only be laid after the return (the return
# would push a line laid earlier off the block), so its time adds to the recoat. Two-sided, with a doser line each
# side, the cord already sits outboard of the next line when the scan starts, so the line is laid during the scan.
DOSER_S = (5.0, 7.0)
P_REF, RATE_REF = 255.0, 125.0                                      # process_model.py: the repo's lists at 255 W
# The repo's builds (process_model.BUILDS; the Ø25 from issue 388's scaling): RTC list and laser energy a layer at
# the 255 W reference set, layers of 30 um, and the bed and stage each runs on.
BUILDS = {
    "t3": dict(label="Three E8 tensile bars, FT-1 three-bar bed (11 mm)", list_s=34.3, E_J=8321.0, layers=366,
               bed="t3", stage="X-LSM150B", thermal="T3"),
    "d40": dict(label="First coupons, Ø40 bed: 3 x 10 mm + 2 x 5 mm cubes (10 mm)", list_s=3.40, E_J=746.0,
                layers=333, bed="d40", stage="X-LSM150B (FT-1) or X-LSM100B (FT-1V)", thermal="D40"),
    "d25": dict(label="Ø25 sleeve, one small load (10 mm; scaled, not run)", list_s=0.81 + 0.475 * 100 / 367,
                E_J=205.0, layers=333, bed="d25", stage="X-LSM150B", thermal="D25"),
}


def laser_set(alloy):
    for r in csv.DictReader(open(PROCESS)):
        if r["laser_id"] == LASER and r["alloy"] == alloy:
            return dict(P_W=float(r["best_power_W"]), v_m_s=float(r["best_speed_m_s"]),
                        hatch_um=float(r["best_hatch_um"]), area_rate=float(r["area_rate_mm2_s"]))
    raise KeyError(alloy)


def recoat_parts(bed, motion=None):
    """The recoat a layer, part by part, as ftctl's supervisor runs it (seconds)."""
    mo = motion or Config().for_state("FT-1", bed).motion
    d = abs(mo.park_right_x - mo.park_left_x)
    a = mo.recoater_accel
    parked = mo.choke_s is not None and mo.dose_s is not None
    return dict(
        stroke_mm=d,
        ret=trapezoid_time(d, mo.return_speed, a),
        step=trapezoid_time(mo.layer_mm, mo.piston_step_speed, mo.piston_accel) + mo.settle_s,
        dose=(mo.dose_s + mo.choke_s) if parked else mo.dose_lead_s,
        spread=trapezoid_time(d, mo.spread_speed, a),
        host=HOST_S,
    )


def by_hand(reposition_s=0.0):
    rows = []
    for key, b in BUILDS.items():
        rp = recoat_parts(b["bed"])
        th = THERMAL["P10_W"][b["thermal"]]
        on_ref = b["E_J"] / P_REF
        overhead = b["list_s"] - on_ref
        for alloy in ("AlSi10Mg", "316L"):
            ls = laser_set(alloy)
            t_on = on_ref * RATE_REF / ls["area_rate"]
            lst = t_on + overhead
            E = ls["P_W"] * t_on
            one = rp["ret"] + rp["step"] + rp["dose"] + rp["spread"] + rp["host"]
            two = one - rp["ret"] + reposition_s
            for heat, P10 in (("block at set point", th["setpoint"]), ("block 20 K low", th["minus20K"]),
                              ("block unheated", th["cold"])):
                for A in (0.30, 0.45, 0.60):
                    lim = A * E / P10
                    l1, l2 = max(lst + one, lim), max(lst + two, lim)
                    n = b["layers"]
                    rows.append(dict(
                        build=key, label=b["label"], alloy=alloy, heat=heat, A=A, layers=n,
                        stroke_mm=round(rp["stroke_mm"], 1), return_s=round(rp["ret"], 2),
                        step_s=round(rp["step"], 2), dose_s=round(rp["dose"], 2), spread_s=round(rp["spread"], 2),
                        host_s=rp["host"], recoat_one_s=round(one, 2), recoat_two_s=round(two, 2),
                        scan_s=round(lst, 2), E_layer_J=round(E, 0), P10_W=round(P10, 1),
                        heat_limit_s=round(lim, 2), layer_one_s=round(l1, 2), layer_two_s=round(l2, 2),
                        dwell_one_s=round(l1 - lst - one, 2), recoat_share_one=round(one / l1, 3),
                        return_share_one=round(rp["ret"] / l1, 3),
                        build_one_h=round(n * l1 / 3600, 2), build_two_h=round(n * l2 / 3600, 2),
                        saved_min=round(n * (l1 - l2) / 60, 1), paced_by="scan + recoat" if lst + one >= lim else "heat",
                        reposition_s=reposition_s))
    return rows


def rng(a, b, fmt):
    """'a-b', or one value when both ends print the same."""
    x, y = format(a, fmt), format(b, fmt)
    return x if x == y else f"{x}-{y}"


def doser_rows():
    """The three-bar build with #354's doser line instead of the pulsed hopper: one-sided (return, step, the doser's
    5-7 s, spread) against two-sided with a doser line each side (step and spread; the line laid during the scan)."""
    rows = []
    b = BUILDS["t3"]
    rp = recoat_parts("t3")
    th = THERMAL["P10_W"][b["thermal"]]
    on_ref = b["E_J"] / P_REF
    overhead = b["list_s"] - on_ref
    n = b["layers"]
    for alloy in ("AlSi10Mg", "316L"):
        ls = laser_set(alloy)
        t_on = on_ref * RATE_REF / ls["area_rate"]
        lst = t_on + overhead
        E = ls["P_W"] * t_on
        two = rp["step"] + rp["spread"] + rp["host"]
        for heat, P10 in (("block at set point", th["setpoint"]), ("block 20 K low", th["minus20K"]),
                          ("block unheated", th["cold"])):
            for A in (0.30, 0.45, 0.60):
                lim = A * E / P10
                l2 = max(lst + two, lim)
                one = [rp["ret"] + rp["step"] + d + rp["spread"] + rp["host"] for d in DOSER_S]
                l1 = [max(lst + o, lim) for o in one]
                rows.append(dict(build="t3", alloy=alloy, heat=heat, A=A, scan_s=round(lst, 2),
                                 recoat_one_s=rng(*one, ".1f"), recoat_two_s=round(two, 2),
                                 heat_limit_s=round(lim, 2), layer_one_s=rng(*l1, ".1f"),
                                 layer_two_s=round(l2, 2), build_one_h=rng(n * l1[0] / 3600, n * l1[1] / 3600, ".2f"),
                                 build_two_h=round(n * l2 / 3600, 2),
                                 saved_min=rng(n * (l1[0] - l2) / 60, n * (l1[1] - l2) / 60, ".0f"),
                                 paced_by_one="heat" if lst + one[0] < lim else "scan + recoat"))
    return rows


# ---------------------------------------------------------------------------------------------- ftctl, both ways
class TwoSided(Supervisor):
    """The supervisor as written, except: no return stroke (the hopper stays where the last spread left it), and
    each spread runs to the other park, so the strokes alternate direction. The dose, the step, the spread speed,
    the camera and the dwell rule are unchanged."""

    def move(self, ax, target, speed=None, accel=None):
        from ftctl.states import S
        if ax is self.m.recoater and self.sm.state == S.RECOAT_RETURN:
            return 0.0
        return super().move(ax, target, speed, accel)

    def spread(self, why="", state=True):
        t = super().spread(why, state)
        mo = self.cfg.motion
        self.cfg = replace(self.cfg, motion=replace(mo, park_left_x=mo.park_right_x, park_right_x=mo.park_left_x))
        return t


def simulate(state, bed, program, layers, block_offset, A, two_sided, out_dir):
    import tempfile
    from ftctl.clock import SimClock
    from ftctl.hw.sim import make_sim_machine
    from ftctl.lasers import preset
    from ftctl.logger import BuildLog
    from ftctl.scanprog import load_npz
    cfg = Config().for_state(state, bed)
    cfg.laser = preset("ylr-300-ac")
    cfg = replace(cfg, thermal=replace(cfg.thermal, block_offset_K=block_offset, absorptivity=A))
    prog = load_npz(program)
    clock = SimClock(speed=0)
    m = make_sim_machine(cfg, clock, prog.timing(), seed=1)
    log = BuildLog(pathlib.Path(tempfile.mkdtemp(dir=out_dir)), clock, "run")
    sup = (TwoSided if two_sided else Supervisor)(m, cfg, prog, log, clock)
    s = sup.run(list(range(layers)), startup=True, finish=False)
    if s["result"] != "complete":
        raise RuntimeError(json.dumps(s.get("fault")))
    return dict(build_h=s["times_s"]["build_s"] / 3600, period_s=s["layer_period_s"]["mean"],
                scan_s=s["scan_s"]["mean"], recoat_s=s["recoat_s"]["mean"], dwell_s=s["dwell_s"]["mean"],
                plate_max_C=s["sim"]["plate_max_C"])


def ftctl_runs():
    import tempfile
    progs = {"t3": FT / "process" / "out" / "build_t3_three_bars_11mm.npz",
             "d40": FT / "process" / "out" / "build_first_coupons_15mm.npz"}
    tmp = tempfile.mkdtemp(prefix="ftctl-two-sided-")
    rows = []
    for state, bed, n in (("FT-1", "t3", 366), ("FT-1", "d40", 333), ("FT-1V", "d40", 333)):
        for off in (0.0, -20.0):
            for A in (0.30, 0.45, 0.60):
                r1 = simulate(state, bed, str(progs[bed]), n, off, A, False, tmp)
                r2 = simulate(state, bed, str(progs[bed]), n, off, A, True, tmp)
                rows.append(dict(state=state, bed=bed, layers=n, block_offset_K=off, A=A,
                                 **{f"one_{k}": round(v, 3) for k, v in r1.items()},
                                 **{f"two_{k}": round(v, 3) for k, v in r2.items()},
                                 saved_min=round((r1["build_h"] - r2["build_h"]) * 60, 1)))
                print(state, bed, off, A, rows[-1]["one_build_h"], rows[-1]["two_build_h"], rows[-1]["saved_min"],
                      flush=True)
    return rows


def write(rows, name, cols=None):
    OUT.mkdir(exist_ok=True)
    cols = cols or list(rows[0])
    with open(OUT / f"{name}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def md_tables(rows, sims, doser=None):
    L = ["# Layer time, one-sided against two-sided recoat (issue 422)", "",
         "Written by `layer_time.py`. Times in seconds a layer unless marked. The scan is the RTC list at the 300 W "
         "laser's set (YLR-300-AC). The heat limit is A × E / P10 (the repo's thermal FE, +10 K band). "
         "Two-sided = the same recoat without the return stroke.", ""]
    L += ["## The recoat, part by part (ftctl's sequence)", "",
          "| Bed | Stroke (mm) | Return | Plate step | Dose | Spread at 40 mm/s | Host | Recoat, one-sided | Two-sided |",
          "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    seen = set()
    for r in rows:
        if r["build"] in seen:
            continue
        seen.add(r["build"])
        L.append(f"| {r['build']} | {r['stroke_mm']} | {r['return_s']:.2f} | {r['step_s']:.2f} | {r['dose_s']:.2f} | "
                 f"{r['spread_s']:.2f} | {r['host_s']:.2f} | {r['recoat_one_s']:.2f} | {r['recoat_two_s']:.2f} |")
    L += ["", "## Per layer and per build", "",
          "| Build | Alloy | Plate heat | A | Scan | Recoat (one / two) | Heat limit | Layer, one-sided | Layer, two-sided | "
          "Recoat share | Return share | Paced by | Build, one-sided (h) | Two-sided (h) | Saved (min) |",
          "|---|---|---|---:|---:|---|---:|---:|---:|---:|---:|---|---:|---:|---:|"]
    for r in rows:
        L.append(f"| {r['build']} | {r['alloy']} | {r['heat']} | {r['A']:.2f} | {r['scan_s']:.1f} | "
                 f"{r['recoat_one_s']:.2f} / {r['recoat_two_s']:.2f} | {r['heat_limit_s']:.1f} | {r['layer_one_s']:.1f} | "
                 f"{r['layer_two_s']:.1f} | {r['recoat_share_one']:.0%} | {r['return_share_one']:.1%} | {r['paced_by']} | "
                 f"{r['build_one_h']:.2f} | {r['build_two_h']:.2f} | {r['saved_min']:.1f} |")
    L += ["", "## Best case a build (the most a one-pass layer saves across the cases above)", "",
          "| Build | Most saved (min) | Most saved (h) | Cases paced by the scan and recoat (of 18) |", "|---|---:|---:|---:|"]
    for key in BUILDS:
        rs = [r for r in rows if r["build"] == key]
        best = max(r["saved_min"] for r in rs)
        k = sum(r["paced_by"] != "heat" for r in rs)
        L.append(f"| {key} | {best:.1f} | {best / 60:.2f} | {k} |")
    if doser:
        L += ["", "## With FT-1's planned doser line (#354), three-bar build", "",
              "One-sided: return, step, the doser's 5-7 s (weigh, bridge, 52 mm line, weigh), spread. Two-sided: a "
              "doser line each side, laid during the scan, so the recoat is the step and the spread.", "",
              "| Alloy | Plate heat | A | Scan | Recoat (one / two) | Heat limit | Layer, one-sided | Layer, two-sided | "
              "Build, one-sided (h) | Two-sided (h) | Saved (min) |",
              "|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|"]
        for r in doser:
            L.append(f"| {r['alloy']} | {r['heat']} | {r['A']:.2f} | {r['scan_s']:.1f} | {r['recoat_one_s']} / "
                     f"{r['recoat_two_s']:.2f} | {r['heat_limit_s']:.1f} | {r['layer_one_s']} | {r['layer_two_s']:.1f} | "
                     f"{r['build_one_h']} | {r['build_two_h']:.2f} | {r['saved_min']} |")
    if sims:
        L += ["", "## ftctl's simulated build, as written and with the return skipped", "",
              "The supervisor and simulated machine as they are (lumped thermal model, +5 K dwell band), AlSi10Mg scan "
              "programs, YLR-300-AC preset. Means a layer.", "",
              "| State | Bed | Block offset (K) | A | Period, one-sided | Recoat | Dwell | Period, two-sided | Recoat | "
              "Dwell | Build, one-sided (h) | Two-sided (h) | Saved (min) |",
              "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for s in sims:
            L.append(f"| {s['state']} | {s['bed']} | {s['block_offset_K']:g} | {s['A']:.2f} | {s['one_period_s']:.1f} | "
                     f"{s['one_recoat_s']:.2f} | {s['one_dwell_s']:.1f} | {s['two_period_s']:.1f} | {s['two_recoat_s']:.2f} | "
                     f"{s['two_dwell_s']:.1f} | {s['one_build_h']:.2f} | {s['two_build_h']:.2f} | {s['saved_min']:.1f} |")
    (OUT / "layer_time.md").write_text("\n".join(L) + "\n")


def read_sims():
    """The last ftctl runs (out/ftctl_sim.csv), for --no-sim."""
    f = OUT / "ftctl_sim.csv"
    if not f.exists():
        return []
    out = []
    for r in csv.DictReader(open(f)):
        out.append({k: (v if k in ("state", "bed") else float(v)) for k, v in r.items()})
    return out


if __name__ == "__main__":
    rows = by_hand()
    write(rows, "layer_time")
    doser = doser_rows()
    write(doser, "layer_time_doser")
    if "--no-sim" in sys.argv:
        sims = read_sims()
    else:
        sims = ftctl_runs()
        write(sims, "ftctl_sim")
    md_tables(rows, sims, doser)
    print((OUT / "layer_time.md").read_text()[:6000])
