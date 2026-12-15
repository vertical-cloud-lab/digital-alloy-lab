#!/usr/bin/env python3
"""Back reflection into the fiber laser from an aluminum plate (issue 451): a Gaussian-beam and aperture model.

The fast-track optics (desktop-lpbf/fast-track/process/optics.py section G, optics_v2.py section 3, optics_t3.py
section 4) already cover a level plate: the cat's-eye return on the lens axis (342 W at 400 W), its walk-off with
distance from the axis (displacement 2 k r at the scan mirrors) and what the head's openings let through. This script
re-derives those numbers as a check and adds what they leave out:

  C  the on-axis bound (P x R x round-trip transmission) for each laser power, with the reflectance range
  D  plate tilt on the lens axis: how many degrees take the return out of the core, the cladding path and the head
  E  the level plate over the T3 field (lens axis 30 mm in front of the plate), and over a centered field for contrast,
     split into: core, cladding (through the collimator but outside the mode), collimator housing, head, mirrors
  F  tilted plates: a leveling error, a 3 deg head tilt, and the tilted focus-ladder plate (10-15 deg) in each
     orientation, which can put the retroreflection back inside the field
  E2 the same level plate if the offset lay along galvo 1 (lower k)
  G  surface finish: the specular share of polished, machined and blasted plates (scalar scatter theory), the
     coupling of the diffuse share (powder, blasted plate) into the core, the collimator and onto the mirrors, and
     (G2) ground or machined plates, whose gentle slopes scatter into a lobe a few degrees wide (facet model)
  H  a curved melt pool at focus
  I  the fiber end: where a return that passes the collimator lands, against the core and cladding acceptance

Units: mm, W, rad unless stated. Coordinates on the bed are relative to the lens axis (the fast-track frame has the
axis at (0, -30); the T3 plate spans x -56..56, y_rel 13..64). Every input below carries its source or the label
"estimate". Run: python desktop-lpbf/analysis/optics/back-reflection/return_model.py  -> out/return_model.{json,md},
img/*.png
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

import numpy as np
from scipy.stats import ncx2

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"
IMG = HERE / "img"
FT = HERE.parents[2] / "fast-track" / "process"
sys.path.insert(0, str(FT))
import optics as FTO  # noqa: E402  (fast-track optics constants: lens, head, beam)

# ---------------------------------------------------------------------------------------------------------------
# A. Inputs
# ---------------------------------------------------------------------------------------------------------------
LAM = FTO.LAM                 # 1.070e-3 mm (IPG); SPI, TRUMPF and the PRC units are 1,080 nm (lasers.py)
M2 = FTO.M2_MAX               # 1.1 (IPG YLR-SM spec, as fast-track/process/optics.py)
F = FTO.F                     # 254.4 mm, LINOS F-Theta-Ronar 4401-288-000-20 EFL (datasheet 2021.12-V4)
D = 5.0                       # mm, 1/e2 collimated beam (IPG affixed collimator; lasers.py beam_mm)
WC = D / 2                    # collimated 1/e2 radius at the scan mirrors
W0 = FTO.spot_d(D) / 2        # 38.1 um focus radius
ZR = FTO.z_rayleigh(D)        # 3.88 mm
TH0 = WC / F                  # far-field 1/e2 half-angle in image space (= M2 lam / (pi w0))
P_LASERS = (200.0, 300.0, 400.0, 500.0)
P_REF = 400.0                 # the fast-track design's cap (YLR-400-SM-EOS; 500 W units capped at 400 W in ftctl)
K_LO, K_MID, K_HI = 0.58, 0.72, 0.86   # chief-ray angle / scan angle, optics_t3.py R3.1 range (measured at S2)
AXIS_Y = 30.0                 # lens axis 30 mm in front of the plate's datum (cad/ft_model.py P['axis_off'])
T3_X = (-56.0, 56.0)          # T3 plate 112 x 51 centered at (0, 8.5) (cad/ft_model.py T3): relative to the axis
T3_Y = (13.0, 64.0)
BLANKS_Y = ((16.0, 29.0), (32.0, 45.0), (48.0, 61.0))   # the three 104 x 13 blanks, relative to the axis
R_MIRROR = FTO.HEAD["aperture"] / 2     # 12.5: hurrySCAN 25 mm aperture
R_ENTR_LO, R_ENTR_HI = 9.0, 17.5        # head entrance: Ø18 CAD estimate (optics_t3.py) / Ø35 H7 as drawn (optics_v2.py)
# IPG's affixed 5 mm collimator: focal length from the single-mode fiber's divergence (130-150 mrad full angle, 86 %,
# IPG spec G22-29856 for the YLR-500-U3-SM-AC, quoted in desktop-lpbf/quotes/) -> f_c = D / theta = 33-38 mm; its
# clear aperture is not published: Ø10 is an estimate (the lens must pass the 5 mm beam at 1/e2 with margin).
FC = D / 0.140                # 35.7 mm (estimate)
R_COLL = 5.0                  # mm (estimate)
NA_CORE = 0.065               # single-mode / few-mode delivery fiber core NA (estimate; MFD ~10 um from the divergence)
NA_CLAD = (0.22, 0.46)        # glass second cladding / low-index polymer coating (estimate)
R_AL = (0.85, 0.90, 0.94)     # polished Al alloy at 1,070 nm, normal incidence: alloy ... fast-track bound ... pure Al
                              # (see README sources [R1]-[R3]; 0.90 is the value fast-track used)
T_ROUND = (0.91, 0.95)        # lens + window + slide, down and back: T3 stack 0.975 a pass (optics_t3.py 4.1) x lens
                              # 0.98 a pass (estimate) squared = 0.913; 0.95 is fast-track's bound
SRC = {
    "lens": "LINOS F-Theta-Ronar 4401-288-000-20, EFL 254.4 mm (datasheet 2021.12-V4), via fast-track/process/optics.py",
    "head": "SCANLAB hurrySCAN 25: 25 mm aperture (fast-track/process/optics.py HEAD); entrance Ø18 (CAD est., optics_t3.py) "
            "or Ø35 H7 (as drawn, optics_v2.py)",
    "beam": "5 mm 1/e2 collimated, M2 1.1, 1,070 nm: spot 76 um, z_R 3.88 mm (fast-track/process/optics.py)",
    "k": "chief-ray ratio k = 0.58-0.86 (optics_t3.py R3.1); not published for the LINOS lens; measured at S2",
    "field": "T3 plate 112 x 51 mm at (0, 8.5), lens axis at (0, -30) (cad/ft_model.py)",
    "collimator": "f_c 35.7 mm from IPG's 130-150 mrad divergence (estimate); clear aperture Ø10 (estimate)",
    "R_Al": "polished Al at 1,070 nm: 0.85-0.94 (README sources); 0.90 as fast-track",
    "T_round": "T3 window + V-coated slide 0.975 a pass (optics_t3.py 4.1) x lens 0.98 a pass (estimate)",
}


# ---------------------------------------------------------------------------------------------------------------
# B. Helpers
# ---------------------------------------------------------------------------------------------------------------
def overlap(alpha, z=0.0, rc=math.inf, m2=M2, lam=LAM, w0=W0):
    """Power overlap of the specular return with the reversed incident mode, evaluated at the plate.

    The plate surface sits z above the focus; the incident beam there has q = -z + i zR (still converging). A flat
    surface keeps q; a curved one (radius rc, a melt pool) adds 2 / rc to 1/q. The reversed incident mode has
    q = z + i zR. alpha is the angle between their axes (2 (u + tau)). Two circular Gaussians, tilt along one axis:
      eta_1D = 2 sqrt(Re a1 Re a2) / |A| exp(-B^2 Re(1/A) / 2), A = a1 + conj(a2), a = i k' / (2 q), B = k' alpha.
    Limits: exp(-(alpha / theta0)^2) for a flat surface at focus; 1 / (1 + (z / zR)^2) square to the beam;
    1 / (1 + (zR / rc)^2) for a curved surface at focus, whose tilt tolerance also widens by sqrt(1 + (zR / rc)^2)."""
    kp = 2 * math.pi / (m2 * lam)
    zr = math.pi * w0 ** 2 / (m2 * lam)
    q1 = complex(z, zr)
    inv_q2 = 1 / complex(-z, zr) - (0.0 if math.isinf(rc) else 2.0 / rc)
    a1, a2 = 1j * kp / (2 * q1), 1j * kp / 2 * inv_q2
    A = a1 + a2.conjugate()
    pref = 2 * math.sqrt(a1.real * a2.real) / abs(A)
    B = kp * alpha
    return pref * math.exp(-B ** 2 * (1 / A).real / 2) * pref


def frac_in_disc(delta, a, w):
    """Share of a Gaussian beam (1/e2 radius w) centered delta from a circular opening's center that passes it."""
    sig = w / 2.0
    return float(ncx2.cdf((a / sig) ** 2, 2, (delta / sig) ** 2))


