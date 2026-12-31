"""FT-1T3 (2026-12-09): optics, back-reflection, build time and the layer camera for three sub-size ASTM E8 bars a build
on FT-1 (#294; PR 339's tensile-bars.md §10.2 and §10.7).

FT-1 now builds three 104 x 13 mm blanks (8 mm on a 3 mm base: 11 mm of build) on a 112 x 51 mm plate centered at
(0, 8.5), and the box (S2, FT-0, FT-1) gets a Ø100 window stack (cad/ft_model.py P['win_t3']: Edmund #29-606, Ø100 x 5
Corning 7980 with the NIR II coat, 90 mm clear; a Ø88 cover-slide holder at (0, -4.5); a Ø88 beam tube at (0, -13)).
The geometry is read from cad/ft_model.py (P, T3, levels(), the stack centers); the solvers are round 2's (optics.py,
scan_program.py, rtc4_list.py) and round 3's (optics_v2.return_chain). Nothing here has been run on hardware.

  1. field: galvo angles, distance from the lens axis, the LINOS flat field, and the scanned beam at every opening of
     the box's stack. The beam is the chief rays from the exit pupil F/k above the focus (air-equivalent; k 0.58-0.86,
     i.e. the pivot 439-296 mm), plus 2w of the beam (R3.1's envelope). Margin and the diameter each opening needs;
  2. the focus shift of the 5 mm window and the slide (1.0 mm since #348; 1.1 as first drawn), and the lens working
     distance for the box states;
  3. back-reflection: each face of the window (NIR II, <= 1.0 %) and the slide (uncoated 3.4 % or V-coated 0.25 %)
     into the fiber core, with the angular mismatch of an off-axis return; where each face's ghost goes (its chief
     ray through the stack, its displacement and size at the scan mirrors); the plate's own specular return;
  4. the window's thermal lens at 400 W: parked beam (optics.solve_disc, r-z) and while a T3 layer scans
     (optics.transient_lens on that layer's path), with Corning 7980's bulk absorption and a coating absorption;
  5. build time and heat input for three bars at FT-1's starting set: every layer's list time, laser-on time and
     energy (scan_program's timing), the X-LSM150B's recoat between the T3 parks, RTC4 commands a layer;
  6. the layer camera (Pi HQ, IMX477) with a 6, 8, 12 or 16 mm lens at the T3 port: what it sees, um/px, depth of
     field, the Scheimpflug wedge, and the port's clear aperture;
  7. a figure of the bed, the beam at the tightest opening, and every opening's margin.

Run: python desktop-lpbf/fast-track/process/optics_t3.py   (about 2.5 min, < 1 GB; writes
     out/ft1t3-optics.json, out/heat_input_t3.csv, img/ft1t3-field.png and the T3 build program). The JSON and CSV
     in out/ are from Dec 11 (three bars, no keep-out) and were not rerun on Dec 31. out/ft1t3-optics.md is written by
     hand from the JSON. out/build_t3_three_bars_11mm.npz is the Dec 11 program, which the scan controller refuses
     (process/README.md, Dec 31); it stays because the video and layer-time scripts read it.
     python desktop-lpbf/fast-track/process/optics_t3.py program   (the build program only, checked first:
         out/build_t3_two_bars_11mm.npz at keepout.KEEPOUT_MM; add --keepout 15 for out/at-keepout-15/)

The build program is scan_program.py's format (save_build; read with control/ftctl/scanprog.load_npz): the three blanks
as three parts at the nominal set, hatch 0.10 mm at 255 W and 1.25 m/s turning 67 deg a layer (skipping angles within
30 deg of the gas flow, Y), each blank's contour at 150 W and 0.8 m/s after its hatch, blanks scanned from +Y to -Y, 366
layers of 30 um (11 / 0.03 = 366.7: the 367th, which would pass 11 mm, is dropped).
"""
from __future__ import annotations

import functools
import json
import math
import pathlib
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"
IMG = HERE / "img"
SCRATCH = pathlib.Path("/tmp/ft1t3-optics")
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "cad"))
import optics as O  # noqa: E402
import scan_program as SPG  # noqa: E402
import rtc4_list as R4  # noqa: E402
import ft_model as M  # noqa: E402  (CadQuery import)
import ft_vendor as VEN  # noqa: E402
import optics_v2 as O2  # noqa: E402
import scan_rules as SR  # noqa: E402
from keepout import KEEPOUT_MM  # noqa: E402

P, T3 = M.P, M.T3
STATE = "FT-1"
F = O.F                                  # 254.4, LINOS EFL
LINOS_WD, LINOS_FFL = O.LINOS["WD"], O.LINOS["FFL"]
D_BEAM = P["beam_d"]                     # 5 mm collimated (1/e2)
W0 = O.spot_d(D_BEAM) / 2                # 38 um
ZR = O.z_rayleigh(D_BEAM)                # 3.88 mm
AXIS = tuple(P["axis_off"])              # lens axis on the bed (0, -30)
K_LO, K_HI = 0.58, 0.86                  # R3.1's k range: exit pupil F/k = 439 ... 296 mm above the focus
KS = np.round(np.linspace(K_LO, K_HI, 15), 3)
CLIP = 2.0                               # beam counted to 2w (0.03 % outside), as R3.1
P_LASER = 400.0
GALVO = dict(x=0.26, y=0.40)             # optical, rad: galvo 1 (x), galvo 2 (y) (README R3.1)
LINOS_HALF = 157.0 / 2                   # datasheet: scan angle +-theta_x,y 17.7 deg, field 157 x 157 (per axis)
MIRROR_R, ENTR_R, TURRET_R = 12.5, 9.0, 8.0   # scan mirrors 25 mm; head entrance Ø18 and turret Ø16 (CAD est.)


def n_fused_silica(lam_um):
    """Malitson (1965) Sellmeier for fused silica; Corning 7980 follows it to ~1e-5."""
    l2 = lam_um ** 2
    return math.sqrt(1 + 0.6961663 * l2 / (l2 - 0.0684043 ** 2) + 0.4079426 * l2 / (l2 - 0.1162414 ** 2)
                     + 0.8974794 * l2 / (l2 - 9.896161 ** 2))


N_FS = n_fused_silica(1.070)
GLASS = (1 - 1 / N_FS)                   # focus shift per mm of glass, paraxial


# ------------------------------------------------------------------------------------------------ geometry
def stack_t3():
    """Heights (above the bed) of the box's T3 stack, as build() draws it (d82410f on): the window ring from the door's
    outer face, 2 mm seat + window + 0.5 tall, the window on its seat, the retaining flange 6 thick on the ring, the beam
    tube from the flange's top; the slide's lower face at P['cs_z'], the holder from 4.5 mm under it to 6 mm under the
    door. (As first drawn, b8fafd4, the flange was estimated from the window's top to 16 mm above the door's face.)"""
    L = M.levels(STATE)
    W3 = P["win_t3"]
    ro, ri = L["roof_out"], L["roof_in"]
    w0 = ro + 2.0
    s0 = P["cs_z"]
    f0 = ro + W3["window"][1] + 2.5
    return dict(roof_in=ri, roof_out=ro, slide=(s0, s0 + W3["slide"][1]), window=(w0, w0 + W3["window"][1]),
                holder=(s0 - 4.5, ri - 6.0), flange=(f0, f0 + 6.0), tube0=f0 + 6.0)


ST = stack_t3()
SHIFT = dict(
    t3_box=(ST["window"][1] - ST["window"][0] + ST["slide"][1] - ST["slide"][0]) * GLASS,
    t3_box_slide_1mm=(ST["window"][1] - ST["window"][0] + 1.0) * GLASS,
    t3_window_only=(ST["window"][1] - ST["window"][0]) * GLASS,
    old_box=(P["window_t"] + 1.0) * GLASS,          # Ø50.8 x 9.53 window + 1.0 mm slide (FT-1V keeps it)
)
WD_NEW = LINOS_WD + SHIFT["t3_box"]
FFL_NEW = LINOS_FFL + SHIFT["t3_box"]


