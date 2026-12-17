"""Full-fidelity buoyant purge cases for FT-1 (issue 503), written with the repo's own geometry and case writer.

The 3.1 min purge in `fast-track/analysis/out/cfd/results.md` (R3.3) came from `make_case.py --kind buoyant` on a coarse
purge mesh (35,374 cells, 6-19 mm), laminar, at Courant up to 30, for 3.5 min of purge with the tail extrapolated. This
script writes the same physics (rhoReactingBuoyantFoam: O2, N2 and Ar, no reactions, real mixture density, gravity,
isothermal 25 C, air at rest at t = 0) through the same `make_case.build()`, and changes only what was cut to fit the
runner:

  - mesh: three background levels, L1 / L2 / L3 = 4 x 6 x 2, 2.8 x 4.2 x 1.4 and 2 x 3 x 1 mm (x, y, z; z is the
    finest because the argon/air interface is horizontal), against 12.8 x 19.2 x 6.4 mm for 'coarse'; every surface of
    the hardware refined one level; snappyHexMesh's cell caps raised;
  - turbulence: LES (WALE, cube-root-volume delta) in place of laminar, with Spalding wall functions;
  - time: Courant <= 0.9 (was 15-30), 10 min of purge (was 3.5) so 1000, 500 and 100 ppm are all reached in the run;
    second-order time (Crank-Nicolson 0.9) and LUST for momentum;
  - ports: the G9 pair as R3.3 ran it (a 40 x 40 mm diffuser low on the left wall, a 40 x 20 mm vent high on the right
    wall at the back), plus the door vent that R3.3 recommended but did not run (40 x 20 mm in the door's inner face,
    over the back right corner, inside the gasket band);
  - outputs: the box average, the exhaust, probes at the plate, under the slide, in the door's top layer and in the
    corners, every 5 steps; full fields every 30 s (kept, with every checkpoint).

Run (light, ~1 s a case):
    python desktop-lpbf/analysis/hifi/purge/make_purge.py --geom /tmp/hifi/geom/ft1 --res L2 --vent vent_high \
        --lpm 20 --t-end 600 --np 64 --out /tmp/hifi/purge/d40-L2-LH20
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
import make_case as MC  # noqa: E402

MC.RES.update({"L1": 0.5, "L2": 0.35, "L3": 0.25})
_ports = MC.ports


def ports(g):
    """The repo's four wall ports plus a door vent at the box's highest point (estimate of where a bulkhead would go)."""
    P = _ports(g)
    if isinstance(g, dict):
        x0, x1, y0, y1, z0, z1 = g["enclosure"]
        P["vent_door"] = (x1 - 75, x1 - 35, y1 - 75, y1 - 55, z1 - 1, z1 + 1)
    return P


MC.ports = ports


def les_files(meta_closed, out_patch, inlets, wall_re):
    allin = "|".join(inlets)
    f = {}
    f["constant/turbulenceProperties"] = MC.hdr("dictionary", "turbulenceProperties") + """simulationType LES;
LES
{
    model WALE;
    LESModel WALE;
    turbulence on;
    printCoeffs on;
    delta cubeRootVol;
    cubeRootVolCoeffs { deltaCoeff 1; }
}
"""
    f["0/nut"] = MC.hdr("volScalarField", "nut") + f"""dimensions [0 2 -1 0 0 0 0];
internalField uniform 0;
boundaryField
{{
    "({allin})" {{ type calculated; value uniform 0; }}
    {out_patch} {{ type calculated; value uniform 0; }}
    "({wall_re})" {{ type nutUSpaldingWallFunction; value uniform 0; }}
}}
"""
    f["0/k"] = MC.hdr("volScalarField", "k") + f"""dimensions [0 2 -2 0 0 0 0];