def chain(alpha, z=0.0, P_in=1.0, w_ret=WC, r_entr=R_ENTR_HI, rc=math.inf):
    """Where a specular return goes, per watt arriving back at the lens (P_in = P R T_round).

    In collimated space the return is antiparallel to the outgoing beam and displaced delta = F alpha (cat's eye), so
    it focuses back on the fiber end whatever delta is, but tilted delta / f_c against the fiber's axis. The openings
    are taken coaxial (mirrors, entrance, collimator); w_ret is the return's radius there (WC for a flat plate, larger
    for a curved melt pool)."""
    delta = F * abs(alpha)
    f_m = frac_in_disc(delta, R_MIRROR, w_ret)
    f_e = min(f_m, frac_in_disc(delta, r_entr, w_ret))
    f_c = min(f_e, frac_in_disc(delta, R_COLL, w_ret))
    core = min(f_c, overlap(alpha, z, rc))
    return dict(delta_mm=delta, on_mirrors=P_in * f_m, past_entrance=P_in * f_e, into_collimator=P_in * f_c,
                collimator_housing=P_in * (f_e - f_c), core=P_in * core, cladding=P_in * max(f_c - core, 0.0),
                head_walls=P_in * (f_m - f_e), misses_mirrors=P_in * (1 - f_m), angle_at_fiber=delta / FC)


def tis_specular(rq_um, lam_um=1.07, theta=0.0):
    """Specular share of a randomly rough surface (Davies 1954; Bennett and Porteus 1961): exp(-(4 pi s cos t / lam)^2)."""
    return math.exp(-(4 * math.pi * rq_um * math.cos(theta) / lam_um) ** 2)


def diffuse_into(theta_half):
    """Share of a Lambertian reflection inside a cone of half-angle theta about the normal: sin^2."""
    return math.sin(theta_half) ** 2


