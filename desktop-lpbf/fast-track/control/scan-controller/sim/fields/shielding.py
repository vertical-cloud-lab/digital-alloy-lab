"""Shielding effectiveness of the scan controller's three enclosure options (issue 551).

Models (all labeled "model" in the outputs; inputs labeled by where they come from):
- Wall, magnetic field, any frequency: Kaden's closed spherical shell of the enclosure's volume-equivalent radius a,
  S = cosh(kt) + (1/3)(k a / mu_r + 2 mu_r / (k a)) sinh(kt), k = (1 + j)/delta. It holds the static
  ferromagnetic term (2 mu_r t / 3a), the low-frequency eddy-current term (omega mu0 sigma a t / 3) and the
  thick-wall absorption. This is the enclosure-scale answer for magnetic fields; the plane-sheet Schelkunoff
  formula over-states low-frequency magnetic shielding of small boxes.
- Wall, electric near field and plane wave: Schelkunoff's plane sheet, exact transmission-line form,
  T = 4 Zw Zs / (Zw + Zs)^2 e^(-gamma t) / (1 - ((Zs - Zw)/(Zs + Zw))^2 e^(-2 gamma t)),
  with the wave impedance Zw = 377 ohm (plane wave) or 1 / (2 pi f eps0 r) (electric near field at r).
- Apertures and seams, electric and plane-wave: SE = 20 log10(lambda / 2L) per opening of longest side L (Ott,
  Electromagnetic Compatibility Engineering, 2009, sec. 6.10), 0 dB above c / 2L; openings add in amplitude
  (worst case, in phase).
- Apertures, magnetic near field: Bethe small-hole leakage, the field a distance d inside an opening of
  equivalent diameter D: H_in / H_out = alpha_m / (2 pi d^3), alpha_m = D^3 / 6 (frequency-independent below
  the opening's resonance).
- Total: the wall's leakage and every opening's leakage summed in amplitude.

    python3 shielding.py          # out/shielding.json, img/shielding_*.png (+ img/video/)
"""
from __future__ import annotations

import json
import math
import pathlib

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"
IMG = HERE / "img"
MU0 = 4e-7 * math.pi
EPS0 = 8.8541878128e-12
C0 = 299792458.0
ETA0 = 376.730313668

# ------------------------------------------------------------------------------------------------
# Materials. sigma in S/m, t in m. "basis" says where each number comes from.
# ------------------------------------------------------------------------------------------------
MATERIALS = {
    "al_diecast": dict(label="Die-cast aluminum (Hammond 1590), 2.0 mm", sigma=1.4e7, mu_r=1.0, t=2.0e-3,
                       sigma_range=(1.2e7, 1.6e7),
                       basis="t: Hammond 1590 data sheet, wall ~0.08 in. (2 mm), 2.25-2.5 mm on some drawings "
                             "(data sheet); sigma: 21-27 % IACS for A380/ADC12-type die-casting alloys (published "
                             "range; Hammond names no grade), 25 % used (estimate)"),
    "steel_din": dict(label="Steel DIN-rail enclosure, 1.0 mm cold-rolled", sigma=6.0e6, mu_r=200.0, t=1.0e-3,
                      mu_range=(100.0, 300.0),
                      basis="sigma ~10 % IACS and mu_r 100-300 at low field for cold-rolled low-carbon steel "
                            "(published ranges); 200 used (estimate); mu_r falls at MHz (ignored: conservative "
                            "for absorption only)"),
    "can_tinplate": dict(label="Tin-plated steel shield can, 0.25 mm", sigma=6.0e6, mu_r=200.0, t=0.25e-3,
                         basis="tin-plated cold-rolled steel cans 0.2-0.3 mm (vendor catalogs, e.g. board-level "
                               "shield cans); steel values as above (estimate)"),
    "pla_protopasta": dict(label="Conductive PLA (Proto-pasta), 3 mm print", sigma=1.0 / 0.30, mu_r=1.0, t=3.0e-3,
                           rho_ohm_cm=30.0,
                           basis="Proto-pasta: 15 ohm cm molded, 30 ohm cm printed along layers, 115 ohm cm "
                                 "across layers (vendor data, MatterHackers/Adafruit listings); 30 ohm cm used"),
    "pla_graphene": dict(label="Graphene PLA (Black Magic 3D), 3 mm print", sigma=1.0 / 0.006, mu_r=1.0, t=3.0e-3,
                         rho_ohm_cm=0.6,
                         basis="0.6 ohm cm (company figure in press coverage; launch sheet 1 ohm cm); printed "
                               "parts are usually worse than the filament (published studies)"),
    "electrifi": dict(label="Electrifi (copper-polyester), 3 mm print", sigma=1.0 / 6.0e-5, mu_r=1.0, t=3.0e-3,
                      rho_ohm_cm=0.006, rho_range_ohm_cm=(0.001, 0.1),
                      basis="0.006 ohm cm (retailer spec sheet); 0.001-0.1 ohm cm (Multi3D's own copy via "
                            "Filament2Print), depending on print settings"),
    "petg_esd": dict(label="ESD-safe PETG (3DXSTAT), 3 mm print", sigma=1.0 / (1e8 * 3.0e-3), mu_r=1.0, t=3.0e-3,
                     surface_ohm_sq=(1e7, 1e9),
                     basis="3DXTech: 1e7-1e9 ohm surface resistance (vendor); 1e8 used. Static-dissipative, "
                           "not a shield"),
}

