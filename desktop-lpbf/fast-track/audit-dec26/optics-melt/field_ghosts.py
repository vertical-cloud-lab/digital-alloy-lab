"""Telecentricity of the LINOS lens on this head, clipped power at the T3 window stack, and where the ghosts focus.

Own check for the Dec 26 audit (optics-melt). Inputs are the LINOS data sheet's figures (4401-288-000-20: EFL 254.4,
back focal length 299.1 from the last surface, flange focal length 344.8, working distance 296.2, length 69.2), the
hurrySCAN 25's mirror positions as the design records them (Y mirror 34.6 mm above the lens flange, X mirror 29.88 mm
further up the beam), and the T3 stack's openings at two heights, both from 499a3a4: as tabulated in the design's
optics note, process/out/ft1t3-optics.md (window 152.0-157.0, also used by the Dec 18 review's window_cone.py), and as
the CAD has them, cad/out/checks.md (window 167.7-172.7: the lid went up 15.7 mm on Dec 10, cad/README.md).

1. k (chief-ray slope after the lens = k x field angle) from a two-group thin-lens model pinned to the data sheet,
   for each galvo. The design uses k 0.58 (process note) and the CAD's pivot gives 0.645.
2. Power clipped at each opening over the three T3 blanks, in watts at 255 W, for those k and for lower ones.
3. Paraxial focus heights of the window's and the cover slide's reflections, and the share of the blanks whose window
   ghost comes to its focus inside the lens's exit aperture (on or in the protective glass).

Run:  python field_ghosts.py
"""
from __future__ import annotations

import json
import math
import pathlib

import numpy as np
from scipy.special import erfc

HERE = pathlib.Path(__file__).resolve().parent

F = 254.4                 # EFL, mm
BFL = 299.1               # last optical surface to focus, mm (air)
FFD = 344.8               # flange to focus, mm
WD = 296.2                # housing rim to focus, mm
Y_MIRROR_ABOVE_FLANGE = 34.6
FIRST_SURFACE_ABOVE_FLANGE = 16.0      # so the Y mirror is 18.6 mm before the first surface (data sheet's m2: 23.0 optical)
MIRROR_GAP = 29.88        # hurrySCAN 25: X mirror to Y mirror along the beam (SCANLAB's beam displacement)
N_FS = 1.4496             # fused silica at 1070 nm
W_IN = 2.5                # 1/e2 radius of the collimated beam, mm (5 mm collimator)
LAM = 1.07e-3
M2 = 1.1
AXIS = np.array([0.0, -30.0])


def two_group(d1, d2):
    """Thin negative group d1 below the first surface, thin positive group d2 above the last surface.
    Returns (f1, f2, separation, front focal distance from group 1, k for the Y mirror, k for the X mirror)."""
    surf_len = (FFD + FIRST_SURFACE_ABOVE_FLANGE) - BFL          # first to last optical surface, 61.7 mm
    e = surf_len - d1 - d2
    bfl_thin = BFL + d2
    f1 = e / (1 - bfl_thin / F)
    f2 = 1 / ((1 / F - 1 / f1) / (1 - e / f1))
    ffl = F * (1 - e / f2)
    dy = (Y_MIRROR_ABOVE_FLANGE - FIRST_SURFACE_ABOVE_FLANGE) + d1
    return f1, f2, e, ffl, (ffl - dy) / F, (ffl - dy - MIRROR_GAP) / F


