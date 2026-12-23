"""CuDED-1's laser-hazard numbers for the day-0 request to BYU's Laser Safety Officer (issue 512).

The copper DED's counterpart of the LPBF's `desktop-lpbf/fast-track/day0/lso_numbers.py` (PR 294's branch). The
formulas and MPE values are the copper DED safety study's (`custom-ded/safety/laser_hazard.py`: ANSI Z136.1 as the
NIU laser safety manual and ICNIRP 2013 reproduce it), imported rather than copied. Only the inputs change, to
CuDED-1's (`custom-ded/design/architecture.md` sections 2, 3 and 6):

- a 1 kW CW fiber laser at 1,080 nm (Raycus RFL-C1000 class), 50 um core, QBH; 1.5 kW for decision 3;
- a coaxial powder head with a 100 mm collimator and a 200-300 mm focusing lens, run 1-2 mm out of focus;
- a steel Class 1 chamber 850 x 750 x 600 mm inside, with a door window (or a camera) and two optional glove ports.

These are the inputs an LSO's own hazard evaluation needs; the LSO's numbers decide, not these.

    python custom-ded/day0/lso_numbers.py      # standard library only; writes day0/lso-numbers.md
"""
from __future__ import annotations

import importlib.util
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("laser_hazard", HERE.parent / "safety" / "laser_hazard.py")
LH = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(LH)

PI = math.pi
LAM = 1080                 # nm, Raycus RFL-C series and most 1 kW multimode fiber lasers (architecture.md section 2)
POWERS = (1000.0, 1500.0)  # W, CuDED-1 and decision 3's 1.5 kW option
CORE_UM = 50               # um, the RFL-C1000's process fiber (architecture.md section 2; BOM L01)
NA_BEAM = (0.06, 0.10)     # estimate: half-angle of the beam leaving the fiber (BPP / core radius for 50 um cores);
                           # gives the 0.06-0.10 rad full cone past the focus the safety study uses (f 100 / 200 mm)
NA_FIBER = 0.22            # estimate: a step-index multimode fiber's NA, the widest a broken fiber end could emit
F_COL, F_FOC = 100.0, (200.0, 300.0)   # mm, architecture.md section 3
SPOT_MM = (1.0, 2.0)       # working spot by defocus, architecture.md section 3
WINDOW_M = (0.3, 0.5)      # estimate: door window distance from the melt pool in an 850 x 750 mm chamber
T_STOP_S = ((0.001, 0.001, "the laser's modulation input and wiring, 1 ms (estimate)"),
            (0.015, 0.015, "the safety relay alone (Omron G9SE-201, 15 ms maximum by its datasheet)"),
            (0.025, 0.035, "the chain as it has to be built: the safety relay, then force-guided relays (EN 50205) "
                           "with low-level contacts into the laser's interlock, a passive 5 V 20 mA loop (user guide "
                           "Table 8) whose 5 V is below the G9SE's 24 VDC minimum contact load, then the laser's own "
                           "interlock-to-off time, which the guide doesn't give: 25-35 ms, taking about 10 ms for the "
                           "relays to release and up to 10 ms for the laser (estimates until measured)"),
            (0.100, 0.100, "a slow path, 100 ms (estimate)"))
# A steel skin under the mirror return (IEC 60825-4 4.3.1 asks an unattended machine's guard to hold its foreseeable
# exposure for at least 8 h). Screening estimates, not a guard test:
SKIN_MM = (2.0, 3.0)        # mm, the chamber's steel walls and door (architecture.md section 6)
ROOF_MM = 6.0               # mm, the roof plate (cad/README.md section 1)
SKIN_M = (0.3, 0.5)         # estimate: the chamber's walls and door from the melt pool (850 x 750 x 600 mm inside;
                            # cad/model.py puts every wall at least 0.375 m from the head's axis)
ROOF_M = 0.2                # m: the roof just outside its Ø250 mm opening, late in a 200 mm build. cad/README.md
                            # section 1: the roof's underside at Z 1450, the substrate's top at Z 1092, so 158 mm
                            # above a 200 mm build's top, and 125 mm off the axis: about 0.2 m along the return
