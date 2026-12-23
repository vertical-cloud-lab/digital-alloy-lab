"""Cross-flow LES over the bed (issue 503, audit item 4), written with the repo's own geometry and case writer.

The over-bed shear behind the nozzle and flow choices comes from steady k-omega SST (`fast-track/analysis/cfd/
make_case.py --kind cross --model sst`, 0.24-1.48 M cells), and the margin it gives at FT-1T3's 86 L/min is thin:
0.121 Pa peak against a 0.118 Pa powder pick-up band (estimate). A steady model of an unsteady jet gives neither the
instantaneous peaks nor how often they occur. This script writes the same geometry and boundary conditions through
the same `make_case.build()` (FT-1T3: the nozzle's Ø7 feed bore as the inlet, its plenum, 30 Ø1.5 distributor holes
and 120 x 4 mm slot, the collector's two end ports at p = 0), and changes only what was cut to fit the runner:

  - turbulence: wall-modeled LES (WALE, cube-root-volume delta; Spalding wall functions on walls) in place of SST;
  - mesh: background 'xfine' (5.1 x 7.7 x 2.6 mm, against 8 x 12 x 4 at 'medium'), so the slot jet and the bed get
    0.64 x 0.96 x 0.32 mm cells at level 3 and the distributor holes 0.16 x 0.24 x 0.08 mm at level 5; snappyHexMesh's
    cell caps raised;
  - time: pimpleFoam from rest, Courant <= 0.8, second-order backward time and LUST for momentum, 0.2 s to spin up
    the jet and 0.5 s of statistics;
  - outputs: the bed's wall shear magnitude every step (maximum and area average over the bed patch), the full bed
    shear field every 2 ms after spin-up (for how often each point exceeds the pick-up band), time averages and
    fluctuations of U, p and the wall shear, probes over the blanks, in the nozzle and the collector. Every checkpoint
    is kept (purgeWrite 0).

Not modeled here: spatter and fume (Lagrangian parcels and a scalar in the LES are the next step, as the audit says).

    python make_crossflow.py --geom <geom.py folder> --res xfine --t-end 0.7 --np 128 --out cases/crossflow/t3-xf-86
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
CFD = HERE.parents[2] / "fast-track" / "analysis" / "cfd"
sys.path.insert(0, str(CFD))
sys.path.insert(0, str(HERE.parent / "purge"))
import make_case as MC  # noqa: E402
from make_purge import constraint_types, les_files  # noqa: E402  (make_purge also adds L1-L3 to MC.RES)

TAU_BAND = 0.118      # Pa, the powder pick-up band the RANS margin was read against (estimate, ft1t3.md)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--geom", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--res", default="xfine", choices=tuple(MC.RES))
    ap.add_argument("--lpm", type=float, default=None, help="nozzle flow; default the geometry's (T3 86, Ø40 27 L/min)")
    ap.add_argument("--t-end", type=float, default=0.7)
    ap.add_argument("--avg-from", type=float, default=0.2)
    ap.add_argument("--t-write", type=float, default=0.1)
    ap.add_argument("--sample-dt", type=float, default=2e-3, help="bed shear field sampling interval after spin-up, s")
    ap.add_argument("--max-co", type=float, default=0.8)
    ap.add_argument("--np", type=int, default=128)
    a = ap.parse_args()
    g = json.loads((pathlib.Path(a.geom) / "geom.json").read_text())
    ns = argparse.Namespace(geom=a.geom, out=a.out, kind="cross", t_hot=200.0, model="sst", res=a.res, bed=None,
                            nozzle_lpm=a.lpm, purge_lpm=0.0, inlet="none", outlet="outlet", iters=10, avg_iters=0,
                            t_end=a.t_end, t_write=a.t_write, dt=1e-5, max_co=a.max_co, profile="cross",
                            transient=True, avg_from=a.avg_from)
    MC.build(ns)
    out = pathlib.Path(a.out)
    meta = json.loads((out / "case_meta.json").read_text())
    ins, vent, closed = list(meta["inlets"]), meta["outlet"], list(meta["closed"])
    walls = MC.WALLS[2:-2]
    # every port createPatch carves that is neither an inlet, the outlet nor a wall is a closed port here. The case
    # writer's 'closed' list predates the door-top vent (PR 509), so vent_door had no entry in the 0 fields and both
    # first cross-flow jobs (16479433-34) stopped at t = 0 on "Cannot find patchField entry for vent_door"
    carved = re.findall(r"name\s+(\w+);", (out / "system/createPatchDict").read_text())
    known = set(ins) | set(vent.split("|")) | set(closed) | set(walls.split("|"))
    closed += [n for n in carved if n not in known]
    meta["closed"] = closed
    # mesh: the cross profile's refinement, with the cell caps raised
    sh = out / "system/snappyHexMeshDict"
    s = sh.read_text().replace("maxLocalCells 3000000;", "maxLocalCells 30000000;").replace(
        "maxGlobalCells 6000000;", "maxGlobalCells 80000000;")
    sh.write_text(s)
    # LES fields in place of SST's (no omega)
    for k, v in les_files(closed, MC.okey(vent), ins, walls).items():
        (out / k).write_text(v)
    (out / "0/omega").unlink(missing_ok=True)
    # make_case wrote U and p with its own closed list: give any port it missed a closed-port entry (noSlip, zero gradient)
    for fld, entry in (("U", "{ type noSlip; }"), ("p", "{ type zeroGradient; }")):
        fp = out / "0" / fld
        t = fp.read_text()
        add = "".join(f"    {n} {entry}\n" for n in closed if not re.search(rf"[(|\s]{n}[|)\s]", t))
        if add:
            i = t.rindex("}")
            fp.write_text(t[:i] + add + t[i:])
    constraint_types(out)
    # schemes: unlimited gradients, LUST for momentum
    fs = out / "system/fvSchemes"
    s = fs.read_text().replace(" grad(U) cellLimited Gauss linear 1;", "").replace(
        "div(phi,U) Gauss linearUpwind grad(U);", "div(phi,U) Gauss LUST grad(U);")
    s = s.replace("default none;", "default none;\n    div(phi,k) Gauss limitedLinear 1;", 1)
    fs.write_text(s)
    fv = out / "system/fvSolution"
    s = fv.read_text().replace("nCorrectors 2;", "nCorrectors 3;")
    fv.write_text(s)
    # control: from rest, dt cap 1e-4 s, every checkpoint kept, the bed shear every step and its field every sample_dt
    cd = out / "system/controlDict"
    s = cd.read_text()
    s = s.replace("deltaT 2e-4;", "deltaT 1e-6;").replace("maxDeltaT 1e-3;", "maxDeltaT 1e-4;").replace("purgeWrite 2;", "purgeWrite 0;")
    s = s.replace("U { mean on; prime2Mean off; base time; }", "U { mean on; prime2Mean on; base time; }")
    s = s.replace("wallShearStress { mean on; prime2Mean off; base time; }", "wallShearStress { mean on; prime2Mean on; base time; }")
    fo = f"""    magTau {{ type mag; libs (fieldFunctionObjects); field wallShearStress; result magTau; writeControl writeTime; }}
    tauBedMax {{ type surfaceFieldValue; libs (fieldFunctionObjects); regionType patch; name bed; operation max; fields (magTau); writeFields false; writeControl timeStep; writeInterval 1; log false; }}
    tauBedAvg {{ type surfaceFieldValue; libs (fieldFunctionObjects); regionType patch; name bed; operation areaAverage; fields (magTau); writeFields false; writeControl timeStep; writeInterval 1; log false; }}
    bedTau {{ type surfaces; libs (sampling); timeStart {a.avg_from}; writeControl adjustableRunTime; writeInterval {a.sample_dt}; surfaceFormat raw; fields (wallShearStress); surfaces {{ bed {{ type patch; patches (bed); interpolate false; }} }} }}
    co {{ type CourantNo; libs (fieldFunctionObjects); writeControl writeTime; }}