# openings of the final T3 stack: name, z range (mm above the powder plane), diameter, center (machine x, y).
# First as the optics note has them; STACKS adds the CAD's, where everything on the lid is 15.7 mm higher and the
# slide holder is that much taller (its lip and the slide stay where they were).
LID_UP = 15.7
OPENINGS = [
    ("cover-slide holder, under the slide", 125.5, 130.0, 92.0, (0.0, -3.0)),
    ("cover-slide holder, over the slide", 131.0, 142.1, 92.0, (0.0, -3.0)),
    ("inner clamp ring", 142.1, 148.1, 90.0, (0.0, -6.5)),
    ("door bore", 148.1, 150.0, 94.0, (0.0, -6.5)),
    ("window ring ledge", 150.0, 152.0, 90.0, (0.0, -6.5)),
    ("window clear aperture", 152.0, 157.0, 90.0, (0.0, -6.5)),
    ("window flange (MK-02b)", 157.5, 163.5, 88.0, (0.0, -10.0)),
    ("flange spigot", 163.5, 166.5, 88.0, (0.0, -10.0)),
    ("beam tube", 166.5, 285.1, 88.0, (0.0, -10.0)),
    ("lens collar spigot and floor ring", 285.1, 294.1, 80.0, (0.0, -10.0)),
]
OPENINGS_CAD = [
    ("cover-slide holder, under the slide", 125.5, 130.0, 92.0, (0.0, -3.0)),
    ("cover-slide holder, over the slide", 131.0, 142.1 + LID_UP, 92.0, (0.0, -3.0)),
    ("inner clamp ring", 142.1 + LID_UP, 148.1 + LID_UP, 90.0, (0.0, -6.5)),
    ("door bore", 148.1 + LID_UP, 150.0 + LID_UP, 94.0, (0.0, -6.5)),
    ("window ring ledge", 150.0 + LID_UP, 152.0 + LID_UP, 90.0, (0.0, -6.5)),
    ("window clear aperture", 152.0 + LID_UP, 157.0 + LID_UP, 90.0, (0.0, -6.5)),
    ("window flange (MK-02b)", 157.5 + LID_UP, 163.5 + LID_UP, 88.0, (0.0, -10.0)),
    ("flange spigot", 163.5 + LID_UP, 166.5 + LID_UP, 88.0, (0.0, -10.0)),
    ("beam tube", 166.5 + LID_UP, 285.1, 88.0, (0.0, -10.0)),
    ("lens collar spigot and floor ring", 285.1, 294.1, 80.0, (0.0, -10.0)),
]
# the CAD's own table (cad/out/checks.md, FT-1 rows): holder top and clamp ring 157.8, door bore 163.8, ledge 167.7,
# window's upper face 172.7, flange 173.2 and 179.2, tube's lower spigot 182.2
assert [round(o[1], 1) for o in OPENINGS_CAD[2:9]] == [157.8, 163.8, 165.7, 167.7, 173.2, 179.2, 182.2]
STACKS = {"the optics note's stack (window 152.0-157.0)": (OPENINGS, 152.0),
          "the CAD's stack (window 167.7-172.7)": (OPENINGS_CAD, 152.0 + LID_UP)}
BARS = [(-7.5, "bar 1"), (8.5, "bar 2"), (24.5, "bar 3")]        # center y; each 104 x 13 mm


def blank_points(n=41):
    pts, names = [], []
    for cy, name in BARS:
        xs = np.linspace(-52, 52, 4 * n)
        ys = np.linspace(cy - 6.5, cy + 6.5, n)
        X, Y = np.meshgrid(xs, ys)
        pts.append(np.c_[X.ravel(), Y.ravel()])
        names += [name] * X.size
    return np.vstack(pts), np.array(names)


def clip(points, kx, ky, P=255.0, openings=None):
    """Largest clipped fraction at each opening over the points (straight-edge estimate on a Gaussian beam)."""
    rows = []
    field = points - AXIS
    for name, z0, z1, D, c in (OPENINGS if openings is None else openings):
        worst = np.zeros(len(points))
        for z in (z0, z1):
            w = W_IN * z / F
            x = AXIS[0] + field[:, 0] * (1 - kx * z / F)
            y = AXIS[1] + field[:, 1] * (1 - ky * z / F)
            edge = D / 2 - np.hypot(x - c[0], y - c[1])               # beam center to the edge, + inside
            worst = np.maximum(worst, 0.5 * erfc(math.sqrt(2) * edge / w))
        i = int(np.argmax(worst))
        rows.append(dict(opening=name, worst_fraction=float(worst[i]), worst_W=float(P * worst[i]),
                         at_xy=[float(points[i, 0]), float(points[i, 1])],
                         share_of_blank_area_over_0p1pct=float(np.mean(worst > 1e-3)),
                         share_over_1pct=float(np.mean(worst > 1e-2))))
    return rows


