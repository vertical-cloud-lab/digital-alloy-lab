"""Powder-resolved melt-pool cases for laserbeamFoam (issue 503), one track on a DEM-made bed.

The process windows in this repo (fast track, issue 390 at 300 W, issue 450 at 200 W) all come from the Eagar-Tsai
conduction kernel in `fast-track/process/meltpool.py`: no fluid flow, no recoil, no powder, one fitted absorptivity
(A = 0.20 on powder). This writes the full-physics version of the same single track: laserbeamFoam (OpenFOAM v2506,
branch OpenFoam_com_main) solves the metal and the argon as two incompressible phases with a volume-of-fluid free
surface (isoAdvector), melting and solidification with latent heat, surface tension and Marangoni flow, a recoil
pressure above the boiling point, and a ray-traced laser: the Gaussian beam is split into rays that reflect off the
metal surface, each depositing the Fresnel share given by a Drude model of the metal's electrical resistivity at its
local temperature. Absorptivity is therefore an output (the log's "Total Q deposited" over the power), not an input.

Case layout (laserbeamFoam's LPBF tutorial convention, `tutorials/laserbeamFoam/LPBF_small`): the mesh is built in the
DEM's frame (x along the track, y across it, z up), the substrate and the DEM bed are turned into alpha.metal by
setSolidFraction, then the mesh is rotated so that up is -y; gravity is +y and the beam points +y.

  substrate  0 .. H_sub (bedPlateDict), the bed's spheres above it (constant/location), argon above to the top
  laser      a straight track along x at mid-width, from x0 to x1 at speed v, then off for t_cool
  preheat    the whole domain starts at T0 (the FT-1 plate's 200 C unless set)

Material data are in ALLOYS below; every number there is labeled (repo = this repo's alloys.py / meltpool.py,
lit = literature value, est = estimate). Run (light, < 1 s a case):

    python desktop-lpbf/analysis/hifi/meltpool/make_meltpool.py --alloy AlSi10Mg --power 261 --speed 1.25 \
        --spot 110e-6 --dx 3e-6 --bed bedB.dump --tutorial <LaserbeamFoam>/tutorials/laserbeamFoam/LPBF_small --out case
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib
import shutil

# name: dict of metal-phase properties. T in K. k in W/m K, cp in J/kg K, sigma_e in S/m (electrical conductivity).
ALLOYS = {
    "AlSi10Mg": dict(
        rho=2670.0,                     # repo (meltpool.py); liquid ~2400 (lit)
        nu=5.4e-7,                      # lit: mu ~1.3 mPa s liquid Al-Si / 2400
        Tsol=836.15, Tliq=849.15,       # repo: 563 / 576 C
        L=3.96e5,                       # repo
        beta=2.3e-5,                    # lit (linear expansion; Boussinesq term only)
        k=[(300, 110.0), (836, 115.0), (849, 80.0), (3000, 80.0)],          # repo 110 solid; lit ~80 liquid
        cp=[(300, 915.0), (836, 1080.0), (849, 1180.0), (3000, 1180.0)],    # repo 915 at RT; lit liquid Al 1180
        sigma_e=[(300, 2.2e7), (836, 1.0e7), (849, 3.85e6), (3000, 2.6e6)],  # lit: ~4.5e-8 ohm m as built, ~0.26 uohm m liquid
        e_num=1.81e29,                  # lit: 3 free electrons per Al atom
        sigma=0.84, dsigma=-0.35e-3,    # lit (Al-Si surface tension and its T coefficient)
        Tvap=2743.0, Mm=0.02698, Lv=1.09e7,   # Al (lit); Mg's own evaporation is not modeled
        emS=0.1, emL=0.1),
    "6061": dict(
        rho=2700.0, nu=5.5e-7, Tsol=855.15, Tliq=925.15, L=3.9e5, beta=2.3e-5,   # repo T_sol/T_liq 582/652 C
        k=[(300, 167.0), (855, 180.0), (925, 90.0), (3000, 90.0)],
        cp=[(300, 896.0), (855, 1150.0), (925, 1170.0), (3000, 1170.0)],
        sigma_e=[(300, 2.5e7), (855, 1.0e7), (925, 4.0e6), (3000, 2.9e6)],
        e_num=1.81e29, sigma=0.87, dsigma=-0.155e-3, Tvap=2743.0, Mm=0.02698, Lv=1.09e7, emS=0.1, emL=0.1),
    "7075": dict(
        rho=2810.0, nu=5.5e-7, Tsol=750.15, Tliq=908.15, L=3.76e5, beta=2.3e-5,   # repo 477/635 C
        k=[(300, 130.0), (750, 160.0), (908, 80.0), (3000, 80.0)],
        cp=[(300, 960.0), (750, 1130.0), (908, 1150.0), (3000, 1150.0)],
        sigma_e=[(300, 1.94e7), (750, 9.0e6), (908, 3.7e6), (3000, 2.8e6)],
        e_num=1.81e29, sigma=0.85, dsigma=-0.155e-3,
        Tvap=2743.0, Mm=0.02698, Lv=1.09e7,  # Al; Zn (5.6 %) boils at 1180 K and is not modeled (est: under-predicts vapor)
        emS=0.1, emL=0.1),
    # The other five candidates from 200w-induction/models/alloys.py (rho, T_sol, T_liq, L and the RT conductivity are
    # the repo's handbook values there; the k and cp curves follow the AlSi10Mg pattern: hot solid a little under RT,
    # liquid aluminum ~90 W/m K and ~1170 J/kg K, lit). Electrical conductivity: handbook RT resistivity (lit), liquid
    # aluminum ~0.25 uohm m (lit), the alloys a little lower (est). Mg (5083) and the 5.6 % Zn in 7075 boil far below
    # Al; Tvap is aluminum's for all of them, so recoil and vapor are under-predicted for those two (est).
    "2024": dict(
        rho=2780.0, nu=5.5e-7, Tsol=775.15, Tliq=911.15, L=3.9e5, beta=2.3e-5,   # repo 502/638 C
        k=[(300, 121.0), (775, 150.0), (911, 85.0), (3000, 85.0)],
        cp=[(300, 875.0), (775, 1100.0), (911, 1170.0), (3000, 1170.0)],
        sigma_e=[(300, 1.72e7), (775, 8.5e6), (911, 3.5e6), (3000, 2.7e6)],    # lit 5.82e-8 ohm m at RT
        e_num=1.81e29, sigma=0.86, dsigma=-0.155e-3, Tvap=2743.0, Mm=0.02698, Lv=1.09e7, emS=0.1, emL=0.1),
    "AlMg5083": dict(
        rho=2660.0, nu=5.5e-7, Tsol=847.15, Tliq=911.15, L=3.9e5, beta=2.4e-5,   # repo 574/638 C (Scalmalloy proxy)
        k=[(300, 117.0), (847, 140.0), (911, 85.0), (3000, 85.0)],
        cp=[(300, 900.0), (847, 1120.0), (911, 1170.0), (3000, 1170.0)],
        sigma_e=[(300, 1.69e7), (847, 8.0e6), (911, 3.4e6), (3000, 2.6e6)],    # lit 5.9e-8 ohm m at RT
        e_num=1.81e29, sigma=0.80, dsigma=-0.155e-3,                           # Mg lowers sigma (lit, approx.)
        Tvap=2743.0, Mm=0.02698, Lv=1.09e7, emS=0.1, emL=0.1),
    "1100": dict(
        rho=2710.0, nu=4.8e-7, Tsol=916.15, Tliq=930.15, L=3.97e5, beta=2.3e-5,  # repo 643/657 C
        k=[(300, 222.0), (916, 210.0), (930, 95.0), (3000, 95.0)],
        cp=[(300, 904.0), (916, 1180.0), (930, 1180.0), (3000, 1180.0)],
        sigma_e=[(300, 3.45e7), (916, 1.0e7), (930, 4.1e6), (3000, 3.0e6)],    # lit 2.9e-8 RT, 0.243 uohm m liquid
        e_num=1.81e29, sigma=0.87, dsigma=-0.155e-3, Tvap=2743.0, Mm=0.02698, Lv=1.09e7, emS=0.1, emL=0.1),
    "AlCe": dict(
        rho=2900.0, nu=5.0e-7, Tsol=913.15, Tliq=918.15, L=3.6e5, beta=2.2e-5,   # repo 640/645 C, rho est
        k=[(300, 165.0), (913, 160.0), (918, 85.0), (3000, 85.0)],             # est
        cp=[(300, 880.0), (913, 1100.0), (918, 1120.0), (3000, 1120.0)],       # est
        sigma_e=[(300, 2.5e7), (913, 9.0e6), (918, 3.7e6), (3000, 2.8e6)],     # est
        e_num=1.81e29, sigma=0.85, dsigma=-0.155e-3, Tvap=2743.0, Mm=0.02698, Lv=1.09e7, emS=0.1, emL=0.1),
    "AlFe": dict(
        rho=2740.0, nu=5.0e-7, Tsol=925.15, Tliq=930.15, L=3.9e5, beta=2.3e-5,   # repo 652/657 C
        k=[(300, 200.0), (925, 185.0), (930, 90.0), (3000, 90.0)],             # est (repo k_eff 185)
        cp=[(300, 900.0), (925, 1170.0), (930, 1180.0), (3000, 1180.0)],       # est
        sigma_e=[(300, 3.0e7), (925, 9.5e6), (930, 3.9e6), (3000, 2.9e6)],     # est
        e_num=1.81e29, sigma=0.87, dsigma=-0.155e-3, Tvap=2743.0, Mm=0.02698, Lv=1.09e7, emS=0.1, emL=0.1),
    "316L": dict(
        rho=7980.0, nu=8.7e-7, Tsol=1658.0, Tliq=1723.0, L=2.7e5, beta=5.0e-6,   # repo 1385/1450 C; tutorial L, beta
        k=[(300, 14.5), (1658, 34.9), (1723, 35.8), (3000, 55.0)],          # tutorial's 10 + 0.015 T
        cp=[(300, 542.5), (1658, 644.4), (1723, 649.2), (3000, 745.0)],    # tutorial's 520 + 0.075 T
        sigma_e=[(300, 1.35e6), (1658, 8.1e5), (1723, 7.5e5), (3000, 6.9e5)],  # lit: 0.74 -> 1.33 uohm m
        e_num=5.83e29,                  # tutorial (Parivendhan et al. 2023)
        sigma=1.6, dsigma=-0.43e-3,     # lit (Mills)
        Tvap=3090.0, Mm=0.0558, Lv=6.26e6, emS=0.4, emL=0.1),
}


def foamfile(cls, obj, loc=""):
    return ("FoamFile\n{\n    version 2.0;\n    format ascii;\n    class %s;\n%s    object %s;\n}\n"
            % (cls, ('    location "%s";\n' % loc) if loc else "", obj))


def table(name, pts, dims):
    rows = " ".join(f"({t:g} {v:g})" for t, v in pts)
    return f"    {name} table ( {rows} );\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--alloy", required=True, choices=tuple(ALLOYS))
    ap.add_argument("--power", type=float, required=True, help="W at the bed (the laser's rating x 0.87 optics)")
    ap.add_argument("--speed", type=float, required=True, help="m/s")
    ap.add_argument("--spot", type=float, required=True, help="1/e2 diameter, m")
    ap.add_argument("--dx", type=float, default=3e-6)
    ap.add_argument("--lx", type=float, default=1.2e-3)
    ap.add_argument("--ly", type=float, default=0.4e-3)
    ap.add_argument("--h-sub", type=float, default=0.2e-3, help="substrate thickness, m")
    ap.add_argument("--h-gas", type=float, default=0.09e-3, help="argon above the bed's blade height, m")
    ap.add_argument("--blade", type=float, default=60e-6, help="bed height (the DEM's cut), m")
    ap.add_argument("--x0", type=float, default=0.15e-3)
    ap.add_argument("--x1", type=float, default=1.05e-3)
    ap.add_argument("--t-cool", type=float, default=100e-6)
    ap.add_argument("--T0", type=float, default=473.15)
    ap.add_argument("--wavelength", type=float, default=1.07e-6)
    ap.add_argument("--bed", required=True, help="DEM dump (dem_bed.py), plate top at z = 0")
    ap.add_argument("--tutorial", required=True)
    ap.add_argument("--np", type=int, default=128)
    ap.add_argument("--write", type=float, default=100e-6, help="full fields every ... s")
    ap.add_argument("--plane-write", type=float, default=5e-6)
    ap.add_argument("--sigma-scale", type=float, default=1.0,
                    help="multiply the electrical conductivity table by this. The Drude model's Fresnel absorption goes "
                         "roughly as 1/sqrt(sigma), so 0.5 raises A by about 1.4x: a stand-in for the oxide skin and "
                         "roughness a clean-metal Drude model leaves out (the validation runs against Bosio 2019)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    M = dict(ALLOYS[a.alloy])
    M['sigma_e'] = [(T, v * a.sigma_scale) for T, v in M['sigma_e']]
    tut = pathlib.Path(a.tutorial)
    out = pathlib.Path(a.out)
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(tut / "initial", out / "initial")
    for d in ("system", "constant"):
        (out / d).mkdir(parents=True, exist_ok=True)
    for f in ("fvSolution", "fvSchemes"):
        shutil.copy(tut / "system" / f, out / "system" / f)
    shutil.copy(tut / "constant" / "turbulenceProperties", out / "constant" / "turbulenceProperties")
    shutil.copy(tut / "constant" / "g", out / "constant" / "g")
    # T: second-order bounded convection (the tutorial's upwind adds v dx / 2 of diffusivity, ~40 % of 316L's)
    fs = (out / "system/fvSchemes").read_text().replace("div(rhophicp,T)   Gauss upwind;", "div(rhophicp,T)   Gauss limitedLinear 1;")
    (out / "system/fvSchemes").write_text(fs)
    # initial temperature
    tT = (out / "initial/T").read_text()
    tT = tT.replace("internalField   uniform 300.0;", f"internalField   uniform {a.T0};")
    (out / "initial/T").write_text(tT)

    lz = a.h_sub + a.blade + a.h_gas
    nx, ny, nz = (round(a.lx / a.dx), round(a.ly / a.dx), round(lz / a.dx))
    (out / "system/blockMeshDict").write_text(foamfile("dictionary", "blockMeshDict") + f"""convertToMeters 1.0;
