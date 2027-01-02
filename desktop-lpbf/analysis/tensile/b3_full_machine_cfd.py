"""B3 on the full machine: the cross-flow over its 112 x 51 plate before and after the lid stack of 2026-12-09 (issue #338, PR #266).

Design study only. Reads the JSON that three_bars_cfd.py wrote for each run and puts the B3 numbers side by side:
  old  three_bars_cfd.json and three_bars_cfd_fine.json: the `base` case with the Ø56 lid bore, the Ø46 drawer opening and the
       gas knife at x -32..32, y -42..-36 (the committed runs of 2026-12-09); cfd.json's `wide140` for the Ø75 control and
       the pressure drop of the 140 mm slot on that lid stack (B3 was not sampled on it)
  new  three_bars_cfd_lid88{,_fine}.json and three_bars_cfd_lid88_wide140{,_fine}.json: the same cases on the Ø88 lid bore and
       drawer opening and the knife at x -44..44, y -52..-46 (make_case.py reads them from the model)
  drawn  three_bars_cfd_lid88_drawn{,_fine}.json: `base` on the new lid stack with the upper slot as the model draws it, z 110-114
       with two ribs (make_case.py's defaults); every other run has it at z 114-118 as one window, as the runs of 2026-12-09 did
B3 is three_bars_cfd.py's g = 3 layout: the 112 x 51 plate along x, centered, with three 104 x 13 blanks 3 mm apart and 3 mm
from the plate's edges. Everything is 3 mm above the powder except the bed shear, which is on the floor. The commands that make
the runs and the JSON are in three_bars_cfd.py's docstring.

Run: /tmp/venv/bin/python desktop-lpbf/analysis/tensile/b3_full_machine_cfd.py
Writes analysis/out/tensile/b3_full_machine_cfd.md.

How much of a difference between two runs is the lid stack's: the residuals level off near 1e-3 and the fields still move from
one iteration to the next, so a run's numbers are those of its last iteration. To measure that scatter, copies of the new `base`
solutions, of the new wide140 fine one and of the old lid stack's `base` (re-run for this on both meshes) are run on, writing
every 20 iterations (200 more on the coarse mesh and for wide140, 400 for base on the fine mesh), and each written solution is
sampled as if the run had stopped there; one case at a time, as run_case.sh does it. The old case is written by make_case.py and
cfd_cases.py as they were before this change (commit 340ec1b), on today's model:
    mkdir -p /tmp/lid56/analysis/cfd /tmp/lid56/analysis/tensile && ln -sfn "$PWD/desktop-lpbf/cad" /tmp/lid56/cad
    git show 340ec1b:desktop-lpbf/analysis/cfd/make_case.py > /tmp/lid56/analysis/cfd/make_case.py
    git show 340ec1b:desktop-lpbf/analysis/tensile/cfd_cases.py > /tmp/lid56/analysis/tensile/cfd_cases.py
    export CFD_UPPER_Z=114,118 CFD_UPPER_RIBS=0
    /tmp/venv/bin/python /tmp/lid56/analysis/tensile/cfd_cases.py --case base --res coarse --iters 800 --out /tmp/cfd2/check/base_old
    desktop-lpbf/analysis/cfd/run_case.sh /tmp/cfd2/check/base_old                    # 178251 cells, as the committed run
    /tmp/venv/bin/python /tmp/lid56/analysis/tensile/cfd_cases.py --case base --res fine --iters 600 --out /tmp/cfd2/check/base_old_fine
    desktop-lpbf/analysis/cfd/run_case.sh /tmp/cfd2/check/base_old_fine map /tmp/cfd2/check/base_old   # 442611 cells
    cont() {  # cont SOLVED_CASE COPY ITERATIONS
      T=$(ls "$1" | grep -E '^[0-9]+$' | sort -n | tail -1); mkdir -p "$2"
      cp -a "$1"/constant "$1"/system "$1"/case.foam "$1"/case_meta.json "$1/$T" "$2"/
      docker run --rm --memory=4g --cpus=2 --shm-size=256m --user "$(id -u):$(id -g)" -e HOME=/tmp -e OMP_NUM_THREADS=1 \
        -e OMPI_MCA_btl_vader_single_copy_mechanism=none -e OMPI_MCA_rmaps_base_oversubscribe=1 -v "$2":/case -w /case \
        opencfd/openfoam-run:2406 bash -c "cd /case && foamDictionary -entry endTime -set $((T + $3)) system/controlDict > /dev/null &&
          foamDictionary -entry writeInterval -set 20 system/controlDict > /dev/null &&
          foamDictionary -entry purgeWrite -set 0 system/controlDict > /dev/null &&
          decomposePar -force -latestTime > log.decomposePar 2>&1 && mpirun -np 2 simpleFoam -parallel > log.simpleFoam 2>&1 &&
          reconstructPar > log.reconstructPar 2>&1 && rm -rf processor*"
    }
    cont /tmp/cfd2/check/base_old /tmp/cfd2/scatter/base_old 200; cont /tmp/cfd2/base /tmp/cfd2/scatter/base 200
    cont /tmp/cfd2/check/base_old_fine /tmp/cfd2/scatter/base_old_fine 400; cont /tmp/cfd2/base_fine /tmp/cfd2/scatter/base_fine 400
    cont /tmp/cfd2/wide140_fine /tmp/cfd2/scatter/wide140_fine 200
    /tmp/venv/bin/python desktop-lpbf/analysis/tensile/b3_full_machine_cfd.py --scatter \
        "base, coarse, old=/tmp/cfd2/scatter/base_old" "base, coarse, new=/tmp/cfd2/scatter/base" \
        "base, fine, old=/tmp/cfd2/scatter/base_old_fine" "base, fine, new=/tmp/cfd2/scatter/base_fine" \
        "wide140, fine, new=/tmp/cfd2/scatter/wide140_fine"
which also writes b3_full_machine_cfd_scatter.json; the .md then gives the range over those solutions under the table. (On
2026-12-09 the new fine copy was run as 200 and then 200 more iterations, restarting from its iteration 800.)

The upper slot as drawn, on the new lid stack (make_case.py's defaults, so without the two variables), and its scatter, added to
the JSON with --scatter-add (which keeps the runs already in it):
    unset CFD_UPPER_Z CFD_UPPER_RIBS
    /tmp/venv/bin/python desktop-lpbf/analysis/tensile/cfd_cases.py --case base --res coarse --iters 800 --out /tmp/cfd3/drawn
    desktop-lpbf/analysis/cfd/run_case.sh /tmp/cfd3/drawn                                       # 186101 cells
    /tmp/venv/bin/python desktop-lpbf/analysis/tensile/cfd_cases.py --case base --res fine --iters 600 --out /tmp/cfd3/drawn_fine
    desktop-lpbf/analysis/cfd/run_case.sh /tmp/cfd3/drawn_fine map /tmp/cfd3/drawn              # 447737 cells
    /tmp/venv/bin/python desktop-lpbf/analysis/tensile/three_bars_cfd.py --suffix=_lid88_drawn /tmp/cfd3/drawn
    /tmp/venv/bin/python desktop-lpbf/analysis/tensile/three_bars_cfd.py --suffix=_lid88_drawn_fine /tmp/cfd3/drawn_fine
    cont /tmp/cfd3/drawn /tmp/cfd3/scatter/drawn 200; cont /tmp/cfd3/drawn_fine /tmp/cfd3/scatter/drawn_fine 400
    /tmp/venv/bin/python desktop-lpbf/analysis/tensile/b3_full_machine_cfd.py --scatter-add \
        "base, coarse, new, slot as drawn=/tmp/cfd3/scatter/drawn" "base, fine, new, slot as drawn=/tmp/cfd3/scatter/drawn_fine"
"""
from __future__ import annotations