# ------------------------------------------------------------------------------------------------
# Enclosure options: the wall material, the volume-equivalent radius, and the openings.
# Openings: (name, longest side L [m], equivalent diameter D [m] for the magnetic leakage, count)
# ------------------------------------------------------------------------------------------------
CUTOUTS = [   # the 1590D's openings as the enclosure CAD has them (../../enclosure/out/enclosure.json), worst case
    ("DB-25 cutout 39.5 x 11 mm, as an open slot (a mated plug with a metal backshell closes most of it)",
     0.0395, 0.0235, 1),
    ("hood: nylon M16 gland for the 24 V cable, 16.3 mm hole", 0.0163, 0.0163, 1),
    ("hood: EMC M16 glands with the cable shields clamped (est. 4 mm effective)", 0.004, 0.004, 2),
    ("hood's rear edges, conductive fabric-over-foam gasket (contact every ~10 mm)", 0.010, 0.0, 1),
    ("micro-USB cutout 12 x 9 mm, right end", 0.012, 0.0117, 1)]
SEAM_SCREWED = ("lid seam on its 6 screws, no gasket: the longest slot is an end wall's 110 mm between its "
                "corner screws (screws at x 0 and +-89 mm, y +-55 mm: ../../enclosure/scan_enclosure.py)", 0.110, 0.0, 1)
SEAM_GASKETED = ("lid seam with a conductive gasket (contact every ~10 mm)", 0.010, 0.0, 1)

OPTIONS = {
    "metal_al": dict(label="1a. Hammond 1590D die-cast Al + Al hood, EMC glands, conductive lid gasket (option)", wall="al_diecast",
                     a=0.069, openings=CUTOUTS + [SEAM_GASKETED],
                     note="volume-equivalent radius of a ~188 x 120 x 60 mm box (model)"),
    "metal_al_nogasket": dict(label="1a'. Hammond 1590D + hood as built, lid on its 6 screws", wall="al_diecast", a=0.069,
                              openings=CUTOUTS + [SEAM_SCREWED],
                              note="the end walls' 110 mm between corner screws act as slots above ~100 MHz"),
    "metal_steel": dict(label="1b. Steel DIN-rail enclosure, 1 mm, grounded", wall="steel_din", a=0.069,
                        openings=CUTOUTS + [SEAM_GASKETED], note="same size assumed (model)"),
    "plastic_can": dict(label="2. Plastic DIN housing + tin-plated steel can over the board", wall="can_tinplate",
                        a=0.043,
                        openings=[("isolation-barrier gap in the ground plane under the can's edge", 0.060, 0.010, 3),
                                  ("can fence: solder tabs every ~15 mm", 0.015, 0.0, 1)],
                        note="the can's 6th wall is the board's ground plane, cut by the 3.5 mm isolation gaps; "
                             "connectors and cables sit outside the can, unshielded"),
    "print_protopasta": dict(label="3a. Conductive PLA print (Proto-pasta), 3 mm", wall="pla_protopasta", a=0.069,
                             openings=CUTOUTS + [SEAM_SCREWED], note=""),
    "print_graphene": dict(label="3b. Graphene PLA print, 3 mm", wall="pla_graphene", a=0.069,
                           openings=CUTOUTS + [SEAM_SCREWED], note=""),
    "print_electrifi": dict(label="3c. Electrifi print, 3 mm", wall="electrifi", a=0.069,
                            openings=CUTOUTS + [SEAM_SCREWED], note=""),
    "print_esd_petg": dict(label="3d. ESD-safe PETG print, 3 mm", wall="petg_esd", a=0.069,
                           openings=CUTOUTS + [SEAM_SCREWED], note=""),
}

