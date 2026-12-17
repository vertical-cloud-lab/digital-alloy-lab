"""Laser hazard screening for the custom copper DED study (issue 469): MPE, NHZ, eyewear and window OD, back reflection.

    python custom-ded/safety/laser_hazard.py      # writes out/laser_hazard.csv, out/laser_hazard.md

What it does, for each candidate source (1070 nm fiber 0.5/1/2 kW, 450 nm blue diode 0.2/0.5/1 kW, 515 nm green 1 kW):

1. MPE for the eye and skin at 0.25 s, 10 s and 30 000 s (point source), as ANSI Z136.1 tabulates them.
2. Nominal hazard zone (NHZ) for the direct beam past the focus, a specular return from a flat polished copper
   substrate, a 5-15 % specular return from a convex melt pool, and a diffuse (Lambertian) return from powder and
   oxidized metal.
3. Optical density (OD) for eyewear (direct beam in a 7 mm pupil, and stray light at 0.3 and 1 m), and for a viewing
   window in a Class 1 enclosure (Class 1 limit = MPE at 30 000 s x 7 mm pupil).
4. Distances at which the direct or reflected beam is still a fire hazard (2 and 10 W/cm2).
5. Back reflection into the processing head and the fiber, against tilt and defocus.

Sources for the formulas and inputs (every number below is one of these or labeled "estimate"):
- MPE: ANSI Z136.1-2014 Table 5a (eye) and Table 7 (skin); Z136.1-2022 kept these point-source values as far as the
  university manuals that quote it show. The standard is paywalled; the working parts were read through the NIU Laser
  Safety Manual (2023), https://housing.niu.edu/policies/_pdf/laser-safety-manual23.pdf (CW Nd:YAG eye MPE 5.0 CC
  mW/cm2 at t >= 10 s, skin 0.2 CA W/cm2, CA = 5 at 1.05-1.4 um), and ICNIRP 2013 laser guidelines,
  https://doi.org/10.1097/HP.0b013e3182983fd4 (same values; blue-light C_B = 10^(0.02(lambda-450)), photochemical
  10 mJ/cm2 C_B for 10-100 s and 0.1 mW/cm2 C_B beyond 100 s).
- NHZ, OD and the lens-on-laser formula: Z136.1 Appendix B, as used in PR 266 desktop-lpbf/safety_calcs.py and
  desktop-lpbf/pareto/safety/nhz.py (branch claude/desktop-lpbf-fast-track). OD = log10(H0/MPE). Z136.1's beam
  formulas take 1/e diameters and angles; for a Gaussian the 1/e angle is the 1/e2 angle / sqrt(2).
- Class 1 limit: IEC 60825-1:2014 gives 3.9e-4 C4 C7 W = 1.95 mW at 1070 nm, 3.9e-5 C3 W = 39 uW at 450 nm
  (photochemical, t > 100 s) and 0.39 mW at 515 nm (thermal); MPE(30 000 s) x 0.385 cm2 reproduces these.
- Copper reflectance at normal incidence: Johnson and Christy 1972 optical constants,
  https://doi.org/10.1103/PhysRevB.6.4370, via refractiveindex.info (Cu/Johnson): R = 0.973 at 1070 nm, 0.588 at
  515 nm, 0.538 at 450 nm (polished, room temperature; R = ((n-1)^2 + k^2) / ((n+1)^2 + k^2)).
- Head optics (estimate): generic coaxial powder DED heads, process fiber 400-600 um core, collimator 100 mm,
  focusing lens 200-300 mm, beam NA 0.08-0.2 out of the fiber. The full cone past the focus is D/f.
- Melt-pool specular fraction (5-15 %) and cone (10-45 deg half-angle): estimate, set by a pool 1-2 mm wide whose
  top is a dome of 1-10 mm radius (cone half-angle about 2 atan(spot radius / dome radius)).

Every result is a screening estimate for the design study. The LSO's hazard evaluation (Z136.1 section 3, Z136.9 for
manufacturing), the vendor's classification and an IEC 60825-4 guard test decide.
"""
from __future__ import annotations

import csv
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
PI = math.pi
PUPIL_CM2 = PI * 0.35 ** 2          # 7 mm limiting aperture, 400-1400 nm (Z136.1 Table 8): 0.385 cm2
DURATIONS_S = (0.25, 10.0, 30000.0)

