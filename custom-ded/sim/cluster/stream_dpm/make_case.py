"""Write an OpenFOAM v2406 DPMFoam case for one powder-stream row of ../cases.csv (issue 469).

    python make_case.py S02 --out /path/S02 [--ntasks 16] [--mesh coarse|medium|fine] [--end 0.05]
    python make_case.py --list            # ids of the stream_dpm rows, one per line (for Slurm arrays)

Geometry (estimates, the same as ../../stream-gas/stream.py): nozzle exit plane 14 mm above the substrate, the
powder focus on the substrate (rows with standoff=12 or 16 keep the head and move the substrate by -2 or +2 mm), jets inclined 27.5 deg from vertical, four 1.2 mm channels (or a 0.6 mm annular
gap) on a 7.29 mm exit radius, a 5 mm central (shield) bore, a flat nozzle face to r = 10 mm and open boundaries
outside it. Box domain 50 x 50 mm from the substrate (z = 0) to the exit plane, uniform cells in the central
18 x 18 mm and graded outside. Argon is the continuous phase ("gas"), kOmegaSST, constant density at the lab's
86 kPa and 20 C.

Powder: the lab C63000 atomizer PSD (custom-ded/lab-fit/feedstock.md, D10/D50/D90 = 45.8/103.7/208.5 um by
mass) as a split lognormal sieved to 45-150 um, given to OpenFOAM as a mass (volume) distribution with
parcelBasisType mass, so every parcel carries the same mass. Parcels leave the channels at 0.34 x the gas speed
(the fast model's channel-drag result, estimate) along the jet axis with no extra divergence, so the CFD's
spread comes from drag and the stochastic RAS dispersion only (a test of the fast model's 2.1 deg exit divergence).

Outputs: particleCollector rings at 12 planes (radial mass profile -> D86 waist and focus) and the impacts on
the substrate (patchPostProcessing -> catchment); post.py turns them into waist, focus and catchment.
"""
from __future__ import annotations

import argparse
import csv
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
CASES = os.path.join(HERE, "..", "cases.csv")

# ---- nozzle and process (estimates unless noted; same values as ../../stream-gas/stream.py) ----
H = 14e-3  # exit plane above the substrate (m): the standoff, changed per row
FOCUS = 14e-3  # nozzle focal distance below the exit plane (fixed by the head; estimate)
RE_OVERRIDE = None  # exit radius of the jets or gap if not FOCUS * tan(THETA) (the Keller head in ../o2_species)
THETA = math.radians(27.5)  # jet inclination from vertical
D_CH = 1.2e-3  # 4-jet channel diameter
GAP = 0.6e-3  # annular gap (normal to the sheet)
D_C = 5e-3  # central bore
R_TIP = 10e-3  # radius of the flat nozzle face
W = 25e-3  # domain half-width
CORE = 9e-3  # half-width of the uniform-cell core
FEED = 5.0 / 60e3  # powder feed, kg/s (5 g/min, the design point)
RHO_P = 7580.0  # C63000/NAB density, kg/m3 (Copper Development Association data sheet)
RHO_G, NU_G = 1.41, 1.58e-5  # argon at 86 kPa, 20 C (ideal gas; mu = 2.23e-5 Pa s)
ACT_PER_STD = 101.325 / 86.0  # standard (20 C, 101.325 kPa) to actual liters at the lab
U0_RATIO = 0.34  # particle exit speed / gas speed in the channel (fast model ../../stream-gas, estimate)
PSD = (45.8e-6, 103.7e-6, 208.5e-6)  # D10, D50, D90 by mass (lab C63000 fit)
SIEVE = (45e-6, 150e-6)
MESH_H = {"coarse": 0.28e-3, "medium": 0.20e-3, "fine": 0.15e-3, "smoke": 0.6e-3}  # smoke: local test only
T_SPINUP, T_INJ = 0.02, 0.03  # gas-only start, then powder (s)
PLANES_MM = [0.25, 0.5, 1, 1.5, 2, 3, 4, 5, 6, 8, 10, 12]


def rows():
    return [r for r in csv.DictReader(open(CASES)) if r["job"] == "stream_dpm"]


def params(r):
    p = dict(variant=r["variant"].split()[0], carrier=4.5, shield=10.0, mesh="medium", standoff=H * 1e3)
    for k in ("param1", "param2", "param3"):
        if r.get(k) and "=" in r[k]:
            a, b = r[k].split("=", 1)
            p[a.strip()] = b.strip() if a.strip() == "mesh" else float(b)
    return p