R = {"sources": SRC, "inputs": dict(lam_nm=LAM * 1e6, M2=M2, F_mm=F, D_mm=D, w0_um=W0 * 1e3, zR_mm=ZR, theta0_mrad=TH0 * 1e3,
                                     k=[K_LO, K_MID, K_HI], R_mirror=R_MIRROR, R_entrance=[R_ENTR_LO, R_ENTR_HI],
                                     f_c_mm=FC, R_coll_mm=R_COLL, NA_core=NA_CORE, NA_clad=list(NA_CLAD),
                                     R_Al=list(R_AL), T_round=list(T_ROUND))}

# self-checks against the closed forms and fast-track's numbers
assert abs(overlap(0.0, 0.0) - 1.0) < 1e-12
assert abs(overlap(0.004, 0.0) - math.exp(-(0.004 / TH0) ** 2)) < 1e-9
assert abs(overlap(0.0, 2.0) - 1 / (1 + (2.0 / ZR) ** 2)) < 1e-9
assert abs(P_REF * 0.90 * 0.95 - 342.0) < 0.01


def _overlap_numeric(alpha, rc, n=801):
    """Direct 2D overlap integral at the focus (flat-phase mode against a curved, tilted return): checks overlap()."""
    kp = 2 * math.pi / (M2 * LAM)
    x = np.linspace(-6 * W0, 6 * W0, n)
    X, Y = np.meshgrid(x, x)
    e1 = np.exp(-(X ** 2 + Y ** 2) / W0 ** 2)
    e2 = np.exp(-(X ** 2 + Y ** 2) / W0 ** 2 + 1j * kp * (X ** 2 + Y ** 2) / rc - 1j * kp * alpha * X)
    num = abs((e1 * e2.conj()).sum()) ** 2
    return float(num / ((abs(e1) ** 2).sum() * (abs(e2) ** 2).sum()))


for _rc, _a in ((0.3, 0.0), (0.3, 2 * K_LO * 16.0 / F), (1.0, 0.01)):
    assert abs(overlap(_a, 0.0, _rc) - _overlap_numeric(_a, _rc)) < 1e-3 * max(overlap(_a, 0.0, _rc), 1e-6), (_rc, _a)

# ---------------------------------------------------------------------------------------------------------------
# C. The on-axis bound: a flat polished plate on the lens axis, square to it, at focus
# ---------------------------------------------------------------------------------------------------------------
bound = []
for P in P_LASERS:
    lo, hi = P * R_AL[0] * T_ROUND[0], P * R_AL[2] * T_ROUND[1]
    bound.append(dict(P_W=P, back_to_lens_W=[lo, hi], fast_track_form_W=P * 0.90 * 0.95, share_of_P=[lo / P, hi / P]))
R["on_axis_bound"] = bound
# irradiance of a full return: on the scan mirrors (collimated, w = WC) and where a polished plate's return lands
# 130 mm above the focus (the cover-slide holder; fast-track R3.1 ray cast), peak 2P / (pi w^2)
P_full = P_REF * 0.90 * 0.95
w130 = W0 * math.sqrt(1 + (130.0 / ZR) ** 2)
R["return_irradiance"] = dict(P_W=P_full, on_mirrors_peak_W_cm2=2 * P_full / (math.pi * (WC / 10) ** 2),
                              radius_at_130mm_mm=w130, at_130mm_peak_W_cm2=2 * P_full / (math.pi * (w130 / 10) ** 2))

# ---------------------------------------------------------------------------------------------------------------
# D. Plate tilt on the lens axis (flat polished plate at focus, R 0.90, T 0.95, 400 W)
# ---------------------------------------------------------------------------------------------------------------
P_back = P_REF * 0.90 * 0.95
tilt = []
for deg in (0.0, 0.05, 0.1, 0.2, 0.25, 0.3, 0.4, 0.5, 0.75, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0):
    a = 2 * math.radians(deg)
    c = chain(a, 0.0, P_back)
    tilt.append(dict(tilt_deg=deg, **c))
R["tilt_on_axis"] = tilt


def tilt_for(target_W, key="core", P_in=P_back, r_entr=R_ENTR_HI):
    lo, hi = 0.0, math.radians(10.0)
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if chain(2 * mid, 0.0, P_in, r_entr=r_entr)[key] > target_W else (lo, mid)
    return math.degrees(hi)


R["tilt_thresholds_deg"] = {f"{key} < {t} W": tilt_for(t, key) for key in ("core", "into_collimator", "past_entrance", "on_mirrors")
                            for t in (100.0, 10.0, 1.0, 0.1)}
R["tilt_thresholds_deg_entr18"] = {f"past_entrance < {t} W": tilt_for(t, "past_entrance", r_entr=R_ENTR_LO) for t in (10.0, 1.0, 0.1)}

# ---------------------------------------------------------------------------------------------------------------
# E. Level plate: distance from the lens axis (fast-track offset field) and a centered field for contrast
# ---------------------------------------------------------------------------------------------------------------
level = []
for k in (K_LO, K_MID, K_HI):
    for r in (0.0, 2.0, 3.0, 5.0, 8.0, 10.0, 13.0, 16.0, 20.0, 30.0, 50.0, 80.2):
        u = k * r / F
        c = chain(2 * u, 0.0, P_back)
        level.append(dict(k=k, r_mm=r, chief_deg=math.degrees(u), **c))