import importlib.util
import json
import pathlib
import re
import shutil
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parents[0] / "out" / "tensile"
B3 = "gap 3 mm, shift +0 mm"
TAU = 0.118                     # Pa: the top of the 63 um powder's pick-up band (Shao & Lu, gamma 5e-4 N/m; analysis/out/cfd/cfd_summary.md)

DRAWN = "base, upper slot as drawn"      # z 110-114 with two ribs; every other run has it at z 114-118, one window
RUNS = [  # label, mesh, lid stack, file, case
    ("base", "coarse", "old", "three_bars_cfd.json", "base"),
    ("base", "coarse", "new", "three_bars_cfd_lid88.json", "base"),
    ("base", "fine", "old", "three_bars_cfd_fine.json", "base"),
    ("base", "fine", "new", "three_bars_cfd_lid88_fine.json", "base"),
    ("wide140", "coarse", "old", "cfd.json", "wide140"),
    ("wide140", "coarse", "new", "three_bars_cfd_lid88_wide140.json", "wide140"),
    ("wide140", "fine", "new", "three_bars_cfd_lid88_wide140_fine.json", "wide140"),
    (DRAWN, "coarse", "new", "three_bars_cfd_lid88_drawn.json", "base"),
    (DRAWN, "fine", "new", "three_bars_cfd_lid88_drawn_fine.json", "base"),
]
STACK = {"old": "Ø56 bore, Ø46 opening, knife y -42..-36", "new": "Ø88 bore and opening, knife y -52..-46"}