# Copper, polished, room temperature (Johnson and Christy 1972 via refractiveindex.info): (n, k)
CU_NK = {450: (1.240, 2.393), 515: (1.189, 2.598), 1070: (0.353, 7.079)}


def cu_reflectance(lam_nm: int) -> float:
    n, k = CU_NK[lam_nm]
    return ((n - 1) ** 2 + k ** 2) / ((n + 1) ** 2 + k ** 2)


# ---------------------------------------------------------------------------------------------------------------
# MPE (point source, alpha <= alpha_min = 1.5 mrad), W/cm2 averaged over the exposure
# ---------------------------------------------------------------------------------------------------------------
def c_a(lam_nm: float) -> float:
    if lam_nm < 700:
        return 1.0
    if lam_nm < 1050:
        return 10 ** (0.002 * (lam_nm - 700))
    return 5.0


def c_c(lam_nm: float) -> float:
    if lam_nm < 1150:
        return 1.0
    if lam_nm < 1200:
        return 10 ** (0.018 * (lam_nm - 1150))
    return 8.0


def c_b(lam_nm: float) -> float:
    """Blue-light (photochemical) factor, 400-600 nm."""
    if lam_nm < 450:
        return 1.0
    return 10 ** (0.02 * (lam_nm - 450))


def mpe_eye(lam_nm: float, t_s: float) -> tuple[float, str]:
    """Ocular MPE in W/cm2 and the governing limit (Z136.1 Table 5a, point source, 400-1400 nm, t >= 18 us)."""
    if 400 <= lam_nm < 700:
        thermal = 1.8e-3 * t_s ** 0.75 / t_s if t_s <= 10 else 1.0e-3
        photo = math.inf
        if lam_nm < 600 and t_s >= 10:
            photo = (1.0e-2 * c_b(lam_nm) / t_s) if t_s <= 100 else 1.0e-4 * c_b(lam_nm)
        return (thermal, "thermal") if thermal <= photo else (photo, "photochemical")
    if 700 <= lam_nm < 1400:
        if t_s <= 10:
            h = (1.8e-3 * c_a(lam_nm) if lam_nm < 1050 else 9.0e-3 * c_c(lam_nm)) * t_s ** 0.75
            return h / t_s, "thermal"
        return 1.0e-3 * c_a(lam_nm) * c_c(lam_nm), "thermal"
    raise ValueError(f"wavelength {lam_nm} nm outside 400-1400 nm")


def mpe_skin(lam_nm: float, t_s: float) -> float:
    """Skin MPE in W/cm2 (Z136.1 Table 7, 400-1400 nm). For t > 10 s over more than 100 cm2 of skin, Z136.1 lowers it."""
    if t_s <= 10:
        return 1.1 * c_a(lam_nm) * t_s ** 0.25 / t_s
    return 0.2 * c_a(lam_nm)


def class1_ael_w(lam_nm: float) -> float:
    """Class 1 accessible emission limit for long exposure (t > 100 s), W: MPE(30 000 s) x 7 mm pupil."""
    return mpe_eye(lam_nm, 30000.0)[0] * PUPIL_CM2


