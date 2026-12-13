"""Heated gas cases for the coupled model: the pareto study's structured T3 chamber (pareto/gas-cfd/gcfd.py, half the
chamber with a symmetry plane, the REF nozzle as drawn) turned into buoyantSimpleFoam (OpenFOAM v2406):

  - argon as a perfect gas, Sutherland viscosity fitted to the repo's 22.6 uPa s at 25 C (Ts 144 K; 32.4 uPa s at
    200 C), Eucken conductivity (Pr 0.667), Cp 520.3 J/kg K, gravity -z;
  - the floor (the powder plane z = 0) at a temperature given face by face: the bed (plate, bars, powder and the well
    block's top, |x| <= 68, |y| <= 45.5 mm) from the solid model, the rest at the deck's temperature;
  - the nozzle and collector bodies at the thermal FE's temperatures (46 and 79 C, MK-27 as drawn);
  - the chamber's walls and roof (304, 1.9 mm) losing heat to the 25 C room through a film coefficient
    (externalWallHeatFluxTemperature), so the box gas and walls find their own temperatures;
  - the inlet at the nozzle exit's temperature (the FE's 36.4 C) and the pareto study's flow and profile;
  - the outlet (the collector's opening) a pressure outlet, so the heated gas's expansion leaves freely.

Starts from a solved isothermal case on the same mesh (U, k, omega, nut copied), as analysis/cfd/run_case.sh 'heat'.
Writes wallShearStress (Pa: the compressible solver includes the density) and wallHeatFlux (W/m2, positive into the
gas) on the floor, and their means.

  python gas_case.py write --res xcoarse --out /tmp/cpl/heat_xcoarse --from /tmp/cpl/iso_xcoarse --tbed 200
"""
from __future__ import annotations

import json
import math
import os
import pathlib
import re
import shutil
import subprocess
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
GAS = HERE.parents[2].parent / "pareto" / "gas-cfd"
sys.path.insert(0, str(GAS))
sys.path.insert(0, str(HERE))
import families as F  # noqa: E402
import gcfd  # noqa: E402
import foam_io as fio  # noqa: E402

gcfd.RES.setdefault("xfine", 1.0 / 1.96)   # one more step of the Pareto study's 1.4 ladder, for ORC's mesh study

P0 = 101325.0
T_ROOM = 298.15
BED_X, BED_Y = 68.0, 45.5          # well block footprint half-sizes, mm (136 x 91)
T_NOZ, T_COL = 273.15 + 46.0, 273.15 + 79.0
T_IN = 273.15 + 36.4
T_DECK = 273.15 + 40.0
FRUN = HERE / "frun.sh"


def hdr(cls, obj):
    return gcfd.hdr(cls, obj)


def thermo_dict():
    mu25, Ts = 2.26e-5, 144.0
    As = mu25 * (1 + Ts / 298.15) / math.sqrt(298.15)
    return hdr("dictionary", "thermophysicalProperties") + f"""thermoType
{{
    type            heRhoThermo;
    mixture         pureMixture;
    transport       sutherland;
    thermo          hConst;
    equationOfState perfectGas;
    specie          specie;
    energy          sensibleEnthalpy;
}}
mixture
{{
    specie {{ molWeight 39.948; }}
    thermodynamics {{ Cp 520.3; Hf 0; }}
    transport {{ As {As:.6g}; Ts {Ts}; }}
}}
"""