R["level_plate"] = level
# the nearest a level plate's scanned point may come to the lens axis for each rule
near = {}
for k in (K_LO, K_MID, K_HI):
    for rule, key, lim in (("core < 1 mW", "core", 1e-3), ("into the collimator < 0.1 W", "into_collimator", 0.1),
                           ("on the mirrors < 1 W", "on_mirrors", 1.0), ("on the mirrors < 0.01 W", "on_mirrors", 0.01)):
        lo, hi = 0.0, 100.0
        for _ in range(70):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if chain(2 * k * mid / F, 0.0, P_back)[key] > lim else (lo, mid)
        near[f"k {k}: {rule}"] = hi
R["nearest_r_mm"] = near
# E2. The offset must stay along galvo 2. Along galvo 1 the LINOS's corner reading gives k 0.483 (as drawn) or 0.502
# (on an intelliSCAN III 20): pareto/process/out/telecentricity.md. The same rule and the T3 nearest point (16 mm):
galvo1 = []
for k in (0.483, 0.502):
    lo, hi = 0.0, 100.0
    for _ in range(70):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if chain(2 * k * mid / F, 0.0, P_back)["on_mirrors"] > 0.01 else (lo, mid)
    c16 = chain(2 * k * 16.0 / F, 0.0, P_back, r_entr=R_ENTR_LO)
    galvo1.append(dict(k=k, r_min_mirrors_0p01W_mm=hi, at_16mm_on_mirrors_W=c16["on_mirrors"],
                       at_16mm_past_entrance18_W=c16["past_entrance"], at_16mm_core_W=c16["core"]))
R["galvo1"] = galvo1

# ---------------------------------------------------------------------------------------------------------------
# F. Tilted plates
# ---------------------------------------------------------------------------------------------------------------
# F1. leveling error and a 3 deg head tilt: change of the pupil displacement at the T3 plate's nearest scanned point
F1 = []
for k in (K_LO, K_HI):
    u16 = k * 16.0 / F
    for what, tau in (("level", 0.0), ("leveling error 0.1 deg toward the axis", -math.radians(0.1)),
                      ("leveling error 0.5 deg toward the axis", -math.radians(0.5)),
                      ("3 deg head tilt about X, return pushed outward", math.radians(3.0)),
                      ("3 deg head tilt about X, the wrong way", -math.radians(3.0))):
        c = chain(2 * (u16 + tau), 0.0, P_back)
        F1.append(dict(k=k, case=what, delta_mm=c["delta_mm"], core_W=c["core"], on_mirrors_W=c["on_mirrors"],
                       into_collimator_W=c["into_collimator"]))
R["tilt_cases_r16"] = F1

# F2. a focus-ladder plate tilted 10 or 15 deg, its normal leaning toward the lens axis (-y), away (+y), or along x.
# Worst case: the ladder point is at focus (the plate crosses the focal plane there). Map the T3 plate.
xs = np.linspace(T3_X[0], T3_X[1], 113)
ys = np.linspace(T3_Y[0], T3_Y[1], 52)
MAPS = {}
F2 = []
for tau_deg in (10.0, 15.0):
    t = math.radians(tau_deg)
    for name, tv in (("normal toward the lens axis (-y)", (0.0, -t)), ("normal away from the axis (+y)", (0.0, t)),
                     ("normal along +x", (t, 0.0)), ("normal along -x", (-t, 0.0))):
        for k in (K_LO, K_MID, K_HI):
            core = np.zeros((len(ys), len(xs)))
            coll = np.zeros_like(core)
            mir = np.zeros_like(core)
            for j, y in enumerate(ys):
                for i, x in enumerate(xs):
                    ax_, ay_ = 2 * (k * x / F + tv[0]), 2 * (k * y / F + tv[1])
                    c = chain(math.hypot(ax_, ay_), 0.0, P_back)
                    core[j, i], coll[j, i], mir[j, i] = c["core"], c["into_collimator"], c["on_mirrors"]
            jj, ii = np.unravel_index(np.argmax(core), core.shape)
            # the retroreflection point (u + tau = 0), on the plate or not
            xr, yr = -tv[0] * F / k, -tv[1] * F / k
            on = T3_X[0] <= xr <= T3_X[1] and T3_Y[0] <= yr <= T3_Y[1]
            F2.append(dict(tilt_deg=tau_deg, orientation=name, k=k, max_core_W=float(core.max()),
                           at_xy=(float(xs[ii]), float(ys[jj])), retro_point_xy=(xr, yr), retro_on_plate=bool(on),
                           area_core_over_1W_pct=float(100 * (core > 1.0).mean()),
                           area_into_collimator_over_0p1W_pct=float(100 * (coll > 0.1).mean()),
                           area_mirrors_over_1W_pct=float(100 * (mir > 1.0).mean()),
                           max_on_mirrors_W=float(mir.max())))
            if tau_deg == 10.0 and k == K_MID:
                MAPS[name] = core
R["tilted_ladder_plate"] = F2

# ---------------------------------------------------------------------------------------------------------------
# G. Surface finish: specular share and diffuse coupling (400 W)
# ---------------------------------------------------------------------------------------------------------------
surf = [dict(rq_um=rq, specular_share=tis_specular(rq)) for rq in (0.01, 0.02, 0.05, 0.1, 0.2, 0.4, 0.8, 1.6, 3.2)]
R["specular_share_vs_rq"] = surf
# diffuse (Lambertian) reflection from the spot: into the core (etendue of one mode, lam^2, both polarizations ~
# R_d P theta0^2), into the collimator's aperture (cone a_c / F about the reversed chief ray) and onto the mirrors
# (cone R_mirror / F). R_d: blasted Al plate 0.6-0.8 (estimate), Al alloy powder bed 1 - A = 0.3-0.7 (README sources).
diff = []
for label, rd in (("bead-blasted plate, R_d 0.7 (estimate)", 0.7), ("powder bed, R_d 0.5 (1 - A, A ~ 0.5)", 0.5),
                  ("black-anodized plate, R_d 0.2 (estimate)", 0.2)):
    for P in (300.0, 400.0, 500.0):
        theta0 = M2 * LAM / (math.pi * W0)
        diff.append(dict(surface=label, P_W=P, core_W=rd * P * theta0 ** 2 * 0.95,
                         into_collimator_W=rd * P * diffuse_into(R_COLL / F) * 0.95,
                         on_mirrors_W=rd * P * diffuse_into(R_MIRROR / F) * 0.95))
