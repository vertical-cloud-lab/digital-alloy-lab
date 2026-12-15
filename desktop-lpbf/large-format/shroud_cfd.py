"""2D CFD of the bridge's traveling inert-gas shroud: how much enclosure gas reaches the melt (issue 441).

The section is taken across the 400 mm strip that the heads lase, along the gantry's travel. A slot in the leading
skirt blows argon across the strip, a slot in the trailing skirt draws it off, and both skirts ride a gap g above
the powder. Around the shroud is the enclosure's argon, which holds more oxygen than the shroud's supply. A passive
scalar s marks enclosure gas: s = 1 in the enclosure, s = 0 in the supply. The oxygen near the melt is then
O2 = O2_supply + s (O2_enclosure - O2_supply), which replaces powder_gas.py's assumed 10-30 % entrainment.

The shroud moves with the gantry, supply side first, so in its frame the powder slides under it from the supply
side to the suction side at the gantry's speed v_g. Of the two pass directions this is the worse one: the moving
powder drags enclosure gas in under the supply skirt, beneath the jet.

The solver set-up follows the repo's gas CFD (../pareto/gas-cfd/gcfd.py, PR 397): OpenFOAM v2406 in Docker,
simpleFoam with k-omega SST, run by ../pareto/gas-cfd/grun.sh. The scalar is solved each iteration by the
scalarTransport function object, with laminar and turbulent Schmidt numbers of 0.7 (estimate for O2 in argon).

The supply matches powder_gas.py's per-head cross-flow: 552 L/min across a 400 mm wide field, which is
0.023 m^3/s per meter of slot, here an 8 mm slot at 2.9 m/s. The outlet draws (1 + beta) times the supply.

    python shroud_cfd.py run-all        # writes, meshes and solves the case matrix in /tmp/shroud_cfd, then post
    python shroud_cfd.py post           # tables, JSON and figure from the finished cases
Writes out/gas/shroud_cfd.md, shroud_cfd.json and fig_shroud_cfd.png.
"""
import json
import math
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "gas"
RUNS = Path("/tmp/shroud_cfd")
GRUN = HERE.parent / "pareto" / "gas-cfd" / "grun.sh"

NU = 1.36e-5            # m^2/s, argon at about 20 C (rho 1.66 kg/m^3, mu 22.6 uPa s)
SC, SCT = 0.7, 0.7      # laminar and turbulent Schmidt numbers for O2 in argon (estimate)
Q_PER_M = 552.4 / 60 / 1000 / 0.4   # m^3/s per m of slot: powder_gas.py's 552 L/min per 400 mm head
H_IN, H_OUT = 8.0, 30.0             # mm: supply slot and suction slot heights
A_IN = 225.0                        # mm: half width of the shroud's inside (the 400 mm strip plus 25 mm a side)
T_SKIRT, H_HOOD, T_TOP = 10.0, 150.0, 10.0
X_FAR, Y_TOP = 700.0, 500.0         # mm: the enclosure region modeled around the shroud
O2_SUPPLY = 5.0                     # ppm, as powder_gas.py
O2_ENCLOSURE = (100.0, 1000.0)      # ppm, as powder_gas.py
ITERS, AVG = 4000, 1500
ARGON_USD_M3 = 16.0                 # industrial argon per standard m^3 (issue 426, as powder_gas.py)