STEEL_ABS = (0.30, 0.80)    # estimate: absorptance of mild steel near 1 um, from clean (0.3-0.4) to oxidized,
                            # painted or fume-coated (0.6-0.8), as a chamber's inner walls become
STEEL_ALPHA = (4e-6, 1.3e-5)  # m2/s, estimate: thermal diffusivity of stainless (4e-6) to mild steel (1.3e-5),
                              # handbook values
STEEL_J_CM3 = 7.85 * 1250   # estimate: 7.85 g/cm3 x about 1,250 J/g to heat steel from room temperature to its
                            # melting point (about 1,000 J/g) and melt it (about 250 J/g)


def nhz_cone_m(p_w: float, full_angle_rad: float) -> float:
    """NHZ of a beam diverging from a point (focus or fiber end) with a 1/e2 full angle, as the safety study does."""
    return LH.nhz_direct_m(p_w, LH.mpe_eye(LAM, 10.0)[0], full_angle_rad)


def main() -> None:
    mpe10 = LH.mpe_eye(LAM, 10.0)[0]
    mpe_day = LH.mpe_eye(LAM, 30000.0)[0]
    skin10 = LH.mpe_skin(LAM, 10.0)
    ael = LH.class1_ael_w(LAM)
    r_cu = LH.cu_reflectance(1070)         # Johnson and Christy at 1070 nm; copper's reflectance changes little to 1080
    d_col = [2 * F_COL * na for na in NA_BEAM]                         # mm, collimated beam in the head
    cone = (d_col[0] / F_FOC[1], d_col[1] / F_FOC[0])                  # rad, full cone past the focus
    div_col = CORE_UM * 1e-3 / F_COL                                   # rad, full divergence of the collimated beam
    focus_um = [CORE_UM * f / F_COL for f in F_FOC]                    # geometric image of the core

    rows: list[tuple[str, str, str, str]] = []

    def row(q, v1, v15, basis):
        rows.append((q, v1, v15, basis))

    def both(fn, fmt):
        return [fmt(fn(p)) for p in POWERS]

    row("MPE, eye, 10 s (unintentional viewing; no aversion response in the IR)", f"{mpe10 * 1e3:.2f} mW/cm²", "same", "ICNIRP 2013 Table 5; ANSI "
        "Z136.1-2000 Table A as the NIU manual reproduces it; `safety/laser_hazard.py`")
    row("MPE, eye, 30,000 s (a working day; the basis for a Class 1 window)", f"{mpe_day * 1e3:.2f} mW/cm²", "same",
        "same")
    row("MPE, skin, 10 s", f"{skin10:.2f} W/cm²", "same", "ICNIRP 2013 Table 7; Z136.1-2000 Table B via NIU "
        "(C_A = 5 above 1,050 nm)")
    ael_iec = 3.9e-4 * 5 * 1           # W: IEC 60825-1, 1,050-1,400 nm, from 10 s on; C4 = 5, C7 = 1 (1,050-1,150 nm)
    row("Class 1 accessible emission limit (from 10 s on; 100 s is the Class 1 time base here)",
        f"{ael_iec * 1e3:.2f} mW", "same", "IEC 60825-1's 3.9e-4 C4 C7 W, with C4 = 5 and C7 = 1; use it to classify. "
        f"`safety/laser_hazard.py`'s MPE(30,000 s) x 7 mm pupil (0.385 cm²), {ael * 1e3:.2f} mW, is a little lower")
    row("Collimated beam inside the head (if a head cover came off)",
        f"Ø {d_col[0]:.0f}-{d_col[1]:.0f} mm, {div_col * 1e3:.1f} mrad", "same",
        f"2 x f_col x NA, NA {NA_BEAM[0]}-{NA_BEAM[1]} (estimate); core / f_col")
    v = both(lambda p: LH.nhz_direct_m(p, mpe10, div_col) / 1000, lambda x: f"{x:.0f} km")
    row("NHZ, the collimated beam", *v, "full power in a beam this narrow reaches the horizon: the head must "
        "never be opened with the laser able to emit")
    row("Focus (geometric image of the core) and working spot",
        f"{focus_um[0]:.0f}-{focus_um[1]:.0f} µm; {SPOT_MM[0]:.0f}-{SPOT_MM[1]:.0f} mm by defocus", "same",
        "f_foc / f_col x core; architecture.md section 3")
    v = both(lambda p: (p / (PI * (SPOT_MM[1] / 20) ** 2) / 1e3, p / (PI * (SPOT_MM[0] / 20) ** 2) / 1e3),
             lambda x: f"{x[0]:.0f}-{x[1]:.0f} kW/cm²")
    row("Irradiance at the working spot", *v, "P / spot area")
    v = both(lambda p: (nhz_cone_m(p, cone[1]), nhz_cone_m(p, cone[0])), lambda x: f"{x[0]:.0f}-{x[1]:.0f} m")
    row("NHZ, direct beam past the focus", *v, f"cone {cone[0]:.2f}-{cone[1]:.2f} rad full (D / f_foc)")
    v = both(lambda p: (LH.nhz_direct_m(p, mpe10, cone[1], r_cu), LH.nhz_direct_m(p, mpe10, cone[0], r_cu)),
             lambda x: f"{x[0]:.0f}-{x[1]:.0f} m")
    row("NHZ, mirror return off flat polished copper", *v, f"R = {r_cu:.3f} (Johnson and Christy)")
    v = both(lambda p: (min(LH.nhz_convex_m(p, mpe10, f, a) for f, a in LH.CONVEX.values()),
                        max(LH.nhz_convex_m(p, mpe10, f, a) for f, a in LH.CONVEX.values())),
             lambda x: f"{x[0]:.1f}-{x[1]:.1f} m")
    row("NHZ, glints off the convex melt pool", *v, "5-15 % of the beam into a 10-45° cone (estimate)")
    v = both(lambda p: LH.nhz_diffuse_m(p, mpe10, LH.RHO_DIFFUSE[1070]), lambda x: f"{x:.1f} m")
    row("NHZ, diffuse off powder and oxide", *v, f"Lambertian, rho {LH.RHO_DIFFUSE[1070]} (estimate)")
    v = both(lambda p: (nhz_cone_m(p, 2 * NA_FIBER), nhz_cone_m(p, 2 * min(NA_BEAM))),
             lambda x: f"{x[0]:.0f}-{x[1]:.0f} m")
    row("NHZ, a broken fiber or an open QBH outside the chamber", *v,
        f"full angle {2 * min(NA_BEAM):.2f}-{2 * NA_FIBER:.2f} rad (estimate): from the beam's own NA (a clean break) "
        "to the fiber's (a shattered end); the fiber runs outside the chamber")
    v = both(lambda p: (LH.fire_distance_m(p, cone[1], 10.0), LH.fire_distance_m(p, cone[0], 10.0)),
             lambda x: f"{x[0]:.1f}-{x[1]:.1f} m")
    row("Direct beam above 10 W/cm² (ignites paper, cloth, plastics)", *v, "LSO rule of thumb (estimate)")
    v = both(lambda p: (LH.nhz_direct_m(p, skin10, cone[1]), LH.nhz_direct_m(p, skin10, cone[0])),
             lambda x: f"{x[0]:.1f}-{x[1]:.1f} m")
    row("Skin NHZ, direct beam (10 s)", *v, "anywhere in the 0.85 m chamber: no hands inside while it can emit")
    v = both(lambda p: LH.od(p / LH.PUPIL_CM2, mpe10), lambda x: f"≥ {x:.1f}")
    row("Eyewear OD, the full beam in the pupil", *v, "OD = log10(H0 / MPE), 7 mm pupil")
    v = both(lambda p: LH.od(LH.e_direct(p, 1.0, cone[0], r_cu), mpe10), lambda x: f"≥ {x:.1f}")
    row("Eyewear OD, the mirror return off copper at 1 m", *v, f"narrowest cone ({cone[0]:.2f} rad), the worst case")
    v = both(lambda p: f"D LB{LH.en207_lb(p / (PI * (d_col[0] / 20) ** 2))}", str)
    row("EN 207 damage scale, the collimated beam (head opened)", *v, "LBn holds 10^(n-3) W/cm² for 5 s (CW, EN 207:2017)")
    v = both(lambda p: f"D LB{LH.en207_lb(LH.e_direct(p, 1.0, cone[0], r_cu))}", str)
    row("EN 207 damage scale, the mirror return at 1 m", *v, "narrowest cone; the eyewear is for stray light in "
        "service, not a guard")
    for d in WINDOW_M:
        v = both(lambda p: (LH.od(LH.e_diffuse(p, d, LH.RHO_DIFFUSE[1070]), mpe_day),
                            LH.od(LH.e_convex(p, d, *LH.CONVEX["high"]), mpe_day),
                            LH.od(LH.e_direct(p, d, cone[0], r_cu), mpe_day)),
                 lambda x: f"{x[0]:.1f} / {x[1]:.1f} / {x[2]:.1f}")
        row(f"Window OD for Class 1 behind it, {d:.1f} m from the pool: diffuse / pool glints / flat mirror", *v,
            "30,000 s basis; the flat-mirror case only if the return can reach the window")
    v = both(lambda p: LH.e_direct(p, WINDOW_M[0], cone[0], r_cu), lambda x: f"{x:,.0f} W/cm²")
    row(f"Irradiance on a window {WINDOW_M[0]:.1f} m away that the mirror return reaches (narrowest cone)", *v,
        "no plastic filter holds this: keep the window out of every specular path, or use a camera")
    row(f"The mirror return's spot {ROOF_M:.1f}-{SKIN_M[0]:.1f} m from the pool (1/e² diameter, narrowest cone)",
        f"{cone[0] * ROOF_M * 1000:.0f}-{cone[0] * SKIN_M[0] * 1000:.0f} mm", "same",
        f"{cone[0]:.2f} rad x {ROOF_M:.1f}-{SKIN_M[0]:.1f} m (the roof by its opening, the nearest wall): what a sensor "
        "on the skin has to see")
    v = both(lambda p: (LH.e_direct(p, SKIN_M[1], cone[0], r_cu), LH.e_direct(p, SKIN_M[0], cone[0], r_cu)),
             lambda x: f"{x[0]:,.0f}-{x[1]:,.0f} W/cm²")
    row(f"Irradiance on a steel skin {SKIN_M[0]:.1f}-{SKIN_M[1]:.1f} m away (walls, door) that the mirror return "
        "reaches (narrowest cone)", *v, "the roof's Ø250 mm opening around the head is closed by a fabric bellows "
        "(silicone-coated glass fabric, BOM E06), not steel, and a return off a slightly tilted part goes up toward it")

    def e_peak(p, d_m):
        """Peak irradiance of the mirror return at d_m, W/cm²: laser_hazard.e_direct without its 7 mm pupil cap,
        which is for the eye, not for steel."""
        return 4 * r_cu * p / (math.pi * (cone[0] / math.sqrt(2) * d_m * 100) ** 2)

    v = both(lambda p: e_peak(p, ROOF_M), lambda x: f"{x:,.0f} W/cm²")
    row(f"Peak irradiance on the roof just outside its opening, {ROOF_M:.1f} m from the pool late in a 200 mm build",
        *v, "the same cone, without the 7 mm pupil cap the eye rows use; the fabric bellows in the opening is as close or closer")

    def melt_s(p, t_lo, t_hi, d_m=SKIN_M[0]):
        e = e_peak(p, d_m)
        return (STEEL_J_CM3 * t_lo / 10 / (STEEL_ABS[1] * e), STEEL_J_CM3 * t_hi / 10 / (STEEL_ABS[0] * e))
    v = both(lambda p: melt_s(p, *SKIN_MM), lambda x: f"{x[0]:.1f}-{x[1]:.1f} s")
    row(f"Time for that return to melt through a {SKIN_MM[0]:.0f}-{SKIN_MM[1]:.0f} mm steel wall or door "
        f"{SKIN_M[0]:.1f} m away, if no heat is conducted away", *v,
        f"absorptance {STEEL_ABS[0]}-{STEEL_ABS[1]}, oxidized or coated steel the fast end; "
        f"{STEEL_J_CM3 / 1000:.1f} kJ/cm³ to heat and melt steel (estimates). Conduction and radiation lengthen it, "
        "and a clean 3 mm wall may hold, so only a guard test settles it. IEC 60825-4 4.3.1 asks an unattended "
        "machine's guard to hold for at least 8 h")
    v = both(lambda p: tuple(1000 * math.sqrt(4 * a * t) for a, t in zip(STEEL_ALPHA, melt_s(p, *SKIN_MM))),
             lambda x: f"{x[0]:.0f}-{x[1]:.0f} mm")
    row("How far heat spreads along that wall in its melt-through time, sqrt(4αt)", *v,
        f"α = {STEEL_ALPHA[0] * 1e6:.0f} (stainless) to {STEEL_ALPHA[1] * 1e6:.0f} mm²/s (mild steel), handbook values "
        "(estimate). A thermal switch farther than this from the spot barely warms before the wall is through, "
        "so switches would need a pitch of a few cm over every surface the return can reach")
    v = both(lambda p: melt_s(p, ROOF_MM, ROOF_MM, ROOF_M), lambda x: f"{x[0]:.1f}-{x[1]:.1f} s")
    row(f"The same for the {ROOF_MM:.0f} mm roof plate just outside its opening, {ROOF_M:.1f} m away late in a "
        "200 mm build", *v, "as above; the fabric bellows in the opening would go much faster")
    for t0, t1, lab in T_STOP_S:
        v = both(lambda p: (p * t0, p * t1),
                 lambda x: f"{x[0]:.3g} J" if x[0] == x[1] else f"{x[0]:.3g}-{x[1]:.3g} J")
        row(f"Energy on a stationary spot before the beam stops: {lab}", *v, "P x t")

    lines = ["# CuDED-1 laser-hazard numbers for the LSO (`lso_numbers.py`)", "",
             f"Inputs: {POWERS[0]:.0f} W (and {POWERS[1]:.0f} W, decision 3) CW at {LAM} nm, {CORE_UM} µm core, "
             f"collimator f = {F_COL:.0f} mm, focus f = {F_FOC[0]:.0f}-{F_FOC[1]:.0f} mm, run "
             f"{SPOT_MM[0]:.0f}-{SPOT_MM[1]:.0f} mm out of focus. Formulas and MPE values: "
             "`custom-ded/safety/laser_hazard.py` (ICNIRP 2013, and ANSI Z136.1-2000 as the NIU manual reproduces it), imported. "
             "At 1,080 nm the MPE factors are those at 1,070 nm (C_A = 5, C_C = 1 below 1,150 nm). Screening "
             "estimates for the request; the LSO's evaluation decides.", "",
             "**The wavelength is 1,080 ± 5 nm** (the Raycus RFL-C1000's user guide, Table 5). The MPEs and the "
             "numbers below don't change across 1,075-1,085 nm, but filter ratings do: Thorlabs' LG1 eyewear is rated "
             "OD 7+ (D LB6) to 1,080 nm and only OD 5+ (DIRM LB5) from 1,080 to 1,090 nm (spec sheet 6352-S01 Rev K), "
             "below the OD 5.7 needed for the full beam; Laservision's P5P21 window is OD 7+ at 1,075-1,081 nm and "
             "OD 6+ at 1,081-1,090 nm, more than the window OD below, but neither page gives a damage rating. So "
             "eyewear and windows should be rated through at least 1,090 nm, or the unit's spectrum measured.", "",
             "| Quantity | 1 kW | 1.5 kW | Basis |", "|---|---|---|---|"]
    lines += [f"| {a} | {b} | {c} | {d} |" for a, b, c, d in rows]
    (HERE / "lso-numbers.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