FREQS = {"60 Hz (mains)": 60.0, "180 Hz (3rd harmonic)": 180.0, "1 kHz": 1e3, "20 kHz (PWM, SSR edges)": 2e4,
         "65 kHz (SMPS)": 6.5e4, "100 kHz (SMPS)": 1e5, "150 kHz (SMPS)": 1.5e5, "2 MHz (XY2-100 clock)": 2e6,
         "6 MHz (3rd harmonic)": 6e6, "10 MHz": 1e7, "30 MHz": 3e7, "100 MHz": 1e8, "300 MHz": 3e8}
R_NEAR = 0.10       # m, source-to-enclosure distance for the near-field cases (estimate: cabinet neighbors)
D_INSIDE = 0.030    # m, opening-to-circuit distance for the magnetic aperture leakage (estimate)
SE_CAP = 300.0      # dB: report anything above as 300 (numerically meaningless beyond)


def delta(f, sigma, mu_r):
    return math.sqrt(2.0 / (2 * math.pi * f * MU0 * mu_r * sigma))


def se_kaden_sphere(f, sigma, mu_r, t, a):
    """Magnetic shielding factor of a closed spherical shell (dB). Kaden, Wirbelstroeme und Schirmung (1959)."""
    k = (1 + 1j) / delta(f, sigma, mu_r)
    kt = k * t
    # static term 2 (mu_r - 1)^2 / (mu_r k a): Kaden's 2 mu_r / ka for mu_r >> 1, and zero for a non-magnetic wall
    x = (1.0 / 3.0) * (k * a / mu_r + 2.0 * (mu_r - 1.0) ** 2 / (mu_r * k * a))
    # S = e^kt / 2 * ((1 + x) + (1 - x) e^-2kt), in logs so thick walls don't overflow
    return min(SE_CAP, 20 * (kt.real / math.log(10) + math.log10(abs(((1 + x) + (1 - x) * np.exp(-2 * kt)) / 2))))


def se_kaden_cylinder(f, sigma, mu_r, t, a):
    """Same for a long cylindrical shell in a transverse field (for the 2D FEM check)."""
    k = (1 + 1j) / delta(f, sigma, mu_r)
    kt = k * t
    x = 0.5 * (k * a / mu_r + (mu_r - 1.0) ** 2 / (mu_r * k * a))
    return min(SE_CAP, 20 * (kt.real / math.log(10) + math.log10(abs(((1 + x) + (1 - x) * np.exp(-2 * kt)) / 2))))


def se_sheet(f, sigma, mu_r, t, zw):
    """Schelkunoff plane-sheet SE (dB), exact single-layer transmission-line form."""
    w = 2 * math.pi * f
    # complex permittivity of the wall: conduction plus eps0 (matters only for the poor conductors)
    zs = np.sqrt(1j * w * MU0 * mu_r / (sigma + 1j * w * EPS0))
    gam = np.sqrt(1j * w * MU0 * mu_r * (sigma + 1j * w * EPS0))
    rho = (zs - zw) / (zs + zw)
    log_t = (math.log10(abs(4 * zw * zs / (zw + zs) ** 2)) - (gam * t).real / math.log(10)
             - math.log10(abs(1 - rho ** 2 * np.exp(-2 * gam * t))))
    return min(SE_CAP, -20 * log_t)