R["diffuse"] = diff


# G2. Ground, lapped or machined plates: rough by the scalar test (Rq above ~0.2 um, so almost no specular share) but
# with gentle slopes, so they scatter into a lobe a few degrees wide about the specular direction, not a hemisphere.
# Geometric-optics (Kirchhoff/Beckmann) facet model: a facet with slope s sends the cat's-eye return off by 2 s, so the
# core gets the average of exp(-|alpha + 2 s|^2 / theta0^2) over isotropic Gaussian slopes of per-axis RMS s_q:
#     eta = theta0^2 / (theta0^2 + 8 s_q^2) * exp(-alpha^2 / (theta0^2 + 8 s_q^2))
# (the flat-plate overlap when s_q -> 0), and the share inside a cone of half-angle a about the reversed chief ray is a
# noncentral chi-square CDF with sigma 2 s_q. s_q (a profile's Rdq) is an ESTIMATE: 0.03-0.15 rad for ground and
# machined faces, ~0.3 rad for a blasted face. Total reflectance 0.80 (as-machined 6061, Ra 1.2 um, at 1,064 nm:
# Sonawane 2021 via Edison), so 400 x 0.80 x 0.95 = 304 W comes back to the lens.
def slope_core(alpha, sq, th0=TH0):
    v = th0 ** 2 + 8 * sq ** 2
    return th0 ** 2 / v * math.exp(-alpha ** 2 / v)


def slope_in_cone(alpha, half_angle, sq):
    s = 2 * sq
    return float(ncx2.cdf((half_angle / s) ** 2, 2, (alpha / s) ** 2))


assert abs(slope_core(0.01, 1e-9) - overlap(0.01)) < 1e-9          # flat limit
R_ROUGH = 0.80
P_rough = P_REF * R_ROUGH * 0.95
rough = []
for sq in (0.03, 0.05, 0.1, 0.15, 0.3):
    for where, alpha in (("on the lens axis", 0.0), ("16 mm off axis, k 0.58", 2 * K_LO * 16.0 / F),
                         ("16 mm off axis, k 0.86", 2 * K_HI * 16.0 / F), ("40 mm off axis, k 0.72", 2 * K_MID * 40.0 / F)):
        core = P_rough * slope_core(alpha, sq)
        coll = P_rough * slope_in_cone(alpha, R_COLL / F, sq)
        rough.append(dict(rdq_rad=sq, where=where, alpha_rad=alpha, core_W=core, cladding_W=max(coll - core, 0.0),
                          into_collimator_W=coll, on_mirrors_W=P_rough * slope_in_cone(alpha, R_MIRROR / F, sq)))
R["rough_slope"] = dict(P_back_W=P_rough, R_total=R_ROUGH, rows=rough)

# ---------------------------------------------------------------------------------------------------------------
# H. A curved melt pool at focus (specular liquid, R ~ 0.9 bound): on the lens axis and at the T3 plate's nearest point
# ---------------------------------------------------------------------------------------------------------------
pool = []
for rc in (0.1, 0.3, 1.0, 3.0, 10.0):
    eta_c = 1 / (1 + (ZR / rc) ** 2)                     # overlap with the mode (fast-track optics.py)
    w_ret = WC * math.sqrt(1 + (2 * ZR / rc) ** 2)      # the return's radius in collimated space
    on_axis = chain(0.0, 0.0, P_back, w_ret=w_ret, rc=rc)
    near16 = chain(2 * K_LO * 16.0 / F, 0.0, P_back, w_ret=w_ret, rc=rc)
    far80 = chain(2 * K_HI * 80.2 / F, 0.0, P_back, w_ret=w_ret, rc=rc)
    pool.append(dict(Rc_mm=rc, core_factor=eta_c, w_ret_mm=w_ret, on_axis=on_axis, at_16mm_k058=near16, at_80mm_k086=far80,
                     tilt_tolerance_x=math.sqrt(1 + (ZR / rc) ** 2)))
R["melt_pool"] = pool

# ---------------------------------------------------------------------------------------------------------------
# I. At the fiber end: what passes the collimator arrives within the cladding's acceptance
# ---------------------------------------------------------------------------------------------------------------
R["fiber_end"] = dict(max_angle_through_collimator_rad=R_COLL / FC, NA_core=NA_CORE, NA_clad=list(NA_CLAD),
                      note="R_coll / f_c = 0.14 rad: everything that passes a Ø10 collimator lands on the fiber end "
                           "inside the cladding's acceptance (0.22-0.46) but, beyond delta ~ 1.5 w, outside the core mode")

(OUT).mkdir(parents=True, exist_ok=True)
(OUT / "return_model.json").write_text(json.dumps(R, indent=1, default=float) + "\n")