def air_h(z):
    """Air-equivalent height above the focus of the plane at real height z (glass below it counts t/n)."""
    red = 0.0
    for a, b in (ST["slide"], ST["window"]):
        red += (min(max(z, a), b) - a) * GLASS
    return z - red


def apertures(lb):
    """Every opening of the box's T3 stack as the CAD draws it (d82410f on): (name, z0, z1, center, radius). lb: the
    lens bottom. The holder about P['win_t3']['cs_c']; the clamp ring, door bore, ring ledge and window about the
    window's center; the flange, its spigot, the tube, and the lens collar's spigot and floor ring about the tube's."""
    W3 = P["win_t3"]
    wc, cc, tc = M.window_centre(STATE), M.cs_centre(STATE), M.tube_centre(STATE)
    s0, s1 = ST["slide"]
    w0, w1 = ST["window"]
    h0, h1 = ST["holder"]
    f0, f1 = ST["flange"]
    ri, ro, t0 = ST["roof_in"], ST["roof_out"], ST["tube0"]
    sp_lo, sp_h = W3["spigot_lo"][0] - 1.5, W3["spigot_lo"][1]    # the flange's spigot (1.5 wall), in the tube's counterbore
    sp_up = min(W3["spigot"][0] - 1.5, W3["collar_ir"])           # the collar's spigot, bored as its floor ring

    def d(r):
        return f"Ø{2 * r:g}"
    return [
        (f"Cover-slide holder {d(W3['cs_id'] / 2)}, under the slide", h0, s0, cc, W3["cs_id"] / 2),
        (f"Cover-slide holder {d(W3['cs_id'] / 2)}, over the slide", s1, h1, cc, W3["cs_id"] / 2),
        (f"Inner clamp ring {d(W3['ring_ir'])}", h1, ri, wc, W3["ring_ir"]),
        (f"Door bore {d(W3['door_bore_r'])}", ri, ro, wc, W3["door_bore_r"]),
        (f"Window ring ledge {d(W3['ring_ir'])}", ro, w0, wc, W3["ring_ir"]),
        (f"Window clear aperture {d(W3['ca'] / 2)}", w0, w1, wc, W3["ca"] / 2),
        (f"Window retaining flange {d(W3['flange_ir'])}, about the tube", f0, f1, tc, W3["flange_ir"]),
        (f"Flange's spigot {d(sp_lo)}, in the tube's counterbore", t0, t0 + sp_h, tc, sp_lo),
        (f"Beam tube {d(W3['tube_ir'])}", t0 + sp_h, lb - 13.0, tc, W3["tube_ir"]),
        (f"Lens collar's spigot {d(sp_up)}", lb - 13.0, lb - 10.0, tc, sp_up),
        (f"Lens collar's floor ring {d(W3['collar_ir'])}", lb - 10.0, lb - 4.0, tc, W3["collar_ir"]),
        ("Lens exit Ø70 (CAD est.)", lb, lb, AXIS, VEN.LINOS["nose_d"] / 2),
    ]


def apertures_first(lb):
    """The stack as first drawn (b8fafd4), which §2's alternatives were measured on: the holder Ø88 at (0, -4.5), the
    flange Ø90 about the window from its top to 16 mm above the door's face (estimated), the tube and its two Ø84
    spigots (1.5 wall inside the Ø88 bore) at (0, -13)."""
    W3 = P["win_t3"]
    wc, cc, tc = M.window_centre(STATE), (0.0, -4.5), (0.0, -13.0)
    s0, s1 = ST["slide"]
    w0, w1 = ST["window"]
    h0, h1 = ST["holder"]
    ri, ro = ST["roof_in"], ST["roof_out"]
    t0 = ro + 16.0
    sp_in = 42.0
    return [
        ("Cover-slide holder Ø88, under the slide", h0, s0, cc, 44.0),
        ("Cover-slide holder Ø88, over the slide", s1, h1, cc, 44.0),
        ("Inner clamp ring Ø90", h1, ri, wc, W3["ring_ir"]),
        ("Door bore Ø94", ri, ro, wc, W3["door_bore_r"]),
        ("Window ring ledge Ø90", ro, w0, wc, W3["ring_ir"]),
        ("Window clear aperture Ø90", w0, w1, wc, W3["ca"] / 2),
        ("Window retaining flange Ø90 (est.)", w1, t0, wc, W3["ring_ir"]),
        ("Beam tube's lower spigot Ø84", t0, t0 + 3.0, tc, sp_in),
        ("Beam tube Ø88", t0 + 3.0, lb - 13.0, tc, W3["tube_ir"]),
        ("Lens collar's spigot Ø84", lb - 13.0, lb - 10.0, tc, sp_in),
        ("Lens collar's floor hole Ø88", lb - 10.0, lb - 4.0, tc, W3["tube_ir"]),
        ("Lens exit Ø70 (CAD est.)", lb, lb, AXIS, VEN.LINOS["nose_d"] / 2),
    ]


FIELDS = {
    "three blanks": M.field_rect(STATE),                                         # (-52, 52, -14, 31)
    "whole plate (bound)": (T3["c"][0] - T3["plate"][0] / 2, T3["c"][0] + T3["plate"][0] / 2,
                            T3["c"][1] - T3["plate"][1] / 2, T3["c"][1] + T3["plate"][1] / 2),
}
FIELD_D40 = ("Ø40 swapped in (FT-0, FT-1 bed='d40')", (0.0, 0.0), P["field_d"] / 2)


def footprint(field, z, k):
    """Chief-ray footprint at real height z ((x0, x1, y0, y1) for a rectangle; (cx, cy, r) for a disc) and 2w."""
    h = air_h(z)
    s = 1 - k * h / F
    ax, ay = AXIS
    clip = CLIP * O.w_at(D_BEAM, h)
    if len(field) == 2:                                    # disc: (center, radius)
        (cx, cy), r = field
        return (ax + (cx - ax) * s, ay + (cy - ay) * s, abs(r * s)), clip
    x0, x1, y0, y1 = field
    xs = sorted((ax + (x0 - ax) * s, ax + (x1 - ax) * s))
    ys = sorted((ay + (y0 - ay) * s, ay + (y1 - ay) * s))
    return (xs[0], xs[1], ys[0], ys[1]), clip


def need_r(field, z, k, c):
    fp, clip = footprint(field, z, k)
    if len(fp) == 3:
        return math.hypot(fp[0] - c[0], fp[1] - c[1]) + fp[2] + clip
    return max(math.hypot(x - c[0], y - c[1]) for x in fp[:2] for y in fp[2:]) + clip


def aperture_check(field, ap, ks=KS):
    name, z0, z1, c, r = ap
    zs = np.linspace(z0, z1, 5) if z1 > z0 else [z0]
    worst = {}
    for k in ks:
        worst[float(k)] = max(need_r(field, z, k, c) for z in zs)
    # the y of a center that would minimize the worst need over k and z (x stays 0 by symmetry)
    cys = np.arange(c[1] - 15.0, c[1] + 15.0 + 1e-9, 0.1)
    best = min(((max(need_r(field, z, k, (c[0], cy)) for k in (K_LO, K_HI) for z in zs), cy) for cy in cys))
    ext = []
    for k in (K_LO, K_HI):
        for z in zs:
            fp, clip = footprint(field, z, k)
            if len(fp) == 4:
                ext.append((fp[0] - clip, fp[1] + clip, fp[2] - clip, fp[3] + clip))
    box_ = (min(e[0] for e in ext), max(e[1] for e in ext), min(e[2] for e in ext), max(e[3] for e in ext)) if ext else None
    wk = max(worst, key=worst.get)
    return dict(aperture=name, z=[round(z0, 2), round(z1, 2)], center=list(c), drawn_d=round(2 * r, 2),
                need_d_about_drawn_center=round(2 * max(worst.values()), 2),
                margin_mm=round(r - max(worst.values()), 2), worst_k=wk,
                margin_k_lo=round(r - worst[float(K_LO)], 2), margin_k_hi=round(r - worst[float(K_HI)], 2),
                best_center_y=round(best[1], 1), need_d_at_best_center=round(2 * best[0], 2),
                margin_at_best_center=round(r - best[0], 2),
                footprint_x_by_y=None if box_ is None else [round(box_[1] - box_[0], 1), round(box_[3] - box_[2], 1)],
                footprint_center_y=None if box_ is None else round((box_[2] + box_[3]) / 2, 1))