def header(cls, obj, loc=None):
    l = f'    location    "{loc}";\n' if loc else ""
    return ("FoamFile\n{\n    version     2.0;\n    format      ascii;\n"
            f"    class       {cls};\n{l}    object      {obj};\n}}\n\n")


def graded(L, h0, g=1.15):
    """Cells and expansion ratio for a region of length L whose first cell is h0 (geometric growth near g)."""
    n = max(2, math.ceil(math.log(1 + L * (g - 1) / h0) / math.log(g)))
    lo, hi = 1.0 + 1e-9, 3.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if h0 * (mid ** n - 1) / (mid - 1) > L:
            hi = mid
        else:
            lo = mid
    return n, mid ** (n - 1)


def psd_table(n=40):
    """Mass PDF (per unit diameter) of the split lognormal, truncated to the sieve, on n diameters."""
    d10, d50, d90 = PSD
    s1, s2 = math.log(d50 / d10) / 1.2816, math.log(d90 / d50) / 1.2816
    out = []
    for i in range(n):
        d = SIEVE[0] + (SIEVE[1] - SIEVE[0]) * i / (n - 1)
        s = s1 if d < d50 else s2
        out.append((d, math.exp(-0.5 * (math.log(d / d50) / s) ** 2) / d))
    tot = sum(v for _, v in out)
    return [(d, v / tot) for d, v in out]


def discrete_area(centers_inside, h):
    return centers_inside * h * h


def jet_geometry(h, kind):
    """Inlet definitions and their discrete areas (face centers of the uniform core grid, as topoSet selects)."""
    nc = round(2 * CORE / h)
    xs = [-CORE + (i + 0.5) * 2 * CORE / nc for i in range(nc)]
    hh = 2 * CORE / nc
    Re = RE_OVERRIDE or FOCUS * math.tan(THETA)  # the head is fixed; a standoff error moves the substrate
    jets = []
    if kind == "4jet":
        for k in range(4):
            ph = k * math.pi / 2
            c = (Re * math.cos(ph), Re * math.sin(ph), H)
            a = (-math.sin(THETA) * math.cos(ph), -math.sin(THETA) * math.sin(ph), -math.cos(THETA))
            n = 0
            for x in xs:
                for y in xs:
                    v = (x - c[0], y - c[1], 0.0)
                    cr = (v[1] * a[2] - v[2] * a[1], v[2] * a[0] - v[0] * a[2], v[0] * a[1] - v[1] * a[0])
                    if math.sqrt(sum(q * q for q in cr)) <= D_CH / 2:
                        n += 1
            jets.append(dict(name=f"jet{k}", c=c, a=a, area=discrete_area(n, hh), nominal=math.pi * D_CH ** 2 / 4))
    else:
        half = GAP / (2 * math.cos(THETA))
        n = sum(1 for x in xs for y in xs if Re - half <= math.hypot(x, y) <= Re + half)
        jets.append(dict(name="ring", c=(0, 0, H), a=None, area=discrete_area(n, hh),
                         nominal=2 * math.pi * Re * 2 * half, r_in=Re - half, r_out=Re + half))
    return jets, hh


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(text)