"""
    # the mag and surface objects need the shear every step, so it is executed every step (written at write times)
    s = re.sub(r"(wallShearStress \{ type wallShearStress; libs \(fieldFunctionObjects\); patches \(bed slide\);)",
               r"\1 executeControl timeStep;", s)
    s = s.replace("    avg {", fo + "    avg {", 1)
    if "|" in vent:      # make_case's transient qOut names the outlet regex as one patch (FT-1T3): one object per port
        s = re.sub(r"    qOut \{[^\n]*\n", "".join(
            f"    qOut_{o[-1]} {{ type surfaceFieldValue; libs (fieldFunctionObjects); regionType patch; name {o}; operation sum; "
            f"fields (phi); writeFields false; writeControl timeStep; writeInterval 5; log false; }}\n" for o in vent.split("|")), s)
    cd.write_text(s)
    (out / "system/decomposeParDict").write_text(MC.hdr("dictionary", "decomposeParDict") + f"numberOfSubdomains {a.np};\nmethod scotch;\n")
    f = MC.RES[a.res]
    meta.update(hifi=dict(res=a.res, background_h_mm=[8 * f, 12 * f, 4 * f], turbulence="LES WALE, Spalding wall functions",
                          max_co=a.max_co, t_end_s=a.t_end, avg_from_s=a.avg_from, sample_dt_s=a.sample_dt, np=a.np,
                          lpm=meta.get("nozzle_lpm"), tau_band_Pa=TAU_BAND, issue=503))
    (out / "case_meta.json").write_text(json.dumps(meta, indent=1, default=float))
    print(f"hifi crossflow: {out.name}: {a.res} LES, {meta.get('nozzle_lpm')} L/min, t_end {a.t_end} s, np {a.np}")


if __name__ == "__main__":
    main()