CASES = [  # id, gap (mm), beta (outlet over supply, minus 1), gantry speed (m/s), mesh factor,
           # purge out of the supply skirt's underside (share of the supply), jet speed factor
    ("g5", 5.0, 0.0, 0.01, 1.0, 0.0, 1.0),
    ("g3", 3.0, 0.0, 0.01, 1.0, 0.0, 1.0),
    ("g10", 10.0, 0.0, 0.01, 1.0, 0.0, 1.0),
    ("g5_spill20", 5.0, -0.2, 0.01, 1.0, 0.0, 1.0),
    ("g5_draw20", 5.0, 0.2, 0.01, 1.0, 0.0, 1.0),
    ("g5_v100", 5.0, 0.0, 0.1, 1.0, 0.0, 1.0),
    ("g5_fine", 5.0, 0.0, 0.01, 1.5, 0.0, 1.0),
    ("g5_spill10", 5.0, -0.1, 0.01, 1.0, 0.0, 1.0),
    ("g5_purge10", 5.0, 0.0, 0.01, 1.0, 0.1, 1.0),
    ("g3_spill10", 3.0, -0.1, 0.01, 1.0, 0.0, 1.0),
    ("g3_jet15", 3.0, 0.0, 0.01, 1.0, 0.0, 1.5),
    ("g5_spill20_fine", 5.0, -0.2, 0.01, 1.5, 0.0, 1.0),
    ("g3_jet15_purge10", 3.0, 0.0, 0.01, 1.0, 0.1, 1.5),
    ("g3_jet15_purge10_fine", 3.0, 0.0, 0.01, 1.5, 0.1, 1.5),
    ("g5_fine2", 5.0, 0.0, 0.01, 2.0, 0.0, 1.0),
]


def hdr(cls, obj):
    return ("FoamFile\n{\n    version 2.0;\n    format ascii;\n    class " + cls + ";\n    object " + obj
            + ";\n}\n")


def layout(gap, f=1.0):
    xb = [-X_FAR, -A_IN - T_SKIRT, -A_IN, A_IN, A_IN + T_SKIRT, X_FAR]
    yb = [0.0, gap, gap + H_IN, gap + H_OUT, H_HOOD, H_HOOD + T_TOP, Y_TOP]
    # cells and expansion (last/first) per column and row
    nx = [(70, 0.08), (8, 1.0), (300, 1.0), (8, 1.0), (70, 12.5)]
    ny = [(max(8, int(round(gap / 0.4))), 1.0), (16, 1.0), (22, 3.0), (40, 4.0), (5, 1.0), (40, 8.0)]
    nx = [(int(round(n * f)), g) for n, g in nx]
    ny = [(int(round(n * f)), g) for n, g in ny]
    solid = {(1, 1), (1, 2), (1, 3), (1, 4), (3, 1), (3, 2), (3, 3), (3, 4), (2, 4)}
    return xb, yb, nx, ny, solid


def blockmesh(gap, f=1.0, purge=False):
    xb, yb, nx, ny, solid = layout(gap, f)
    NI, NJ = len(xb), len(yb)
    vid = lambda i, j, k: k * NI * NJ + j * NI + i
    verts = [f"    ({xb[i]:.6g} {yb[j]:.6g} {z:.6g})" for z in (0.0, 1.0) for j in range(NJ) for i in range(NI)]
    blocks, patches = [], {"bed": [], "inlet": [], "outlet": [], "shroud": [], "open": [], "frontAndBack": []}
    if purge:
        patches["purge"] = []
    ncells = 0
    for j in range(NJ - 1):
        for i in range(NI - 1):
            if (i, j) in solid:
                continue
            v = [vid(i, j, 0), vid(i + 1, j, 0), vid(i + 1, j + 1, 0), vid(i, j + 1, 0),
                 vid(i, j, 1), vid(i + 1, j, 1), vid(i + 1, j + 1, 1), vid(i, j + 1, 1)]
            blocks.append(f"    hex ({' '.join(map(str, v))}) ({nx[i][0]} {ny[j][0]} 1) "
                          f"simpleGrading ({nx[i][1]:.6g} {ny[j][1]:.6g} 1)")
            ncells += nx[i][0] * ny[j][0]
            faces = {"xmin": (v[0], v[4], v[7], v[3]), "xmax": (v[1], v[2], v[6], v[5]),
                     "ymin": (v[0], v[1], v[5], v[4]), "ymax": (v[3], v[7], v[6], v[2])}
            nb = {"xmin": (i - 1, j), "xmax": (i + 1, j), "ymin": (i, j - 1), "ymax": (i, j + 1)}
            for side, (ii, jj) in nb.items():
                if ii < 0 or ii >= NI - 1 or jj >= NJ - 1:
                    name = "open"
                elif jj < 0:
                    name = "bed"
                elif (ii, jj) in solid:
                    if side == "xmin" and (i, j) == (2, 1):
                        name = "inlet"
                    elif side == "xmax" and (i, j) in ((2, 1), (2, 2)):
                        name = "outlet"
                    elif purge and side == "ymax" and (i, j) == (1, 0):
                        name = "purge"
                    else:
                        name = "shroud"
                else:
                    continue
                patches[name].append(faces[side])
            patches["frontAndBack"] += [(v[0], v[3], v[2], v[1]), (v[4], v[5], v[6], v[7])]
    types = {"bed": "wall", "inlet": "patch", "outlet": "patch", "shroud": "wall", "open": "patch",
             "frontAndBack": "empty", "purge": "patch"}
    pb = []
    for name, fl in patches.items():
        pb.append(f"    {name}\n    {{\n        type {types[name]};\n        faces\n        (\n"
                  + "\n".join(f"            ({' '.join(map(str, f))})" for f in fl) + "\n        );\n    }")
    txt = (hdr("dictionary", "blockMeshDict") + "convertToMeters 0.001;\nvertices\n(\n" + "\n".join(verts)
           + "\n);\nblocks\n(\n" + "\n".join(blocks) + "\n);\nedges ();\nboundary\n(\n" + "\n".join(pb)
           + "\n);\nmergePatchPairs ();\n")
    return txt, ncells


