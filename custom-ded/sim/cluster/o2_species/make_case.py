"""Write an OpenFOAM v2406 rhoReactingBuoyantFoam case (non-reacting Ar/O2/N2) for one o2_species row of
../cases.csv (issue 469).

    python make_case.py O04 --out /path/O04 [--ntasks 16] [--mesh coarse|medium|fine|smoke] [--end 0.06]
    python make_case.py --list

Same nozzle and box as ../stream_dpm (4 inclined carrier jets, 5 mm central shield bore, flat nozzle face to
r = 10 mm, open boundaries outside it), with a wider box (80 x 80 mm) so the entrained gas comes from far away,
and the substrate at z = 0. The O08 row is the Keller et al. 2023 validation head (Appl. Sci. 13:9470,
doi:10.3390/app13169470): annular carrier gap 0.2 mm on a 3.5 mm radius at 25 deg, 4 mm central bore, 7 mm
standoff, carrier 8 and shield 7.5 L/min, measured 6600 ppm O2 at the pool position (gap radius, bore and the
96 kPa pressure are estimates, as in ../../stream-gas/shield.py).

Chemistry off, no combustion, isothermal 293 K gas (the hot pool's buoyant plume is left out; see README).
Species diffuse with the turbulent viscosity (Sc_t = Pr_t = 0.85) and unity Lewis number in the laminar part.
Ambient: air (open-air rows) or argon holding 500 or 100 ppm O2 by volume with the N2 that came with it
(purged-chamber rows). Supply argon carries 5 ppm O2 (estimate, ISO 14175 I1 allows up to 20 ppm).
Outputs: probes of O2, N2, Ar on the axis and along the substrate, and their time averages; post.py turns them
into O2 mole fraction (ppm) at the pool.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "stream_dpm"))
import make_case as S  # noqa: E402  (geometry helpers and nozzle constants shared with the stream case)

CASES = os.path.join(HERE, "..", "cases.csv")
_S_DEFAULTS = dict(THETA=S.THETA, GAP=S.GAP, D_C=S.D_C, CORE=S.CORE, H=S.H, RE_OVERRIDE=None)
W = 40e-3  # box half-width (estimate: 5x the jet radius)
MESH_H = {"coarse": 0.35e-3, "medium": 0.25e-3, "fine": 0.18e-3, "smoke": 0.8e-3, "keller": 0.1e-3}
MW = dict(Ar=39.948, O2=31.9988, N2=28.0134)
AIR_X = dict(O2=0.2095, N2=0.7808, Ar=0.0097)  # dry air, mole fractions
SUPPLY_PPM = 5.0
T_GAS = 293.15
# JANAF coefficients from OpenFOAM v2406 $FOAM_ETC/thermoData/thermoData; Sutherland As, Ts from F. M. White,
# Viscous Fluid Flow, 3rd ed., table 1-2 (mu0 at 273 K: Ar 2.125e-5, O2 1.919e-5, N2 1.663e-5 Pa s).
THERMO = {
    "Ar": ((2.5, 0, 0, 0, 0, -745.375, 4.37967), (2.5, 0, 0, 0, 0, -745.375, 4.37967), 1.9645e-6, 144.0),
    "O2": ((3.66096, 0.000656366, -1.4115e-07, 2.05798e-11, -1.29913e-15, -1215.98, 3.41536),
           (3.78246, -0.00299673, 9.8473e-06, -9.6813e-09, 3.24373e-12, -1063.94, 3.65768), 1.7528e-6, 139.0),
    "N2": ((2.95258, 0.0013969, -4.92632e-07, 7.8601e-11, -4.60755e-15, -923.949, 5.87189),
           (3.53101, -0.000123661, -5.02999e-07, 2.43531e-09, -1.40881e-12, -1046.98, 2.96747), 1.4010e-6, 107.0),
}


def rows():
    return [r for r in csv.DictReader(open(CASES)) if r["job"] == "o2_species"]


def params(r):
    v = r["variant"]
    p = dict(head="keller" if v.lower().startswith("keller") else "4jet", ambient="air", standoff=14.0,
             carrier=4.5, shield=10.0, mesh="medium", shroud="shroud" in v, P=86e3)
    if "chamber" in v:
        p["ambient"] = "chamber_" + v.split("chamber")[1].split("ppm")[0].strip()
    for k in ("param1", "param2", "param3"):
        if r.get(k) and "=" in r[k]:
            a, b = r[k].split("=", 1)
            p[a.strip()] = b.strip() if a.strip() == "mesh" else float(b)
    if p["head"] == "keller":
        p["mesh"], p["P"] = "keller", 96e3
    return p


def mass_fractions(X):
    m = sum(X[s] * MW[s] for s in X)
    return {s: X[s] * MW[s] / m for s in X}


def ambient_X(kind):
    if kind == "air":
        return dict(AIR_X)
    ppm = float(kind.split("_")[1])
    x_air = ppm * 1e-6 / AIR_X["O2"]  # residual air diluted in argon
    return dict(O2=ppm * 1e-6, N2=x_air * AIR_X["N2"], Ar=1 - ppm * 1e-6 - x_air * AIR_X["N2"])


def thermo_file():
    out = []
    for s, (hi, lo, As, Ts) in THERMO.items():
        out.append(f"{s}\n{{\n    specie {{ molWeight {MW[s]}; }}\n    thermodynamics\n    {{\n        Tlow 200;\n"
                   f"        Thigh 6000;\n        Tcommon 1000;\n        highCpCoeffs ({' '.join(map(str, hi))});\n"
                   f"        lowCpCoeffs ({' '.join(map(str, lo))});\n    }}\n"
                   f"    transport {{ As {As}; Ts {Ts}; }}\n}}\n")
    return "\n".join(out)


def make(case_id, out, ntasks=16, mesh=None, end=None):
    r = {x["id"]: x for x in rows()}[case_id]
    p = params(r)
    for k_, v_ in _S_DEFAULTS.items():  # the Keller head changes the shared nozzle constants; reset per case
        setattr(S, k_, v_)
    H = p["standoff"] * 1e-3
    S.H = H
    if p["head"] == "keller":
        S.THETA, S.GAP, S.D_C, S.CORE = math.radians(25.0), 0.2e-3, 4e-3, 5e-3
        S.H = H
    mesh = mesh or p["mesh"]
    h = MESH_H[mesh]
    kind = "annular" if p["head"] == "keller" else "4jet"
    if kind == "annular":
        S.RE_OVERRIDE = 3.5e-3  # ring radius of the Keller head (estimate), not FOCUS tan(theta)
    jets, hh = S.jet_geometry(h, kind)
    act = (101.325e3 / p["P"]) * (T_GAS / 293.15)
    q_car, q_sh = p["carrier"] * act / 60e3, p["shield"] * act / 60e3
    # ---- mesh (same layout as the stream case, wider box) ----
    nc = round(2 * S.CORE / h)
    no, R = S.graded(W - S.CORE, hh)
    nz = max(10, round(H / h))
    nxy = nc + 2 * no
    g = f"(({W - S.CORE:.6g} {no} {1 / R:.6g}) ({2 * S.CORE:.6g} {nc} 1) ({W - S.CORE:.6g} {no} {R:.6g}))"
    v = [(-W, -W, 0), (W, -W, 0), (W, W, 0), (-W, W, 0), (-W, -W, H), (W, -W, H), (W, W, H), (-W, W, H)]
    S.write(f"{out}/system/blockMeshDict", S.header("dictionary", "blockMeshDict") + "scale 1;\nvertices\n(\n"
            + "".join(f"    ({a:.6g} {b:.6g} {c:.6g})\n" for a, b, c in v) + ");\n"
            f"blocks\n(\n    hex (0 1 2 3 4 5 6 7) ({nxy} {nxy} {nz}) simpleGrading ({g} {g} 1)\n);\n"
            "edges ();\nboundary\n(\n    substrate { type wall; faces ((0 3 2 1)); }\n"
            "    top { type patch; faces ((4 5 6 7)); }\n"
            "    sides { type patch; faces ((0 1 5 4) (1 2 6 5) (2 3 7 6) (3 0 4 7)); }\n);\n")
    eps = 1e-4
    r_tip = 10e-3 if not p["shroud"] else 20e-3  # shroud: a 40 mm flat face (estimate of a trailing shroud)
    acts = []
    for j in jets:
        acts.append(f"    {{ name {j['name']}; type faceSet; action new; source patchToFace; patch top; }}\n")
        if j["a"] is not None:
            c, a = j["c"], j["a"]
            p1 = tuple(c[i] - 2e-3 * a[i] for i in range(3))
            p2 = tuple(c[i] + 2e-3 * a[i] for i in range(3))
            acts.append(f"    {{ name {j['name']}; type faceSet; action subset; source cylinderToFace; point1 "
                        f"({p1[0]:.6g} {p1[1]:.6g} {H + (p1[2] - c[2]):.6g}); point2 ({p2[0]:.6g} {p2[1]:.6g} "
                        f"{H + (p2[2] - c[2]):.6g}); radius {S.D_CH / 2:.6g}; }}\n")
        else:
            acts.append(f"    {{ name ring; type faceSet; action subset; source cylinderToFace; point1 (0 0 {H - eps:.6g}); "
                        f"point2 (0 0 {H + eps:.6g}); radius {j['r_out']:.6g}; innerRadius {j['r_in']:.6g}; }}\n")
    for nm, rad in (("shield", S.D_C / 2), ("nose", r_tip)):
        acts.append(f"    {{ name {nm}; type faceSet; action new; source patchToFace; patch top; }}\n")
        acts.append(f"    {{ name {nm}; type faceSet; action subset; source cylinderToFace; point1 (0 0 {H - eps:.6g}); "
                    f"point2 (0 0 {H + eps:.6g}); radius {rad:.6g}; }}\n")
    for j in jets + [dict(name="shield")]:
        acts.append(f"    {{ name nose; type faceSet; action subtract; source faceToFace; set {j['name']}; }}\n")
    S.write(f"{out}/system/topoSetDict", S.header("dictionary", "topoSetDict") + "actions\n(\n" + "".join(acts) + ");\n")
    pats = "".join(f"    {{ name {j['name']}; patchInfo {{ type patch; }} constructFrom set; set {j['name']}; }}\n"
                   for j in jets)
    pats += ("    { name shield; patchInfo { type patch; } constructFrom set; set shield; }\n"
             "    { name nose; patchInfo { type wall; } constructFrom set; set nose; }\n")
    S.write(f"{out}/system/createPatchDict", S.header("dictionary", "createPatchDict")
            + "pointSync false;\npatches\n(\n" + pats + ");\n")
    # ---- fields ----
    jet_names = [j["name"] for j in jets]
    inl = "|".join(jet_names + ["shield"])
    q_jet = q_car / len(jets)
    U_in, Ujet = [], []
    for j in jets:
        Um = q_jet / (j["area"] * math.cos(S.THETA))
        Ujet.append(Um)
        if j["a"] is not None:
            a = j["a"]
            U_in.append(f"    {j['name']} {{ type fixedValue; value uniform ({Um * a[0]:.6g} {Um * a[1]:.6g} {Um * a[2]:.6g}); }}\n")
        else:
            U_in.append(f"    ring {{ type cylindricalInletVelocity; origin (0 0 {H:.6g}); axis (0 0 1); axialVelocity "
                        f"constant {-Um * math.cos(S.THETA):.6g}; radialVelocity constant {-Um * math.sin(S.THETA):.6g}; "
                        "rpm constant 0; value uniform (0 0 0); }\n")
    U_sh = q_sh / (math.pi * S.D_C ** 2 / 4)
    hdr = lambda cls, nm: S.header(cls, nm, "0")  # noqa: E731
    walls = '"(nose|substrate)"'
    opens = '"(top|sides)"'
    S.write(f"{out}/0/U", hdr("volVectorField", "U") + "dimensions [0 1 -1 0 0 0 0];\ninternalField uniform (0 0 0);\n"
            "boundaryField\n{\n" + "".join(U_in)
            + f"    shield {{ type flowRateInletVelocity; volumetricFlowRate constant {q_sh:.6g}; value uniform (0 0 0); }}\n"
            f"    {walls} {{ type noSlip; }}\n    {opens} {{ type pressureInletOutletVelocity; value uniform (0 0 0); }}\n}}\n")
    P = p["P"]
    S.write(f"{out}/0/p_rgh", hdr("volScalarField", "p_rgh") + f"dimensions [1 -1 -2 0 0 0 0];\ninternalField uniform {P};\n"
            "boundaryField\n{\n"
            f"    \"({inl}|nose|substrate)\" {{ type fixedFluxPressure; value uniform {P}; }}\n"
            f"    {opens} {{ type prghTotalPressure; p0 uniform {P}; value uniform {P}; }}\n}}\n")
    S.write(f"{out}/0/p", hdr("volScalarField", "p") + f"dimensions [1 -1 -2 0 0 0 0];\ninternalField uniform {P};\n"
            f"boundaryField\n{{\n    \".*\" {{ type calculated; value uniform {P}; }}\n}}\n")
    S.write(f"{out}/0/T", hdr("volScalarField", "T") + f"dimensions [0 0 0 1 0 0 0];\ninternalField uniform {T_GAS};\n"
            "boundaryField\n{\n"
            f"    \"({inl})\" {{ type fixedValue; value uniform {T_GAS}; }}\n    {walls} {{ type zeroGradient; }}\n"
            f"    {opens} {{ type inletOutlet; inletValue uniform {T_GAS}; value uniform {T_GAS}; }}\n}}\n")
    k_in = lambda Uq: 1.5 * (0.05 * Uq) ** 2  # noqa: E731
    w_in = lambda Uq, L: math.sqrt(k_in(Uq)) / (0.09 ** 0.25 * L)  # noqa: E731
    dh = S.D_CH if kind == "4jet" else S.GAP
    S.write(f"{out}/0/k", hdr("volScalarField", "k") + "dimensions [0 2 -2 0 0 0 0];\ninternalField uniform 1e-4;\n"
            "boundaryField\n{\n" + "".join(f"    {n} {{ type fixedValue; value uniform {k_in(u):.6g}; }}\n"
                                          for n, u in zip(jet_names, Ujet))
            + f"    shield {{ type fixedValue; value uniform {k_in(U_sh):.6g}; }}\n"
            f"    {walls} {{ type kqRWallFunction; value uniform 1e-4; }}\n"
            f"    {opens} {{ type inletOutlet; inletValue uniform 1e-4; value uniform 1e-4; }}\n}}\n")
    S.write(f"{out}/0/omega", hdr("volScalarField", "omega") + "dimensions [0 0 -1 0 0 0 0];\ninternalField uniform 10;\n"
            "boundaryField\n{\n" + "".join(f"    {n} {{ type fixedValue; value uniform {w_in(u, 0.07 * dh):.6g}; }}\n"
                                          for n, u in zip(jet_names, Ujet))
            + f"    shield {{ type fixedValue; value uniform {w_in(U_sh, 0.07 * S.D_C):.6g}; }}\n"
            f"    {walls} {{ type omegaWallFunction; value uniform 10; }}\n"
            f"    {opens} {{ type inletOutlet; inletValue uniform 10; value uniform 10; }}\n}}\n")
    S.write(f"{out}/0/nut", hdr("volScalarField", "nut") + "dimensions [0 2 -1 0 0 0 0];\ninternalField uniform 0;\n"
            f"boundaryField\n{{\n    {walls} {{ type nutkWallFunction; value uniform 0; }}\n"
            "    \".*\" { type calculated; value uniform 0; }\n}\n")
    S.write(f"{out}/0/alphat", hdr("volScalarField", "alphat") + "dimensions [1 -1 -1 0 0 0 0];\ninternalField uniform 0;\n"
            f"boundaryField\n{{\n    {walls} {{ type compressible::alphatWallFunction; Prt 0.85; value uniform 0; }}\n"
            "    \".*\" { type calculated; value uniform 0; }\n}\n")
    Ya = mass_fractions(ambient_X(p["ambient"]))
    Ys = mass_fractions(dict(O2=SUPPLY_PPM * 1e-6, N2=0.0, Ar=1 - SUPPLY_PPM * 1e-6))
    for s in ("O2", "N2", "Ar"):
        S.write(f"{out}/0/{s}", hdr("volScalarField", s) + f"dimensions [0 0 0 0 0 0 0];\ninternalField uniform {Ya[s]:.8g};\n"
                "boundaryField\n{\n"
                f"    \"({inl})\" {{ type fixedValue; value uniform {Ys[s]:.8g}; }}\n    {walls} {{ type zeroGradient; }}\n"
                f"    {opens} {{ type inletOutlet; inletValue uniform {Ya[s]:.8g}; value uniform {Ya[s]:.8g}; }}\n}}\n")
    S.write(f"{out}/0/Ydefault", hdr("volScalarField", "Ydefault") + "dimensions [0 0 0 0 0 0 0];\ninternalField uniform 0;\n"
            "boundaryField\n{\n    \".*\" { type zeroGradient; }\n}\n")
    # ---- constant ----
    C = lambda nm: S.header("dictionary", nm, "constant")  # noqa: E731
    S.write(f"{out}/constant/g", S.header("uniformDimensionedVectorField", "g", "constant")
            + "dimensions [0 1 -2 0 0 0 0];\nvalue (0 0 -9.81);\n")
    S.write(f"{out}/constant/thermophysicalProperties", C("thermophysicalProperties")
            + "thermoType\n{\n    type heRhoThermo;\n    mixture reactingMixture;\n    transport sutherland;\n"
            "    thermo janaf;\n    energy sensibleEnthalpy;\n    equationOfState perfectGas;\n    specie specie;\n}\n"
            "inertSpecie Ar;\nchemistryReader foamChemistryReader;\nfoamChemistryFile \"<constant>/reactions\";\n"
            "foamChemistryThermoFile \"<constant>/thermo.compressibleGas\";\n")
    S.write(f"{out}/constant/reactions", C("reactions") + "species (O2 N2 Ar);\nreactions {}\n")
    S.write(f"{out}/constant/thermo.compressibleGas", C("thermo.compressibleGas") + thermo_file())
    S.write(f"{out}/constant/chemistryProperties", C("chemistryProperties")
            + "chemistryType { solver EulerImplicit; }\nchemistry off;\ninitialChemicalTimeStep 1e-07;\n"
            "EulerImplicitCoeffs { cTauChem 1; equilibriumRateLimiter off; }\n"
            "odeCoeffs { solver Rosenbrock34; absTol 1e-12; relTol 0.01; }\n")
    S.write(f"{out}/constant/combustionProperties", C("combustionProperties") + "combustionModel none;\n")
    S.write(f"{out}/constant/turbulenceProperties", C("turbulenceProperties")
            + "simulationType RAS;\nRAS\n{\n    RASModel kOmegaSST;\n    turbulence on;\n    printCoeffs on;\n}\n")
    # ---- system ----
    end = end or 0.06
    pts = [(x * 1e-3, 0, 0.1e-3) for x in (0, 0.5, 1, 1.5, 2, 3, 5)] + [(0, 0, z * 1e-3) for z in (0.5, 1, 2, 4, 7)]
    pts = [q for q in pts if q[2] < H]
    S.write(f"{out}/system/controlDict", S.header("dictionary", "controlDict")
            + f"application rhoReactingBuoyantFoam;\nstartFrom latestTime;\nstartTime 0;\nstopAt endTime;\nendTime {end};\n"
            "deltaT 1e-7;\nwriteControl adjustable;\nwriteInterval 0.01;\npurgeWrite 0;\nwriteFormat binary;\n"
            "writePrecision 8;\nwriteCompression off;\ntimeFormat general;\ntimePrecision 8;\nrunTimeModifiable no;\n"
            "adjustTimeStep yes;\nmaxCo 0.5;\nmaxDeltaT 1e-4;\nfunctions\n{\n"
            "    pool\n    {\n        type probes;\n        libs (sampling);\n        writeControl timeStep;\n"
            "        writeInterval 20;\n        fields (O2 N2 Ar U);\n        probeLocations\n        (\n"
            + "".join(f"            ({a:.6g} {b:.6g} {c:.6g})\n" for a, b, c in pts) + "        );\n    }\n"
            "    avg\n    {\n        type fieldAverage;\n        libs (fieldFunctionObjects);\n        timeStart "
            f"{end / 2:.6g};\n        writeControl writeTime;\n        fields\n        (\n"
            "            O2 { mean on; prime2Mean off; base time; }\n            N2 { mean on; prime2Mean off; base time; }\n"
            "        );\n    }\n}\n")
    S.write(f"{out}/system/fvSchemes", S.header("dictionary", "fvSchemes")
            + "ddtSchemes { default Euler; }\ngradSchemes { default Gauss linear; }\n"
            "divSchemes\n{\n    default Gauss limitedLinear 1;\n    div(phi,U) Gauss linearUpwindV grad(U);\n"
            "    div(phi,Yi_h) Gauss limitedLinear01 1;\n    div(((rho*nuEff)*dev2(T(grad(U))))) Gauss linear;\n}\n"
            "laplacianSchemes { default Gauss linear limited 0.5; }\ninterpolationSchemes { default linear; }\n"
            "snGradSchemes { default limited 0.5; }\nwallDist { method meshWave; }\nfluxRequired { default no; p_rgh; }\n")
    S.write(f"{out}/system/fvSolution", S.header("dictionary", "fvSolution")
            + "solvers\n{\n    \"rho.*\" { solver diagonal; }\n"
            "    p_rgh { solver GAMG; tolerance 1e-7; relTol 0.01; smoother GaussSeidel; }\n"
            "    p_rghFinal { solver GAMG; tolerance 1e-7; relTol 0; smoother GaussSeidel; }\n"
            "    \"(U|h|k|omega|Yi|O2|N2)\" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-8; relTol 0.1; }\n"
            "    \"(U|h|k|omega|Yi|O2|N2)Final\" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-8; relTol 0; }\n}\n"
            "PIMPLE\n{\n    momentumPredictor yes;\n    nOuterCorrectors 1;\n    nCorrectors 2;\n"
            "    nNonOrthogonalCorrectors 0;\n}\nrelaxationFactors { equations { \".*\" 1; } }\n")
    S.write(f"{out}/system/decomposeParDict", S.header("dictionary", "decomposeParDict")
            + f"numberOfSubdomains {ntasks};\nmethod scotch;\n")
    info = dict(id=case_id, head=p["head"], ambient=p["ambient"], ambient_X=ambient_X(p["ambient"]), mesh=mesh,
                h_core_m=hh, cells=nxy * nxy * nz, standoff_m=H, P_Pa=P, carrier_lpm_std=p["carrier"],
                shield_lpm_std=p["shield"], jet_U_ms=Ujet, shield_U_ms=U_sh, probes=pts, supply_ppm=SUPPLY_PPM,
                nose_radius_m=r_tip)
    S.write(f"{out}/case_info.json", json.dumps(info, indent=1))
    return info


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("case_id", nargs="?")
    ap.add_argument("--out")
    ap.add_argument("--ntasks", type=int, default=16)
    ap.add_argument("--mesh")
    ap.add_argument("--end", type=float)
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    if a.list:
        print("\n".join(r["id"] for r in rows()))
    else:
        print(make(a.case_id, a.out or a.case_id, a.ntasks, a.mesh, a.end))