ALTERNATIVES = (
    # (what, aperture index in apertures_first(), new center y, new diameter): measured on the stack as first drawn
    ("holder Ø88 moved to y -2.5", (0, 1), -2.5, 88.0),
    ("holder opened to Ø92 at y -3.0", (0, 1), -3.0, 92.0),
    ("holder opened to Ø92 at y -4.5 (center as drawn)", (0, 1), -4.5, 92.0),
    ("tube and both spigots moved to y -10 (spigots Ø84)", (7, 8, 9, 10), -10.0, None),
    ("tube and both spigots moved to y -9 (spigots Ø84)", (7, 8, 9, 10), -9.0, None),
    ("tube at y -13, spigots opened to Ø88 (sockets outside the bore)", (7, 9), -13.0, 88.0),
    ("tube and spigots at y -10, spigots opened to Ø88", (7, 8, 9, 10), -10.0, 88.0),
)


def alternatives():
    aps = apertures_first(WD_NEW)
    out = []
    for what, idx, cy, d in ALTERNATIVES:
        rows = []
        for i in idx:
            n, z0, z1, c, r = aps[i]
            ap = (n, z0, z1, (c[0], cy), r if d is None else d / 2)
            rows.append(dict(aperture=n, margin_mm=aperture_check(FIELDS["three blanks"], ap)["margin_mm"],
                             plate_margin_mm=aperture_check(FIELDS["whole plate (bound)"], ap)["margin_mm"]))
        out.append(dict(change=what, rows=rows, worst_margin_mm=min(r["margin_mm"] for r in rows)))
    return out


def clear_region(step=0.25):
    """The plate's points whose own beam (2w, k 0.58-0.86) clears every opening as drawn: where focus ladders and
    reference crosses can go. Reported for the plate's margin strips outside the blanks."""
    aps = apertures(WD_NEW)
    cx, cy = T3["c"]
    pw, ph = T3["plate"]
    xs = np.arange(cx - pw / 2 + step / 2, cx + pw / 2, step)
    ys = np.arange(cy - ph / 2 + step / 2, cy + ph / 2, step)
    X, Y = np.meshgrid(xs, ys)
    ok = np.ones(X.shape, bool)
    for (n, z0, z1, c, r) in aps:
        for z in np.linspace(z0, z1, 4) if z1 > z0 else [z0]:
            h = air_h(z)
            clip = CLIP * O.w_at(D_BEAM, h)
            for k in (K_LO, K_HI):
                s_ = 1 - k * h / F
                px, py = AXIS[0] + (X - AXIS[0]) * s_, AXIS[1] + (Y - AXIS[1]) * s_
                ok &= np.hypot(px - c[0], py - c[1]) + clip <= r
    far = np.hypot(X - AXIS[0], Y - AXIS[1]) >= 16.0                  # R3.1: 16 mm or more from the lens axis
    fr = M.field_rect(STATE)
    back = (Y > fr[3])
    ends = (np.abs(X) > fr[1])
    res = dict(back_strip_y=[fr[3], cy + ph / 2], end_strips_x=[fr[1], cx + pw / 2])
    sel = back & ok & far
    res["back_strip_clear_x"] = [round(float(X[sel].min()), 1), round(float(X[sel].max()), 1)] if sel.any() else None
    for sgn, nm in ((-1, "left"), (1, "right")):
        sel = ends & (np.sign(X) == sgn) & ok & far
        res[f"{nm}_end_clear_y"] = [round(float(Y[sel].min()), 1), round(float(Y[sel].max()), 1)] if sel.any() else None
    res["share_of_plate_clear_pct"] = round(100.0 * float((ok & far).mean()), 1)
    return res


def cad_helper_margin(ap):
    """The CAD's own check (ft_model.beam_need_r: one pivot P['pivot'], beam to w + 0.1 mm, no glass)."""
    name, z0, z1, c, r = ap
    zs = np.linspace(z0, z1, 5) if z1 > z0 else [z0]
    return round(r - max(M.beam_need_r(STATE, z, c) for z in zs), 2)


def field_numbers(rect):
    x0, x1, y0, y1 = rect
    ax, ay = AXIS
    dx = max(x0 - ax, 0.0, ax - x1)
    dy = max(y0 - ay, 0.0, ay - y1)
    cx = max(abs(x0 - ax), abs(x1 - ax))
    cy = max(abs(y0 - ay), abs(y1 - ay))
    thx, thy = cx / F, cy / F
    return dict(nearest_to_axis_mm=round(math.hypot(dx, dy), 2), farthest_from_axis_mm=round(math.hypot(cx, cy), 2),
                x_rel_max_mm=cx, y_rel_range_mm=[y0 - ay, y1 - ay],
                theta_x_rad=round(thx, 4), theta_y_rad=round(thy, 4),
                theta_y_min_rad=round(dy / F, 4),
                margin_galvo1_rad=round(GALVO["x"] - thx, 4), margin_galvo1_mm_at_bed=round((GALVO["x"] - thx) * F, 1),
                margin_galvo2_rad=round(GALVO["y"] - thy, 4), margin_galvo2_mm_at_bed=round((GALVO["y"] - thy) * F, 1),
                mech_max_deg=round(math.degrees(max(thx, thy) / 2), 2),
                linos_margin_x_mm=round(LINOS_HALF - cx, 1), linos_margin_y_mm=round(LINOS_HALF - cy, 1),
                radial_theta_rad=round(math.hypot(cx, cy) / F, 4))


def field_focus(rect):
    """Focus shift of the plates for the chief ray at the field's far corner: sagittal and tangential, against the
    paraxial value (plane-parallel plates, t_total; z-shifts normal to the plates)."""
    t = (ST["window"][1] - ST["window"][0]) + (ST["slide"][1] - ST["slide"][0])
    r = field_numbers(rect)["farthest_from_axis_mm"]
    out = {}
    for k in (K_LO, K_HI):
        u = k * r / F
        up = math.asin(math.sin(u) / N_FS)
        sag = t * (1 - math.cos(u) / (N_FS * math.cos(up)))
        tan_ = t * (1 - math.cos(u) ** 3 / (N_FS * math.cos(up) ** 3))
        lat = t * math.sin(u) * (1 - math.cos(u) / math.sqrt(N_FS ** 2 - math.sin(u) ** 2))
        out[f"k {k}"] = dict(u_rad=round(u, 4), sagittal_mm=round(sag, 3), tangential_mm=round(tan_, 3),
                             paraxial_mm=round(t * GLASS, 3), lateral_shift_mm=round(lat, 3))
    return out


# ------------------------------------------------------------------------------------------------ back-reflection
FACES = (("cover slide, lower face", "slide", 0), ("cover slide, upper face", "slide", 1),
         ("window, lower face", "window", 0), ("window, upper face", "window", 1))
R_FACE = {
    "window NIR II (Edmund: <= 1.0 % a face at 1064 nm; taken as 1.0 % at 1070 nm)": dict(window=0.010),
    "slide uncoated fused silica": dict(slide=((N_FS - 1) / (N_FS + 1)) ** 2),
    "slide V-coated 1064 nm (0.25 %, as section 1.5)": dict(slide=0.0025),
    "slide with the window's NIR II coat (1.0 %)": dict(slide=0.010),
    "Ø50.8 stack as before: V-coat 0.25 % a face": dict(window=0.0025, slide=0.0025),
}


def face_z(el, i):
    return ST[el][i]


