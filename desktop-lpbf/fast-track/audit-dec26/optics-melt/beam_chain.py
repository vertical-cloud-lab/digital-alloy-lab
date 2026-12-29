"""FT-1 audit, Dec 26 (3/8), optics and melting: the beam from the collimator to the powder plane.

Written cold for the audit; it imports nothing from the design's own scripts. It answers:
  1. spot size and Rayleigh range for the collimators the laser may carry;
  2. beam size, peak irradiance and linear power density on every surface;
  3. how much power each opening clips, centered and off-center;
  4. the focus shift through the window and slide, and its astigmatism off axis;
  5. what a lens left in the scan head's input turret would do;
  6. the power that reaches the plate.

Geometry (mm above the powder plane, FT-1 box with the T3 stack) is read off PR 294's head, 499a3a4:
cad/ft_model.py P[...] and the LINOS data sheet O-LM_DS-4401-288-000-20_2021.12-V4.

Run: python beam_chain.py   (writes out/beam_chain.json and prints the tables)
"""
import json
import math
from pathlib import Path

import numpy as np
from scipy import integrate, special

LAM = 1070e-6          # mm
F = 254.4              # LINOS EFL, mm (data sheet)
N_FS = 1.4496          # fused silica at 1070 nm (Malitson)
P_MAX, P_SET = 400.0, 255.0

# heights above the powder plane, mm (FT-1 box, T3 stack)
Z = dict(slide_lo=130.0, slide_hi=131.0, win_lo=152.0, win_hi=157.0, lens_rim=298.09)
Z["pg_lo"] = Z["lens_rim"] + (299.1 - 296.2)      # the last optical surface: BFL - WD above the rim
Z["first_surface"] = Z["lens_rim"] + 69.2 - 4.5   # nose tip minus the concave first surface's 4.5 mm (m2 - m2m)
Z["flange_A"] = Z["lens_rim"] + 69.2 - 20.5
Z["mirror_y"] = Z["flange_A"] + 34.6              # CAD: the Y mirror 34.6 above flange A
MIRROR_GAP = 29.88                                # SCANLAB: beam displacement, X mirror to Y mirror


def gauss(d_in, m2):
    """Focused spot of a collimated beam of 1/e2 diameter d_in (mm)."""
    w_in = d_in / 2
    w0 = m2 * LAM * F / (math.pi * w_in)
    zr = math.pi * w0 ** 2 / (m2 * LAM)
    return w0, zr


def w_at(h, d_in, m2):
    """1/e2 radius of the converging beam h mm above its focus."""
    w0, zr = gauss(d_in, m2)
    return w0 * math.sqrt(1 + (h / zr) ** 2)


def clip_fraction(a, w, off=0.0):
    """Fraction of a Gaussian beam (1/e2 radius w) outside a circular opening of radius a, the beam's center `off`
    from the opening's. Centered: exp(-2 a^2 / w^2). Off-center: numeric."""
    if off == 0:
        return math.exp(-2 * a * a / (w * w))
    # inside power = integral over the disc of (2 / pi w^2) exp(-2 r'^2 / w^2), r' measured from the beam center
    def ring(r):
        # angular integral gives I0
        return (4 * r / w ** 2) * math.exp(-2 * (r * r + off * off) / w ** 2) * special.i0e(4 * r * off / w ** 2) \
            * math.exp(4 * r * off / w ** 2)
    inside, _ = integrate.quad(ring, 0, a, limit=200)
    return max(0.0, 1 - inside)


def edge_fraction(d, w):
    """Fraction of a Gaussian beam past a straight edge d from its center."""
    return 0.5 * special.erfc(math.sqrt(2) * d / w)


def spots():
    rows = []
    for d_in in (5.0, 7.5):
        for m2 in (1.05, 1.1, 1.3):
            w0, zr = gauss(d_in, m2)
            rows.append(dict(collimator_mm=d_in, M2=m2, spot_um=2e3 * w0, zR_mm=zr,
                             depth_5pct_mm=zr * math.sqrt(1.05 ** 2 - 1),
                             peak_MW_cm2_at_255W=2 * P_SET / (math.pi * (w0 / 10) ** 2) / 1e6))
    return rows