# ---------------------------------------------------------------------------------------------------------------
# Sources and heads (estimates unless noted)
# ---------------------------------------------------------------------------------------------------------------
SOURCES = [
    # name, wavelength nm, powers W, beam full angle past the focus (1/e2) low/high rad, fiber core um,
    # collimator f mm, focus f mm, eye-exposure basis for the NHZ headline (Z136.1: 0.25 s aversion response for
    # unintended visible viewing, 10 s for IR)
    dict(name="IR fiber laser", lam=1070, powers=(500.0, 1000.0, 2000.0), phi=(0.06, 0.10), core_um=400,
         f_col=100.0, f_foc=200.0, basis_t=10.0),
    dict(name="Blue diode laser", lam=450, powers=(200.0, 500.0, 1000.0), phi=(0.08, 0.15), core_um=600,
         f_col=100.0, f_foc=250.0, basis_t=0.25),
    dict(name="Green disk/fiber laser", lam=515, powers=(1000.0,), phi=(0.06, 0.10), core_um=200,
         f_col=100.0, f_foc=200.0, basis_t=0.25),
]
DIST_M = (0.3, 1.0)                 # operator distances for stray-light OD (estimate: at the cell wall, at 1 m)
WINDOW_M = (0.3, 0.5)               # viewing window distance from the melt pool (estimate)
CONVEX = {"low": (0.05, 45.0), "mid": (0.10, 20.0), "high": (0.15, 10.0)}   # (specular fraction, cone half-angle deg)
RHO_DIFFUSE = {1070: 0.7, 515: 0.5, 450: 0.4}   # estimate: share of power scattered diffusely (1 - A - specular)
FIRE_W_CM2 = (10.0, 2.0)            # estimate: LSO rules of thumb for igniting paper, cloth and plastics
# Barrier ratings, W/cm2 for 100 s with a 1 mm beam: Newport PLSP panels 2,500 at 1050-1400 nm and 1,000 at
# 315-1050 nm (https://www.newport.com/f/laser-safety-barriers). Larger beams fail at lower irradiance (EN 12254
# beam-size factor), so the standoff below is a floor, not a design value.
BARRIER_W_CM2 = {1070: 2500.0, 515: 1000.0, 450: 1000.0}


def nhz_direct_m(p_w: float, mpe: float, phi_e2: float, r: float = 1.0) -> float:
    """Distance from the focus at which the diverging beam (or its flat-mirror image, reflectance r) falls to the
    MPE: (1/phi_1/e) sqrt(4 r P / (pi MPE)); phi_1/e = phi_1/e2 / sqrt(2). cm -> m."""
    phi_e = phi_e2 / math.sqrt(2)
    return math.sqrt(4 * r * p_w / (PI * mpe)) / phi_e / 100.0


def omega_cone(half_deg: float) -> float:
    return 2 * PI * (1 - math.cos(math.radians(half_deg)))


def nhz_convex_m(p_w: float, mpe: float, frac: float, half_deg: float) -> float:
    """Specular return spread uniformly into a cone: I = f P / Omega (W/sr); NHZ = sqrt(I / MPE). cm -> m."""
    return math.sqrt(frac * p_w / omega_cone(half_deg) / mpe) / 100.0


def nhz_diffuse_m(p_w: float, mpe: float, rho: float) -> float:
    """Lambertian, normal viewing: sqrt(rho P / (pi MPE)). cm -> m."""
    return math.sqrt(rho * p_w / (PI * mpe)) / 100.0


def e_direct(p_w: float, d_m: float, phi_e2: float, r: float = 1.0) -> float:
    """Peak irradiance (W/cm2) of the diverging beam at d_m from the focus, capped at the full power in a 7 mm pupil."""
    d_cm = phi_e2 / math.sqrt(2) * d_m * 100
    return min(4 * r * p_w / (PI * d_cm ** 2), r * p_w / PUPIL_CM2)


def e_convex(p_w: float, d_m: float, frac: float, half_deg: float) -> float:
    return frac * p_w / omega_cone(half_deg) / (d_m * 100) ** 2


def e_diffuse(p_w: float, d_m: float, rho: float) -> float:
    return rho * p_w / (PI * (d_m * 100) ** 2)


def od(e_w_cm2: float, mpe: float) -> float:
    return max(0.0, math.log10(e_w_cm2 / mpe)) if e_w_cm2 > 0 else 0.0


def en207_lb(e_w_cm2: float) -> int:
    """EN 207 scale number for CW (D) use, 315-1400 nm: LBn holds up to 10^(n+1) W/m2 = 10^(n-3) W/cm2."""
    return max(1, math.ceil(math.log10(e_w_cm2)) + 3)


def fire_distance_m(p_w: float, phi_e2: float, e_fire: float, r: float = 1.0) -> float:
    """Distance from the focus beyond which the diverging beam's peak irradiance is below e_fire (W/cm2)."""
    return math.sqrt(4 * r * p_w / (PI * e_fire)) / (phi_e2 / math.sqrt(2)) / 100.0