# ---------------------------------------------------------------------------------------------------------------
# Markdown
# ---------------------------------------------------------------------------------------------------------------
def w(x):
    if x == 0:
        return "0"
    if x >= 100:
        return f"{x:.0f}"
    if x >= 1:
        return f"{x:.1f}"
    if x >= 1e-3:
        return f"{x:.3f}"
    return f"{x:.0e}"


L = ["# Back reflection into the laser: model results (`return_model.py`)", "",
     f"1,070 nm, M² {M2}, 5 mm beam, f = {F} mm: spot {2 * W0 * 1e3:.0f} µm, z_R {ZR:.2f} mm, image-space half-angle "
     f"{TH0 * 1e3:.1f} mrad. Openings: scan mirrors Ø{2 * R_MIRROR:.0f}, head entrance Ø{2 * R_ENTR_HI:.0f} (Ø{2 * R_ENTR_LO:.0f} in "
     f"optics_t3.py), collimator Ø{2 * R_COLL:.0f} at f_c {FC:.1f} mm (estimates). Polished plate R 0.90 and round trip "
     f"T 0.95 (fast-track's values) unless stated: **{P_back:.0f} W comes back to the lens at 400 W**.", "",
     "## C. On-axis bound: flat polished plate on the lens axis, square to it, at focus", "",
     "| Laser (W) | Back at the lens, R 0.85–0.94 × T 0.91–0.95 (W) | Fast-track form, 0.90 × 0.95 (W) |", "|---|---|---|"]
L += [f"| {b['P_W']:.0f} | {b['back_to_lens_W'][0]:.0f}–{b['back_to_lens_W'][1]:.0f} | {b['fast_track_form_W']:.0f} |" for b in bound]
ri = R["return_irradiance"]
L += ["", f"Peak irradiance of the full {ri['P_W']:.0f} W return: {ri['on_mirrors_peak_W_cm2'] / 1e3:.1f} kW/cm² on the scan mirrors "
      f"(collimated, w {WC} mm); radius {ri['radius_at_130mm_mm']:.2f} mm and {ri['at_130mm_peak_W_cm2'] / 1e3:.1f} kW/cm² "
      f"130 mm above the focus, where a polished plate's return meets the cover-slide holder."]
L += ["", "## D. Plate tilt on the lens axis (400 W, 342 W back)", "",
      "| Tilt (°) | Δ at the mirrors (mm) | Core (W) | Cladding (W) | Collimator housing (W) | Head walls (W) | On the mirrors (W) |",
      "|---|---|---|---|---|---|---|"]
L += [f"| {t['tilt_deg']} | {t['delta_mm']:.1f} | {w(t['core'])} | {w(t['cladding'])} | {w(t['collimator_housing'])} | "
      f"{w(t['head_walls'])} | {w(t['on_mirrors'])} |" for t in tilt]
L += ["", "Tilt needed on the lens axis (degrees): " + "; ".join(f"{k}: {v:.2f}" for k, v in R["tilt_thresholds_deg"].items()), "",
      "With the Ø18 entrance of optics_t3.py: " + "; ".join(f"{k}: {v:.2f}" for k, v in R["tilt_thresholds_deg_entr18"].items()), "",
      "## E. Level plate against distance from the lens axis (400 W)", "",
      "| k | r (mm) | Chief ray (°) | Δ (mm) | Core (W) | Cladding (W) | Collimator housing (W) | On the mirrors (W) |", "|---|---|---|---|---|---|---|---|"]
L += [f"| {e['k']} | {e['r_mm']:g} | {e['chief_deg']:.2f} | {e['delta_mm']:.1f} | {w(e['core'])} | {w(e['cladding'])} | "
      f"{w(e['collimator_housing'])} | {w(e['on_mirrors'])} |" for e in level]
L += ["", "Nearest distance from the lens axis for each limit (mm): " + "; ".join(f"{k}: {v:.1f}" for k, v in near.items()), "",
      "If the offset lay along galvo 1 instead (k from pareto/process/out/telecentricity.md): " + "; ".join(
          f"k {g['k']}: mirrors < 0.01 W from {g['r_min_mirrors_0p01W_mm']:.1f} mm; at 16 mm {w(g['at_16mm_on_mirrors_W'])} W "
          f"on the mirrors, {w(g['at_16mm_past_entrance18_W'])} W past a Ø18 entrance" for g in galvo1), "",
      "## F. Tilted plates", "", "At the T3 blanks' nearest point (16 mm from the axis):", "",
      "| k | Case | Δ (mm) | Core (W) | Into the collimator (W) | On the mirrors (W) |", "|---|---|---|---|---|---|"]
L += [f"| {f['k']} | {f['case']} | {f['delta_mm']:.1f} | {w(f['core_W'])} | {w(f['into_collimator_W'])} | {w(f['on_mirrors_W'])} |" for f in F1]
L += ["", "Focus-ladder plate tilted over the whole T3 plate (each point taken at focus; 400 W, polished):", "",
      "| Tilt (°) | Normal leans | k | Retro point (x, y) from the axis (mm) | On the plate? | Max into the core (W) | Plate area > 1 W into the core | > 0.1 W into the collimator | > 1 W on the mirrors |",
      "|---|---|---|---|---|---|---|---|---|"]
L += [f"| {f['tilt_deg']:.0f} | {f['orientation']} | {f['k']} | ({f['retro_point_xy'][0]:.0f}, {f['retro_point_xy'][1]:.0f}) | "
      f"{'**yes**' if f['retro_on_plate'] else 'no'} | {w(f['max_core_W'])} | {f['area_core_over_1W_pct']:.1f} % | "
      f"{f['area_into_collimator_over_0p1W_pct']:.1f} % | {f['area_mirrors_over_1W_pct']:.1f} % |" for f in F2]