def real_above(z_face, d_air):
    """Real height reached after d_air of air-equivalent path upward from z_face (glass above counts t/n)."""
    z, d = z_face, d_air
    for a, b in sorted((ST["slide"], ST["window"])):
        if b <= z:
            continue
        gap = max(a - z, 0.0)
        if d <= gap:
            return z + d
        z, d = max(a, z), d - gap
        glass_air = (b - z) / N_FS
        if d <= glass_air:
            return z + d * N_FS
        z, d = b, d - glass_air
    return z + d


def eta_defocus(h):
    """Section 1.5's mode overlap of a plane reflection at h (air-equivalent) above the focus: waist 2h out of place."""
    return 1.0 / (1.0 + (h / ZR) ** 2)


def eta_tilt(r, k):
    """The angular mismatch of the same return off the lens axis: the plane mirrors the chief ray (u = k r / F), so the
    return comes back tilted 2u against the fiber's mode in the focal space: exp(-(2 u zR / w0)^2). Exact for two
    Gaussian beams and independent of h (derived in out/ft1t3-optics.md §4.2)."""
    u = k * r / F
    return math.exp(-(2 * u * ZR / W0) ** 2)


def ghost_at_stop(h, k):
    """1/e2 radius of a face's ghost at the scan mirrors (thin-lens model: lens at F above the focus, stop at
    F(2 - k)), from the Gaussian q of the reflected beam (M2 1.1). The ghost re-focuses near 2h above the focus."""
    lam_eff = O.M2_MAX * O.LAM
    q = -h + 1j * ZR                    # reflected beam at the face, moving up: its waist is h further on
    q = q + (F - h)                     # to the lens
    q = 1 / (1 / q - 1 / F)
    q = q + F * (1 - k)                 # to the stop (the mirrors)
    return math.sqrt(lam_eff / (math.pi * -(1 / q).imag))


def ghost_rows():
    rows = []
    for name, el, i in FACES:
        z = face_z(el, i)
        h = air_h(z)
        e0 = eta_defocus(h)
        # the ghost converges to the mirror image of the focus: h_air further up from the face (a lower face's ghost
        # first goes back up through its own element)
        zg = real_above(z, h)
        # a plane face keeps the beam's q: the ghost comes to the main beam's own 38 um waist, directly above its field
        # point, at zg (air above the window, so the distance to the lens's exit plane is plain air)
        d_exit = zg - WD_NEW
        w_exit = W0 * math.sqrt(1 + (d_exit / ZR) ** 2)
        row = dict(face=name, z=round(z, 3), h_air=round(h, 3), eta_on_axis=e0,
                   ghost_focus_z_real=round(zg, 1), ghost_focus_above_lens_exit_mm=round(d_exit, 1),
                   ghost_w_um_at_focus=round(W0 * 1e3, 1), ghost_w_um_at_lens_exit=round(w_exit * 1e3, 0),
                   peak_kW_cm2_per_W_at_focus=round(2 / (math.pi * W0 ** 2) / 10, 1),
                   peak_kW_cm2_per_W_at_lens_exit=round(2 / (math.pi * w_exit ** 2) / 10, 2), cases={}, per_k={})
        for case, rr in R_FACE.items():
            if el in rr:
                row["cases"][case] = dict(R=rr[el], reflected_W=P_LASER * rr[el], core_W_on_axis=P_LASER * rr[el] * e0)
        for k in (K_LO, K_HI):
            wg = ghost_at_stop(h, k)
            sc = 2 * k * (1 - k * h / F)               # displacement at the stop per mm of field radius
            row["per_k"][f"k {k}"] = dict(
                ghost_w_at_mirrors_mm=round(wg, 2), delta_per_mm_r=round(sc, 4),
                delta_at_r16_mm=round(16.0 * sc, 2), delta_at_r13_mm=round(13.0 * sc, 2),
                tilt_at_r16_rad=round(2 * k * h * 16.0 / F ** 2, 4),
                r_min_miss_mirrors=round((MIRROR_R + CLIP * wg) / sc, 1),
                r_min_miss_entrance=round((ENTR_R + CLIP * wg) / sc, 1),
                r_min_miss_turret=round((TURRET_R + CLIP * wg) / sc, 1),
                eta_tilt_r16=eta_tilt(16.0, k), eta_tilt_r13=eta_tilt(13.0, k))
        # field radius beyond which this face puts < 1 uW into the core (k 0.58, the slowest fall-off; worst R)
        Rw = max(rr[el] for rr in R_FACE.values() if el in rr)
        Pc = P_LASER * Rw * e0
        x = math.log(Pc / 1e-6)
        row["r_below_1uW_mm"] = round(math.sqrt(x) * W0 / (2 * ZR) * F / K_LO, 1) if x > 0 else 0.0
        rows.append(row)
    return rows


def ghost_cast(k, step=1.0):
    """Chief ray of each face's ghost from every point of the three blanks (1 mm grid): the mirrored chief ray from
    the reflection point up through the stack's openings in order; where it is stopped, or whether it enters the
    lens's Ø70 exit, and for those its displacement at the scan mirrors against the mirrors, entrance and turret."""
    aps = apertures(WD_NEW)
    pts = []
    for b in T3["blanks"]:
        xs = np.arange(b[0] + step / 2, b[1], step) + T3["c"][0]
        ys = np.arange(b[2] + step / 2, b[3], step) + T3["c"][1]
        X, Y = np.meshgrid(xs, ys)
        pts.append(np.c_[X.ravel(), Y.ravel()])
    pts = np.vstack(pts)
    rel = pts - np.array(AXIS)
    rr = np.hypot(rel[:, 0], rel[:, 1])
    out = {}
    for name, el, i in FACES:
        zf = face_z(el, i)
        hf = air_h(zf)
        c0 = np.array(AXIS) + rel * (1 - k * hf / F)
        land = np.full(len(pts), "", dtype=object)
        for (an, z0, z1, c, r) in aps:
            if z1 <= zf + 1e-6:                        # openings below the face
                continue
            for z in (max(z0, zf), z1):
                pos = c0 + rel * (k / F) * (air_h(z) - hf)
                out_ = (np.hypot(pos[:, 0] - c[0], pos[:, 1] - c[1]) > r) & (land == "")
                land[out_] = an if not an.startswith("Lens exit") else "lens nose or collar (outside the Ø70 exit)"
        into = land == ""
        land[into] = "into the lens (inside its Ø70 exit)"
        wg = ghost_at_stop(hf, k)
        d = 2 * k * rr * (1 - k * hf / F)
        shares = {}
        for nm in dict.fromkeys(land):
            shares[nm] = round(100.0 * float(np.mean(land == nm)), 1)
        di = d[into]
        out[name] = dict(shares_pct=shares, into_lens_r_range=[round(float(rr[into].min()), 1),
                                                              round(float(rr[into].max()), 1)] if into.any() else None,
                         into_lens_delta_min_mm=round(float(di.min()), 2) if into.any() else None,
                         ghost_w_mm=round(wg, 2),
                         share_touching_mirrors_pct=round(100.0 * float(np.mean(into & (d - CLIP * wg < MIRROR_R))), 1),
                         share_reaching_entrance_pct=round(100.0 * float(np.mean(into & (d - CLIP * wg < ENTR_R))), 2),
                         share_reaching_turret_pct=round(100.0 * float(np.mean(into & (d - CLIP * wg < TURRET_R))), 2))
    return out


# ------------------------------------------------------------------------------------------------ thermal lens
WIN_RIM_R = 50.0                       # the Ø100 window is held at its edge (the ring's seat and the flange)
ABS_BULK = 20e-6                       # per cm: optics.py's (PR 266's) value for Corning 7980
ABS_COAT = {"plausible: 200 ppm a face (est.)": 200e-6, "bound: 0.1 % a face (est.)": 1e-3}