def write_case(cid, gap, beta, vg, out, f=1.0, purge=0.0, jet=1.0):
    o = Path(out)
    for d in ("system", "constant", "0"):
        (o / d).mkdir(parents=True, exist_ok=True)
    bm, ncells = blockmesh(gap, f, purge > 0)
    (o / "system" / "blockMeshDict").write_text(bm)
    q_in = jet * Q_PER_M
    u_in = q_in / (H_IN * 1e-3)
    u_out = (1 + beta) * q_in / (H_OUT * 1e-3)
    u_purge = purge * q_in / (T_SKIRT * 1e-3)   # downward, out of the skirt's 10 mm underside
    tu, lm = 0.05, 0.07 * H_IN * 1e-3
    k_in = 1.5 * (tu * u_in) ** 2
    w_in = math.sqrt(k_in) / (0.09 ** 0.25 * lm)
    k0, w0 = 1e-5, 10.0
    pU = f"    purge {{ type fixedValue; value uniform (0 {-u_purge:.6g} 0); }}\n" if purge > 0 else ""
    pZ = "    purge { type zeroGradient; }\n" if purge > 0 else ""
    pS0 = "    purge { type fixedValue; value uniform 0; }\n" if purge > 0 else ""
    pNut = "    purge { type calculated; value uniform 0; }\n" if purge > 0 else ""
    F = {}
    F["0/U"] = hdr("volVectorField", "U") + f"""dimensions [0 1 -1 0 0 0 0];
internalField uniform (0 0 0);
boundaryField
{{
    inlet {{ type fixedValue; value uniform ({u_in:.6g} 0 0); }}
    outlet {{ type fixedValue; value uniform ({u_out:.6g} 0 0); }}
{pU}
    bed {{ type fixedValue; value uniform ({vg:.6g} 0 0); }}
    shroud {{ type noSlip; }}
    open {{ type pressureInletOutletVelocity; value uniform (0 0 0); }}
    frontAndBack {{ type empty; }}
}}
"""
    F["0/p"] = hdr("volScalarField", "p") + """dimensions [0 2 -2 0 0 0 0];
internalField uniform 0;
boundaryField
{
    "(inlet|outlet|bed|shroud)" { type zeroGradient; }
    open { type totalPressure; p0 uniform 0; value uniform 0; }
    frontAndBack { type empty; }
""" + pZ + "}\n"
    for name, val0, inbc, wall, dim in (
            ("k", k0, f"turbulentIntensityKineticEnergyInlet; intensity {tu}; value uniform {k_in:.4g}",
             "kqRWallFunction", "[0 2 -2 0 0 0 0]"),
            ("omega", w0, f"turbulentMixingLengthFrequencyInlet; mixingLength {lm:.4g}; value uniform {w_in:.4g}",
             "omegaWallFunction", "[0 0 -1 0 0 0 0]")):
        F[f"0/{name}"] = hdr("volScalarField", name) + f"""dimensions {dim};
internalField uniform {val0:.4g};
boundaryField
{{
    "(inlet|purge)" {{ type {inbc}; }}
    outlet {{ type zeroGradient; }}
    "(bed|shroud)" {{ type {wall}; value uniform {val0:.4g}; }}
    open {{ type inletOutlet; inletValue uniform {val0:.4g}; value uniform {val0:.4g}; }}
    frontAndBack {{ type empty; }}
}}
"""
    F["0/nut"] = hdr("volScalarField", "nut") + """dimensions [0 2 -1 0 0 0 0];
internalField uniform 0;
boundaryField
{
    "(inlet|outlet|open|purge)" { type calculated; value uniform 0; }
    "(bed|shroud)" { type nutLowReWallFunction; value uniform 0; }
    frontAndBack { type empty; }
}
"""
    F["0/s"] = hdr("volScalarField", "s") + """dimensions [0 0 0 0 0 0 0];
internalField uniform 1;
boundaryField
{
    "(inlet|purge)" { type fixedValue; value uniform 0; }
    "(outlet|bed|shroud)" { type zeroGradient; }
    open { type inletOutlet; inletValue uniform 1; value uniform 1; }
    frontAndBack { type empty; }
}
"""
    F["constant/transportProperties"] = hdr("dictionary", "transportProperties") + f"transportModel Newtonian;\nnu {NU};\n"
    F["constant/turbulenceProperties"] = hdr("dictionary", "turbulenceProperties") + \
        "simulationType RAS;\nRAS\n{\n    RASModel kOmegaSST;\n    turbulence on;\n    printCoeffs on;\n}\n"
    F["system/controlDict"] = hdr("dictionary", "controlDict") + f"""application simpleFoam;
startFrom latestTime;
startTime 0;
stopAt endTime;
endTime {ITERS};
deltaT 1;
writeControl timeStep;
writeInterval {ITERS};
purgeWrite 0;
writeFormat ascii;
writePrecision 7;
writeCompression off;
timeFormat general;
runTimeModifiable true;
functions
{{
    s {{ type scalarTransport; libs (solverFunctionObjects); field s; schemesField s; nCorr 1;
        alphaD {1 / SC:.4g}; alphaDt {1 / SCT:.4g}; writeControl writeTime; }}
    avg {{ type fieldAverage; libs (fieldFunctionObjects); timeStart {ITERS - AVG}; writeControl writeTime;
          fields ( U {{ mean on; prime2Mean off; base time; }} s {{ mean on; prime2Mean off; base time; }} ); }}
    sOut {{ type surfaceFieldValue; libs (fieldFunctionObjects); regionType patch; name outlet; operation areaAverage;
           fields (s); writeFields false; writeControl timeStep; writeInterval 50; log false; }}
}}
"""
    F["system/fvSchemes"] = hdr("dictionary", "fvSchemes") + """ddtSchemes { default steadyState; }
gradSchemes { default Gauss linear; grad(U) cellLimited Gauss linear 1; grad(k) cellLimited Gauss linear 1; grad(omega) cellLimited Gauss linear 1; }
divSchemes
{
    default none;
    div(phi,U) bounded Gauss linearUpwind grad(U);
    div(phi,k) bounded Gauss limitedLinear 1;
    div(phi,omega) bounded Gauss limitedLinear 1;
    div(phi,s) bounded Gauss limitedLinear01 1;
    div((nuEff*dev2(T(grad(U))))) Gauss linear;
}
laplacianSchemes { default Gauss linear limited corrected 0.5; }
interpolationSchemes { default linear; }
snGradSchemes { default limited corrected 0.5; }
wallDist { method meshWave; }
"""
    F["system/fvSolution"] = hdr("dictionary", "fvSolution") + """solvers
{
    p { solver GAMG; tolerance 1e-8; relTol 0.05; smoother GaussSeidel; }
    "(U|k|omega|s)" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-9; relTol 0.1; }
}
SIMPLE
{
    nNonOrthogonalCorrectors 0;
    consistent no;
    residualControl { p 1e-6; U 1e-7; "(k|omega)" 1e-7; }
}
relaxationFactors
{
    fields { p 0.3; }
    equations { U 0.7; k 0.7; omega 0.7; s 0.9; }
}
"""
    F["system/decomposeParDict"] = hdr("dictionary", "decomposeParDict") + "numberOfSubdomains 2;\nmethod scotch;\n"
    for k, v in F.items():
        (o / k).write_text(v)
    meta = dict(id=cid, gap_mm=gap, beta=beta, vg_m_s=vg, mesh_factor=f, purge_share=purge, jet_factor=jet,
                u_in=u_in, u_out=u_out, u_purge=u_purge, ncells=ncells, q_in_m3_s_per_m=q_in, iters=ITERS, avg=AVG)
    (o / "case.json").write_text(json.dumps(meta, indent=1))
    return meta