def pct(x):
    """Share as a percentage: one decimal, or two where one would round a shortfall up to 100 %."""
    return f"{100 * x:.1f} %" if x == 1.0 or round(100 * x, 1) < 100.0 else f"{100 * x:.2f} %"


def mmm(s):
    return f"{s['mean']:.2f} ({s['min']:.2f}–{s['max']:.2f})"


def load():
    rows = []
    for label, mesh, stack, fn, case in RUNS:
        f = OUT / fn
        if not f.exists():
            rows.append(dict(label=label, mesh=mesh, stack=stack, file=fn, missing=True))
            continue
        rec = json.loads(f.read_text())[case]
        r = dict(label=label, mesh=mesh, stack=stack, file=fn, missing=False, cells=rec["cells"], iterations=rec["iterations"],
                 q=(rec["q_bed_lpm"], rec["q_upper_lpm"]), dp=rec["pressure_drop_Pa"])
        d75 = rec["regions"].get("Ø75 (control)") or rec["regions"]["Ø75 (today's L75)"]
        r["d75"] = d75["z3"]
        r["d75_shear_max"] = d75["bed_shear"]["max"]
        r["along"] = rec.get("along_flow_3mm")
        r["residuals"] = rec.get("residuals")
        if "three" in rec:
            g = rec["three"][B3]
            r.update(blanks=g["bars_all"]["z3"], down=g["downstream"]["z3"], plate=g["plate_stats"]["z3"],
                     shear_blanks=g["bars_all"]["bed_shear"]["max"], shear_plate=g["plate_stats"]["bed_shear"]["max"],
                     shear_plate_mean=g["plate_stats"]["bed_shear"]["mean"])
        rows.append(r)
    return rows