def surfaces(d_in=5.0, m2=1.1):
    """Beam radius, peak irradiance and linear power density at each surface, at 400 W."""
    rows = []

    def add(name, w, note=""):
        peak = 2 * P_MAX / (math.pi * (w / 10) ** 2)          # W/cm2
        lin = P_MAX / (2 * w / 10)                              # W per cm of 1/e2 diameter
        rows.append(dict(surface=name, beam_dia_mm=2 * w, peak_kW_cm2=peak / 1e3, linear_W_per_cm=lin, note=note))

    add("collimated: collimator window, turret, 45 deg mirror", d_in / 2, "45 deg mirror: footprint x1.41 long")
    add("galvo mirrors (near 45 deg)", d_in / 2, "footprint x1.41 long, so the peak is 0.71 of this")
    add("f-theta, first surface", d_in / 2)
    for nm, key in (("f-theta protective glass", "pg_lo"), ("window, upper face", "win_hi"),
                    ("window, lower face", "win_lo"), ("cover slide, upper face", "slide_hi"),
                    ("cover slide, lower face", "slide_lo")):
        add(nm, w_at(Z[key], d_in, m2), f"z {Z[key]:.1f}")
    # the window heights above are the optics note's (process/out/ft1t3-optics.md); the CAD has the lid, and the
    # window on it, 15.7 mm higher (cad/out/checks.md: 167.7 and 172.7)
    for nm, key in (("window, upper face, at the CAD's height", "win_hi"), ("window, lower face, at the CAD's height", "win_lo")):
        add(nm, w_at(Z[key] + 15.7, d_in, m2), f"z {Z[key] + 15.7:.1f}")
    add("S2 dump lens at h 120", w_at(120.0, d_in, m2), "Edmund 21-027, clear aperture 5.4 mm")
    return rows


def dump_lens(d_in=5.0, m2=1.1, h=120.0, f_lens=-12.24, L=140.0):
    """The S2 power check: a diverging lens h above the focus, the Kentek's target L below the lens."""
    w = w_at(h, d_in, m2)
    s = 1 / (1 / f_lens + 1 / h)           # image of the converging beam's aim point (a virtual object h below)
    s = abs(s)                             # the beam leaves the lens as if from a point s above it
    w_t = w * (L + s) / s
    return dict(collimator_mm=d_in, beam_dia_on_lens_mm=2 * w, virtual_source_above_lens_mm=s,
                target_below_lens_mm=L, spot_dia_on_target_mm=2 * w_t,
                peak_W_cm2_400W=2 * P_MAX / (math.pi * (w_t / 10) ** 2),
                mean_W_cm2_400W=P_MAX / (math.pi * (w_t / 10) ** 2),
                outside_2in_target_W=P_MAX * clip_fraction(25.4, w_t),
                clipped_on_lens_centered_W=P_MAX * clip_fraction(2.7, w),
                clipped_on_lens_0p5mm_off_W=P_MAX * clip_fraction(2.7, w, 0.5),
                clipped_on_lens_1mm_off_W=P_MAX * clip_fraction(2.7, w, 1.0),
                lens_peak_kW_cm2=2 * P_MAX / (math.pi * (w / 10) ** 2) / 1e3,
                lens_linear_W_per_cm=P_MAX / (2 * w / 10))


def glass_shift(t, u=0.0, n=N_FS):
    """Focus shift of a plane-parallel plate of thickness t in a converging beam whose chief ray is u (rad) off the
    plate's normal: (tangential, sagittal) shifts measured along the plate's normal, which is the vertical here."""
    s, c = math.sin(u), math.cos(u)
    root = math.sqrt(n * n - s * s)
    sag = t * (1 - c / root)
    tan = t * (1 - n * n * c ** 3 / root ** 3)
    return tan, sag


def turret_lens(d_in=5.0, m2=1.1, path_to_ftheta=300.0):
    """A lens of focal length ft left in the head's input turret, `path_to_ftheta` mm of beam path before the
    f-theta's front principal plane (estimate: 250-350 mm). Thin lenses. Returns where the focus goes."""
    rows = []
    for ft in (100, 160, 250, 500, 1000, 2000, 5000, 20000, -20000, -5000, -1000, -250):
        s = ft - path_to_ftheta                     # aim point beyond the f-theta (negative: before it)
        if abs(s) < 1e-9:
            continue
        w_spot = m2 * LAM * abs(ft) / (math.pi * d_in / 2)
        if 0 < ft < path_to_ftheta:
            where = f"a focus inside the head, {ft} mm after the turret lens ({2e3 * w_spot:.0f} um spot)"
            irr = 2 * 10.0 / (math.pi * (w_spot / 10) ** 2)       # W/cm2 at only 10 W
            shift = None
        else:
            where = "focus moves"
            shift = -F * F / (F + s)
            irr = None
        rows.append(dict(turret_f_mm=ft, effect=where, focus_shift_mm=shift,
                         focus_shift_zR=None if shift is None else shift / gauss(d_in, m2)[1],
                         peak_MW_cm2_at_10W_at_inner_focus=None if irr is None else irr / 1e6))
    return rows