# ------------------------------------------------------------------------------------------------- post
def read_internal(path):
    txt = Path(path).read_text()
    m = re.search(r"internalField\s+nonuniform\s+List<(\w+)>\s*(\d+)\s*\(", txt)
    if not m:
        m2 = re.search(r"internalField\s+uniform\s+([^;]+);", txt)
        raise ValueError(f"{path}: uniform field {m2.group(1) if m2 else '?'}")
    n, body = int(m.group(2)), txt[m.end():]
    if m.group(1) == "scalar":
        return np.array(body.split(None, n)[:n], dtype=float)
    vals = re.findall(r"\(([^()]+)\)", body[: body.index("\n)\n") + 1])[:n]
    return np.array([list(map(float, v.split())) for v in vals])


def last_time(case):
    ts = [float(p.name) for p in Path(case).iterdir() if re.fullmatch(r"\d+(\.\d+)?", p.name) and p.name != "0"]
    t = max(ts)
    return Path(case) / (str(int(t)) if t == int(t) else str(t))


def residual_tail(case):
    log = Path(case) / "log.simpleFoam"
    if not log.exists():
        return {}
    txt = log.read_text(errors="ignore")
    out = {}
    for f in ("Ux", "p", "s"):
        r = re.findall(rf"Solving for {f}, Initial residual = ([0-9.eE+-]+)", txt)
        if r:
            out[f] = float(r[-1])
    out["converged_early"] = "reached convergence" in txt or "SIMPLE solution converged" in txt
    return out