vertices
(
    (0 0 0) ({a.lx:g} 0 0) ({a.lx:g} {a.ly:g} 0) (0 {a.ly:g} 0)
    (0 0 {lz:g}) ({a.lx:g} 0 {lz:g}) ({a.lx:g} {a.ly:g} {lz:g}) (0 {a.ly:g} {lz:g})
);
blocks ( hex (0 1 2 3 4 5 6 7) ({nx} {ny} {nz}) simpleGrading (1 1 1) );
edges ();
boundary
(
    back {{ type patch; faces ((0 4 7 3)); }}
    front {{ type patch; faces ((1 2 6 5)); }}
    leftWall {{ type patch; faces ((1 5 4 0)); }}
    rightWall {{ type patch; faces ((3 7 6 2)); }}
    topWall {{ type patch; faces ((4 5 6 7)); }}
    bottomWall {{ type wall; faces ((0 3 2 1)); }}
);
mergePatchPairs ();
""")
    (out / "system/bedPlateDict").write_text(foamfile("dictionary", "bedPlateDict", "system") +
                                             f"Bed true;\nxmin 0.0;\nxmax {a.lx:g};\nymin 0.0;\nymax {a.ly:g};\nzmin 0.0;\nzmax {a.h_sub:g};\n")
    # the bed, lifted onto the substrate
    lines = pathlib.Path(a.bed).read_text().splitlines()
    n = int(lines[3])
    body = []
    for ln in lines[9:9 + n]:
        x, y, z, r = map(float, ln.split()[:4])
        if x < a.lx and y < a.ly:
            body.append(f"{x:.6e} {y:.6e} {z + a.h_sub:.6e} {r:.6e} ")
    hdr = ["ITEM: TIMESTEP", "0", "ITEM: NUMBER OF ATOMS", str(len(body)), "ITEM: BOX BOUNDS m m m",
           f"0 {a.lx:.6e}", f"0 {a.ly:.6e}", f"0 {lz:.6e}", "ITEM: ATOMS v_x1 v_y1 v_z1 v_rad1 "]
    (out / "constant/location").write_text("\n".join(hdr + body) + "\n")
    # laser: positions in the rotated frame (x along the track, -y up, z across); the beam enters at the top (y = -lz)
    t_scan = (a.x1 - a.x0) / a.speed
    t_end = t_scan + a.t_cool
    zc = a.ly / 2
    (out / "constant/timeVsLaserPosition").write_text(
        f"(\n    (0 ({a.x0:.6e} {-lz:.6e} {zc:.6e}))\n    ({t_scan:.6e} ({a.x1:.6e} {-lz:.6e} {zc:.6e}))\n"
        f"    ({t_end:.6e} ({a.x1:.6e} {-lz:.6e} {zc:.6e}))\n)\n")
    (out / "constant/timeVsLaserPower").write_text(
        f"(\n    (0 {a.power:g})\n    ({t_scan:.6e} {a.power:g})\n    ({t_scan + 1e-8:.6e} 0)\n    ({t_end:.6e} 0)\n)\n")
    (out / "constant/LaserProperties").write_text(foamfile("dictionary", "LaserProperties", "constant") + f"""radialPolarHeatSource no;