def zw_electric(f, r):
    return 1.0 / (2 * math.pi * f * EPS0 * r)


def se_aperture_e(f, L):
    lam = C0 / f
    return max(0.0, 20 * math.log10(lam / (2 * L))) if L > 0 else 300.0


def se_aperture_h(D, d=D_INSIDE):
    if D <= 0:
        return 300.0
    alpha = D ** 3 / 6.0
    return -20 * math.log10(alpha / (2 * math.pi * d ** 3))


def combine(se_list):
    leak = sum(10 ** (-s / 20.0) for s in se_list)
    return -20 * math.log10(leak)


def option_se(opt, f, field):
    m = MATERIALS[opt["wall"]]
    if field == "H":
        wall = se_kaden_sphere(f, m["sigma"], m["mu_r"], m["t"], opt["a"])
        aps = []
        for name, L, D, n in opt["openings"]:
            # an opening leaks magnetic field by its Bethe polarizability well below resonance and by lambda/2L
            # toward it; the smaller of the two keeps the curve continuous
            s = min(se_aperture_h(D) if D > 0 else SE_CAP, se_aperture_e(f, L))
            aps += [s] * n
    else:
        zw = ETA0 if field == "plane" else zw_electric(f, R_NEAR)
        wall = se_sheet(f, m["sigma"], m["mu_r"], m["t"], zw)
        aps = []
        for name, L, D, n in opt["openings"]:
            aps += [se_aperture_e(f, L)] * n
    # openings can only lower the wall's SE; the amplitude sum is a worst case, so clip it at 0 dB
    total = max(0.0, min(wall, combine([wall] + aps)))
    return wall, total


def checks_summary():
    """What the FEM (GetDP) and FDTD (Meep) checks say about these formulas (run getdp_check.py, meep_check.py)."""
    out = {}
    g = OUT / "getdp_check.json"
    if g.exists():
        rows = json.loads(g.read_text())["cases"]
        ring = [r for r in rows if r["geometry"] == "ring"]
        rect = [r for r in rows if r["geometry"].startswith("rect")]
        out["getdp_2d_magnetodynamic"] = dict(
            ring_vs_kaden_cylinder=f"{len(ring)} cases (Al, steel, Electrifi; 60 Hz-2 MHz): FEM within "
                                   f"{max(abs(r['diff_dB']) for r in ring):.2f} dB of the formula (simulated)",
            box_section_vs_equal_area_cylinder=f"1590D long section, Al: {min(r['diff_dB'] for r in rect):+.1f} to "
                                               f"{max(r['diff_dB'] for r in rect):+.1f} dB vs the formula, depending on "
                                               "the field's direction (simulated): the equal-area model overstates "
                                               "the box by up to ~2 dB for a field along its length and understates "
                                               "it by up to ~10 dB for a field across it",
            file="out/getdp_check.json")
    m = OUT / "meep_check.json"
    if m.exists():
        mm = json.loads(m.read_text())["materials"]
        out["meep_1d_fdtd_plane_wave"] = {k: f"FDTD within {v['max_abs_diff_dB']} dB of the sheet formula, "
                                             f"100 MHz-1 GHz (simulated)" for k, v in mm.items()}
        out["meep_1d_fdtd_plane_wave"]["file"] = "out/meep_check.json"
    return out