def post_case(case):
    meta = json.loads((Path(case) / "case.json").read_text())
    t = last_time(case)
    cx, cy = read_internal(t / "Cx") * 1e3, read_internal(t / "Cy") * 1e3
    s = read_internal(t / ("sMean" if (t / "sMean").exists() else "s"))
    U = read_internal(t / ("UMean" if (t / "UMean").exists() else "U"))
    field = (np.abs(cx) <= 200.0)
    res = dict(meta)
    for lo, hi in ((0.0, 1.0), (0.0, 3.0), (3.0, 10.0)):
        sel = field & (cy >= lo) & (cy < hi)
        res[f"s_mean_{lo:g}_{hi:g}mm"] = float(s[sel].mean())
        res[f"s_max_{lo:g}_{hi:g}mm"] = float(s[sel].max())
    # velocity along the bed at about 3 mm, over the field
    sel3 = field & (np.abs(cy - 3.0) <= 0.5)
    ux = U[sel3, 0]
    res["ux_3mm_mean_m_s"] = float(ux.mean())
    res["ux_3mm_min_m_s"] = float(ux.min())
    res["share_field_ux_3mm_ge_2_5"] = float((ux >= 2.5).mean())
    # flow under each skirt, into the shroud, as a share of the supply (gap rows are uniform, so mean u x gap)
    for side, x0, sign in (("supply_skirt", -A_IN - T_SKIRT / 2, 1.0), ("suction_skirt", A_IN + T_SKIRT / 2, -1.0)):
        sel = (np.abs(cx - x0) < T_SKIRT / 2) & (cy < meta["gap_mm"])
        q = sign * float(U[sel, 0].mean()) * meta["gap_mm"] * 1e-3
        res[f"inflow_{side}_share"] = q / meta["q_in_m3_s_per_m"]
        res[f"s_{side}"] = float(s[sel].mean())
    # profile of s along the field at 0-3 mm (for the figure), 10 mm bins
    bins = np.arange(-200, 201, 10.0)
    prof = []
    for a, b in zip(bins[:-1], bins[1:]):
        sel = (cx >= a) & (cx < b) & (cy < 3.0)
        prof.append(float(s[sel].mean()) if sel.any() else float("nan"))
    res["profile_x_mm"] = list(0.5 * (bins[:-1] + bins[1:]))
    res["profile_s_0_3mm"] = prof
    res["residuals_last"] = residual_tail(case)
    # clean gas that a spill or a purge needs, made up for 8 heads of 400 mm (powder_gas.py's head), and its price
    share = max(-meta["beta"], 0.0) + meta.get("purge_share", 0.0)
    res["makeup_8_heads_m3_h"] = share * meta["q_in_m3_s_per_m"] * 0.4 * 3600 * 8
    res["makeup_8_heads_usd_h"] = res["makeup_8_heads_m3_h"] * ARGON_USD_M3
    for c in O2_ENCLOSURE:
        res[f"o2_ppm_0_3mm_enc{int(c)}"] = O2_SUPPLY + res["s_mean_0_3mm"] * (c - O2_SUPPLY)
        res[f"o2_ppm_max_0_3mm_enc{int(c)}"] = O2_SUPPLY + res["s_max_0_3mm"] * (c - O2_SUPPLY)
    return res