def write(res="xcoarse", out="/tmp/cpl/heat", src=None, spec=None, tbed=None, floor_T=None, lpm=None,
          h_ext=10.0, iters=600, avg=200, gravity=True, tin=T_IN, t_deck=T_DECK, walls_T=None, p0=None):
    """floor_T: callable (x_mm, y_mm) -> K for the floor faces, or None for a uniform bed at tbed (C).
    walls_T: callable (x_mm, y_mm, z_mm) -> K for the chamber's walls and lid (fixed; Q4's box model), or None for
    the 1.9 mm 304 wall with h_ext to the 25 C room outside."""
    P0 = globals()["P0"] if p0 is None else float(p0)     # absolute pressure (Pa): sea level, or Provo's 85.6 kPa
    spec = spec or (F.spec("REF", "T3", lpm=lpm) if lpm else F.spec("REF", "T3"))
    spec = dict(spec)
    spec["iters"], spec["avg"] = iters, avg
    o = pathlib.Path(out)
    if o.exists():
        shutil.rmtree(o)
    meta = gcfd.write_case(spec, str(o), res)
    if src:
        # same mesh as src: copy polyMesh to skip blockMesh, and the solved fields as the start
        shutil.copytree(pathlib.Path(src) / "constant/polyMesh", o / "constant/polyMesh")
    else:
        subprocess.run(["bash", str(FRUN), str(o), "mesh"], check=True, env={**__import__("os").environ, "NP": "1"})
    C, S = fio.patch_geometry(o, "floor")
    xm, ym = C[:, 0] * 1e3, C[:, 1] * 1e3
    if floor_T is None:
        tb = 273.15 + (200.0 if tbed is None else tbed)
        Tf = np.where((np.abs(xm) <= BED_X) & (np.abs(ym) <= BED_Y), tb, t_deck)
    else:
        Tf = np.asarray(floor_T(xm, ym), dtype=float)
    np.savez(o / "floor_geom.npz", C=C, S=S)
    files = {}
    inl = [p for p in (fio.read_boundary(o) if (o / "constant/polyMesh/boundary").exists() else {}) if p.startswith("in")]
    if walls_T is None:
        walls_bc = (f"walls {{ type externalWallHeatFluxTemperature; mode coefficient; h uniform {h_ext}; Ta uniform {T_ROOM};\n"
                    f"             thicknessLayers (0.001905); kappaLayers (16.2); kappaMethod fluidThermo; value uniform {T_ROOM + 10:.6g}; }}")
    else:
        Cw, _ = fio.patch_geometry(o, "walls")
        Tw = np.asarray(walls_T(Cw[:, 0] * 1e3, Cw[:, 1] * 1e3, Cw[:, 2] * 1e3), dtype=float)
        walls_bc = f"walls {{ type fixedValue; value {fio.nonuniform_scalar(Tw)}; }}"
    sym = "    sym { type symmetryPlane; }\n"
    walls_noz = "    nozzle { type fixedValue; value uniform %.6g; }\n    collector { type fixedValue; value uniform %.6g; }\n" % (T_NOZ, T_COL)
    files["0/T"] = hdr("volScalarField", "T") + f"""dimensions [0 0 0 1 0 0 0];
internalField uniform {tin:.6g};
boundaryField
{{
    "in.*" {{ type fixedValue; value uniform {tin:.6g}; }}
    outlet {{ type inletOutlet; inletValue uniform {tin:.6g}; value uniform {tin:.6g}; }}
    floor {{ type fixedValue; value {fio.nonuniform_scalar(Tf)}; }}
{walls_noz}    {walls_bc}
{sym}}}
"""
    files["0/p"] = hdr("volScalarField", "p") + f"""dimensions [1 -1 -2 0 0 0 0];
internalField uniform {P0};
boundaryField {{ ".*" {{ type calculated; value uniform {P0}; }}
{sym}}}
"""
    files["0/p_rgh"] = hdr("volScalarField", "p_rgh") + f"""dimensions [1 -1 -2 0 0 0 0];
internalField uniform {P0};
boundaryField
{{
    "in.*" {{ type fixedFluxPressure; value uniform {P0}; }}
    outlet {{ type prghPressure; p uniform {P0}; value uniform {P0}; }}
    "(floor|walls|nozzle|collector)" {{ type fixedFluxPressure; value uniform {P0}; }}
{sym}}}
"""
    files["0/alphat"] = hdr("volScalarField", "alphat") + f"""dimensions [1 -1 -1 0 0 0 0];
internalField uniform 0;
boundaryField
{{
    "(in.*|outlet)" {{ type calculated; value uniform 0; }}
    "(floor|walls|nozzle|collector)" {{ type compressible::alphatWallFunction; Prt 0.85; value uniform 0; }}
{sym}}}
"""
    files["constant/thermophysicalProperties"] = thermo_dict()
    gz = -9.81 if gravity else 0.0
    files["constant/g"] = hdr("uniformDimensionedVectorField", "g") + f"dimensions [0 1 -2 0 0 0 0];\nvalue (0 0 {gz});\n"
    it = iters
    files["system/controlDict"] = hdr("dictionary", "controlDict") + f"""application buoyantSimpleFoam;
startFrom latestTime;
startTime 0;
stopAt endTime;
endTime {it};
deltaT 1;
writeControl timeStep;
writeInterval {int(os.environ.get('WRITE_EVERY', it))};
purgeWrite 0;
writeFormat ascii;
writePrecision 7;
writeCompression off;
timeFormat general;
runTimeModifiable true;
functions
{{
    wallShearStress {{ type wallShearStress; libs (fieldFunctionObjects); patches (floor); writeControl writeTime; log false; }}
    wallHeatFlux {{ type wallHeatFlux; libs (fieldFunctionObjects); patches (floor walls nozzle collector); writeControl writeTime; log false; }}
    avg {{ type fieldAverage; libs (fieldFunctionObjects); timeStart {max(0, it - avg)}; writeControl writeTime;
          fields ( U {{ mean on; prime2Mean off; base time; }} T {{ mean on; prime2Mean off; base time; }}
                   p_rgh {{ mean on; prime2Mean off; base time; }} k {{ mean on; prime2Mean off; base time; }}
                   wallShearStress {{ mean on; prime2Mean off; base time; }} wallHeatFlux {{ mean on; prime2Mean off; base time; }} ); }}
    yPlus {{ type yPlus; libs (fieldFunctionObjects); writeControl writeTime; log false; }}
}}
"""
    files["system/fvSchemes"] = hdr("dictionary", "fvSchemes") + """ddtSchemes { default steadyState; }
gradSchemes { default Gauss linear; grad(U) cellLimited Gauss linear 1; grad(k) cellLimited Gauss linear 1; grad(omega) cellLimited Gauss linear 1; }
divSchemes
{
    default none;
    div(phi,U) bounded Gauss linearUpwind grad(U);
    div(phi,h) bounded Gauss limitedLinear 1;
    div(phi,K) bounded Gauss linear;
    div(phi,k) bounded Gauss limitedLinear 1;
    div(phi,omega) bounded Gauss limitedLinear 1;
    div(((rho*nuEff)*dev2(T(grad(U))))) Gauss linear;
}
laplacianSchemes { default Gauss linear limited corrected 0.5; }
interpolationSchemes { default linear; }
snGradSchemes { default limited corrected 0.5; }
wallDist { method meshWave; }
"""
    files["system/fvSolution"] = hdr("dictionary", "fvSolution") + """solvers
{
    p_rgh { solver GAMG; tolerance 1e-8; relTol 0.05; smoother GaussSeidel; }
    "(U|h|k|omega)" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-9; relTol 0.1; }
}
SIMPLE
{
    momentumPredictor yes;
    nNonOrthogonalCorrectors 0;
    residualControl { p_rgh 1e-6; U 1e-7; h 1e-7; "(k|omega)" 1e-7; }
}
relaxationFactors
{
    fields { rho 1; p_rgh 0.5; }
    equations { U 0.5; h 0.6; k 0.5; omega 0.5; }
}
"""
    for k_, v_ in files.items():
        (o / k_).write_text(v_)
    tp = o / "constant/transportProperties"
    if tp.exists():
        tp.unlink()
    # k, omega: outlet may see backflow at a pressure outlet
    for name in ("k", "omega"):
        f = o / "0" / name
        t = f.read_text()
        m = re.search(r"internalField uniform ([-+0-9.eE]+)", t)
        v0 = m.group(1)
        t = t.replace("outlet { type zeroGradient; }", f"outlet {{ type inletOutlet; inletValue uniform {v0}; value uniform {v0}; }}")
        f.write_text(t)
    u = o / "0/U"
    t = u.read_text()
    t = re.sub(r"outlet \{ type fixedValue; value uniform \([^)]*\); \}",
               "outlet { type inletOutlet; inletValue uniform (0 0 0); value uniform (0 0 0); }", t)
    u.write_text(t)
    if src:
        tl = fio.latest_time(src)
        for name in ("U", "k", "omega", "nut"):
            txt = (tl / name).read_text()
            # keep the solved internal field, take this case's boundary conditions
            new = (o / "0" / name).read_text()
            ii = txt.find("internalField")
            jj = txt.find("boundaryField")
            ni, nj = new.find("internalField"), new.find("boundaryField")
            (o / "0" / name).write_text(new[:ni] + txt[ii:jj] + new[nj:])
    info = dict(res=res, ncells=meta["ncells"], spec_lpm=spec["noz"]["lpm"], tbed=tbed, h_ext=h_ext, gravity=gravity,
                T_in=tin, T_deck=t_deck, T_noz=T_NOZ, T_col=T_COL, iters=iters, avg=avg, src=str(src) if src else None)
    (o / "heat.json").write_text(json.dumps(info, indent=1))
    return info