def window_parked():
    t = (ST["window"][1] - ST["window"][0]) * 1e-3
    h = air_h(ST["window"][0])
    w = O.w_at(D_BEAM, h) * 1e-3
    rows = []
    r, opd_b, Tb = O.solve_disc(WIN_RIM_R * 1e-3, t, w, ABS_BULK * t * 100 * P_LASER, where="bulk", nr=400)
    for name, ac in ABS_COAT.items():
        r, opd_c, Tc = O.solve_disc(WIN_RIM_R * 1e-3, t, w, 2 * ac * P_LASER, where="bottom", nr=400)
        Dp = O.fit_defocus(r, opd_b + opd_c, w)
        dz = O.focus_shift_mm(h, Dp)
        a_tot = ABS_BULK * t * 100 + 2 * ac
        rows.append(dict(case=name, a_tot=a_tot, P_abs_W=a_tot * P_LASER, h_air_mm=h, w_mm=w * 1e3,
                         dT_center_K=Tb + Tc, focus_shift_mm=dz, x_zR=dz / ZR))
    return rows


def scanned_lens(npz, element, k=O.K_MID, pix=0.3, dt=5e-3):
    """optics.transient_lens on layer 1 of the T3 build: the element's rim, center and heights and the T3 recoat are
    put in through optics' module globals and a stack dict (restored afterwards). Linear in the absorption: run at
    a_ref = 1e-3 and scale."""
    if element == "window":
        st = dict(state="box", slide=ST["window"], window=ST["slide"])   # transient_lens reads its element as 'slide'
        cen, rim = M.window_centre(STATE), WIN_RIM_R
    else:
        st = dict(state="box", slide=ST["slide"], window=ST["window"])
        cen, rim = M.cs_centre(STATE), P["win_t3"]["slide"][0] / 2
    saved = (O.STACK_Y, O.HOLDER_R, O.N_FS, SPG.Recoat, SPG.X_LSM100B)
    try:
        O.STACK_Y, O.HOLDER_R, O.N_FS = {"box": cen[1]}, rim, N_FS
        SPG.Recoat = functools.partial(saved[3], stroke=T3["park"][1] - T3["park"][0])
        SPG.X_LSM100B = SPG.Stage("Zaber X-LSM150B-E03", 104.0, 1000.0)
        r = O.transient_lens(st, "slide", 1e-3, npz, k=k, axis=AXIS, pix=pix, dt=dt, periods=2, sample=0.02)
    finally:
        O.STACK_Y, O.HOLDER_R, O.N_FS, SPG.Recoat, SPG.X_LSM100B = saved
    r.pop("t"), r.pop("dz")
    return r


# ------------------------------------------------------------------------------------------------ build time
X_LSM150B = dict(name="Zaber X-LSM150B-E03", v_max=104.0, travel=152.4)
ACCELS = (1000.0, 250.0)
SPREADS = (40.0, 10.0)
P_ALLOWED = (14.0, 26.7, 50.0, 75.0, 100.0, 150.0)
ABSORPTIVITY = (0.3, 0.45, 0.6)


def t3_parts(keepout_mm=None):
    """The three blanks as parts at the nominal set. With keepout_mm, only the blanks whose contour clears the
    back-reflection keep-out by scan_rules.KEEPOUT_MARGIN_MM: at 30 mm the front blank (16-29 mm from the lens axis
    along its middle) is left out, at 15 mm all three stay (the front one's contour starts 16.08 mm off it)."""
    cx, cy = T3["c"]
    parts = [SPG.Part(f"bar {i + 1}", cx + (b[0] + b[1]) / 2, cy + (b[2] + b[3]) / 2, b[1] - b[0], b[3] - b[2],
                      T3["blank_h"], "nominal") for i, b in enumerate(T3["blanks"])]
    if keepout_mm is not None:
        parts = [p for p in parts if SPG.contour_clearance(p, keepout_mm) >= SR.KEEPOUT_MARGIN_MM - 1e-9]
    return parts


def t3_npz(keepout_mm=KEEPOUT_MM):
    """Where the T3 program for a keep-out goes: out/ at keepout.KEEPOUT_MM, else out/at-keepout-<mm>/; named for its
    number of bars."""
    n = len(t3_parts(keepout_mm))
    d = OUT if abs(keepout_mm - KEEPOUT_MM) < 1e-9 else OUT / f"at-keepout-{keepout_mm:g}"
    return d / f"build_t3_{({1: 'one', 2: 'two', 3: 'three'}).get(n, str(n))}_bars_11mm.npz"


T3_NPZ = t3_npz()
JP2_FITTED_S = 0.430           # a board measured at its nominal time with JP2 fitted (control/ftctl/hw/xy2.BOARD_DWELL_S)


def program(npz=None, keepout_mm=KEEPOUT_MM, check=True):
    """The T3 build program: the blanks' vectors, layer by layer (scan_program.build_vectors), saved with save_build.
    Layers with no vectors at the top (the 367th) are dropped. Returns (parts, psets, tm, segs, kinds, pidx, ptr).

    Dec 31 (audit 7 C-03): the blanks that clear the keep-out (t3_parts), each layer's hatch turned toward the lens
    axis with no mark under the scan controller's floor, and each contour cut into six runs of 48.7 ms with their
    seams moving along it layer by layer (scan_rules.contour_runs), so the controller takes every layer under its
    built-in limits block (67.77 ms, the board taken as JP2 open) and under the block for a board measured with JP2
    fitted. check_programs checks both before the file is written (check=False skips it)."""
    npz = t3_npz(keepout_mm) if npz is None else pathlib.Path(npz)
    npz.parent.mkdir(parents=True, exist_ok=True)
    parts = t3_parts(keepout_mm)
    psets = {"nominal": SPG.PSETS["nominal"]}
    tm = SPG.Timing()
    stats = {}
    segs, kinds, pidx, ptr = SPG.build_vectors(parts, psets, stats=stats)
    while len(ptr) > 1 and ptr[-1] == ptr[-2]:
        ptr = ptr[:-1]
    stats.pop("dropped_pieces", None)
    names = ", ".join(p.name for p in parts)
    meta = dict(note=f"FT-1T3: {len(parts)} of the three 104 x 13 mm tensile-bar blanks ({names}), 11 mm tall, on "
                     f"the T3 plate (process/optics_t3.py program); at a {keepout_mm:g} mm keep-out",
                state="FT-1T3", plate=list(T3["plate"]), plate_c=list(T3["c"]), keepout_mm=keepout_mm,
                skywriting=SPG.SKYWRITING, turn=stats,
                hatch="turned toward the lens axis, no mark under scan_rules.FLOOR_MM (scan_rules.turn_inward)",
                contours="cut into runs of at most 0.8 x 67.77 ms, seams moving layer by layer (scan_rules.contour_runs)")
    if check:
        import check_programs as CP
        prog = SPG._as_program(parts, psets, tm, segs, kinds, pidx, ptr, meta, npz)
        for dwell in (None, JP2_FITTED_S):
            CP.check_or_raise(prog, "t3", npz.name, board_dwell_s=dwell, keepout_mm=keepout_mm)
    SPG.save_build(npz, parts, psets, tm, segs, kinds, pidx, ptr, meta=meta)
    return parts, psets, tm, segs, kinds, pidx, ptr