internalField uniform 0;
boundaryField
{{
    "({allin})" {{ type fixedValue; value uniform 0; }}
    {out_patch} {{ type inletOutlet; inletValue uniform 0; value uniform 0; }}
    "({wall_re})" {{ type zeroGradient; }}
}}
"""
    return f


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--geom", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--res", default="L2", choices=tuple(MC.RES))
    ap.add_argument("--inlet", default="purge_low")
    ap.add_argument("--vent", default="vent_high", choices=("vent_high", "vent_door", "vent_low"))
    ap.add_argument("--lpm", type=float, default=20.0)
    ap.add_argument("--t-end", type=float, default=600.0)
    ap.add_argument("--t-write", type=float, default=30.0)
    ap.add_argument("--max-co", type=float, default=0.9)
    ap.add_argument("--np", type=int, default=64)
    ap.add_argument("--laminar", action="store_true", help="laminar instead of WALE (for a model check)")
    a = ap.parse_args()
    g = json.loads((pathlib.Path(a.geom) / "geom.json").read_text())
    t3 = g.get("bed") == "t3"
    MC.PORTS = ("purge_low", "purge_high", "vent_high", "vent_low", "vent_door") + (("outlet_l", "outlet_r") if t3 else ())
    ns = argparse.Namespace(geom=a.geom, out=a.out, kind="buoyant", t_hot=200.0, model="laminar", res=a.res, bed=None,
                            nozzle_lpm=0.0, purge_lpm=a.lpm, inlet=a.inlet, outlet=a.vent, iters=10, avg_iters=0,
                            t_end=a.t_end, t_write=a.t_write, dt=0.002, max_co=a.max_co, profile="purge",
                            transient=False, avg_from=0.1)
    MC.build(ns)
    out = pathlib.Path(a.out)
    # mesh: one level of refinement at every surface (the purge profile kept 3 at the nozzle and collector), caps up
    sh = out / "system/snappyHexMeshDict"
    s = sh.read_text()
    s = re.sub(r"level \(\d (\d)\); patchInfo", "level (1 1); patchInfo", s)
    s = s.replace("maxLocalCells 3000000;", "maxLocalCells 20000000;").replace("maxGlobalCells 6000000;", "maxGlobalCells 60000000;")
    sh.write_text(s)
    # LES in place of laminar
    meta = json.loads((out / "case_meta.json").read_text())
    ins, vent = list(meta["inlets"]), meta["outlet"]
    closed = meta["closed"]
    wall_re = MC.WALLS[2:-2] + ("|" + "|".join(closed) if closed else "")
    if not a.laminar:
        for k, v in les_files(closed, vent, ins, wall_re).items():
            (out / k).write_text(v)
        at = out / "0/alphat"
        at.write_text(MC.hdr("volScalarField", "alphat") + f"""dimensions [1 -1 -1 0 0 0 0];
internalField uniform 0;
boundaryField
{{
    "({'|'.join(ins)})" {{ type calculated; value uniform 0; }}
    {vent} {{ type calculated; value uniform 0; }}
    "({wall_re})" {{ type compressible::alphatWallFunction; Prt 0.85; value uniform 0; }}
}}
""")
    # schemes: second order in time, LUST for momentum (LES); species stay bounded (limitedLinear01)
    fs = out / "system/fvSchemes"
    s = fs.read_text().replace("ddtSchemes { default Euler; }", "ddtSchemes { default CrankNicolson 0.9; }")
    s = s.replace("div(phi,U) Gauss limitedLinearV 1;", "div(phi,U) Gauss LUST grad(U);")
    s = s.replace("default none;", "default none;\n    div(phi,k) Gauss limitedLinear 1;")
    fs.write_text(s)
    fv = out / "system/fvSolution"
    s = fv.read_text().replace("nOuterCorrectors 2;", "nOuterCorrectors 2;\n    nCorrectors 3;").replace("    nCorrectors 2;\n", "")
    fv.write_text(s)
    # control: Courant 0.9, dt cap 0.05 s, probes in the door layer and the corners, checkpoints every t_write
    x0, x1, y0, y1, z0, z1 = g["enclosure"]
    zb, wt = g["zb"], g.get("wall_top", z1)
    m = 1e-3
    pts = {"plate_1mm": (0, 0, zb + 1), "plate_5mm": (0, 0, zb + 5), "door_mid": ((x0 + x1) / 2, (y0 + y1) / 2, z1 - 4),
           "door_layer": ((x0 + x1) / 2, (y0 + y1) / 2, (wt + z1) / 2), "floor_front_left": (x0 + 20, y0 + 20, z0 + 10),
           "top_front_left": (x0 + 20, y0 + 20, wt - 10), "top_back_right": (x1 - 20, y1 - 20, wt - 10),
           "mid_box": ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + wt) / 2)}
    plist = " ".join(f"({p[0] * m:.6g} {p[1] * m:.6g} {p[2] * m:.6g})" for p in pts.values())
    cd = out / "system/controlDict"
    s = cd.read_text()
    s = s.replace("maxDeltaT 0.25;", "maxDeltaT 0.05;")
    s = re.sub(r"probes \{ type probes;.*?probeLocations \((.*?)\); \}",
               lambda mm: f"probes {{ type probes; libs (sampling); writeControl timeStep; writeInterval 5; fields (O2 Ar U); probeLocations ({mm.group(1)} {plist}); }}",
               s, flags=re.S)
    s = s.replace("functions\n{", "functions\n{\n    co { type CourantNo; libs (fieldFunctionObjects); writeControl writeTime; }", 1)
    cd.write_text(s)
    (out / "system/decomposeParDict").write_text(MC.hdr("dictionary", "decomposeParDict") + f"numberOfSubdomains {a.np};\nmethod scotch;\n")
    meta.update(hifi=dict(res=a.res, background_h_mm=[8 * MC.RES[a.res], 12 * MC.RES[a.res], 4 * MC.RES[a.res]],
                          turbulence="laminar" if a.laminar else "LES WALE", max_co=a.max_co, t_end_s=a.t_end, np=a.np,
                          vent=a.vent, lpm=a.lpm, probes=pts, issue=503))
    (out / "case_meta.json").write_text(json.dumps(meta, indent=1, default=float))
    print(f"hifi: {out.name}: {a.res} LES={not a.laminar} vent={a.vent} {a.lpm} L/min np={a.np}")


if __name__ == "__main__":
    main()