def floor_results(case):
    """Floor faces: centers (mm), areas, wall T, heat flux into the gas and shear (Pa) from the means."""
    o = pathlib.Path(case)
    g = np.load(o / "floor_geom.npz")
    C, S = g["C"], g["S"]
    A = np.linalg.norm(S, axis=1)
    tl = fio.latest_time(o)
    q = fio.read_patch_scalar(tl / ("wallHeatFluxMean" if (tl / "wallHeatFluxMean").exists() else "wallHeatFlux"), "floor")
    T = fio.read_patch_scalar(tl / "T", "floor")
    w = fio.read_patch_vector(tl / ("wallShearStressMean" if (tl / "wallShearStressMean").exists() else "wallShearStress"), "floor")
    tau = np.linalg.norm(np.atleast_2d(w), axis=1)
    return dict(x=C[:, 0] * 1e3, y=C[:, 1] * 1e3, A=A, T=np.broadcast_to(T, A.shape).copy(),
                q=np.broadcast_to(q, A.shape).copy(), tau=np.broadcast_to(tau, A.shape).copy())


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("write",))
    ap.add_argument("--res", default="xcoarse")
    ap.add_argument("--out", required=True)
    ap.add_argument("--from", dest="src")
    ap.add_argument("--tbed", type=float, default=200.0)
    ap.add_argument("--lpm", type=float)
    ap.add_argument("--iters", type=int, default=600)
    ap.add_argument("--no-gravity", action="store_true")
    a = ap.parse_args()
    print(write(a.res, a.out, a.src, tbed=a.tbed, lpm=a.lpm, iters=a.iters, gravity=not a.no_gravity))