def build_time(npz):
    parts, psets, tm, segs, kinds, pidx, ptr = program(npz)
    rows = []
    n_layers = len(ptr) - 1
    for k in range(n_layers):
        a, b = ptr[k], ptr[k + 1]
        lt = SPG.layer_time(segs[a:b], kinds[a:b], pidx[a:b], parts, psets, tm, start=AXIS, end=AXIS)
        cmds = R4.layer_commands(segs[a:b], kinds[a:b], pidx[a:b], parts, psets, tm)
        if lt["n_mark"] == 0:       # 11 / 0.03 = 366.7: scan_program drops a 367th layer that would pass 11 mm
            continue
        rows.append(dict(layer=k + 1, angle_deg=SPG.hatch_angle(k), t_list=lt["t_list"], t_on=lt["t_laser_on"],
                         E=lt["energy_J"], n_mark=lt["n_mark"], n_jump=lt["n_jump"], cmds=len(cmds),
                         mark_mm=lt["mark_mm"]))
    t_list = np.array([r["t_list"] for r in rows])
    E = np.array([r["E"] for r in rows])
    t_on = np.array([r["t_on"] for r in rows])
    cmds = np.array([r["cmds"] for r in rows])
    stroke = T3["park"][1] - T3["park"][0]
    recoat = {}
    for acc in ACCELS:
        for vs in SPREADS:
            st_ = SPG.Stage(X_LSM150B["name"], X_LSM150B["v_max"], acc)
            recoat[f"{acc:g} mm/s2, spread {vs:g} mm/s"] = SPG.recoat_time(SPG.Recoat(stroke=stroke, v_spread=vs), st_,
                                                                          SPG.PSETS["nominal"].layer)
    base_rc = recoat["1000 mm/s2, spread 40 mm/s"]["t_recoat"]
    period = t_list + base_rc
    dwell = {}
    for Pa in P_ALLOWED:
        for A in ABSORPTIVITY:
            per = np.maximum(period, A * E / Pa)
            dwell[f"P_allowed {Pa:g} W, A {A}"] = dict(h=round(per.sum() / 3600, 2), s_layer=round(per.mean(), 1))
    by_angle = {}
    for a in (0.0, 15.0, 30.0, 45.0, 60.0):
        r = min(rows, key=lambda r_: abs(((r_["angle_deg"] + 90.0) % 180.0) - 90.0 - a)
                if a > 0 else abs(((r_["angle_deg"] + 90.0) % 180.0) - 90.0))
        by_angle[a] = r
    dry = R4.dry_run(R4.layer_commands(segs[ptr[0]:ptr[1]], kinds[ptr[0]:ptr[1]], pidx[ptr[0]:ptr[1]], parts, psets, tm),
                     tm, R4.control_commands(tm))
    area = sum(p.sx * p.sy for p in parts)
    ps = SPG.PSETS["nominal"]
    return dict(
        layers=len(rows), layer_mm=ps.layer, build_mm=T3["blank_h"], area_mm2=area,
        area_rate_s=area / (ps.v_hatch * ps.hatch),
        process=dict(P_hatch=ps.P_hatch, v_hatch=ps.v_hatch, hatch=ps.hatch, P_contour=ps.P_contour,
                     v_contour=ps.v_contour, layer=ps.layer, rot_deg=ps.rot_deg, exclude_deg=ps.exclude_deg),
        t_list_s=dict(mean=float(t_list.mean()), min=float(t_list.min()), max=float(t_list.max())),
        t_on_s=dict(mean=float(t_on.mean()), min=float(t_on.min()), max=float(t_on.max())),
        energy_J=dict(mean=float(E.mean()), min=float(E.min()), max=float(E.max()), total_MJ=float(E.sum() / 1e6)),
        rtc4_cmds=dict(mean=float(cmds.mean()), min=int(cmds.min()), max=int(cmds.max()),
                       layers_over_4000=int((cmds > 4000).sum()), layers_over_8000=int((cmds > 8000).sum())),
        rtc4_layer1_dry_run=dict(t_list=dry["t_list"], t_on=dry["t_laser_on"], E=dry["energy_J"],
                                 layer_time_t_list=rows[0]["t_list"]),
        by_angle={f"{a:g} deg from x (layer {r['layer']}: {r['angle_deg']:.0f} deg)": dict(
            t_list=round(r["t_list"], 2), t_on=round(r["t_on"], 2), E=round(r["E"]), vectors=r["n_mark"], cmds=r["cmds"])
            for a, r in by_angle.items()},
        stroke_mm=stroke, recoat=recoat,
        period_no_dwell_s=dict(mean=float(period.mean())),
        build_h_no_dwell={k_: round((t_list + v["t_recoat"]).sum() / 3600, 2) for k_, v in recoat.items()},
        mean_W_over_period=float((E / period).mean()),
        absorbed_W_over_period={f"A {A}": round(float((A * E / period).mean()), 1) for A in ABSORPTIVITY},
        laser_on_share=float((t_on / period).mean()),
        dwell_lookup=dwell, rows=rows)


# ------------------------------------------------------------------------------------------------ camera
SENSOR = (4056 * 1.55e-3, 3040 * 1.55e-3)        # IMX477: 6.287 x 4.712 mm
PX_UM = 1.55
PUPIL_ABOVE_WINDOW = 25.0                        # entrance pupil above the port window (ft_model.camera_geometry, est.)
PORT_CLEAR_R = 0.9 * 25.4 / 2                    # MK-19's Ø1 in. window, 90 % clear (est.)
LAM_VIS = 0.55e-3


def camera(f_mm, coc_px=2.0):
    L = M.levels(STATE)
    W = np.array([*P["cam_xy_t3"], L["roof_out"]])
    tgt = np.array([*T3["c"], 0.0])
    u = (W - tgt) / np.linalg.norm(W - tgt)
    E = W + PUPIL_ABOVE_WINDOW * u
    s = float(np.linalg.norm(E - tgt))
    zc = -u
    xc = np.array([1.0, 0.0, 0.0]) - zc[0] * zc
    xc /= np.linalg.norm(xc)
    yc = np.cross(zc, xc)
    v = f_mm * s / (s - f_mm)
    m = v / s
    tilt = math.degrees(math.acos(u[2]))

    def proj(p):
        d = np.asarray(p, float) - E
        Z = d @ zc
        return np.array([v * (d @ xc) / Z, v * (d @ yc) / Z]), Z

    def foot(p, eps=0.01):
        """Pixel footprint on the plate (um): the singular values of d(plate)/d(image) times the pixel."""
        p = np.asarray(p, float)
        i0, _ = proj(p)
        J = np.zeros((2, 2))
        for j, e in enumerate(((eps, 0, 0), (0, eps, 0))):
            J[:, j] = (proj(p + np.array(e))[0] - i0) / eps
        sv = np.linalg.svd(np.linalg.inv(J), compute_uv=False)
        return sv.min() * PX_UM, sv.max() * PX_UM

    cx, cy = T3["c"]
    pw, ph = T3["plate"]
    plate = [(cx + a * pw / 2, cy + b * ph / 2, 0.0) for a in (-1, 1) for b in (-1, 1)]
    fr = M.field_rect(STATE)
    blanks = [(x, y, 0.0) for x in fr[:2] for y in fr[2:]]
    ip = np.array([proj(p)[0] for p in plate])
    ib = np.array([proj(p)[0] for p in blanks])
    Zs = [proj(p)[1] for p in plate + blanks]
    half = np.array(SENSOR) / 2
    fp_c = foot(tgt)
    fps = [foot(p) for p in blanks]
    c = coc_px * PX_UM * 1e-3                    # circle of confusion on the sensor, mm

    def dof(N):
        near = s * f_mm ** 2 / (f_mm ** 2 + N * c * (s - f_mm))
        den = f_mm ** 2 - N * c * (s - f_mm)
        far = s * f_mm ** 2 / den if den > 0 else float("inf")
        return near, far

    zmin, zmax = min(Zs), max(Zs)
    N_need = None
    for N in np.arange(1.4, 64.0, 0.1):
        nr, fa = dof(N)
        if nr <= zmin and fa >= zmax:
            N_need = round(float(N), 1)
            break
    sch = math.degrees(math.atan(m * math.tan(math.radians(tilt))))
    # the plate's corners seen through the port: where their sight lines cross the window plane, from its center
    port = []
    for p in plate + blanks:
        p = np.asarray(p)
        t = (E[2] - W[2]) / (E[2] - p[2])
        q = E + t * (p - E)
        port.append(float(np.hypot(q[0] - W[0], q[1] - W[1])))
    out = dict(f_mm=f_mm, pupil=E.round(1).tolist(), dist_mm=round(s, 1), tilt_deg=round(tilt, 1), m=round(m, 5),
               um_px_center_across_along=[round(fp_c[0], 1), round(fp_c[1], 1)],
               um_px_blanks_max_along=round(max(f[1] for f in fps), 1), um_px_blanks_min_across=round(min(f[0] for f in fps), 1),
               field_perp_mm=[round(SENSOR[0] / m, 1), round(SENSOR[1] / m, 1)],
               plate_image_extent_mm=[round(float(ip[:, 0].min()), 2), round(float(ip[:, 0].max()), 2),
                                      round(float(ip[:, 1].min()), 2), round(float(ip[:, 1].max()), 2)],
               sensor_half_mm=[round(half[0], 3), round(half[1], 3)],
               plate_fits=bool((np.abs(ip) <= half).all()), blanks_fit=bool((np.abs(ib) <= half).all()),
               plate_fill_pct=[round(100 * float(np.ptp(ip[:, 0])) / SENSOR[0], 0),
                               round(100 * float(np.ptp(ip[:, 1])) / SENSOR[1], 0)],
               plate_margin_px=round(float(min((half[0] - np.abs(ip[:, 0])).min(), (half[1] - np.abs(ip[:, 1])).min()))
                                     / PX_UM * 1e3, 0),
               depth_range_mm=[round(zmin, 1), round(zmax, 1)],
               dof_no_tilt={f"f/{N:g}": [round(x, 1) for x in dof(N)] for N in (2.8, 4.0, 5.6, 8.0, 11.0, 16.0)},
               N_needed_no_tilt=N_need, airy_um_at_N_needed=None if N_need is None else round(2.44 * LAM_VIS * 1e3 * N_need, 1),
               scheimpflug_deg=round(sch, 2),
               dof_with_wedge_normal_mm={f"f/{N:g}": round((dof(N)[1] - dof(N)[0]) / 2 / math.cos(math.radians(tilt))
                                                          if math.isfinite(dof(N)[1]) else float("inf"), 1)
                                         for N in (4.0, 5.6)},
               airy_um={f"f/{N:g}": round(2.44 * LAM_VIS * 1e3 * N, 1) for N in (2.8, 4.0, 5.6, 8.0)},
               port_offset_max_mm=round(max(port), 1),
               port_need_r_mm_at_f4=round(max(port) + f_mm / 4 / 2, 1), port_clear_r_mm=round(PORT_CLEAR_R, 1))
    return out