def glass(t):
    return t * (1 - 1 / N_FS)


def ghosts(win_lo=152.0):
    """Paraxial focus height of each face's reflection. Without glass the focus would sit glass(6) above the plane."""
    z0 = glass(6.0)                                 # focus height with no glass, mm above the powder plane
    out = {}
    # window win_lo to win_lo + 5 (152.0-157.0 in the optics note), slide 130.0-131.0
    win_hi = win_lo + 5.0
    out["window, upper face"] = win_hi + (win_hi - z0)
    out["window, lower face"] = win_lo + (win_lo - (z0 - glass(5.0))) + glass(5.0)
    out["slide, upper face"] = 131.0 + (131.0 - (z0 - glass(5.0))) + glass(5.0)
    out["slide, lower face"] = 130.0 + (130.0 - 0.0) + glass(1.0) + glass(5.0)
    return out


def main():
    res = {}
    print("1. k from the data sheet (two thin groups; d1, d2 = where the groups sit inside the first and last surfaces)")
    rows = []
    for d1, d2 in ((2, 4), (4, 10), (6, 20), (3, 15), (8, 12), (5, 28)):
        f1, f2, e, ffl, ky, kx = two_group(d1, d2)
        rows.append(dict(d1=d1, d2=d2, f1=f1, f2=f2, separation=e, front_focal_distance=ffl, k_y_mirror=ky, k_x_mirror=kx))
        print(f"   d1 {d1:2d} d2 {d2:2d}: f1 {f1:7.1f} f2 {f2:6.1f} sep {e:5.1f} FFL {ffl:6.1f} -> k(Y mirror) {ky:.3f}, "
              f"k(X mirror) {kx:.3f}")
    res["k_model"] = rows
    kys = [r["k_y_mirror"] for r in rows]
    kxs = [r["k_x_mirror"] for r in rows]
    print(f"   range: k_y {min(kys):.3f}-{max(kys):.3f}, k_x {min(kxs):.3f}-{max(kxs):.3f}")

    pts, names = blank_points()
    res["clip"] = {}
    print("\n2. worst clipped power over the three blanks at 255 W (and share of blank area over 0.1 %)")
    for label, kx, ky in (("design, one k 0.58", 0.58, 0.58), ("model high, 0.60 / 0.48", 0.48, 0.60),
                          ("per galvo, k_y 0.58 / k_x 0.463", 0.463, 0.58),
                          ("model low, 0.575 / 0.457", 0.457, 0.575), ("lower, 0.55 / 0.43", 0.43, 0.55),
                          ("much lower, 0.50 / 0.38", 0.38, 0.50), ("CAD pivot, 0.645 / 0.528", 0.528, 0.645)):
        rows = clip(pts, kx, ky)
        res["clip"][label] = rows
        worst = max(rows, key=lambda r: r["worst_fraction"])
        tot_area = max(r["share_of_blank_area_over_0p1pct"] for r in rows)
        print(f"   {label:34s}: worst {worst['worst_W']:8.3f} W ({100 * worst['worst_fraction']:.3f} %) at "
              f"{worst['opening']} for the point {worst['at_xy']}; {100 * tot_area:.1f} % of the blank area over 0.1 %")
    # the same per bar for the per-galvo case
    for cy, name in BARS:
        m = names == name
        rows = clip(pts[m], 0.463, 0.58)
        worst = max(rows, key=lambda r: r["worst_fraction"])
        print(f"      {name}, per galvo 0.58 / 0.463: worst {worst['worst_W']:.3f} W at {worst['opening']}")

    g = ghosts()
    w0 = M2 * LAM * F / (math.pi * W_IN)
    zr = math.pi * w0 ** 2 / (M2 * LAM)
    last_surface = BFL + glass(6.0)                 # above the powder plane, with the head set for 6 mm of glass
    rim = WD + glass(6.0)
    res["ghost_focus_z"] = g
    res["lens_last_surface_z"] = last_surface
    res["lens_rim_z"] = rim
    print(f"\n3. ghost foci (paraxial), mm above the powder plane; lens rim {rim:.1f}, last optical surface {last_surface:.1f}; "
          f"spot {2e3 * w0:.0f} um, z_R {zr:.2f} mm")
    for k, z in g.items():
        print(f"   {k:20s}: {z:6.1f}  ({z - last_surface:+.1f} mm from the last surface, {z - rim:+.1f} from the rim)")
    per_watt = 2 / (math.pi * (w0 / 10) ** 2) / 1e3
    print(f"   at such a focus: {per_watt:.0f} kW/cm2 and {1 / (2 * w0 / 10):.0f} W/cm per watt of ghost")
    res["ghost_focus_kW_cm2_per_W"] = per_watt
    # the ghost focus lies almost straight above the target (x_g = X (1 + k (z_g - 2 z_r) / f), z_g ~ 2 z_r): the share
    # of the blanks within the lens's exit aperture
    r = np.hypot(*(pts - AXIS).T)
    for R in (35.0, 45.0):
        sh = {name: float(np.mean(r[names == name] < R)) for _, name in BARS}
        print(f"   share of each blank whose window ghost focuses inside a Ø{2 * R:.0f} exit aperture: "
              + ", ".join(f"{k} {100 * v:.0f} %" for k, v in sh.items()))
        res[f"share_inside_exit_aperture_R{R:.0f}"] = sh
    for label, R_face, P in (("NIR II at its 1 % limit, 255 W", 0.01, 255.0), ("NIR II typical 0.28 % (Edmund's file), 255 W", 0.0028, 255.0),
                             ("uncoated window, 255 W", 0.034, 255.0), ("uncoated window, 400 W", 0.034, 400.0),
                             ("NIR II 1 %, 300 W, beam held still (no procedure does this)", 0.01, 300.0)):
        Pg = R_face * P
        print(f"   {label:52s}: {Pg:5.2f} W a face -> {Pg * per_watt:6.0f} kW/cm2, {Pg / (2 * w0 / 10):5.0f} W/cm at focus")
    # the same two checks with the stack at the CAD's height. A ghost that would focus above the lens's lower group
    # passes through that group first; in the two-group model it then focuses s f2 / (s + f2) above the group
    res["by_stack"] = {}
    for label, (openings, win_lo) in STACKS.items():
        entry = {"clip_worst_W_at_255W": {}, "ghost_focus_z": ghosts(win_lo)}
        for klabel, kx, ky in (("design, one k 0.58", 0.58, 0.58), ("model high, 0.60 / 0.48", 0.48, 0.60),
                               ("per galvo, k_y 0.58 / k_x 0.463", 0.463, 0.58),
                               ("model low, 0.575 / 0.457", 0.457, 0.575), ("lower, 0.55 / 0.43", 0.43, 0.55),
                               ("much lower, 0.50 / 0.38", 0.38, 0.50)):
            worst = max(clip(pts, kx, ky, openings=openings), key=lambda r: r["worst_fraction"])
            entry["clip_worst_W_at_255W"][klabel] = {"W": worst["worst_W"], "opening": worst["opening"], "at_xy": worst["at_xy"]}
        # the tightest opening's edge distance for bar 3's far corner, in beam radii, per galvo k
        tight = []
        for name, z0_, z1_, D, c in openings:
            for z in (z0_, z1_):
                fld = np.array([-52.0, 31.0]) - AXIS
                xy = AXIS + fld * np.array([1 - 0.463 * z / F, 1 - 0.58 * z / F])
                tight.append(((D / 2 - math.hypot(xy[0] - c[0], xy[1] - c[1])) / (W_IN * z / F), name, z))
        e, name, z = min(tight)
        entry["tightest_opening_for_bar3_corner"] = {"opening": name, "z": z, "edge_in_beam_radii": e}
        through = {}
        for face in ("window, lower face", "window, upper face"):
            zg = entry["ghost_focus_z"][face]
            zs = []
            for d1, d2 in ((2, 4), (4, 10), (6, 20), (3, 15), (8, 12), (5, 28)):
                _, f2, sep, *_ = two_group(d1, d2)
                z2 = last_surface + d2
                if zg <= z2:
                    zs.append(zg)                                   # focuses before it reaches the lower group
                else:
                    sp = (zg - z2) * f2 / (zg - z2 + f2)
                    assert sp < sep                                 # and before the upper group
                    zs.append(z2 + sp)
            through[face] = {"above_last_surface_mm": [min(zs) - last_surface, max(zs) - last_surface]}
        entry["ghost_focus_through_the_lower_group"] = through
        res["by_stack"][label] = entry
        print(f"   {label}:")
        print("     worst clip at 255 W: " + "; ".join(f"{k_}: {v['W']:.3f} W" for k_, v in entry["clip_worst_W_at_255W"].items()))
        print(f"     tightest opening for bar 3's far corner (per galvo k): {name} at z {z:.1f}, edge at {e:.2f} beam radii")
        print("     window ghost foci above the lens's last surface: " + "; ".join(
            f"{k_}: paraxial {entry['ghost_focus_z'][k_] - last_surface:+.1f} mm, through the lower group "
            f"{v['above_last_surface_mm'][0]:+.1f} to {v['above_last_surface_mm'][1]:+.1f} mm" for k_, v in through.items()))
    # how much the lid's height matters: everything on the lid moved by d from the optics note's stack (the slide and
    # the holder's lip stay); worst clip over the three blanks at 255 W
    res["clip_by_lid_height"] = {}
    print("   worst clip at 255 W by the lid's height, relative to the optics note's stack (the CAD's is +15.7 mm):")
    for d in (-15.0, -10.0, -5.0, 0.0, 5.0, 10.0, LID_UP):
        ops = []
        for name, z0_, z1_, D, c in OPENINGS:
            if name == "cover-slide holder, under the slide" or name.startswith("lens collar"):
                ops.append((name, z0_, z1_, D, c))
            elif name == "cover-slide holder, over the slide":
                ops.append((name, z0_, z1_ + d, D, c))
            elif name == "beam tube":
                ops.append((name, z0_ + d, z1_, D, c))
            else:
                ops.append((name, z0_ + d, z1_ + d, D, c))
        row = {}
        for klabel, kx, ky in (("model high, 0.60 / 0.48", 0.48, 0.60), ("per galvo, k_y 0.58 / k_x 0.463", 0.463, 0.58),
                               ("model low, 0.575 / 0.457", 0.457, 0.575)):
            worst = max(clip(pts, kx, ky, openings=ops), key=lambda r: r["worst_fraction"])
            row[klabel] = {"W": worst["worst_W"], "opening": worst["opening"]}
        res["clip_by_lid_height"][f"{d:+.1f} mm"] = row
        print(f"     {d:+5.1f} mm: " + "; ".join(f"{k_}: {v['W']:.2f} W at the {v['opening']}" for k_, v in row.items()))
    assert abs(res["clip_by_lid_height"]["+15.7 mm"]["model low, 0.575 / 0.457"]["W"]
               - res["by_stack"]["the CAD's stack (window 167.7-172.7)"]["clip_worst_W_at_255W"]["model low, 0.575 / 0.457"]["W"]) < 1e-9
    # the stack as it is drawn and partly ordered for the CAD's lid (the slide holder's cover MK-02e is "26.6 tall"),
    # on a lid that is lower by d: everything that hangs from the lid comes down with it, the slide and the holder's
    # lip included; the beam tube's lower end follows
    res["clip_as_ordered_on_a_lower_lid"] = {}
    print("   the stack as ordered for the CAD's lid, on a lid lower by d: worst clip at 255 W")
    for d in (0.0, 5.0, 10.0, 15.0, 20.0, 25.0):
        ops = [(name, z0_, z1_, D, c) if name.startswith("lens collar") else
               ((name, z0_ - d, z1_, D, c) if name == "beam tube" else (name, z0_ - d, z1_ - d, D, c))
               for name, z0_, z1_, D, c in OPENINGS_CAD]
        row = {}
        for klabel, kx, ky in (("model high, 0.60 / 0.48", 0.48, 0.60), ("per galvo, k_y 0.58 / k_x 0.463", 0.463, 0.58),
                               ("model low, 0.575 / 0.457", 0.457, 0.575)):
            worst = max(clip(pts, kx, ky, openings=ops), key=lambda r: r["worst_fraction"])
            row[klabel] = {"W": worst["worst_W"], "opening": worst["opening"]}
        res["clip_as_ordered_on_a_lower_lid"][f"{d:.0f} mm lower"] = row
        print(f"     {d:4.0f} mm lower: " + "; ".join(f"{k_}: {v['W']:.2f} W at the {v['opening']}" for k_, v in row.items()))
    # the same lid sweep with the slide holder's cover as its programs still are (10.9 mm; fab/README.md at 499a3a4
    # calls the 26.6 mm cover "not resolved": it is more than its 1/2 in. plate). The holder is then 15.7 mm shorter,
    # so on the CAD's lid its lip and the slide sit 15.7 mm higher, and the whole stack is the optics note's moved
    # rigidly by 15.7 - d
    res["clip_with_the_short_cover_on_a_lower_lid"] = {}
    print("   the stack with the 10.9 mm cover, on a lid lower than the CAD's by d: worst clip at 255 W")
    for d in (0.0, 5.0, 10.0, LID_UP, 20.0, 25.0):
        up = LID_UP - d
        ops = [(name, z0_, z1_, D, c) if name.startswith("lens collar") else
               ((name, z0_ + up, z1_, D, c) if name == "beam tube" else (name, z0_ + up, z1_ + up, D, c))
               for name, z0_, z1_, D, c in OPENINGS]
        row = {}
        for klabel, kx, ky in (("model high, 0.60 / 0.48", 0.48, 0.60), ("per galvo, k_y 0.58 / k_x 0.463", 0.463, 0.58),
                               ("model low, 0.575 / 0.457", 0.457, 0.575)):
            worst = max(clip(pts, kx, ky, openings=ops), key=lambda r: r["worst_fraction"])
            row[klabel] = {"W": worst["worst_W"], "opening": worst["opening"]}
        res["clip_with_the_short_cover_on_a_lower_lid"][f"{d:.1f} mm lower"] = row
        print(f"     {d:4.1f} mm lower (lip at z {125.5 + up:.1f}): "
              + "; ".join(f"{k_}: {v['W']:.2f} W at the {v['opening']}" for k_, v in row.items()))
    assert abs(res["clip_with_the_short_cover_on_a_lower_lid"]["15.7 mm lower"]["model low, 0.575 / 0.457"]["W"]
               - res["by_stack"]["the optics note's stack (window 152.0-157.0)"]["clip_worst_W_at_255W"]["model low, 0.575 / 0.457"]["W"]) < 1e-9
    # where the uncoated slide's own ghosts focus, by the slide's height: as drawn (z 130.0 to 131.0), and 15.7 mm
    # higher (the 10.9 mm cover on the CAD's lid). Each face reflects 3.4 %; the beam's radius at the lens's last
    # surface is the Gaussian's at that distance from the ghost's focus
    res["slide_ghost_by_slide_height"] = {}
    print("   the uncoated slide's ghosts by the slide's height (3.4 % a face, at 255 W):")
    base = ghosts()
    for label, up in (("slide as drawn, z 130.0 to 131.0", 0.0), ("slide 15.7 mm higher (the 10.9 mm cover on the CAD's lid)", LID_UP),
                      ("slide 19.0 mm higher", 19.0)):
        row = {}
        for face in ("slide, lower face", "slide, upper face"):
            zf = base[face] + 2 * up
            gap = last_surface - zf                 # focus below the last surface when positive
            w_at = w0 * math.sqrt(1 + (gap / zr) ** 2)
            row[face] = {"focus_z": zf, "below_last_surface_mm": gap, "beam_radius_at_last_surface_um": w_at * 1e3,
                         "kW_cm2_on_last_surface_at_255W": 0.034 * 255.0 * 2 / (math.pi * (w_at / 10) ** 2) / 1e3}
        res["slide_ghost_by_slide_height"][label] = row
        print(f"     {label}: " + "; ".join(
            f"{f_.split(', ')[1]} focus at z {v['focus_z']:.1f} ({v['below_last_surface_mm']:+.1f} mm under the last surface), "
            f"{v['kW_cm2_on_last_surface_at_255W']:.0f} kW/cm2 there" for f_, v in row.items()))
    # the ghost under a small circle (F5's dump exposure): it traces the same circle as the spot on the bed, so its
    # time average on the track's center line is P sqrt(2/pi) / (w0 x circumference), against 2 P / (pi w0^2) parked
    circle_d = 0.5
    ring_per_watt = math.sqrt(2 / math.pi) / ((w0 / 10) * (math.pi * circle_d / 10)) / 1e3
    res["ghost_under_0p5mm_circle"] = {"kW_cm2_per_W_time_average": ring_per_watt, "times_less_than_parked": per_watt / ring_per_watt,
                                       "at_400W_kW_cm2": {}}
    print(f"   under a Ø{circle_d} mm circle the ghost's time average is {ring_per_watt:.2f} kW/cm2 per watt, "
          f"{per_watt / ring_per_watt:.0f} times less than parked; at 400 W:")
    for label, R_face in (("NIR II typical 0.28 %", 0.0028), ("NIR II at its 1 % limit", 0.01), ("uncoated window", 0.034)):
        ring, still = R_face * 400.0 * ring_per_watt, R_face * 400.0 * per_watt
        res["ghost_under_0p5mm_circle"]["at_400W_kW_cm2"][label] = {"circle": ring, "parked": still}
        print(f"     {label:24s}: {ring:5.1f} kW/cm2 on the circle, {still:5.0f} parked")
    # how long a spot that small takes to settle (w0^2 / 4 alpha), against the beam's dwell on it (2 w0 / v)
    settle = {name: (w0 * 1e-3) ** 2 / (4 * k_ / (rho * cp)) * 1e3 for name, k_, rho, cp in
              (("N-BK7", 1.11, 2510.0, 858.0), ("fused silica", 1.38, 2200.0, 740.0))}
    dwell = {f"{v} mm/s": 2 * w0 / v * 1e3 for v in (100, 300, 1000)}
    # a first-order lag of 0.5 ms (SCANLAB's tracking error) shrinks the commanded circle: amplitude 1/sqrt(1+(w tau)^2)
    traced = {}
    for v in (100, 300, 1000):
        shrink = 1 / math.sqrt(1 + (2 * v / circle_d * 0.5e-3) ** 2)
        traced[f"{v} mm/s"] = {"traced_diameter_mm": circle_d * shrink, "times_less_than_parked": per_watt / ring_per_watt * shrink}
    res["ghost_under_0p5mm_circle"]["with_0p5ms_lag"] = traced
    res["main_beam_on_the_lens_kW_cm2_at_400W"] = 2 * 400.0 / (math.pi * (W_IN / 10) ** 2) / 1e3
    print("     with a 0.5 ms lag the circle is traced at " + ", ".join(
        f"Ø{t['traced_diameter_mm']:.2f} mm at {k_} ({t['times_less_than_parked']:.0f} times less than parked)" for k_, t in traced.items())
        + f"; the main beam itself is {res['main_beam_on_the_lens_kW_cm2_at_400W']:.1f} kW/cm2 on the lens at 400 W")
    res["ghost_under_0p5mm_circle"]["settling_time_ms"] = settle
    res["ghost_under_0p5mm_circle"]["dwell_ms"] = dwell
    print("     a spot that size settles in " + ", ".join(f"{v:.2f} ms ({k_})" for k_, v in settle.items())
          + "; the beam dwells " + ", ".join(f"{v:.2f} ms at {k_}" for k_, v in dwell.items()))
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "field_ghosts.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