def table(rows):
    L = ["| Case | Mesh | Lid stack | Cells, iterations | Three blanks: mean (min–max) | Downstream blank: mean (min–max) | "
         "Share ≥ 2.5 m/s: blanks / plate | Bed shear max: blanks / plate (Pa) | Ø75 control: mean (min–max) | Pressure drop (Pa) |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        head = f"| {r['label']} ({r['q'][0]:.0f} + {r['q'][1]:.0f} L/min) " if not r["missing"] else f"| {r['label']} "
        head += f"| {r['mesh']} | {r['stack']}: {STACK[r['stack']]} "
        if r["missing"]:
            L.append(head + f"| not run (`{r['file']}` missing) | | | | | | |")
            continue
        head += f"| {r['cells']}, {r['iterations']:.0f} "
        if "blanks" in r:
            b3 = (f"| {mmm(r['blanks'])} | {mmm(r['down'])} | {pct(r['blanks']['frac_ge_2p5'])} / {pct(r['plate']['frac_ge_2p5'])} | "
                  f"{r['shear_blanks']:.3f} / {r['shear_plate']:.3f} ")
        else:
            b3 = "| not sampled | | | "
        L.append(head + b3 + f"| {mmm(r['d75'])} | {r['dp']:.0f} |")
    return L


def main():
    rows = load()
    get = {(r["label"], r["mesh"], r["stack"]): r for r in rows}
    L = ["# B3 on the full machine: the cross-flow after the lid stack of 2026-12-09", "",
         "Written by `analysis/tensile/b3_full_machine_cfd.py` (issue #338, PR #266) from the JSON of `three_bars_cfd.py`. B3 is the "
         "112 × 51 plate along x, centered, with three 104 × 13 blanks 3 mm apart and 3 mm from the plate's edges. Speeds are "
         "horizontal, 3 mm above the powder; bed shear is on the floor, against the top of the 63 µm powder's pick-up band, "
         f"{TAU} Pa. Gas flows in −y, so the downstream blank is the one at −y. Every run is on the screened layout. All but the "
         "last two rows have the upper slot at z 114–118 as one 100 mm window, as in the runs of 2026-12-09 "
         "(`CFD_UPPER_Z=114,118 CFD_UPPER_RIBS=0`); the last two, \"upper slot as drawn\", have it where the model draws it now, "
         "z 110–114 with two 5 mm ribs. Old and new differ only in the recess under the cover slide and the gas knife body. "
         "Coarse runs 800 iterations from rest; fine runs 600, started from the coarse solution.", ""]
    L += table(rows)
    L += [""]
    scf = OUT / "b3_full_machine_cfd_scatter.json"
    sc = json.loads(scf.read_text()) if scf.exists() else None
    if sc:
        old = sc.get("base, coarse, old", {}).get("snapshots", [{}])[0]
        rerun = (f" The old re-runs don't repeat the committed runs exactly: at the committed run's last iteration the coarse one "
                 f"puts the slowest point at {old['blanks']['min']:.2f} m/s, where the committed run had "
                 f"{get[('base', 'coarse', 'old')]['blanks']['min']:.2f}.") if old and not get[("base", "coarse", "old")]["missing"] else ""
        L += ["The scatter within one run: each run was continued past its end (200 more iterations on the coarse mesh and for "
              "wide140, 400 for base on the fine mesh, with either upper slot) and sampled every 20 iterations, the first solution "
              "being the run's own; the old lid stack was re-run on both meshes for this (`b3_full_machine_cfd_scatter.json`). "
              "Ranges over those solutions "
              "(the under-slide column is the mean speed over a Ø40 disc on the beam axis, 1 mm into the recess)." + rerun, ""]
        L += scatter_rows(sc)
        L += [""]
    L += SENTENCES(get, sc)
    L += DRAWN_SENTENCES(get, sc)
    L += ["", "Files: " + ", ".join(f"[`{r['file']}`]({r['file']})" for r in rows if not r["missing"]) + "; the 3 mm planes are "
          "`three_bars_cfd_planes_lid88{,_fine,_wide140,_wide140_fine,_drawn,_drawn_fine}.png`."]
    (OUT / "b3_full_machine_cfd.md").write_text("\n".join(L) + "\n")
    print("wrote", OUT / "b3_full_machine_cfd.md")


def SENTENCES(get, sc):
    """What moved and why, in plain sentences. The numbers are read from the JSON; the statements around them were written
    against the runs of 2026-12-09 (check them if the runs are redone)."""
    keys = [("base", "coarse", "old"), ("base", "coarse", "new"), ("base", "fine", "old"), ("base", "fine", "new"),
            ("wide140", "coarse", "old"), ("wide140", "coarse", "new"), ("wide140", "fine", "new")]
    need = ("base, coarse, old", "base, coarse, new", "base, fine, old", "base, fine, new", "wide140, fine, new")
    if any(get[k]["missing"] for k in keys) or not sc or any(k not in sc for k in need):
        return []
    oc, nc, of, nf, wo, wc, wf = (get[k] for k in keys)

    def vals(label, f):
        return [f(s) for s in sc[label]["snapshots"]]

    def rg(label, f, fmt="{:.2f}"):
        v = vals(label, f)
        lo, hi = fmt.format(min(v)), fmt.format(max(v))
        return lo if lo == hi else f"{lo}–{hi}"

    def mean(label, f, fmt="{:.2f}"):
        v = vals(label, f)
        return fmt.format(sum(v) / len(v))

    slow = lambda s: s["blanks"]["min"]                    # noqa: E731  (on the downstream blank's far edge)
    tau = lambda s: s["shear_plate"]                       # noqa: E731
    share_pl = lambda s: 100 * s["plate"]["frac_ge_2p5"]   # noqa: E731
    share_dn = lambda s: 100 * s["down"]["frac_ge_2p5"]    # noqa: E731
    dp = lambda s: s["dp"]                                 # noqa: E731
    ax = lambda z: (lambda s: s["axis"][z]["mean_speed"])  # noqa: E731

    def at24(r):
        a = r["along"]
        i = a["x+0"]["y_mm"].index(24.0)
        return a["x+0"]["speed"][i], 0.5 * (a["x-50"]["speed"][i] + a["x+50"]["speed"][i])
    w0, w50 = at24(wf)
    b0, b50 = at24(nf)
    res = [wf["residuals"]["tail_mean"][k] / nf["residuals"]["tail_mean"][k] for k in ("Ux", "p", "k")]
    d75 = [mean(lab, lambda s: s["d75"]["mean"]) for lab in ("base, fine, old", "base, fine, new")]
    d75 = f"{d75[0]} m/s, old and new" if d75[0] == d75[1] else f"{d75[0]} m/s old, {d75[1]} new"
    fo, fn, w = "base, fine, old", "base, fine, new", "wide140, fine, new"
    S = [
        "B3's plate and plug, like the round modules' port insert, are flush with the floor, so the module adds no walls to the "
        "gas volume; the change in the gas between old and new is the lid stack's, 106 to 127 mm above the powder.",
        "Over B3 the change is about the size of one run's own scatter: as the fine run goes on, the slowest point on the blanks "
        f"wanders over {rg(fo, slow)} m/s with the old lid stack and {rg(fn, slow)} m/s with the new (means {mean(fo, slow)} and "
        f"{mean(fn, slow)}), the plate's share at ≥ 2.5 m/s over {rg(fo, share_pl, '{:.1f}')} % and {rg(fn, share_pl, '{:.1f}')} %, "
        f"and only the plate's peak bed shear moves by more than its scatter, up about 1 % from {rg(fo, tau, '{:.3f}')} to "
        f"{rg(fn, tau, '{:.3f}')} Pa; part of that may be the mesh, since the recess and knife boxes set grid lines that run "
        "through the whole domain, so the cells over the plate are laid out differently in the two runs.",
        f"The pressure drop ({oc['dp']:.0f} Pa on the coarse mesh; {rg(fo, dp, '{:.0f}')} and {rg(fn, dp, '{:.0f}')} Pa as the fine "
        f"run goes on) and the Ø75 control on the fine mesh (its mean speed at 3 mm, averaged over each run: {d75}) don't change.",
        "What moved is the gas under the cover slide: the upper slot's jet runs along the ceiling toward the door at z 114–118, "
        "and it now spreads up into the 78 mm recess, so 1 mm into the recess, over the beam axis, the gas moves at "
        f"{rg(fn, ax('z121'))} m/s instead of {rg(fo, ax('z121'))} (fine mesh), while the jet's lower edge at z 110 slows from "
        f"{rg(fo, ax('z110'))} to {rg(fn, ax('z110'))} m/s; from z 90 down the old and new ranges overlap, and 3 mm above the "
        "powder the flow is the bed slot's jet (z 4–12), which the lid stack doesn't reach.",
        "So B3's margin is what it was, and thinner than a single run shows: on the fine mesh the slowest point, on the far edge "
        f"of the downstream blank 38–52 mm either side of its middle, averages {mean(fn, slow)} m/s and dips to "
        f"{min(vals(fn, slow)):.2f} (old: {mean(fo, slow)} and {min(vals(fo, slow)):.2f}), against the 2.5 m/s criterion, and the "
        f"plate's peak bed shear, {min(vals(fo, tau) + vals(fn, tau)):.3f}–{max(vals(fo, tau) + vals(fn, tau)):.3f} Pa in the two "
        f"runs, is at the {TAU} Pa top of the 63 µm band.",
        f"The 140 mm slot at {wf['q'][0]:.0f} + {wf['q'][1]:.0f} L/min doesn't raise B3's slowest point: its jet is fast in the middle "
        "and at its edges, and the wider slot moves the fast edges out past the blanks' ends (3 mm up at y +24 on the fine mesh, "
        f"{w0:.2f} m/s at x = 0 and {w50:.2f} at x = ±50, against {b0:.2f} and {b50:.2f} with the 120 mm slot), so the far edge "
        f"of the downstream blank falls to {rg(w, slow)} m/s and {rg(w, share_dn, '{:.1f}')} % of that blank reaches 2.5 m/s, "
        f"while the whole plate does better ({rg(w, share_pl, '{:.1f}')} %) and its peak shear drops to {rg(w, tau, '{:.3f}')} Pa; "
        f"its pressure drop is {wc['dp']:.0f} Pa on the coarse mesh ({wo['dp']:.0f} on the old lid stack) and swings over "
        f"{rg(w, dp, '{:.0f}')} Pa on the fine mesh, whose run settles less well (its Ux, p and k residuals level off "
        f"{min(res):.1f}–{max(res):.1f} times higher than base's).",
    ]
    return ["What moved and why:", ""] + [f"- {s_}" for s_ in S]


def DRAWN_SENTENCES(get, sc):
    """The upper slot as drawn against the z 114-118 runs, both on the new lid stack. As SENTENCES: the numbers are read from
    the JSON, the statements around them were written against the runs of 2026-12-09."""
    zf, zc = get[("base", "fine", "new")], get[("base", "coarse", "new")]
    df, dc = get[(DRAWN, "fine", "new")], get[(DRAWN, "coarse", "new")]
    fz, fd = "base, fine, new", "base, fine, new, slot as drawn"
    if any(r["missing"] for r in (zf, zc, df, dc)) or not sc or any(k not in sc for k in (fz, fd, "base, coarse, new, slot as drawn")):
        return []

    def vals(label, f):
        return [f(s) for s in sc[label]["snapshots"]]

    def rg(label, f, fmt="{:.2f}"):
        v = vals(label, f)
        lo, hi = fmt.format(min(v)), fmt.format(max(v))
        return lo if lo == hi else f"{lo}–{hi}"

    def mean(label, f, fmt="{:.2f}"):
        v = vals(label, f)
        return fmt.format(sum(v) / len(v))

    slow = lambda s: s["blanks"]["min"]                    # noqa: E731
    bmean = lambda s: s["blanks"]["mean"]                  # noqa: E731
    tau = lambda s: s["shear_plate"]                       # noqa: E731
    share_pl = lambda s: 100 * s["plate"]["frac_ge_2p5"]   # noqa: E731
    share_dn = lambda s: 100 * s["down"]["frac_ge_2p5"]    # noqa: E731
    d75 = lambda s: s["d75"]["mean"]                       # noqa: E731
    dp = lambda s: s["dp"]                                 # noqa: E731
    ax = lambda z: (lambda s: s["axis"][z]["mean_speed"])  # noqa: E731
    fo, dcl, zcl = "base, fine, old", "base, coarse, new, slot as drawn", "base, coarse, new"
    S = [
        "The model draws the upper slot at z 110–114 with two 5 mm ribs; the other runs have it at z 114–118 as one window. So "
        "the slot sits 4 mm lower, 6 mm under the lid instead of 2, and the same 40 L/min leaves through 90 mm of open window "
        "instead of 100.",
        "Over B3 that changes nothing beyond the scatter. On the fine mesh, over the solutions of each run (slot as drawn against "
        f"z 114–118): the three blanks average {rg(fd, bmean)} m/s against {rg(fz, bmean)}; the slowest point is {rg(fd, slow)} "
        f"against {rg(fz, slow)} (means {mean(fd, slow)} and {mean(fz, slow)}); the downstream blank reaches 2.5 m/s over "
        f"{rg(fd, share_dn, '{:.1f}')} % against {rg(fz, share_dn, '{:.1f}')} %, and the plate over {rg(fd, share_pl, '{:.1f}')} % "
        f"against {rg(fz, share_pl, '{:.1f}')} %; the plate's peak bed shear is {rg(fd, tau, '{:.3f}')} Pa against "
        f"{rg(fz, tau, '{:.3f}')}; the Ø75 control averages {rg(fd, d75)} m/s against {rg(fz, d75)}; and the pressure drop is "
        f"{rg(fd, dp, '{:.0f}')} Pa against {rg(fz, dp, '{:.0f}')}.",
        "Above the bed jet the gas follows the slot. Over the beam axis on the fine mesh, at z 110, the lowered jet's own height, "
        f"it moves at {rg(fd, ax('z110'))} m/s against {rg(fz, ax('z110'))}; 1 mm into the recess (z 121) it is slower, "
        f"{rg(fd, ax('z121'))} against {rg(fz, ax('z121'))}, though still well above the {rg(fo, ax('z121'))} of the old lid stack with the z 114–118 slot; "
        f"at z 117 the ranges overlap ({rg(fd, ax('z117'))} against {rg(fz, ax('z117'))}). On the coarse mesh the z 121 ranges "
        f"overlap: {rg(dcl, ax('z121'))} against {rg(zcl, ax('z121'))}.",
    ]
    return ["", "The upper slot as drawn:", ""] + [f"- {s_}" for s_ in S]


# ---------------------------------------------------------------------------------------------------------------- scatter
def load_tb():
    spec = importlib.util.spec_from_file_location("three_bars_cfd", HERE / "three_bars_cfd.py")
    TB = importlib.util.module_from_spec(spec)
    sys.modules["three_bars_cfd"] = TB
    spec.loader.exec_module(TB)
    return TB


def b3_metrics(TB, cs):
    """The numbers of the table, for B3 (three_bars_cfd.py's g = 3 layout, centered) and the Ø75 control, on one solution."""
    plate, bars = TB.three_bar_layout(3.0, 0.0)
    pl, al, dn = TB.stats_block(cs, [plate]), TB.stats_block(cs, bars), TB.stats_block(cs, [bars[0]])
    return dict(iteration=float(cs.time), blanks=al["z3"], down=dn["z3"], plate=pl["z3"], shear_blanks=al["bed_shear"]["max"],
                shear_plate=pl["bed_shear"]["max"], d75=TB.TP.speed_stats(cs, TB.PB.disc(37.5, 3.0)), dp=TB.TP.pressure_drop(cs),
                axis=TB.PB.window_stats(cs))   # mean speed over the beam axis (Ø40 at z 121, in the recess; Ø50 at 117, 110, 90, 60)


def scatter(specs):
    """specs: (label, case directory) pairs. Each directory is a copy of a solved case that was run on and written every few
    iterations (see the module's docstring); every written time is sampled as if it were the end of the run, through a
    directory of links that holds only that time (post.py's Case reads the latest time)."""
    TB = load_tb()
    res = {}
    with tempfile.TemporaryDirectory() as tmp:
        for label, d in specs:
            d = pathlib.Path(d).resolve()
            times = sorted((p for p in d.iterdir() if p.is_dir() and re.fullmatch(r"[0-9.]+", p.name) and float(p.name) > 0),
                           key=lambda p: float(p.name))
            snaps = []
            for t in times:
                v = pathlib.Path(tmp) / f"{label}_{t.name}"
                v.mkdir()
                for n in ("constant", "system"):
                    (v / n).symlink_to(d / n)
                (v / t.name).symlink_to(t)
                (v / "case.foam").write_text("")
                shutil.copy(d / "case_meta.json", v / "case_meta.json")
                snaps.append(b3_metrics(TB, TB.PB.Case(v)))
                s = snaps[-1]
                print(f"{label} {t.name}: blanks {s['blanks']['mean']:.4f} (min {s['blanks']['min']:.4f}), plate share "
                      f"{s['plate']['frac_ge_2p5']:.4f}, shear {s['shear_blanks']:.4f} / {s['shear_plate']:.4f}, Ø75 min {s['d75']['min']:.4f}")
            res[label] = dict(case=d.name, snapshots=snaps)
    return res


def scatter_rows(sc):
    """One row a run: the range of each number over its solutions."""
    def rng(vals, f="{:.2f}"):
        lo, hi = min(vals), max(vals)
        return f.format(lo) if f.format(lo) == f.format(hi) else f"{f.format(lo)}–{f.format(hi)}"
    L = ["| Run | Solutions (iterations) | Three blanks: mean; slowest point | Share ≥ 2.5 m/s: blanks / downstream blank / plate (%) | "
         "Bed shear max: blanks / plate (Pa) | Ø75 control: mean; min | Under the slide (z 121): mean speed | Pressure drop (Pa) |",
         "|---|---|---|---|---|---|---|---|"]
    for label, r in sc.items():
        S = r["snapshots"]
        its = [s["iteration"] for s in S]
        L.append(f"| {label} | {len(S)} ({min(its):.0f}–{max(its):.0f}) | {rng([s['blanks']['mean'] for s in S])}; "
                 f"{rng([s['blanks']['min'] for s in S])} | {rng([100 * s['blanks']['frac_ge_2p5'] for s in S], '{:.1f}')} / "
                 f"{rng([100 * s['down']['frac_ge_2p5'] for s in S], '{:.1f}')} / {rng([100 * s['plate']['frac_ge_2p5'] for s in S], '{:.1f}')} | "
                 f"{rng([s['shear_blanks'] for s in S], '{:.3f}')} / {rng([s['shear_plate'] for s in S], '{:.3f}')} | "
                 f"{rng([s['d75']['mean'] for s in S])}; {rng([s['d75']['min'] for s in S])} | "
                 f"{rng([s['axis']['z121']['mean_speed'] for s in S])} | {rng([s['dp'] for s in S], '{:.0f}')} |")
    return L


if __name__ == "__main__":
    # --scatter LABEL=DIR [LABEL=DIR ...]: sample the snapshots of continued runs into b3_full_machine_cfd_scatter.json first
    # --scatter-add LABEL=DIR ...: the same, keeping the runs already in the JSON (a label given again is replaced)
    _a = sys.argv[1:]
    if _a and _a[0] in ("--scatter", "--scatter-add"):
        _f = OUT / "b3_full_machine_cfd_scatter.json"
        _res = json.loads(_f.read_text()) if _a[0] == "--scatter-add" and _f.exists() else {}
        _res.update(scatter([tuple(x.split("=", 1)) for x in _a[1:]]))
        _f.write_text(json.dumps(_res, indent=1))
    main()