timeVsLaserPosition {{ file "$FOAM_CASE/constant/timeVsLaserPosition"; outOfBounds clamp; }}
timeVsLaserPower {{ file "$FOAM_CASE/constant/timeVsLaserPower"; outOfBounds clamp; }}
V_incident (0 1 0);
laserRadius {a.spot / 2:.6g};
N_sub_divisions 1;
wavelength {a.wavelength:g};
e_num_density {M['e_num']:g};
Radius_Flavour 2.0;
PowderSim true;
""")
    tp = foamfile("dictionary", "transportProperties", "constant") + f"""interfaceTrackingScheme isoAdvector;
phases (metal gas);
metal
{{
    transportModel Newtonian;
    nu {M['nu']:g};
    rho {M['rho']:g};
    Tsolidus {M['Tsol']:g};
    Tliquidus {M['Tliq']:g};
    LatentHeat {M['L']:g};
    beta {M['beta']:g};
{table('cp', M['cp'], '')}{table('kappa', M['k'], '')}{table('Elec_conductivity', M['sigma_e'], '')}}}
gas
{{
    transportModel Newtonian;
    nu 1.4e-05;
    rho 1.6;
    Tsolidus 1.0;
    Tliquidus 10.0;
    LatentHeat 1;
    beta 3.3e-3;
    poly_kappa (0.04 0 0 0 0 0 0 0);
    poly_cp (520 0 0 0 0 0 0 0);
    Elec_conductivity 1e-10;
}}
sigma {M['sigma']:g};
dsigmadT {M['dsigma']:g};
Marangoni_Constant {M['dsigma']:g};
p0 101325.0;
Tvap {M['Tvap']:g};
Mm {M['Mm']:g};
LatentHeatVap {M['Lv']:g};
emS {M['emS']:g};
emL {M['emL']:g};
TRef TRef [0 0 0 1 0 0 0] {a.T0:g};
"""
    (out / "constant/transportProperties").write_text(tp)
    cut_x = 0.5 * (a.x0 + a.x1)
    (out / "system/controlDict").write_text(foamfile("dictionary", "controlDict", "system") + f"""application laserbeamFoam;