L += ["", "## G. Surface finish", "", "Specular share of a randomly rough surface at 1,070 nm, normal incidence (Davies; Bennett and Porteus):", "",
      "| Rq (µm) | " + " | ".join(f"{s['rq_um']:g}" for s in surf) + " |", "|---|" + "---|" * len(surf),
      "| Specular share | " + " | ".join(f"{s['specular_share']:.2g}" for s in surf) + " |", "",
      "Diffuse (Lambertian) reflection from the spot, on the lens axis (the worst place):", "",
      "| Surface | Laser (W) | Into the core (W) | Into the collimator (W) | On the mirrors (W) |", "|---|---|---|---|---|"]
L += [f"| {d['surface']} | {d['P_W']:.0f} | {w(d['core_W'])} | {w(d['into_collimator_W'])} | {w(d['on_mirrors_W'])} |" for d in diff]
L += ["", f"Ground or machined plate (rough by the scalar test but gently sloped; facet model, total R {R_ROUGH}, "
      f"{P_rough:.0f} W back at the lens, RMS slope Rdq an estimate):", "",
      "| Rdq (rad) | Where | Into the core (W) | Cladding (W) | Into the collimator (W) | On the mirrors (W) |", "|---|---|---|---|---|---|"]
L += [f"| {g['rdq_rad']} | {g['where']} | {w(g['core_W'])} | {w(g['cladding_W'])} | {w(g['into_collimator_W'])} | "
      f"{w(g['on_mirrors_W'])} |" for g in rough]
L += ["", "## H. Curved melt pool at focus (specular, 342 W back)", "",
      "| Curvature radius (mm) | Core factor on axis | Tilt tolerance × flat | Return radius at the mirrors (mm) | On axis: core / cladding / on the mirrors (W) | 16 mm off axis, k 0.58: core / cladding / on the mirrors (W) | 80 mm off axis, k 0.86: core / cladding / on the mirrors (W) |",
      "|---|---|---|---|---|---|---|"]
L += [f"| {p['Rc_mm']:g} | {p['core_factor']:.1e} | {p['tilt_tolerance_x']:.1f} | {p['w_ret_mm']:.0f} | {w(p['on_axis']['core'])} / "
      f"{w(p['on_axis']['cladding'])} / {w(p['on_axis']['on_mirrors'])} | {w(p['at_16mm_k058']['core'])} / {w(p['at_16mm_k058']['cladding'])} / "
      f"{w(p['at_16mm_k058']['on_mirrors'])} | {w(p['at_80mm_k086']['core'])} / {w(p['at_80mm_k086']['cladding'])} / "
      f"{w(p['at_80mm_k086']['on_mirrors'])} |" for p in pool]
L += ["", f"## I. Fiber end", "", R["fiber_end"]["note"] + "."]
(OUT / "return_model.md").write_text("\n".join(L) + "\n")
print("\n".join(L))