# ------------------------------------------------------------------------------------------------ figure
def figure(res):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, FancyBboxPatch, Rectangle
    C1, C2 = "#257de0", "#f47230"                 # categorical slots 1-2 (dataviz reference palette, as optics.py)
    INK, INK2, GRID, FILL = "#191919", "#666666", "#e6e6e6", "#eeeeee"
    plt.rcParams.update({"font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                         "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False})
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13.0, 5.6), gridspec_kw=dict(width_ratios=[1.05, 1.0]))
    a1.set_aspect("equal")
    cx, cy = T3["c"]
    pw, ph = T3["plate"]
    a1.add_patch(FancyBboxPatch((cx - pw / 2, cy - ph / 2), pw, ph, boxstyle=f"round,pad=0,rounding_size={T3['plate_r']}",
                                fc=FILL, ec=INK2, lw=1.0))
    for b in T3["blanks"]:
        a1.add_patch(Rectangle((cx + b[0], cy + b[2]), b[1] - b[0], b[3] - b[2], fc="#d9d9d9", ec=INK2, lw=0.8))
    a1.plot(*AXIS, marker="+", ms=11, mew=1.8, color=INK, ls="none")
    a1.add_patch(Circle(AXIS, 16.0, fc="none", ec=INK, lw=0.9, ls=":"))
    aps = {ap[0]: ap for ap in apertures(WD_NEW)}
    tight = min((r for r in res["apertures"]["three blanks"] if not r["aperture"].startswith("Lens exit")),
                key=lambda r: r["margin_mm"])
    t_name, z_lip, _, cc, rad = aps[tight["aperture"]]                  # the tightest opening, at its lower face
    a1.add_patch(Circle(cc, rad, fc="none", ec=INK, lw=1.4))
    a1.add_patch(Rectangle((0, 0), 0, 0, fc=FILL, ec=INK2, lw=1.0, label="112 × 51 plate; three 104 × 13 blanks (gray)"))
    a1.plot([], [], color=INK, lw=1.4, label=f"{t_name[0].lower() + t_name[1:]}: at ({cc[0]:g}, "
            + f"{cc[1]:g}".replace("-", "\u2212") + "), as drawn")
    a1.plot([], [], color=INK, lw=0.9, ls=":", marker="+", ms=8, label="lens axis (0, \u221230); 16 mm keep-off (R3.1)")
    for k, col in ((K_LO, C1), (K_HI, C2)):
        fp, clip = footprint(FIELDS["three blanks"], z_lip, k)
        a1.add_patch(FancyBboxPatch((fp[0] - clip, fp[2] - clip), fp[1] - fp[0] + 2 * clip, fp[3] - fp[2] + 2 * clip,
                                    boxstyle=f"round,pad=0,rounding_size={clip:.2f}", fc="none", ec=col, lw=1.8))
    a1.plot([], [], color=C1, lw=1.8, label=f"beam at z {z_lip:.1f} (that opening's lower face), k {K_LO} (pivot {F / K_LO:.0f} mm)")
    a1.plot([], [], color=C2, lw=1.8, label=f"same, k {K_HI} (pivot {F / K_HI:.0f} mm)")
    a1.set_xlim(-66, 66)
    a1.set_ylim(-56, 44)
    a1.set_xlabel("x on the bed (mm)  (+x recoat)")
    a1.set_ylabel("y on the bed (mm)  (gas flows +y)")
    a1.grid(color=GRID, lw=0.6)
    a1.legend(loc="upper left", bbox_to_anchor=(0.0, -0.11), fontsize=7.5, frameon=False)
    a1.set_title("The T3 bed and the scanned beam at the tightest opening", fontsize=10, color=INK, loc="left")
    rows = [r for r in res["apertures"]["three blanks"]]
    plate_rows = {r["aperture"]: r for r in res["apertures"]["whole plate (bound)"]}
    ys = np.arange(len(rows))[::-1]
    for y, r in zip(ys, rows):
        lo, hi = r["margin_k_lo"], r["margin_k_hi"]
        a2.plot([lo, hi], [y, y], color=INK2, lw=1.0, zorder=1)
        a2.plot(lo, y, "o", color=C1, ms=7, zorder=3)
        a2.plot(hi, y, "o", color=C2, ms=7, zorder=3)
        pr = plate_rows[r["aperture"]]
        a2.plot(pr["margin_k_lo"], y, "o", mfc="white", mec=C1, mew=1.5, ms=7, zorder=2)
        a2.text(max(lo, hi) + 0.8, y, f"{min(lo, hi):+.1f}".replace("-", "\u2212"), va="center", fontsize=7.5, color=INK)
    a2.axvline(0.0, color=INK, lw=0.9)
    a2.axvline(2.0, color=INK2, lw=0.8, ls="--")
    a2.text(2.3, ys[-1] - 0.75, "2 mm", fontsize=7.5, color=INK2, va="center")
    a2.set_yticks(ys)
    a2.set_yticklabels([f"{r['aperture']}  (z {r['z'][0]:.0f})" for r in rows], fontsize=7.5)
    a2.set_xlabel("margin a side, beam to 2w (mm); below 0 the opening clips the beam")
    a2.plot([], [], "o", color=C1, label=f"three blanks, k {K_LO}")
    a2.plot([], [], "o", color=C2, label=f"three blanks, k {K_HI}")
    a2.plot([], [], "o", mfc="white", mec=C1, mew=1.5, label=f"whole plate (bound), k {K_LO}")
    a2.legend(loc="upper left", bbox_to_anchor=(0.0, -0.11), fontsize=7.5, frameon=False, ncol=3)
    a2.grid(color=GRID, lw=0.6, axis="x")
    a2.set_xlim(min(-6.0, min(p["margin_k_lo"] for p in plate_rows.values()) - 1), 32)
    a2.set_ylim(ys[-1] - 1.2, ys[0] + 0.6)
    a2.set_title("Each opening of the box's Ø100 stack, as drawn\n(numbers: the worst margin for the three blanks)", fontsize=10, color=INK, loc="left")
    fig.tight_layout()
    fig.savefig(IMG / "ft1t3-field.png", dpi=150, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


# ------------------------------------------------------------------------------------------------ main
def main():
    t0 = time.time()
    OUT.mkdir(exist_ok=True)
    IMG.mkdir(exist_ok=True)
    SCRATCH.mkdir(parents=True, exist_ok=True)
    res = dict(model="cad/ft_model.py at 6b02246 (P['win_t3'], T3, levels('FT-1'))", axis=AXIS, n_fs_1070=N_FS,
               beam=dict(D=D_BEAM, w0_um=W0 * 1e3, zR_mm=ZR, M2=O.M2_MAX), k_range=[K_LO, K_HI],
               pivot_range_air_mm=[F / K_HI, F / K_LO], stack=ST)
    # 2. focus shift and the working distance
    res["focus"] = dict(shift_mm=SHIFT, lens_wd_box=WD_NEW, lens_ffl_box=FFL_NEW, lens_wd_cad=P["lens_wd"],
                        lens_ffl_cad=P["lens_ffl"], lens_wd_cube=LINOS_WD + SHIFT["old_box"],
                        far_corner=field_focus(FIELDS["three blanks"]))
    # 1. field and apertures
    res["field"] = {n: field_numbers(r) for n, r in FIELDS.items()}
    aps = apertures(WD_NEW)
    res["apertures"] = {}
    for n, f in FIELDS.items():
        res["apertures"][n] = [aperture_check(f, ap) for ap in aps]
    res["apertures"][FIELD_D40[0]] = [aperture_check((FIELD_D40[1], FIELD_D40[2]), ap) for ap in aps]
    res["cad_helper_margin"] = {ap[0]: cad_helper_margin(ap) for ap in apertures(P["lens_wd"])}
    res["apertures_first_drawn"] = {n: [aperture_check(f, ap) for ap in apertures_first(WD_NEW)] for n, f in FIELDS.items()}
    res["alternatives"] = alternatives()
    res["plate_clear_region"] = clear_region()
    gas = M.t3_gas()
    low = {}
    for k in (K_LO, K_HI):
        nz = [footprint(FIELDS["three blanks"], z, k) for z in np.linspace(0.0, gas["noz"]["z"][1], 8)]
        cz = [footprint(FIELDS["three blanks"], z, k) for z in np.linspace(0.0, gas["col"]["z"][1], 8)]
        rc = [footprint(FIELDS["three blanks"], z, k) for z in np.linspace(0.0, 20.0, 9)]
        low[f"k {k}"] = dict(nozzle_exit_clear_mm=round(min(fp[2] - c - gas["y_exit"] for fp, c in nz), 1),
                             collector_face_clear_mm=round(min(gas["y_face"] - fp[3] - c for fp, c in cz), 1),
                             hopper_right_park_inner_face_clear_mm=round(
                                 min(T3["park"][1] - T3["hopper"][0] / 2 - fp[1] - c for fp, c in rc), 1))
    res["low_parts"] = low
    print(f"field and apertures ({time.time() - t0:.0f} s)", flush=True)
    # 3. back-reflection
    res["faces"] = ghost_rows()
    res["ghost_cast"] = {f"k {k}": ghost_cast(k) for k in (K_LO, K_HI)}
    res["plate_return"] = {f"r {r:g}": [O2.return_chain(r, k) for k in (K_LO, K_HI)] for r in (13.0, 16.0, 80.15)}
    stack_T = dict(old=(1 - 0.0025) ** 4, t3_vslide=(1 - 0.01) ** 2 * (1 - 0.0025) ** 2,
                   t3_nir2_slide=(1 - 0.01) ** 4, t3_uncoated_slide=(1 - 0.01) ** 2 * (1 - R_FACE["slide uncoated fused silica"]["slide"]) ** 2)
    res["stack_transmission"] = stack_T
    print(f"back-reflection ({time.time() - t0:.0f} s)", flush=True)
    # 5. build time (writes the T3 build file used by the scanned thermal lens)
    npz = T3_NPZ
    bt = build_time(npz)
    rows = bt.pop("rows")
    res["build"] = bt
    print(f"build time ({time.time() - t0:.0f} s): list {bt['t_list_s']}, E {bt['energy_J']}, cmds {bt['rtc4_cmds']}",
          flush=True)
    # 4. thermal lens
    res["window_parked"] = window_parked()
    print(f"parked lens ({time.time() - t0:.0f} s): {[round(r['focus_shift_mm'], 2) for r in res['window_parked']]}", flush=True)
    sc = {}
    for el in ("window", "slide"):
        r = scanned_lens(npz, el)
        sc[el] = r
        print(f"scanned lens {el} ({time.time() - t0:.0f} s): {r['transient_dz_mm']}", flush=True)
    t_win = (ST["window"][1] - ST["window"][0]) * 0.1
    cases = {f"window, {n}": ("window", ABS_BULK * t_win + 2 * a) for n, a in ABS_COAT.items()}
    cases.update({"slide, clean (uncoated: bulk only)": ("slide", ABS_BULK * 0.11),
                  "slide, clean, coated (0.1 % a face, bound)": ("slide", ABS_BULK * 0.11 + 2e-3),
                  "slide, 1 % soot": ("slide", 0.01), "slide, 2 % soot": ("slide", 0.02)})
    p_scale = P_LASER / SPG.PSETS["nominal"].P_hatch
    res["scanned_lens"] = {}
    for n, (el, a_tot) in cases.items():
        r = sc[el]
        f_ = a_tot / r["a_tot"]
        res["scanned_lens"][n] = dict(a_tot=a_tot, period_s=r["period_s"], steady_dz_mm=[x * f_ for x in r["steady_dz_mm"]],
                                      transient_mean_mm=r["transient_dz_mm"]["mean"] * f_,
                                      transient_max_mm=r["transient_dz_mm"]["max"] * f_,
                                      transient_max_at_400W_mm=r["transient_dz_mm"]["max"] * f_ * p_scale,
                                      x_zR_max=r["x_zR_max"] * f_, T_max_K=r["T_max_K"] * f_)
    # 6. camera
    res["camera"] = {f"{f:g} mm": camera(f) for f in (6.0, 8.0, 12.0, 16.0)}
    res["camera_cad"] = {k_: (v if not isinstance(v, tuple) else list(v)) for k_, v in M.camera_geometry(STATE).items()}
    # layer-wise heat input for the thermal worker, in out/heat_input.csv's columns (no dwell: scan + recoat)
    rc = bt["recoat"]["1000 mm/s2, spread 40 mm/s"]["t_recoat"]
    lines_ = ["layer,t_start_s,exposure_s,energy_J,mean_W,laser_on_s,period_s,hatch_angle_deg,rtc4_commands"]
    t_ = 0.0
    for r in rows:
        per = r["t_list"] + rc
        lines_.append(f"{r['layer']},{t_:.3f},{r['t_list']:.4f},{r['E']:.1f},{r['E'] / per:.2f},{r['t_on']:.4f},"
                      f"{per:.4f},{r['angle_deg']:.0f},{r['cmds']}")
        t_ += per
    (OUT / "heat_input_t3.csv").write_text("\n".join(lines_) + "\n")
    res["run_s"] = round(time.time() - t0, 1)
    (OUT / "ft1t3-optics.json").write_text(json.dumps(res, indent=1, default=float))
    figure(res)
    print(f"done in {time.time() - t0:.0f} s")
    return res, rows


if __name__ == "__main__":
    if sys.argv[1:2] == ["program"]:
        ko = float(sys.argv[sys.argv.index("--keepout") + 1]) if "--keepout" in sys.argv else KEEPOUT_MM
        out = program(keepout_mm=ko)
        f = t3_npz(ko)
        print(f"{f}: {len(out[-1]) - 1} layers, {len(out[3])} vectors, {f.stat().st_size / 1e3:.0f} kB")
    else:
        main()