# ---------------------------------------------------------------------------------------------------------------
# Back reflection into the head and the fiber (screening geometry, top-hat cones and spots)
# ---------------------------------------------------------------------------------------------------------------
def circle_overlap(r1: float, r2: float, d: float) -> float:
    """Area of overlap of two circles of radii r1, r2 whose centers are d apart."""
    if d >= r1 + r2:
        return 0.0
    if d <= abs(r1 - r2):
        return PI * min(r1, r2) ** 2
    a = r1 ** 2 * math.acos((d ** 2 + r1 ** 2 - r2 ** 2) / (2 * d * r1))
    b = r2 ** 2 * math.acos((d ** 2 + r2 ** 2 - r1 ** 2) / (2 * d * r2))
    c = 0.5 * math.sqrt((-d + r1 + r2) * (d + r1 - r2) * (d - r1 + r2) * (d + r1 + r2))
    return a + b - c


def back_reflection(src: dict, p_w: float, tilt_deg: float, defocus_mm: float, surface: str, head: int = 0) -> dict:
    """Power returned into the head's clear aperture and onto the fiber core.

    surface = "flat": polished copper at the wavelength's reflectance (first light on a bare substrate, or a lap
    over a smooth solidified track). The mirror image of the focused cone comes back tilted by 2 x tilt.
    surface = "pool": the "high" convex melt-pool case (15 % into a 10 deg cone), centered on the axis when untilted.
    surface = "diffuse": Lambertian at RHO_DIFFUSE; the head collects sin^2(theta_h) of it.
    Head acceptance half-angle theta_h = the focused cone's half-angle, phi[head] / 2 (head 0 = narrow cone, 1 = wide;
    a wide head collects more of the pool's and the diffuse return, and needs more tilt to clear the mirror return).
    At the fiber: the spot images back onto the core (radius rc), blurred by the defocus, 2 dz theta_h (f_col/f_foc),
    and displaced laterally by 2 dz tilt (f_col/f_foc).
    """
    th = src["phi"][head] / 2                   # rad, head acceptance half-angle
    tilt = math.radians(tilt_deg)
    m = src["f_col"] / src["f_foc"]
    rc = src["core_um"] / 2000.0                # mm
    if surface == "flat":
        r = cu_reflectance(src["lam"])
        into_head = r * circle_overlap(th, th, 2 * tilt) / (PI * th ** 2)
        dz = defocus_mm
    elif surface == "pool":
        frac, half = CONVEX["high"]
        cone = math.radians(half)
        # the cone (half-angle `cone`) centered 2 x tilt off axis, against the head's acceptance (half-angle th)
        into_head = frac * circle_overlap(cone, th, 2 * tilt) / (PI * cone ** 2)
        dz = defocus_mm + 2.5                   # estimate: a dome of 5 mm radius acts as a mirror of f = 2.5 mm
    else:
        into_head = RHO_DIFFUSE[src["lam"]] * math.sin(th) ** 2
        return {"into_head_W": p_w * into_head, "onto_core_W": None}
    blur = 2 * dz * th * m
    rb = math.hypot(rc, blur)
    shift = 2 * dz * math.tan(tilt) * m
    core_frac = circle_overlap(rb, rc, shift) / (PI * rb ** 2)
    return {"into_head_W": p_w * into_head, "onto_core_W": p_w * into_head * core_frac}


def min_tilt_to_clear_head_deg(src: dict, head: int = 0) -> float:
    """Tilt at which the flat-mirror return misses the acceptance cone entirely: 2 tilt >= 2 theta_h."""
    return math.degrees(src["phi"][head] / 2)