def main():
    OUT.mkdir(exist_ok=True)
    res = dict(
        what="Shielding effectiveness of the scan controller's enclosure options (issue 551). All SE values are "
             "model results (dB, larger is better); inputs are labeled by basis.",
        models=dict(H="Kaden closed spherical shell of the volume-equivalent radius (wall) + Bethe small-hole "
                      f"leakage {D_INSIDE * 1000:.0f} mm inside each opening (model)",
                    E=f"Schelkunoff plane sheet, electric near-field wave impedance at r = {R_NEAR:.2f} m + "
                      "lambda/2L aperture leakage (model)",
                    plane="Schelkunoff plane sheet, 377 ohm + lambda/2L aperture leakage (model)"),
        materials={k: {kk: vv for kk, vv in v.items()} for k, v in MATERIALS.items()},
        options={}, frequencies_Hz=FREQS)
    for key, opt in OPTIONS.items():
        m = MATERIALS[opt["wall"]]
        rows = {}
        for fl, f in FREQS.items():
            r = {}
            for field in ("H", "E", "plane"):
                wall, total = option_se(opt, f, field)
                r[field] = dict(wall_dB=round(wall, 1), with_openings_dB=round(total, 1))
            r["skin_depth_mm"] = round(delta(f, m["sigma"], m["mu_r"]) * 1000, 4)
            rows[fl] = r
        res["options"][key] = dict(label=opt["label"], wall=opt["wall"], a_eq_m=opt["a"], note=opt["note"],
                                   openings=[dict(name=n, L_mm=L * 1000, D_mm=D * 1000, count=c)
                                             for n, L, D, c in opt["openings"]],
                                   surface_resistance_ohm_sq=1.0 / (m["sigma"] * m["t"]), se=rows)
    # the plain numbers the README quotes for the filaments
    fil = {}
    for k in ("pla_protopasta", "pla_graphene", "electrifi", "petg_esd", "al_diecast"):
        m = MATERIALS[k]
        fil[k] = dict(label=m["label"], sigma_S_per_m=m["sigma"], surface_resistance_ohm_sq=1.0 / (m["sigma"] * m["t"]),
                      skin_depth_mm_at_100kHz=round(delta(1e5, m["sigma"], m["mu_r"]) * 1000, 3),
                      skin_depth_mm_at_100MHz=round(delta(1e8, m["sigma"], m["mu_r"]) * 1000, 4),
                      plane_wave_wall_SE_dB_at_100MHz=round(se_sheet(1e8, m["sigma"], m["mu_r"], m["t"], ETA0), 1),
                      magnetic_wall_SE_dB_at_100kHz=round(se_kaden_sphere(1e5, m["sigma"], m["mu_r"], m["t"], 0.069), 1),
                      magnetic_wall_SE_dB_at_60Hz=round(se_kaden_sphere(60.0, m["sigma"], m["mu_r"], m["t"], 0.069), 2))
    res["filament_numbers"] = fil
    res["solver_checks"] = checks_summary()
    # sweep for the plots
    fs = np.logspace(1, 9, 161)
    sweep = {"f_Hz": fs.tolist()}
    for key, opt in OPTIONS.items():
        sweep[key] = {fld: [round(option_se(opt, f, fld)[1], 2) for f in fs] for fld in ("H", "E", "plane")}
        sweep[key + "_wall"] = {fld: [round(option_se(opt, f, fld)[0], 2) for f in fs] for fld in ("H", "E", "plane")}
    (OUT / "shielding.json").write_text(json.dumps(res, indent=1))
    (OUT / "shielding_sweep.json").write_text(json.dumps(sweep))
    print("wrote out/shielding.json, out/shielding_sweep.json")
    for key, opt in OPTIONS.items():
        s = res["options"][key]["se"]
        print(f"{opt['label'][:58]:58s} H 60Hz {s['60 Hz (mains)']['H']['with_openings_dB']:6.1f}  "
              f"H 100k {s['100 kHz (SMPS)']['H']['with_openings_dB']:6.1f}  E 2M {s['2 MHz (XY2-100 clock)']['E']['with_openings_dB']:6.1f}  "
              f"PW 100M {s['100 MHz']['plane']['with_openings_dB']:6.1f}  PW 100M wall {s['100 MHz']['plane']['wall_dB']:6.1f}")
    return res


if __name__ == "__main__":
    main()