startFrom latestTime;
startTime 0;
stopAt endTime;
endTime {t_end:.6e};
deltaT 1.0e-9;
writeControl adjustableRunTime;
writeInterval {a.write:g};
purgeWrite 0;
writeFormat binary;
writePrecision 10;
writeCompression off;
timeFormat general;
timePrecision 10;
runTimeModifiable yes;
adjustTimeStep yes;
maxCo 0.2;
maxAlphaCo 0.2;
maxDeltaT 1e-7;
functions
{{
    // per cell: time of the last solidification and the temperature gradient then (G, and with the scan speed R),
    // written with every field write; the solidification map and the microstructure step read them
    meltPoolHistory
    {{
        type meltPoolHistory; libs ("liblaserbeamFoamFunctionObjects.so");
        executeControl timeStep; executeInterval 1; writeControl writeTime;
        temperature T; liquidFraction epsilon1; alphaMetal alpha.metal;
        liquidMetalThreshold 0.5; solidificationThreshold 1e-15;
    }}
    planes
    {{
        type surfaces; libs (sampling);
        writeControl adjustableRunTime; writeInterval {a.plane_write:g};
        surfaceFormat vtk; interpolationScheme cell;
        fields (T alpha.metal U epsilon1);
        surfaces
        {{
            mid {{ type cuttingPlane; planeType pointAndNormal; pointAndNormalDict {{ point (0 0 {zc:.6e}); normal (0 0 1); }} interpolate false; }}
            xsec {{ type cuttingPlane; planeType pointAndNormal; pointAndNormalDict {{ point ({cut_x:.6e} 0 0); normal (1 0 0); }} interpolate false; }}
            // two more cross-sections, 0.2 mm after the start and 0.2 mm before the end (added at run time to the first
            // matrix, at t ~ 75 us, before the beam reached x = 0.35 mm in any case)
            xsec1 {{ type cuttingPlane; planeType pointAndNormal; pointAndNormalDict {{ point ({a.x0 + 0.2e-3:.6e} 0 0); normal (1 0 0); }} interpolate false; }}
            xsec2 {{ type cuttingPlane; planeType pointAndNormal; pointAndNormalDict {{ point ({a.x1 - 0.2e-3:.6e} 0 0); normal (1 0 0); }} interpolate false; }}
        }}
    }}
}}
""")
    (out / "system/decomposeParDict").write_text(foamfile("dictionary", "decomposeParDict", "system") +
                                                 f"numberOfSubdomains {a.np};\nmethod scotch;\n")
    (out / "system/setFieldsDict").write_text(foamfile("dictionary", "setFieldsDict", "system") +
                                              "defaultFieldValues ( volScalarFieldValue alpha.metal 0 );\nregions ( );\n")
    meta = dict(alloy=a.alloy, power_W_at_bed=a.power, speed_m_s=a.speed, spot_1e2_m=a.spot, dx_m=a.dx,
                domain_m=[a.lx, a.ly, lz], cells=[nx, ny, nz], n_cells=nx * ny * nz, h_sub_m=a.h_sub, blade_m=a.blade,
                track_m=[a.x0, a.x1], t_scan_s=t_scan, t_end_s=t_end, T0_K=a.T0, wavelength_m=a.wavelength,
                bed=str(pathlib.Path(a.bed).name), spheres=len(body), np=a.np, properties=M, sigma_scale=a.sigma_scale,
                energy_density_J_mm3=a.power / (a.speed * 1e3 * 0.1 * 0.03),
                note="properties: see ALLOYS in make_meltpool.py (repo / lit / est labels)", issue=503)
    (out / "case_meta.json").write_text(json.dumps(meta, indent=1))
    print(f"{out.name}: {a.alloy} {a.power:g} W {a.speed:g} m/s spot {a.spot * 1e6:.0f} um dx {a.dx * 1e6:.1f} um: "
          f"{nx}x{ny}x{nz} = {nx * ny * nz / 1e6:.2f} M cells, t_end {t_end * 1e3:.3f} ms, {len(body)} spheres")


if __name__ == "__main__":
    main()