# ---------------------------------------------------------------------------------------------------------------
# Figures (palette: the repo's categorical slots 1-4 and its sequential blue, as beam_path.py)
# ---------------------------------------------------------------------------------------------------------------
try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LogNorm, LinearSegmentedColormap

    IMG.mkdir(parents=True, exist_ok=True)
    INK, INK2, SURF = "#0b0b0b", "#52514e", "#fcfcfb"
    C1, C2, C3, C4 = "#2a78d6", "#eb6834", "#1baf7a", "#eda100"
    # 1. on-axis tilt: where the 342 W goes (values below 1e-4 W are left off the log axis)
    tt = np.linspace(0, 3.0, 601)
    rows = [chain(2 * math.radians(d), 0.0, P_back) for d in tt]
    fig, ax = plt.subplots(figsize=(7.5, 4.4), dpi=150)
    fig.patch.set_facecolor(SURF)
    ax.set_facecolor(SURF)
    series = (("on_mirrors", C4, "-", 3.2, "onto the scan mirrors"),
              ("collimator_housing", C3, (0, (4, 2)), 2.0, "past the head, onto the collimator housing"),
              ("cladding", C2, "-", 2.0, "onto the fiber end, outside the core mode"),
              ("core", C1, "-", 2.0, "into the fiber core"))
    for key, col, ls, lw, lab in series:
        yy = np.array([r[key] for r in rows])
        yy = np.where(yy >= 1e-4, yy, np.nan)
        ax.plot(tt, yy, color=col, ls=ls, lw=lw, label=lab)
    for txt, xy in (("into the core", (0.52, 3e-3)), ("fiber end,\noutside the mode", (1.12, 0.25)),
                    ("mirrors, then the\ncollimator housing", (1.86, 3.0))):
        ax.annotate(txt, xy, fontsize=7.5, color=INK2)
    ax.axvspan(0, 0.1, color=INK2, alpha=0.12, lw=0)
    ax.text(0.11, 1.6e-4, "leveling error", fontsize=7, color=INK2)
    ax.set_yscale("log")
    ax.set_ylim(1e-4, 800)
    ax.set_xlim(0, 3.0)
    ax.set_xlabel("plate tilt on the lens axis (degrees)")
    ax.set_ylabel("watts, of the 342 W that come back at 400 W")
    ax.grid(alpha=0.25, lw=0.5)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(fontsize=7, frameon=False, loc="center right", bbox_to_anchor=(1.0, 0.42))
    ax.set_title("Polished plate on the lens axis: where the specular return goes as the plate tilts", fontsize=9, color=INK)
    fig.tight_layout()
    fig.savefig(IMG / "tilt_on_axis.png", facecolor=SURF)
    plt.close(fig)

    # 2. tilted focus-ladder plate, 10 deg, k 0.72: watts into the core over the T3 plate, two orientations
    seq = LinearSegmentedColormap.from_list("seqblue", ["#eaf2fb", "#9cc3ee", "#2a78d6", "#0e3f7a"])
    fig, axs = plt.subplots(1, 2, figsize=(9.5, 3.4), dpi=150, sharey=True)
    fig.patch.set_facecolor(SURF)
    for a_, name in zip(axs, ("normal toward the lens axis (-y)", "normal away from the axis (+y)")):
        a_.set_facecolor(SURF)
        z = np.clip(MAPS[name], 1e-6, None)
        im = a_.pcolormesh(xs, ys, z, cmap=seq, norm=LogNorm(1e-6, 400), shading="auto")
        for (y0, y1) in BLANKS_Y:
            a_.add_patch(plt.Rectangle((-52, y0), 104, y1 - y0, fill=False, ec=INK2, lw=0.8, ls="--"))
        if "toward" in name:
            a_.plot(0.0, math.radians(10.0) * F / K_MID, marker="+", ms=9, mew=1.5, color=C2, ls="none")
            a_.annotate("retroreflection: ~330 W into the core", (5.0, 50.5), fontsize=7, color=INK)
        else:
            a_.annotate("< 10⁻⁶ W everywhere", (-50.0, 52.0), fontsize=7, color=INK)
        a_.set_title(f"10° tilt, {name}", fontsize=8.5, color=INK, loc="left")
        a_.set_xlabel("x from the lens axis (mm)")
        a_.set_aspect("equal")
    axs[0].set_ylabel("y from the lens axis (mm)")
    cb = fig.colorbar(im, ax=axs, shrink=0.85, pad=0.02)
    cb.set_label("W into the fiber core (polished plate, 400 W, k 0.72)", fontsize=7.5)
    fig.savefig(IMG / "tilted_ladder_plate.png", facecolor=SURF, bbox_inches="tight")
    plt.close(fig)

    # 3. surface finish at the T3 plate's nearest scanned point (16 mm from the axis, k 0.58), 400 W
    lv16 = next(e for e in level if e["k"] == K_LO and e["r_mm"] == 16.0)
    rg = {g["rdq_rad"]: g for g in rough if g["where"] == "16 mm off axis, k 0.58"}
    pw = next(d for d in diff if d["P_W"] == 400.0 and d["surface"].startswith("powder"))
    mp = next(q for q in pool if q["Rc_mm"] == 0.3)["at_16mm_k058"]
    cats = [("polished\n(specular)", lv16["core"], lv16["on_mirrors"]),
            ("ground or\nmachined,\nslope 0.05 rad", rg[0.05]["core_W"], rg[0.05]["on_mirrors_W"]),
            ("ground,\nslope 0.1 rad", rg[0.1]["core_W"], rg[0.1]["on_mirrors_W"]),
            ("bead-blasted,\nslope 0.3 rad", rg[0.3]["core_W"], rg[0.3]["on_mirrors_W"]),
            ("powder\n(diffuse)", pw["core_W"], pw["on_mirrors_W"]),
            ("melt pool,\nR_c 0.3 mm\n(upper bound)", mp["core"], mp["on_mirrors"])]
    FLOOR = 1e-4
    fig, ax = plt.subplots(figsize=(8.2, 4.2), dpi=150)
    fig.patch.set_facecolor(SURF)
    ax.set_facecolor(SURF)
    xi = np.arange(len(cats))
    bw = 0.36
    for j, (lab, col, off) in enumerate((("into the fiber core", C1, -bw / 2), ("onto the scan mirrors", C4, bw / 2))):
        vals = np.array([max(c[1 + j], FLOOR * 1.0001) for c in cats])
        ax.bar(xi + off, vals - FLOOR, width=bw, bottom=FLOOR, color=col, edgecolor=SURF, linewidth=1.0, label=lab)
    for i, c in enumerate(cats):
        core = c[1]
        txt = "≈0" if core < FLOOR else (f"{core:.2f} W" if core < 1 else f"{core:.1f} W")
        ax.annotate(txt, (i - bw / 2, max(core, FLOOR) * 1.25), ha="center", fontsize=7, color=INK)
    ax.annotate("its 342 W return\nlands on the\nslide holder and\nclamp ring", (0.0, 1.2e-3), ha="center", fontsize=6.8,
                color=INK2)
    ax.set_yscale("log")
    ax.set_ylim(FLOOR, 1e3)
    ax.set_xticks(xi)
    ax.set_xticklabels([c[0] for c in cats], fontsize=7.2)
    ax.set_ylabel("watts at 400 W")
    ax.grid(axis="y", alpha=0.25, lw=0.5)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(fontsize=7.5, frameon=False, loc="upper right")
    ax.set_title("Surface finish at the plate's nearest scanned point (16 mm from the lens axis, k 0.58): the offset "
                 "protects\nagainst a polished plate, not against a ground one (slopes are estimates)", fontsize=8.5,
                 color=INK, loc="left")
    fig.tight_layout()
    fig.savefig(IMG / "surface_finish_16mm.png", facecolor=SURF)
    plt.close(fig)
except Exception as e:  # figures are optional
    print("figure skipped:", e)