def collimator_error():
    """Focus shift per mrad of residual divergence (half-angle) of the 'collimated' beam: f^2 * delta / w."""
    out = {}
    for d_in in (5.0, 7.5):
        out[f"{d_in:g} mm"] = dict(mm_per_mrad_half_angle=F * F * 1e-3 / (d_in / 2),
                                   diffraction_half_angle_mrad=1e3 * 1.1 * LAM / (math.pi * d_in / 2))
    return out


def power_budget():
    """Power at the plate as a fraction of the collimator's output."""
    cases = {}
    mirrors = 0.995 ** 3                 # 45 deg input mirror and two galvo mirrors, 99.5 % each (estimate)
    for lens_T, lens_nm in ((0.96, "f-theta at its data-sheet floor (> 96 %)"), (0.985, "f-theta at 98.5 %")):
        for win_R, win_nm in ((0.010, "NIR II at its 1.0 % a face limit"), (0.004, "NIR II at 0.4 % a face"),
                              (0.0028, "NIR II typical, 0.28 % a face (Edmund's file: 99.44 % through both faces)")):
            for sl_R, sl_nm in ((0.0337, "uncoated slide"), (0.0025, "V-coated slide")):
                T = mirrors * lens_T * (1 - win_R) ** 2 * (1 - sl_R) ** 2
                cases[f"{lens_nm}; {win_nm}; {sl_nm}"] = dict(T=T, at_plate_for_255W=255 * T, at_plate_for_400W=400 * T)
    return cases


def main():
    out = dict(spots=spots(), surfaces_5mm=surfaces(5.0), surfaces_7p5mm=surfaces(7.5),
               dump_lens=[dump_lens(5.0), dump_lens(5.0, L=100.0), dump_lens(7.5), dump_lens(5.0, h=140.0, L=114.0)],
               collimator_error=collimator_error(), turret_lens=turret_lens(), power_budget=power_budget())
    # glass
    t_stack = 5.0 + 1.0
    out["glass"] = dict(on_axis_shift_mm=t_stack * (1 - 1 / N_FS))
    rows = []
    for u_deg in (0, 5, 10, 15, 18):
        tan, sag = glass_shift(t_stack, math.radians(u_deg))
        rows.append(dict(chief_ray_deg=u_deg, tangential_mm=tan, sagittal_mm=sag, astigmatism_mm=tan - sag))
    out["glass"]["off_axis"] = rows
    # clipping at openings, by distance from the edge
    w_fl = w_at(157.5 - 1.9, 5.0, 1.1)       # at the window flange's lower face, air-equivalent height
    out["edge_clip"] = [dict(edge_to_beam_center_mm=d, in_w=d / w_fl, clipped_fraction=edge_fraction(d, w_fl),
                             clipped_W_at_255=255 * edge_fraction(d, w_fl)) for d in (0.5, 1.0, 1.3, 2.0, 2.5, 3.1)]
    out["heights"] = Z
    Path(__file__).with_name("out").mkdir(exist_ok=True)
    Path(__file__).with_name("out").joinpath("beam_chain.json").write_text(json.dumps(out, indent=1))

    print("Spot (1/e2 diameter) and Rayleigh range")
    for r in out["spots"]:
        print(f"  {r['collimator_mm']:.1f} mm, M2 {r['M2']}: {r['spot_um']:.1f} um, zR {r['zR_mm']:.2f} mm, "
              f"+-{r['depth_5pct_mm']:.2f} mm for 5 % growth, {r['peak_MW_cm2_at_255W']:.1f} MW/cm2 at 255 W")
    for key in ("surfaces_5mm", "surfaces_7p5mm"):
        print(key, "(400 W)")
        for r in out[key]:
            print(f"  {r['surface']:52s} {r['beam_dia_mm']:5.2f} mm  {r['peak_kW_cm2']:6.1f} kW/cm2  "
                  f"{r['linear_W_per_cm']:6.0f} W/cm  {r['note']}")
    print("dump lens cases")
    for r in out["dump_lens"]:
        print("  ", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})
    print("collimator error", out["collimator_error"])
    print("turret lens")
    for r in out["turret_lens"]:
        print("  ", {k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()})
    print("glass", out["glass"]["on_axis_shift_mm"])
    for r in rows:
        print("  ", {k: round(v, 3) for k, v in r.items()})
    print("power budget")
    for k, v in out["power_budget"].items():
        print(f"  {k}: T {v['T']:.3f}, {v['at_plate_for_255W']:.0f} W of 255, {v['at_plate_for_400W']:.0f} W of 400")
    print("edge clip at the flange (w = %.2f mm)" % w_fl)
    for r in out["edge_clip"]:
        print("  ", {k: (round(v, 5) if isinstance(v, float) else v) for k, v in r.items()})


if __name__ == "__main__":
    main()