# ---------------------------------------------------------------------------------------------------------------
def main() -> None:
    OUT.mkdir(exist_ok=True)
    rows: list[dict] = []

    def add(source, lam, p, quantity, value, unit, basis):
        rows.append({"source": source, "wavelength_nm": lam, "power_W": p, "quantity": quantity,
                     "value": (f"{value:.4g}" if isinstance(value, float) else value), "unit": unit, "basis": basis})

    md: list[str] = []
    md.append("# Laser hazard numbers for the copper DED candidates (screening)\n")
    md.append("Written by `custom-ded/safety/laser_hazard.py`. Every number is a screening estimate; the LSO's "
              "evaluation decides. Inputs and sources are in the script's header.\n")

    # 1. MPE table
    md.append("## 1. MPE (point source)\n")
    md.append("| Wavelength | Eye 0.25 s | Eye 10 s | Eye 30 000 s | Skin 0.25 s | Skin 10 s | Skin 30 000 s | "
              "Class 1 limit (t > 100 s) |")
    md.append("|---|---|---|---|---|---|---|---|")
    for lam in (1070, 515, 450):
        eye = [mpe_eye(lam, t) for t in DURATIONS_S]
        skin = [mpe_skin(lam, t) for t in DURATIONS_S]
        md.append(f"| {lam} nm | " + " | ".join(f"{e * 1e3:.2f} mW/cm² ({g[:5]})" for e, g in eye) + " | "
                  + " | ".join(f"{s:.2f} W/cm²" for s in skin) + f" | {class1_ael_w(lam) * 1e3:.3f} mW |")
        for t, (e, g) in zip(DURATIONS_S, eye):
            add("all", lam, "", f"MPE eye, t = {t:g} s", e, "W/cm2", f"Z136.1 Table 5a ({g})")
        for t, s in zip(DURATIONS_S, skin):
            add("all", lam, "", f"MPE skin, t = {t:g} s", s, "W/cm2", "Z136.1 Table 7")
        add("all", lam, "", "Class 1 AEL, t > 100 s", class1_ael_w(lam), "W", "MPE(30 000 s) x 7 mm pupil")
        add("all", lam, "", "Cu reflectance, polished, normal", cu_reflectance(lam), "-", "Johnson and Christy 1972")
    md.append("")
    md.append("Z136.1 uses 0.25 s for unintended viewing of visible beams (the aversion response), 10 s for IR, and "
              "30 000 s for a full day of intended viewing (the basis for a window in a Class 1 enclosure). At 450 nm "
              "the photochemical (blue-light) limit governs from 10 s on, so the long-exposure MPE is 50 times lower "
              "than at 1070 nm. Polished copper reflects "
              + ", ".join(f"{cu_reflectance(l):.3f} at {l} nm" for l in (1070, 515, 450)) + " (Johnson and Christy).\n")

    # 2. NHZ and OD per source
    md.append("## 2. NHZ, eyewear OD and window OD by source and power\n")
    md.append("NHZ headline basis: 10 s for 1070 nm, 0.25 s for 450/515 nm (10 s in brackets). Ranges are over the "
              "head's beam cone (narrow-wide) for the direct and flat-specular cases, and over the convex-pool cases "
              "(5 % in 45°, 10 % in 20°, 15 % in 10°).\n")
    md.append("| Source | P | NHZ direct beam past focus | NHZ flat Cu mirror | NHZ convex pool | NHZ diffuse | "
              "Eyewear OD, beam in pupil | OD, stray at 1 m | Window OD (Class 1), pool at 0.3 m: diffuse / convex / "
              "flat mirror | Fire reach of beam (10 / 2 W/cm²) | Skin NHZ, direct beam (10 s) |")
    md.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for s in SOURCES:
        lam = s["lam"]
        r_cu = cu_reflectance(lam)
        rho = RHO_DIFFUSE[lam]
        for p in s["powers"]:
            m_b, _ = mpe_eye(lam, s["basis_t"])
            m10, _ = mpe_eye(lam, 10.0)
            m_long, _ = mpe_eye(lam, 30000.0)
            nd = [nhz_direct_m(p, m_b, phi) for phi in s["phi"]]
            nd10 = [nhz_direct_m(p, m10, phi) for phi in s["phi"]]
            nf = [nhz_direct_m(p, m_b, phi, r_cu) for phi in s["phi"]]
            nc = {k: nhz_convex_m(p, m_b, f, h) for k, (f, h) in CONVEX.items()}
            nc10 = {k: nhz_convex_m(p, m10, f, h) for k, (f, h) in CONVEX.items()}
            ndf = nhz_diffuse_m(p, m_b, rho)
            ndf10 = nhz_diffuse_m(p, m10, rho)
            od_beam = od(p / PUPIL_CM2, m_b)
            od_beam10 = od(p / PUPIL_CM2, m10)
            # stray at 1 m: the worst of convex (high) and diffuse; flat-mirror stray at 1 m reported separately
            e1_conv = e_convex(p, 1.0, *CONVEX["high"])
            e1_diff = e_diffuse(p, 1.0, rho)
            e1_flat = e_direct(p, 1.0, s["phi"][0], r_cu)
            od_stray = od(max(e1_conv, e1_diff), m_b)
            od_stray10 = od(max(e1_conv, e1_diff), m10)
            # window at 0.3 m, Class 1 basis
            ew = {"diffuse": e_diffuse(p, 0.3, rho), "convex": e_convex(p, 0.3, *CONVEX["high"]),
                  "flat": e_direct(p, 0.3, s["phi"][0], r_cu), "direct": e_direct(p, 0.3, s["phi"][0])}
            odw = {k: od(v, m_long) for k, v in ew.items()}
            fire = [fire_distance_m(p, s["phi"][0], e) for e in FIRE_W_CM2]
            skin = [nhz_direct_m(p, mpe_skin(lam, 10.0), phi) for phi in s["phi"]]
            standoff = fire_distance_m(p, s["phi"][0], BARRIER_W_CM2[lam])
            vis = lam < 700
            md.append(
                f"| {s['name']} {lam} nm | {p / 1e3:g} kW | {nd[1]:.0f}-{nd[0]:.0f} m"
                + (f" [{nd10[1]:.0f}-{nd10[0]:.0f}]" if vis else "")
                + f" | {nf[1]:.0f}-{nf[0]:.0f} m | {nc['low']:.1f}-{nc['high']:.1f} m"
                + (f" [{nc10['low']:.1f}-{nc10['high']:.1f}]" if vis else "")
                + f" | {ndf:.1f} m" + (f" [{ndf10:.1f}]" if vis else "")
                + f" | {od_beam:.1f}" + (f" [{od_beam10:.1f}]" if vis else "")
                + f" | {od_stray:.1f}" + (f" [{od_stray10:.1f}]" if vis else "")
                + f" | {odw['diffuse']:.1f} / {odw['convex']:.1f} / {odw['flat']:.1f}"
                + f" | {fire[0]:.1f} / {fire[1]:.1f} m | {skin[1]:.1f}-{skin[0]:.1f} m |")
            src = f"{s['name']} {lam} nm"
            for t_lab, mm, ndd, ncc, ndff, odb, ods in (
                    (f"{s['basis_t']:g} s", m_b, nd, nc, ndf, od_beam, od_stray),
                    ("10 s", m10, nd10, nc10, ndf10, od_beam10, od_stray10)):
                if t_lab == "10 s" and s["basis_t"] == 10.0:
                    continue
                add(src, lam, p, f"NHZ direct beam from focus, narrow head ({t_lab})", ndd[0], "m",
                    f"phi 1/e2 {s['phi'][0]} rad, lens-on-laser formula")
                add(src, lam, p, f"NHZ direct beam from focus, wide head ({t_lab})", ndd[1], "m",
                    f"phi 1/e2 {s['phi'][1]} rad")
                for k, (f, h) in CONVEX.items():
                    add(src, lam, p, f"NHZ convex pool {k}: {f:.0%} in {h:g} deg ({t_lab})", ncc[k], "m",
                        "I = f P / Omega; estimate")
                add(src, lam, p, f"NHZ diffuse, rho {rho} ({t_lab})", ndff, "m", "Lambertian, normal viewing")
                add(src, lam, p, f"Eyewear OD, full beam in 7 mm pupil ({t_lab})", odb, "OD", "log10(P/A/MPE)")
                add(src, lam, p, f"Eyewear OD, stray at 1 m ({t_lab})", ods, "OD", "worst of convex-high and diffuse")
            add(src, lam, p, "NHZ flat polished Cu mirror, narrow head", nf[0], "m", f"R {r_cu:.3f}")
            add(src, lam, p, "NHZ flat polished Cu mirror, wide head", nf[1], "m", f"R {r_cu:.3f}")
            add(src, lam, p, "Irradiance at 1 m, flat-mirror return (narrow head)", e1_flat, "W/cm2",
                "for curtain and eyewear damage ratings")
            add(src, lam, p, "EN 207 scale for the flat-mirror return at 1 m", f"D LB{en207_lb(e1_flat)}", "-",
                "LBn holds 10^(n-3) W/cm2 (CW); screening")
            for k, v in ew.items():
                add(src, lam, p, f"Window OD for Class 1, {k} at 0.3 m", odw[k], "OD",
                    f"E {v:.3g} W/cm2 vs MPE(30 000 s)")
                add(src, lam, p, f"Irradiance on a window at 0.3 m, {k}", v, "W/cm2", "for window damage ratings")
            add(src, lam, p, "Minimum focus-to-barrier standoff for a rated panel (1 mm-beam rating)", standoff, "m",
                f"{BARRIER_W_CM2[lam]:g} W/cm2 for 100 s (Newport PLSP); narrow head; a floor, not a design value")
            add(src, lam, p, "Skin NHZ, direct beam, 10 s (narrow head)", skin[0], "m", "Z136.1 Table 7 MPE")
            add(src, lam, p, "Skin NHZ, direct beam, 10 s (wide head)", skin[1], "m", "Z136.1 Table 7 MPE")
            for e, d in zip(FIRE_W_CM2, fire):
                add(src, lam, p, f"Fire reach of the direct beam (>= {e:g} W/cm2)", d, "m", "narrow head; estimate")
    md.append("")

    # 3. Back reflection
    md.append("## 3. Back reflection into the head and fiber (screening)\n")
    md.append("Polished copper returns most of an IR beam: with the surface square to the beam, the mirror image of "
              "the focused cone re-enters the head and is imaged back onto the fiber. Tilt moves the return off the "
              "acceptance cone; defocus blurs and (with tilt) displaces it on the fiber face.\n")
    md.append("| Source | P | Surface | Tilt | Defocus | Into head (optics, nozzle, ferrule) | Onto fiber core |")
    md.append("|---|---|---|---|---|---|---|")
    for s in SOURCES:
        p = s["powers"][1] if len(s["powers"]) > 1 else s["powers"][0]
        for surface in ("flat", "pool", "diffuse"):
            cases = ((0.0, 0.0), (0.0, 3.0), (1.0, 3.0), (3.0, 3.0), (5.0, 3.0)) if surface != "diffuse" else ((0.0, 0.0),)
            for tilt, dz in cases:
                br = back_reflection(s, p, tilt, dz, surface)
                core = "n/a" if br["onto_core_W"] is None else f"{br['onto_core_W']:.0f} W"
                md.append(f"| {s['name']} {s['lam']} nm | {p / 1e3:g} kW | {surface} | {tilt:g}° | {dz:g} mm | "
                          f"{br['into_head_W']:.0f} W | {core} |")
                add(f"{s['name']} {s['lam']} nm", s["lam"], p, f"Back reflection into head, {surface}, tilt {tilt:g} deg, "
                    f"defocus {dz:g} mm", br["into_head_W"], "W", "screening geometry")
                if br["onto_core_W"] is not None:
                    add(f"{s['name']} {s['lam']} nm", s["lam"], p, f"Back reflection onto core, {surface}, tilt {tilt:g} "
                        f"deg, defocus {dz:g} mm", br["onto_core_W"], "W", "screening geometry")
        brw = back_reflection(s, p, 0.0, 0.0, "pool", head=1)
        md.append(f"| {s['name']} {s['lam']} nm | {p / 1e3:g} kW | pool, wide head | 0° | 0 mm | "
                  f"{brw['into_head_W']:.0f} W | {brw['onto_core_W']:.0f} W |")
        add(f"{s['name']} {s['lam']} nm", s["lam"], p, "Back reflection into head, pool, wide head, tilt 0", brw["into_head_W"],
            "W", "screening geometry")
        md.append(f"| | | | tilt that clears the head for a flat mirror: {min_tilt_to_clear_head_deg(s, 0):.1f}° (narrow) - "
                  f"{min_tilt_to_clear_head_deg(s, 1):.1f}° (wide) | | | |")
        add(f"{s['name']} {s['lam']} nm", s["lam"], p, "Tilt that clears the head, flat mirror (narrow - wide head)",
            f"{min_tilt_to_clear_head_deg(s, 0):.1f}-{min_tilt_to_clear_head_deg(s, 1):.1f}", "deg", "2 tilt >= cone")
    md.append("")
    md.append("Reading: a bare polished Cu substrate square to an IR beam can send nearly all of the power back to "
              "the fiber; a 3-5° tilt (or a rough, oxidized or grit-blasted start surface) removes the mirror "
              "return, and what is left is the convex pool's few percent. Fiber lasers need that kept below their "
              "rated back-reflection level; ask the vendor for core and cladding limits.\n")

    with open(OUT / "laser_hazard.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    (OUT / "laser_hazard.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