def make(case_id, out, ntasks=16, mesh=None, end=None, soi=None):
    global T_SPINUP
    if soi is not None:
        T_SPINUP = soi
    r = {x["id"]: x for x in rows()}[case_id]
    p = params(r)
    global H
    H = p["standoff"] * 1e-3
    mesh = mesh or p["mesh"]
    h = MESH_H[mesh]
    kind = "annular" if p["variant"].startswith("annular") else "4jet"
    jets, hh = jet_geometry(h, kind)
    q_car = p["carrier"] * ACT_PER_STD / 60e3  # actual m3/s
    q_sh = p["shield"] * ACT_PER_STD / 60e3
    # ---- mesh ----
    nc = round(2 * CORE / h)
    no, R = graded(W - CORE, hh)
    nz = max(10, round(H / h))
    nxy = nc + 2 * no
    grading = f"(({W - CORE:.6g} {no} {1 / R:.6g}) ({2 * CORE:.6g} {nc} 1) ({W - CORE:.6g} {no} {R:.6g}))"
    v = [(-W, -W, 0), (W, -W, 0), (W, W, 0), (-W, W, 0), (-W, -W, H), (W, -W, H), (W, W, H), (-W, W, H)]
    write(f"{out}/system/blockMeshDict", header("dictionary", "blockMeshDict") + "scale 1;\nvertices\n(\n"
          + "".join(f"    ({a:.6g} {b:.6g} {c:.6g})\n" for a, b, c in v) + ");\n"
          f"blocks\n(\n    hex (0 1 2 3 4 5 6 7) ({nxy} {nxy} {nz}) simpleGrading ({grading} {grading} 1)\n);\n"
          "edges ();\nboundary\n(\n"
          "    substrate { type wall; faces ((0 3 2 1)); }\n"
          "    top { type patch; faces ((4 5 6 7)); }\n"
          "    sides { type patch; faces ((0 1 5 4) (1 2 6 5) (2 3 7 6) (3 0 4 7)); }\n);\n")
    # ---- inlets: topoSet + createPatch ----
    acts = []
    eps = 1e-4
    for j in jets:
        acts.append(f"    {{ name {j['name']}; type faceSet; action new; source patchToFace; patch top; }}\n")
        if j["a"] is not None:
            c, a = j["c"], j["a"]
            p1 = tuple(c[i] - 2e-3 * a[i] for i in range(3))
            p2 = tuple(c[i] + 2e-3 * a[i] for i in range(3))
            acts.append(f"    {{ name {j['name']}; type faceSet; action subset; source cylinderToFace; "
                        f"point1 ({p1[0]:.6g} {p1[1]:.6g} {p1[2]:.6g}); point2 ({p2[0]:.6g} {p2[1]:.6g} {p2[2]:.6g}); "
                        f"radius {D_CH / 2:.6g}; }}\n")
        else:
            acts.append(f"    {{ name ring; type faceSet; action subset; source cylinderToFace; point1 (0 0 {H - eps:.6g}); "
                        f"point2 (0 0 {H + eps:.6g}); radius {j['r_out']:.6g}; innerRadius {j['r_in']:.6g}; }}\n")
    acts.append("    { name shield; type faceSet; action new; source patchToFace; patch top; }\n")
    acts.append(f"    {{ name shield; type faceSet; action subset; source cylinderToFace; point1 (0 0 {H - eps:.6g}); "
                f"point2 (0 0 {H + eps:.6g}); radius {D_C / 2:.6g}; }}\n")
    acts.append("    { name nose; type faceSet; action new; source patchToFace; patch top; }\n")
    acts.append(f"    {{ name nose; type faceSet; action subset; source cylinderToFace; point1 (0 0 {H - eps:.6g}); "
                f"point2 (0 0 {H + eps:.6g}); radius {R_TIP:.6g}; }}\n")
    for j in jets + [dict(name="shield")]:
        acts.append(f"    {{ name nose; type faceSet; action subtract; source faceToFace; set {j['name']}; }}\n")
    write(f"{out}/system/topoSetDict", header("dictionary", "topoSetDict") + "actions\n(\n" + "".join(acts) + ");\n")
    pats = "".join(f"    {{ name {j['name']}; patchInfo {{ type patch; }} constructFrom set; set {j['name']}; }}\n"
                   for j in jets)
    pats += "    { name shield; patchInfo { type patch; } constructFrom set; set shield; }\n"
    pats += "    { name nose; patchInfo { type wall; } constructFrom set; set nose; }\n"
    write(f"{out}/system/createPatchDict", header("dictionary", "createPatchDict")
          + "pointSync false;\npatches\n(\n" + pats + ");\n")
    # ---- fields ----
    q_jet = q_car / len(jets)
    inl_U, inl_k, inl_w, Ujet = [], [], [], []
    for j in jets:
        Umag = q_jet / (j["area"] * math.cos(THETA))
        Ujet.append(Umag)
        if j["a"] is not None:
            a = j["a"]
            inl_U.append(f"    {j['name']} {{ type fixedValue; value uniform ({Umag * a[0]:.6g} {Umag * a[1]:.6g} "
                         f"{Umag * a[2]:.6g}); }}\n")
        else:
            inl_U.append(f"    ring {{ type cylindricalInletVelocity; origin (0 0 {H:.6g}); axis (0 0 1); "
                         f"axialVelocity constant {-Umag * math.cos(THETA):.6g}; radialVelocity constant "
                         f"{-Umag * math.sin(THETA):.6g}; rpm constant 0; value uniform (0 0 0); }}\n")
    jet_re = "(" + "|".join(j["name"] for j in jets) + ")"
    U_sh = q_sh / (math.pi * D_C ** 2 / 4)
    dh = D_CH if kind == "4jet" else GAP
    U = ("dimensions [0 1 -1 0 0 0 0];\ninternalField uniform (0 0 0);\nboundaryField\n{\n" + "".join(inl_U)
         + f"    shield {{ type flowRateInletVelocity; volumetricFlowRate constant {q_sh:.6g}; value uniform (0 0 0); }}\n"
         "    \"(nose|substrate)\" { type noSlip; }\n"
         "    \"(top|sides)\" { type pressureInletOutletVelocity; phi phi.gas; value uniform (0 0 0); }\n}\n")
    write(f"{out}/0/U.gas", header("volVectorField", "U.gas", "0") + U)
    P = ("dimensions [0 2 -2 0 0 0 0];\ninternalField uniform 0;\nboundaryField\n{\n"
         f"    \"({jet_re[1:-1]}|shield|nose|substrate)\" {{ type fixedFluxPressure; value uniform 0; }}\n"
         "    \"(top|sides)\" { type totalPressure; p0 uniform 0; U U.gas; phi phi.gas; value uniform 0; }\n}\n")
    write(f"{out}/0/p", header("volScalarField", "p", "0") + P)
    k_in = lambda Uq: 1.5 * (0.05 * Uq) ** 2  # noqa: E731  5 % intensity (estimate)
    w_in = lambda Uq, L: math.sqrt(k_in(Uq)) / (0.09 ** 0.25 * L)  # noqa: E731
    kk = ("dimensions [0 2 -2 0 0 0 0];\ninternalField uniform 1e-4;\nboundaryField\n{\n"
          + "".join(f"    {j['name']} {{ type fixedValue; value uniform {k_in(u):.6g}; }}\n" for j, u in zip(jets, Ujet))
          + f"    shield {{ type fixedValue; value uniform {k_in(U_sh):.6g}; }}\n"
          "    \"(nose|substrate)\" { type kqRWallFunction; value uniform 1e-4; }\n"
          "    \"(top|sides)\" { type inletOutlet; phi phi.gas; inletValue uniform 1e-4; value uniform 1e-4; }\n}\n")
    write(f"{out}/0/k.gas", header("volScalarField", "k.gas", "0") + kk)
    ww = ("dimensions [0 0 -1 0 0 0 0];\ninternalField uniform 10;\nboundaryField\n{\n"
          + "".join(f"    {j['name']} {{ type fixedValue; value uniform {w_in(u, 0.07 * dh):.6g}; }}\n"
                    for j, u in zip(jets, Ujet))
          + f"    shield {{ type fixedValue; value uniform {w_in(U_sh, 0.07 * D_C):.6g}; }}\n"
          "    \"(nose|substrate)\" { type omegaWallFunction; value uniform 10; }\n"
          "    \"(top|sides)\" { type inletOutlet; phi phi.gas; inletValue uniform 10; value uniform 10; }\n}\n")
    write(f"{out}/0/omega.gas", header("volScalarField", "omega.gas", "0") + ww)
    nut = ("dimensions [0 2 -1 0 0 0 0];\ninternalField uniform 0;\nboundaryField\n{\n"
           "    \"(nose|substrate)\" { type nutkWallFunction; value uniform 0; }\n"
           "    \".*\" { type calculated; value uniform 0; }\n}\n")
    write(f"{out}/0/nut.gas", header("volScalarField", "nut.gas", "0") + nut)
    # ---- constant ----
    write(f"{out}/constant/g", header("uniformDimensionedVectorField", "g", "constant")
          + "dimensions [0 1 -2 0 0 0 0];\nvalue (0 0 -9.81);\n")
    write(f"{out}/constant/transportProperties", header("dictionary", "transportProperties")
          + f"continuousPhase gas;\nrho.gas {RHO_G};\ntransportModel Newtonian;\nnu {NU_G};\n")
    write(f"{out}/constant/turbulenceProperties.gas", header("dictionary", "turbulenceProperties.gas")
          + "simulationType RAS;\nRAS\n{\n    RASModel kOmegaSST;\n    turbulence on;\n    printCoeffs on;\n}\n")
    dist = "".join(f"                    ({d:.4e} {v:.5e})\n" for d, v in psd_table())
    sizedist = ("        sizeDistribution\n        {\n            type general;\n            generalDistribution\n"
                "            {\n                cumulative false;\n                distribution\n                (\n"
                + dist + "                );\n            }\n        }\n")
    pps = 5e5 if kind == "4jet" else 2e6
    inj = []
    for j, u in zip(jets, Ujet):
        u0 = U0_RATIO * u
        common = (f"        parcelBasisType mass;\n        minParticlesPerParcel 1e-6;\n        massTotal {FEED / len(jets) * T_INJ:.6g};\n"
                  f"        SOI {T_SPINUP};\n        duration {T_INJ};\n        parcelsPerSecond {pps:.6g};\n"
                  "        flowRateProfile constant 1;\n" + sizedist)
        if j["a"] is not None:
            a = j["a"]
            inj.append(f"    {j['name']}\n    {{\n        type patchInjection;\n        patch {j['name']};\n"
                       f"        U0 ({u0 * a[0]:.6g} {u0 * a[1]:.6g} {u0 * a[2]:.6g});\n" + common + "    }\n")
        else:
            # converging annular sheet: cone nozzle on a disc with a negative cone angle (inward), see README
            inj.append(f"    ring\n    {{\n        type coneNozzleInjection;\n        injectionMethod disc;\n"
                       f"        flowType constantVelocity;\n        UMag {u0:.6g};\n"
                       f"        outerDiameter {2 * j['r_out']:.6g};\n        innerDiameter {2 * j['r_in']:.6g};\n"
                       f"        position (0 0 {H - 0.5 * h:.6g});\n        direction (0 0 -1);\n"
                       f"        thetaInner constant {-math.degrees(THETA):.4g};\n"
                       f"        thetaOuter constant {-math.degrees(THETA):.4g};\n" + common + "    }\n")
    rad = [round(0.1e-3 * i, 6) for i in range(1, 31)] + [round(3e-3 + 0.25e-3 * i, 6) for i in range(1, 29)]
    coll = "".join(
        f"    coll_z{str(z).replace('.', 'p')}\n    {{\n        type particleCollector;\n        mode concentricCircle;\n"
        f"        origin (0 0 {z * 1e-3:.6g});\n        radius ({' '.join(f'{x:.6g}' for x in rad)});\n"
        "        nSector 4;\n        refDir (1 0 0);\n        normal (0 0 -1);\n"
        "        negateParcelsOppositeNormal yes;\n        removeCollected no;\n        surfaceFormat none;\n"
        "        resetOnWrite no;\n        log yes;\n    }\n" for z in PLANES_MM if z * 1e-3 < H - 1e-3)
    cloud = (header("dictionary", "kinematicCloudProperties")
             + "solution\n{\n    active true;\n    coupled true;\n    transient yes;\n    cellValueSourceCorrection off;\n"
             "    maxCo 0.3;\n    interpolationSchemes\n    {\n        rho.gas cell;\n        U.gas cellPoint;\n"
             "        mu.gas cell;\n    }\n    integrationSchemes\n    {\n        U Euler;\n    }\n"
             "    sourceTerms\n    {\n        schemes\n        {\n            U semiImplicit 1;\n        }\n    }\n}\n"
             f"constantProperties\n{{\n    parcelTypeId 1;\n    rhoMin 1e-15;\n    minParcelMass 1e-20;\n"
             f"    rho0 {RHO_P};\n    youngsModulus 1.1e11;\n    poissonsRatio 0.32;\n    constantVolume false;\n"
             "    alphaMax 0.99;\n}\n"
             "subModels\n{\n    particleForces\n    {\n        sphereDrag;\n        gravity;\n    }\n"
             "    injectionModels\n    {\n" + "".join(inj) + "    }\n"
             "    dispersionModel stochasticDispersionRAS;\n"
             "    patchInteractionModel localInteraction;\n    localInteractionCoeffs\n    {\n        patches\n        (\n"
             "            substrate { type stick; }\n            nose { type rebound; e 0.5; mu 0.3; }\n"
             f"            \"({jet_re[1:-1]}|shield|top|sides)\" {{ type escape; }}\n        );\n    }}\n"
             "    surfaceFilmModel none;\n    collisionModel none;\n    stochasticCollisionModel none;\n"
             "    heatTransferModel none;\n}\n"
             "cloudFunctions\n{\n" + coll
             + "    impacts\n    {\n        type particlePostProcessing;\n        maxStoredParcels 2000000;\n"
             "        fields (position d nParticle U);\n        patches (substrate);\n    }\n"
             "    depositFields\n    {\n        type patchInteractionFields;\n        resetMode none;\n    }\n}\n")
    write(f"{out}/constant/kinematicCloudProperties", cloud)
    # ---- system ----
    end = end or (T_SPINUP + T_INJ)
    write(f"{out}/system/controlDict", header("dictionary", "controlDict")
          + f"application DPMFoam;\nstartFrom latestTime;\nstartTime 0;\nstopAt endTime;\nendTime {end};\n"
          "deltaT 1e-7;\nwriteControl adjustable;\nwriteInterval 0.01;\npurgeWrite 0;\nwriteFormat binary;\n"
          "writePrecision 8;\nwriteCompression off;\ntimeFormat general;\ntimePrecision 8;\nrunTimeModifiable no;\n"
          "adjustTimeStep yes;\nmaxCo 0.5;\nmaxDeltaT 1e-4;\n"
          "functions\n{\n}\n")
    write(f"{out}/system/fvSchemes", header("dictionary", "fvSchemes")
          + "ddtSchemes { default Euler; }\ngradSchemes { default Gauss linear; }\n"
          "divSchemes\n{\n    default Gauss limitedLinear 1;\n    div(alphaPhi.gas,U.gas) Gauss linearUpwindV grad(U.gas);\n"
          "    div(((alpha.gas*nuEff.gas)*dev2(T(grad(U.gas))))) Gauss linear;\n    div(phiGByA,kinematicCloud:alpha) Gauss linear;\n}\n"
          "laplacianSchemes { default Gauss linear limited 0.5; }\ninterpolationSchemes { default linear; }\n"
          "snGradSchemes { default limited 0.5; }\nwallDist { method meshWave; }\n")
    write(f"{out}/system/fvSolution", header("dictionary", "fvSolution")
          + "solvers\n{\n    p { solver GAMG; tolerance 1e-6; relTol 0.01; smoother GaussSeidel; }\n"
          "    pFinal { $p; relTol 0; }\n"
          "    \"(U|k|omega).gas\" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-6; relTol 0.1; }\n"
          "    \"(U|k|omega).gasFinal\" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-6; relTol 0; }\n"
          "    \"kinematicCloud:alpha\" { solver GAMG; tolerance 1e-6; relTol 0; smoother GaussSeidel; }\n}\n"
          "PIMPLE\n{\n    nOuterCorrectors 1;\n    nCorrectors 2;\n    momentumPredictor yes;\n"
          "    nNonOrthogonalCorrectors 0;\n    pRefCell 0;\n    pRefValue 0;\n}\n"
          "relaxationFactors { equations { \".*\" 1; } }\n")
    write(f"{out}/system/decomposeParDict", header("dictionary", "decomposeParDict")
          + f"numberOfSubdomains {ntasks};\nmethod scotch;\n")
    info = dict(id=case_id, kind=kind, mesh=mesh, h_core_m=hh, cells=nxy * nxy * nz, standoff_m=H,
                carrier_lpm_std=p["carrier"], shield_lpm_std=p["shield"], q_carrier_m3s=q_car, q_shield_m3s=q_sh,
                jet_U_ms=Ujet, shield_U_ms=U_sh, particle_U0_ms=[U0_RATIO * u for u in Ujet],
                inlet_area_discrete_over_nominal=[j["area"] / (j["nominal"] / math.cos(THETA)) for j in jets],
                feed_kg_s=FEED, rho_p=RHO_P, planes_mm=[z for z in PLANES_MM if z * 1e-3 < H - 1e-3],
                collector_radii_m=rad, soi_s=T_SPINUP, injection_s=T_INJ)
    import json
    write(f"{out}/case_info.json", json.dumps(info, indent=1))
    return info


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("case_id", nargs="?")
    ap.add_argument("--out")
    ap.add_argument("--ntasks", type=int, default=16)
    ap.add_argument("--mesh")
    ap.add_argument("--end", type=float)
    ap.add_argument("--soi", type=float, help="start of powder injection (default 0.02 s)")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    if a.list:
        print("\n".join(r["id"] for r in rows()))
    else:
        info = make(a.case_id, a.out or a.case_id, a.ntasks, a.mesh, a.end, a.soi)
        print({k: v for k, v in info.items() if k != "planes_mm"})