def post():
    rows = []
    for cid, *_ in CASES:
        case = RUNS / cid
        if not (case / "case.json").exists():
            continue
        try:
            rows.append(post_case(case))
        except Exception as e:  # a case that did not finish
            print(cid, "not post-processed:", e)
    OUT.mkdir(parents=True, exist_ok=True)
    json.dump({"o2_supply_ppm": O2_SUPPLY, "o2_enclosure_ppm": O2_ENCLOSURE, "schmidt": [SC, SCT], "rows": rows},
              open(OUT / "shroud_cfd.json", "w"), indent=1)
    L = ["# Traveling shroud, 2D CFD: enclosure gas reaching the melt (model)", "",
         f"Supply {Q_PER_M * 1e3:.1f} L/s per m of slot ({H_IN:.0f} mm slot), suction {H_OUT:.0f} mm slot drawing (1 + beta) "
         f"times the supply; skirts {T_SKIRT:.0f} mm thick riding gap g above the powder; strip 400 mm. s = share of "
         f"enclosure gas (0 = supply, 1 = enclosure). O2 = {O2_SUPPLY:.0f} ppm + s x (enclosure - {O2_SUPPLY:.0f} ppm). "
         f"Means over the 400 mm strip; {ITERS} iterations, fields averaged over the last {AVG}.", "",
         "| case | gap (mm) | suction / supply | purge / supply | jet (m/s) | gantry (mm/s) | cells | s, 0-1 mm | "
         "s, 0-3 mm (max) | s, 3-10 mm | O2 at 0-3 mm, enclosure 100 / 1,000 ppm | u at 3 mm, mean (min), m/s | "
         "strip at 2.5 m/s or more | flow into the shroud under the supply / suction skirt, share of supply | "
         "clean make-up for 8 heads (m3/h, $/h) | last residuals p / Ux / s |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        rr = r["residuals_last"]
        L.append(f"| {r['id']} | {r['gap_mm']:g} | {1 + r['beta']:.1f} | {r.get('purge_share', 0.0):.1f} | {r['u_in']:.1f} | "
                 f"{r['vg_m_s'] * 1e3:.0f} | {r['ncells']:,} | "
                 f"{r['s_mean_0_1mm']:.3f} | {r['s_mean_0_3mm']:.3f} ({r['s_max_0_3mm']:.3f}) | {r['s_mean_3_10mm']:.3f} | "
                 f"{r['o2_ppm_0_3mm_enc100']:.0f} / {r['o2_ppm_0_3mm_enc1000']:.0f} ppm | "
                 f"{r['ux_3mm_mean_m_s']:.2f} ({r['ux_3mm_min_m_s']:.2f}) | {100 * r['share_field_ux_3mm_ge_2_5']:.0f} % | "
                 f"{100 * r['inflow_supply_skirt_share']:+.0f} % / {100 * r['inflow_suction_skirt_share']:+.0f} % | "
                 f"{r['makeup_8_heads_m3_h']:.0f}, {r['makeup_8_heads_usd_h']:.0f} | "
                 f"{rr.get('p', float('nan')):.1e} / {rr.get('Ux', float('nan')):.1e} / {rr.get('s', float('nan')):.1e} |")
    (OUT / "shroud_cfd.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    try:
        figure(rows)
        field_figure(["g5", "g5_spill20", "g3_jet15_purge10"])
    except Exception as e:
        print("figure skipped:", e)
    return rows


def figure(rows):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
    BLUE, ORANGE, GREEN, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"
    by = {r["id"]: r for r in rows}
    panels = [("Skirt gap (outlet = supply, 10 mm/s)",
               [("g3", "gap 3 mm", BLUE, "-"), ("g5", "gap 5 mm", ORANGE, "-"), ("g10", "gap 10 mm", GREEN, "-"),
                ("g5_fine", "gap 5 mm, finer mesh", ORANGE, "--")]),
              ("Outlet flow and speed (gap 5 mm)",
               [("g5_spill20", "outlet 0.8 x supply", BLUE, "-"), ("g5", "outlet = supply", ORANGE, "-"),
                ("g5_draw20", "outlet 1.2 x supply", GREEN, "-"), ("g5_v100", "outlet = supply, 100 mm/s", YELLOW, "-")]),
              ("Sealing the gap, and a faster jet",
               [("g5_spill10", "gap 5 mm, outlet 0.9 x supply", BLUE, "-"), ("g5_purge10", "gap 5 mm, purge 0.1 x supply", ORANGE, "-"),
                ("g3_jet15", "gap 3 mm, jet 1.5 x", GREEN, "-"), ("g3_jet15_purge10", "gap 3 mm, jet 1.5 x, purge 0.1", YELLOW, "-")])]
    vals = [v for r in rows for v in r["profile_s_0_3mm"] if v == v and v > 0]
    logy = bool(vals) and max(vals) / max(min(vals), 1e-9) > 50
    fig, axes = plt.subplots(1, len(panels), figsize=(4.6 * len(panels), 4.2), dpi=150, sharey=True)
    for ax, (title, series) in zip(axes, panels):
        for cid, label, col, ls in series:
            if cid not in by:
                continue
            r = by[cid]
            ax.plot(r["profile_x_mm"], r["profile_s_0_3mm"], color=col, lw=2 if ls == "-" else 1.2, ls=ls, label=label)
        ax.set_title(title, fontsize=10, color=TEXT)
        ax.set_xlabel("across the strip (mm): supply at -225, suction at +225", color=TEXT2, fontsize=8)
        ax.grid(color=GRID, lw=0.6)
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(colors=TEXT2, labelsize=8)
        if logy:
            ax.set_yscale("log")
        ax.legend(fontsize=7, frameon=False)
    axes[0].set_ylabel("enclosure gas share 0-3 mm above the powder, s", color=TEXT2, fontsize=8)
    fig.suptitle("Traveling shroud, 2D CFD (model): how much enclosure gas reaches the powder", fontsize=10, color=TEXT)
    fig.tight_layout()
    fig.savefig(OUT / "fig_shroud_cfd.png")


def field_figure(cids, name="fig_shroud_cfd_field.png"):
    """The enclosure-gas share s over the section, near the shroud, for a few cases (log color scale)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LogNorm
    from matplotlib.patches import Rectangle
    import matplotlib.tri as mtri
    TEXT, TEXT2 = "#191919", "#666666"
    cids = [c for c in cids if (RUNS / c / "case.json").exists()]
    if not cids:
        return
    fig, axes = plt.subplots(len(cids), 1, figsize=(10, 2.6 * len(cids) + 0.6), dpi=150, squeeze=False)
    for ax, cid in zip(axes[:, 0], cids):
        case = RUNS / cid
        meta = json.loads((case / "case.json").read_text())
        t = last_time(case)
        cx, cy = read_internal(t / "Cx") * 1e3, read_internal(t / "Cy") * 1e3
        sv = read_internal(t / ("sMean" if (t / "sMean").exists() else "s"))
        sel = (np.abs(cx) <= 330) & (cy <= 175)
        tri = mtri.Triangulation(cx[sel], cy[sel])
        xm, ym = cx[sel][tri.triangles].mean(axis=1), cy[sel][tri.triangles].mean(axis=1)
        g = meta["gap_mm"]
        solid = (((np.abs(np.abs(xm) - (A_IN + T_SKIRT / 2)) < T_SKIRT / 2) & (ym > g) & (ym < H_HOOD + T_TOP))
                 | ((np.abs(xm) < A_IN + T_SKIRT) & (ym > H_HOOD) & (ym < H_HOOD + T_TOP)))
        tri.set_mask(solid)
        cs = ax.tripcolor(tri, np.clip(sv[sel], 1e-4, 1.0), shading="gouraud", cmap="Blues",
                          norm=LogNorm(vmin=1e-3, vmax=1.0))
        for x0 in (-A_IN - T_SKIRT, A_IN):
            ax.add_patch(Rectangle((x0, g), T_SKIRT, H_HOOD + T_TOP - g, color="#9a9a9a"))
        ax.add_patch(Rectangle((-A_IN - T_SKIRT, H_HOOD - 1.5), 2 * (A_IN + T_SKIRT), T_TOP + 1.5, color="#9a9a9a"))
        ax.annotate("supply slot", (-A_IN, g + H_IN / 2), (-A_IN + 30, 60), fontsize=7, color=TEXT,
                    arrowprops=dict(arrowstyle="-", color=TEXT2, lw=0.6))
        ax.annotate("suction slot", (A_IN, g + H_OUT / 2), (A_IN - 110, 75), fontsize=7, color=TEXT,
                    arrowprops=dict(arrowstyle="-", color=TEXT2, lw=0.6))
        ax.set_xlim(-330, 330)
        ax.set_ylim(0, 175)
        ax.set_aspect("equal")
        extra = (f", purge {meta.get('purge_share', 0.0):.1f} x supply" if meta.get("purge_share", 0.0) else "") + \
                (f", jet {meta.get('jet_factor', 1.0):.1f} x" if meta.get("jet_factor", 1.0) != 1.0 else "")
        ax.set_title(f"{cid}: gap {g:g} mm, outlet {1 + meta['beta']:.1f} x supply{extra}, powder moving "
                     f"{meta['vg_m_s'] * 1e3:.0f} mm/s left to right (model)", fontsize=8, color=TEXT)
        ax.tick_params(colors=TEXT2, labelsize=7)
        ax.set_ylabel("height (mm)", fontsize=7, color=TEXT2)
        cb = fig.colorbar(cs, ax=ax, pad=0.01, fraction=0.03)
        cb.set_label("enclosure gas share s", fontsize=7, color=TEXT2)
        cb.ax.tick_params(labelsize=6, colors=TEXT2)
    axes[-1, 0].set_xlabel("along the gantry's travel (mm)", fontsize=7, color=TEXT2)
    fig.tight_layout()
    fig.savefig(OUT / name)


def run(cid):
    case = RUNS / cid
    r = subprocess.run(["bash", str(GRUN), str(case)], env={"NP": "1", "MEM": "2g", "PATH": "/usr/bin:/bin"},
                       capture_output=True, text=True)
    return r.returncode


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "post"
    if cmd == "write":
        for cid, g, b, v, f, pg, jt in CASES:
            print(write_case(cid, g, b, v, RUNS / cid, f, pg, jt))
    elif cmd == "run-all":
        only = sys.argv[2:] or [c[0] for c in CASES]
        for cid, g, b, v, f, pg, jt in CASES:
            if cid not in only:
                continue
            write_case(cid, g, b, v, RUNS / cid, f, pg, jt)
            print(cid, "exit", run(cid), flush=True)
        post()
    elif cmd == "post":
        post()
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
