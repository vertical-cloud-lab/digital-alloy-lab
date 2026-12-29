"""CadQuery model of the twist-collar cup (README.md, concept 2), mated to the measured cone, with its checks.

Not the current plan (PR 647, 2026-12-28): the all-catalog cup in catalog/ replaced the twist collar. Its machine() (the cone, couplings, rails, cabinet,
chamber and floor) is still the machine the catalog cup is checked against.

    python robot/cad_r.py            # STEP + STL, masses, static and path interference checks (a few minutes)

Frame and sizes: robot/params_r.py (z = 0 at the cone's KF joint, x to the operator's right, y away from the
operator). The cone, its KF flange and side port, the centering ring, O-ring, over-pressure ring and KF clamp are
../cad/parts.py's (as measured on 2026-12-04). Writes robot/out/:
- twist_collar_cup.step (the cup on the cone, seated and locked), and a STEP and STL per part in robot/out/cad/;
- checks.json / checks.md: masses, overlaps when seated, and the remove-and-refit sweeps of the fixed cell (CB 154):
  at the cone (tool approach, unlock, drop, slide out; refit is the same states backwards) with the raised lid station
  in front of it; the transfer from the cone up to the lid; the same states at the lid; the lidded pot leaving the
  station; the 160 mm variant (slide 125 mm, rise, go forward) over a 90 mm obstacle; and the pot stand's nest.
"""

import json
import math
import sys
import time
from pathlib import Path

import cadquery as cq
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "cad"))
sys.path.insert(0, str(HERE))
import params as P  # noqa: E402
import params_r as R  # noqa: E402
import parts as PT  # noqa: E402

OUT = HERE / "out"
(OUT / "cad").mkdir(parents=True, exist_ok=True)

STEEL, STEEL_DK, FKM, HOT = PT.STEEL, PT.STEEL_DK, PT.FKM, PT.STEEL_HOT
BRONZE = (0.80, 0.58, 0.30)
ALU = (0.72, 0.75, 0.80)
BLUE = (0.20, 0.38, 0.70)
DARK = (0.25, 0.25, 0.27)
DENS = {"316L": 8000, "304": 8000, "302": 7900, "FKM": 1850, "6061": 2700, "C95400": 7450, "416": 7700,
        "plastic": 1200, "concrete": 2300, "steel": 7850}
TOOL_PREFIX = ("fingertip", "2F-85", "tool", "UR")


def rot_z(shape, deg):
    return shape.rotate((0, 0, 0), (0, 0, 1), deg) if deg else shape


def radial_cyl(d, r0, r1, z, ang_deg):
    """A cylinder of diameter d along the radius from r0 to r1, at height z and angle ang (deg from +x)."""
    c = cq.Workplane("YZ").circle(d / 2).extrude(r1 - r0).val().translate((r0, 0, z))
    return rot_z(c, ang_deg)


def box_at(dx, dy, dz, x, y, z):
    return cq.Workplane("XY").box(dx, dy, dz).val().translate((x, y, z))


def box_span(x0, x1, y0, y1, z0, z1):
    return box_at(x1 - x0, y1 - y0, z1 - z0, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)


def cyl_y(r, y0, y1, x=0.0, z=0.0):
    """A cylinder along +y from y0 to y1."""
    return cq.Workplane("XZ").circle(r).extrude(-(y1 - y0)).val().translate((x, y0, z))


# ------------------------------------------------------------------------------------------ the adapter
def socket_profile(z_top_outer):
    """The part of the adapter's (and the lid's) outline that the pot meets, from the pin band's top down: the
    band, its chamfer, the bottom face, the socket's lead-in and bore, up to the socket floor. (r, z) points."""
    a = R.AD
    rb, ch = a["pin_band_od"] / 2, a["band_chamfer"]
    rs, zf, zm, zme = a["sock_d"] / 2, a["z_floor"], a["z_mouth"], a["z_mouth_end"]
    return [(rb, z_top_outer), (rb, zme + ch), (rb - ch, zme), (rs + a["mouth_chamfer"], zme), (rs, zm), (rs, zf)]


def adapter_profile():
    """(r, z) outline of the adapter: B''s KF-50 flange, bore and neck, then a 45 deg shoulder out to the pin band,
    the band down to the bottom face, the socket (lead-in, bore, floor; the O-ring gland is cut separately), and
    inside a 45 deg cone from the 50.0 bore out to 71.9 above the socket floor."""
    kf, a = P.JOINT, R.AD
    top = R.Z_KF_FACE
    rf, rh, rb = kf.flange_od / 2, kf.hub_od / 2, a["bore"] / 2
    t_edge = kf.lip - (rf - rh) * math.tan(math.radians(kf.taper_deg))
    rband = a["pin_band_od"] / 2
    z_n = a["z_neck"]
    z_sh = z_n - (rband - rh)                     # 45 deg out to the band
    z_c0 = z_n - 2.0                              # inside: the 50.0 bore runs 2 mm under the neck (as B')
    r_i = a["inner_d"] / 2
    z_c1 = z_c0 - (r_i - rb)                      # 45 deg inside, 50.0 -> 71.9
    rr, rd = kf.recess_d / 2, kf.recess_depth
    fr = 2.0                                      # R2 where the neck meets the shoulder (B')
    cx, cz = rh + fr, z_n + fr * math.tan(math.radians(22.5))
    fil = [(cx + fr * math.cos(math.radians(t)), cz + fr * math.sin(math.radians(t))) for t in np.linspace(180, 225, 7)]
    pts = ([(rf, top), (rf, top - t_edge), (rh, top - kf.lip)] + fil + socket_profile(z_sh) +
           [(r_i, a["z_floor"]), (r_i, z_c1), (rb, z_c0), (rb, top - rd), (rr, top - rd), (rr, top)])
    return pts, dict(z_sh=z_sh, z_c0=z_c0, z_c1=z_c1)


def gland_cutter():
    a = R.AD
    return PT.tube(a["groove_root_d"] / 2, a["sock_d"] / 2 - 0.01, a["z_groove_top"] - a["groove_w"], a["z_groove_top"])


def pin_holes():
    a = R.AD
    return [radial_cyl(a["pin_d"], a["pin_r_tip"] - 2 * a["pin_depth"] - 0.01, a["pin_band_od"] / 2 + 0.5, a["z_pin"], t)
            for t in R.PIN_ANGLES]


def pins():
    """Three hardened Ø6 dowels (416 or 17-4PH), pressed 5 mm into the band, standing 5 mm proud."""
    a = R.AD
    ps = [radial_cyl(a["pin_d"], a["pin_r_tip"] - 2 * a["pin_depth"], a["pin_r_tip"], a["z_pin"], t)
          for t in R.PIN_ANGLES]
    return ps[0].fuse(*ps[1:])


def adapter():
    s = PT.revolve(adapter_profile()[0]).cut(gland_cutter())
    for h in pin_holes():
        s = s.cut(h)
    return s


def oring_r():
    """The AS568-235 FKM O-ring as fitted: in its groove, squeezed against the spigot (ID 80.0)."""
    a = R.AD
    r_in, r_out = a["sock_d"] / 2, a["groove_root_d"] / 2
    zc = a["z_groove_top"] - a["groove_w"] / 2
    a_r, a_z = (r_out - r_in) / 2 - 0.01, a["oring_cs"] / 2 * 1.16
    rc = (r_in + r_out) / 2
    return cq.Workplane("XZ").center(rc, zc).ellipse(a_r, a_z).revolve(360, (-rc, 0, 0), (-rc, 1, 0)).val()


# ----------------------------------------------------------------------------------------- the slot path
R_SLOT = (R.COL["wall_id"] + R.COL["wall_od"]) / 4      # 53.0: the slot's mean radius


def slot_angles():
    """Angles along a slot (deg from its mouth, in the collar's frame): helix end, dwell end, pocket."""
    c = R.COL
    d_notch = math.degrees((c["dip"] / math.tan(math.radians(c["notch_wall_deg"]))) / R_SLOT)
    a_pocket = c["twist_deg"]
    a_dwell_end = a_pocket - d_notch
    a_helix_end = a_dwell_end - c["dwell_deg"]
    return a_helix_end, a_dwell_end, a_pocket


def depths():
    """Pin-center depths below the collar's top edge: helix start, helix end, seated in the pocket."""
    c, a = R.COL, R.AD
    d0 = a["pin_d"] / 2 + c["entry"]
    d1 = d0 + c["lift"]
    return d0, d1, d1 - c["dip"]


def slot_path(n_helix=56):
    """The slot's centerline as (psi, d): psi = deg turned from the mouth (the slot runs toward -theta in the
    collar's frame), d = depth below the collar's top edge. Entry straight down, helix, dwell, the 45 deg notch
    wall, and the pocket (taller than the pin's travel, so it sits free under pressure or vacuum)."""
    c = R.COL
    a_h, a_d, a_p = slot_angles()
    d0, d1, ds = depths()
    pts = [(0.0, float(z)) for z in np.arange(-4.0, d0 + 1e-9, 1.0)]
    pts += [(a_h * t, d0 + (d1 - d0) * t) for t in np.linspace(0, 1, n_helix)[1:]]
    pts += [(a_h + (a_d - a_h) * t, d1) for t in np.linspace(0, 1, 4)[1:]]
    pts += [(a_d + (a_p - a_d) * t, d1 - (d1 - ds) * t) for t in np.linspace(0, 1, 5)[1:]]
    pts += [(a_p, ds + z) for z in np.linspace(0, c["pocket_extra"], 4)[1:]]
    return pts


def pot_dz(phi):
    """The pot's height above seated (mm) when the collar has turned phi deg from home with the pins in the slots
    (the pot hanging on the pins, except where the robot holds it up on the dwell)."""
    a_h, a_d, a_p = slot_angles()
    d0, d1, ds = depths()
    if phi <= a_h:
        d = d0 + (d1 - d0) * phi / a_h
    elif phi <= a_d:
        d = d1
    else:
        d = d1 - (d1 - ds) * (phi - a_d) / (a_p - a_d)
    return d - ds


# -------------------------------------------------------------------------------------------- the collar
def collar_profile():
    c = R.COL
    ri, ro, wi, ch = c["lip_id"] / 2, c["wall_od"] / 2, c["wall_id"] / 2, c["top_chamfer"]
    return [(ri, c["z_bot"]), (ro, c["z_bot"]), (ro, c["z_top"]), (wi + ch, c["z_top"]), (wi, c["z_top"] - ch),
            (wi, c["z_lip_top"]), (ri, c["z_lip_top"])]


def collar_home():
    """The twist collar at home (0 deg: each slot's mouth over its pin), in the seated frame."""
    c = R.COL
    s = PT.revolve(collar_profile())
    wi, ro, w = c["wall_id"] / 2, c["wall_od"] / 2, c["slot_w"]
    cutters = []
    for t0 in R.PIN_ANGLES:
        for (psi, d) in slot_path():
            cutters.append(radial_cyl(w, wi - 1.0, ro + 1.0, c["z_top"] - d, t0 - psi))
        fl = c["mouth_flare"]           # the mouth flares +/- 2 mm over its top 4 mm
        wedge = (cq.Workplane("YZ").polyline([(-w / 2 - fl, c["z_top"] + 0.1), (w / 2 + fl, c["z_top"] + 0.1),
                                               (w / 2, c["z_top"] - 4.0), (-w / 2, c["z_top"] - 4.0)]).close()
                 .extrude(ro - wi + 4.0).val().translate((wi - 2.0, 0, 0)))
        cutters.append(rot_z(wedge, t0))
    for k in range(c["n_notches"]):     # the fingertips' ribs drop into these
        nb = box_at(ro - c["lip_id"] / 2 + 4.0, c["notch_w"], 2 * c["notch_h"], (ro + c["lip_id"] / 2) / 2, 0, c["z_bot"])
        cutters.append(rot_z(nb, -22.5 + 45.0 * k))
    return s.cut(cutters[0].fuse(*cutters[1:]))


# --------------------------------------------------------------------------------------------- the pot
def pot_profile():
    p = R.POT
    ri, rs = p["bore"] / 2, p["spig_d"] / 2
    rn = rs - p["nose_dr"]
    zn = p["z_top"] - p["nose_dr"] / math.tan(math.radians(p["nose_deg"]))
    rsh, rbd, rt = p["shoulder_od"] / 2, p["band_d"] / 2, p["tube_od"] / 2
    zb, flr, fr = p["z_bot"], p["z_inner_floor"], p["cap_fillet"]
    arc = [(ri - fr + fr * math.sin(math.radians(t)), flr + fr - fr * math.cos(math.radians(t)))
           for t in np.linspace(0, 90, 10)]
    return [(ri, p["z_top"]), (rn, p["z_top"]), (rs, zn), (rs, p["z_shoulder_top"]), (rsh, p["z_shoulder_top"]),
            (rsh, p["z_shoulder_bot"]), (rbd, p["z_shoulder_bot"]), (rbd, p["z_band_bot"]),
            (rt, p["z_band_bot"] - (rbd - rt)), (rt, zb), (0, zb), (0, flr)] + arc


def ring_z():
    """The retaining ring's groove (top, bottom) in the pot's band, just under the collar's lip."""
    cl = R.POT["circlip"]
    top = R.COL["z_bot"] - cl["play"]
    return top, top - cl["groove_w"]


def pot_body():
    """Spigot ring + 3 in tube + end cap, welded (W2b at the ring's foot, W3 at the cap), with the retaining
    ring's groove. Axisymmetric: nothing on it needs to face a particular way."""
    cl = R.POT["circlip"]
    gt, gb = ring_z()
    return PT.revolve(pot_profile()).cut(PT.tube(R.POT["band_d"] / 2 + 0.01, cl["groove_d"] / 2, gb, gt))


def retaining_ring():
    cl = R.POT["circlip"]
    gt, _ = ring_z()
    return PT.tube(cl["od"] / 2, cl["groove_d"] / 2 + 0.02, gt - cl["s"], gt)


def weld_beads():
    p = R.POT
    out = []
    for zz in (p["z_ring_bot"], p["z_bot"] + p["cap_floor"] + p["cap_rim"]):   # W2b; W3 20 mm up the cap, as B''s
        rr = p["tube_od"] / 2
        out.append(cq.Workplane("XZ").center(rr + 0.2, zz).circle(1.5).revolve(360, (-(rr + 0.2), 0, 0),
                                                                                  (-(rr + 0.2), 1, 0)).val())
    return out


def puck_and_liner():
    b = P.B
    flr = R.POT["z_inner_floor"]
    puck = PT.revolve(PT.puck_profile_b(flr + 0.2))
    z0 = flr + 0.2 + b["puck_h"] + 0.2
    z1 = R.POT["z_top"] - b.get("liner_gap_top", 3.0)
    liner = PT.tube(b["liner_od"] / 2, b["liner_od"] / 2 - b["liner_wall"], z0, z1)
    return puck, liner


# ---------------------------------------------------------------------------------------------- the lid
def lid_body():
    """The carrying lid, in the adapter's frame (it meets the pot where the adapter does): the same socket, gland,
    pin band and pins, closed by a 14 mm top with a purge port, and a flange it hangs by in the lid station's fork."""
    a, lid = R.AD, R.LID
    zf = a["z_floor"]
    zt = zf + lid["top_t"]
    rfl = lid["flange_d"] / 2
    pts = [(0, zt), (rfl, zt), (rfl, zt - lid["flange_t"])] + socket_profile(zt - lid["flange_t"]) + [(0, zf)]
    s = PT.revolve(pts).cut(gland_cutter())
    for h in pin_holes():
        s = s.cut(h)
    # the key notch in the flange's back edge, over the 90 deg pin
    s = s.cut(box_span(-lid["key_w"] / 2, lid["key_w"] / 2, lid["key_y0"], rfl + 5, zt - lid["flange_t"] - 1, zt + 1))
    boss = cq.Workplane("XY").circle(lid["boss_d"] / 2).extrude(lid["boss_h"]).val().translate((0, 0, zt))
    port = cq.Workplane("XY").circle(4.4).extrude(lid["top_t"] + lid["boss_h"] + 2).val().translate((0, 0, zf - 1))
    return s.fuse(boss).cut(port)


def check_valve():
    """Envelope of check valve R11 threaded into the lid's port boss."""
    lid = R.LID
    zt = R.AD["z_floor"] + lid["top_t"]
    return cq.Workplane("XY").circle(lid["valve_d"] / 2).extrude(lid["valve_h"]).val().translate(
        (0, 0, zt + lid["boss_h"]))


def lid_fork():
    """The lid station's fork, in the lid's frame: a plate with a slot open toward the arm (-y) that the lid's flange
    rests on, with a dowel at the back that keys the flange's notch; and a top plate 1 mm over the lid, slotted for the
    port boss, that stops the lid riding up while the pot is pushed into its O-ring."""
    f, lid, a = R.FORK, R.LID, R.AD
    zt = a["z_floor"] + lid["top_t"]
    z_pl_top = zt - lid["flange_t"]
    z_top0, z_top1 = zt + f["top_gap"], zt + f["top_gap"] + f["plate_t"]
    low = box_span(-f["w"] / 2, f["w"] / 2, -f["depth"] / 2, f["depth"] / 2, z_pl_top - f["plate_t"], z_pl_top)
    low = low.cut(box_span(-f["slot_w"] / 2, f["slot_w"] / 2, -f["depth"], 0.0, z_pl_top - 20, z_pl_top + 1))
    low = low.cut(cq.Workplane("XY").circle(f["slot_w"] / 2).extrude(30).val().translate((0, 0, z_pl_top - 20)))
    dowel = cq.Workplane("XY").circle(f["dowel_d"] / 2).extrude(f["plate_t"] + f["dowel_h"]).val().translate(
        (0, f["dowel_y"], z_pl_top - f["plate_t"]))
    low = low.fuse(dowel)
    top = box_span(-f["w"] / 2, f["w"] / 2, -f["depth"] / 2, f["depth"] / 2, z_top0, z_top1)
    hw = f["top_slot_w"] / 2
    top = top.cut(box_span(-hw, hw, -f["depth"], 0.0, z_top0 - 1, z_top1 + 1))
    top = top.cut(cq.Workplane("XY").circle(hw).extrude(f["plate_t"] + 2).val().translate((0, 0, z_top0 - 1)))
    back = box_span(-f["w"] / 2, f["w"] / 2, f["depth"] / 2 - 10, f["depth"] / 2, z_pl_top - f["plate_t"], z_top1)
    return [low, top, back]


def lid_station():
    """The fixed lid station in front of the cone (replaces the cart's fork), in the lid's frame: the fork, an arm
    from its lower plate out to a post left of the lane, the post down to the floor, and its foot plate. The post
    stands at x = post_x, clear of the wrist as it turns the collar at the cone."""
    f, lid, a, ls = R.FORK, R.LID, R.AD, R.LID_STATION
    zt = a["z_floor"] + lid["top_t"]
    z_low = zt - lid["flange_t"] - f["plate_t"]
    z_floor = P.Z_FLOOR - ls["z"]
    px, (pw, pd) = ls["post_x"], ls["post"]
    fx, fy, ft = ls["foot"]
    arm = box_span(px - pw / 2, -f["w"] / 2 + 1.0, -40.0, 40.0, z_low, z_low + f["plate_t"])
    post = box_span(px - pw / 2, px + pw / 2, -pd / 2, pd / 2, z_floor + ft, z_low)
    gusset = box_span(px + pw / 2, px + pw / 2 + 60.0, -4.0, 4.0, z_low - 60.0, z_low)
    foot = box_span(px - fx / 2, px + fx / 2, -fy / 2, fy / 2, z_floor, z_floor + ft)
    return lid_fork() + [arm.fuse(gusset), post, foot]


# ------------------------------------------------------------------------------------ the robot's tooling
def fingertips(gap):
    """Two fingertips on a Robotiq 2F-85, in the tool's frame (closing along x, approaching along +y, the pot's
    axis at the origin, heights as the pot's when engaged)."""
    f, c = R.FINGERTIP, R.COL
    zl = c["z_bot"] - f["z_ledge_gap"]
    out = []
    for sx in (-1, 1):
        p = gap / 2
        xi, xo = p + f["ledge_dr"], p + f["arm_t"]
        up = box_span(xi, xo, f["y_back"], f["y_front"], f["z_pad_top"], zl)
        pad = box_span(p, xo, f["y_back"], f["y_front"], f["z_bot"], f["z_pad_top"])
        sh = p - f["closed_gap"] / 2
        rib = box_span(f["rib_r"][0] + sh, f["rib_r"][1] + sh, -f["rib_w"] / 2, f["rib_w"] / 2, zl - 0.01, zl + f["rib_h"])
        tip = up.fuse(pad).fuse(rib)
        if sx < 0:
            tip = tip.mirror("YZ")
        out.append(tip)
    return out


GRIP = dict(zc=(R.COL["z_bot"] + R.FINGERTIP["z_bot"]) / 2,    # the gripper's mid-plane
            y_finger=(-106.0, -40.0), y_body=(-191.0, -106.0), y_coupling=(-204.5, -191.0),
            y_changer=(-234.5, -204.5), y_flange=(-242.5, -234.5), y_wrist=(-302.5, -242.5))


def gripper_body(gap):
    """Envelope of the Robotiq 2F-85 (fingers, body, coupling), a mechanical tool changer and the UR10e's wrist 3,
    in the tool's frame."""
    g = GRIP
    zc = g["zc"]
    out = []
    for sx in (-1, 1):
        x0 = gap / 2 + 2.0
        fx = box_span(x0, x0 + 16.0, g["y_finger"][0], g["y_finger"][1], zc - 11, zc + 11)
        out.append(fx if sx > 0 else fx.mirror("YZ"))
    out.append(box_span(-75, 75, g["y_body"][0], g["y_body"][1], zc - 20, zc + 20))
    out.append(cyl_y(37.5, *g["y_coupling"], z=zc))
    out.append(cyl_y(35.0, *g["y_changer"], z=zc))
    out.append(cyl_y(31.5, *g["y_flange"], z=zc))
    out.append(cyl_y(45.0, *g["y_wrist"], z=zc))
    return out


def rest_stand():
    """One nest of the pot stand, in its own frame (the pot's bottom at z = 0): a ring that guides the tube."""
    p = R.POT
    rt = p["tube_od"] / 2
    nest = PT.tube(rt + 8.0, rt + 1.0, 0.0, 40.0)
    flare = PT.revolve([(rt + 1.0, 40.0), (rt + 8.0, 40.0), (rt + 8.0, 46.0), (rt + 6.0, 46.0)])
    return [nest, flare]


def pot_stand():
    """The pot stand by the pedestal (replaces the cart's rest stand), in its own frame (the nests' floors at z = 0,
    the nests at x = -/+ pitch/2): a plate with two nests, one for the full lidded pot, one for the clean pot, and a
    bonding lug. It stands on its own post (or a shelf off the pedestal) at bench height."""
    ps = R.POT_STAND
    w, d, t = ps["plate"]
    out = [box_span(-w / 2, w / 2, -d / 2, d / 2, -t, 0)]
    for sx in (-1, 1):
        for part in rest_stand():
            out.append(part.translate((sx * ps["pitch"] / 2, 0, 0)))
    out.append(box_span(w / 2, w / 2 + 20, -10, 10, -t, -t + 8))
    return out


# ---------------------------------------------------------------------------------------- the machine
def machine():
    """Static machine geometry near the cup: the cone, its KF hardware (clamp's wing nut turned to -x), the water
    couplings and their hoses (estimated envelope), the base rails, the blue cabinet, the chamber and the floor."""
    out = [(n, s, col, m) for n, s, col, m in PT.cone_section()]
    out += [(n, s, col, m) for n, s, col, m in PT.joint_hardware() if "clamp" not in n]
    out.append(("joint: KF clamp", PT.kf_clamp(P.JOINT, 0.0, hinge_angle=R.KF_CLAMP_WING_DEG - 180.0), STEEL, "304"))
    m = R.MACHINE
    cp = m["couplings"]
    cpl = box_span(cp["r_in"], cp["r_in"] + cp["x_extent"], -cp["y_half"], cp["y_half"], cp["z_bot"], cp["z_top"])
    out.append(("water couplings and hoses (estimated)", cpl, (0.15, 0.15, 0.15), "steel"))
    for x in m["rails_x"]:
        out.append((f"base rail x={x:.0f}", box_span(x - m["rail_w"] / 2, x + m["rail_w"] / 2, m["rails_y0"], 750.0,
                                                     *m["rails_z"]), BLUE, "steel"))
    out.append(("blue cabinet", box_span(-350, 350, m["cabinet_front_y"], 665.0, m["cabinet_bot_z"], 400.0), BLUE, "steel"))
    out.append(("chamber (estimated envelope)", box_span(-300, 300, m["chamber_front_y"], 400.0, m["chamber_bot_z"],
                                                         700.0), (0.6, 0.6, 0.62), "steel"))
    out.append(("concrete floor", box_span(-700, 700, -1100, 700, P.Z_FLOOR - 20, P.Z_FLOOR), (0.55, 0.55, 0.55),
                "concrete"))
    return out


# ---------------------------------------------------------------------------------------- assemblies
_CACHE = {}


def cached(key, fn):
    if key not in _CACHE:
        _CACHE[key] = fn()
    return _CACHE[key]


def pot_items():
    puck, liner = cached("pl", puck_and_liner)
    return ([("pot body (spigot ring + tube + end cap)", cached("pot", pot_body), STEEL, "316L"),
             ("retaining ring (carbon spring steel, R10)", cached("ring", retaining_ring), STEEL_DK, "steel"),
             ("catch puck", puck, HOT, "304"), ("liner", liner, (0.70, 0.72, 0.76), "304")] +
            [("weld bead", w, HOT, "316L") for w in cached("welds", weld_beads)])


def tool_items(gap):
    tips = cached(("tips", gap), lambda: fingertips(gap))
    body = cached(("body", gap), lambda: gripper_body(gap))
    names = ["2F-85 finger R", "2F-85 finger L", "2F-85 body", "2F-85 coupling", "tool changer", "UR flange",
             "UR wrist 3"]
    return ([(f"fingertip {'LR'[i]}", t, ALU, "6061") for i, t in enumerate(tips)] +
            [(names[i], b, DARK, "steel") for i, b in enumerate(body)])


def moving(state):
    """Moving parts for one state: the pot (and collar) at (twist, dz, dy); the tool at its own pose."""
    out = []
    for n, s, c, m in pot_items():
        out.append((n, s.translate((0, state["dy"], state["dz"])), c, m))
    col = rot_z(cached("collar", collar_home), state["twist"])
    out.append(("twist collar", col.translate((0, state["dy"], state["dz"])), BRONZE, "C95400"))
    t = state.get("tool")
    if t:
        for n, s, c, m in tool_items(t["gap"]):
            s2 = rot_z(s.translate((0, t["dy_local"], t["dz"])), t["yaw"])
            out.append((n, s2.translate((0, state["dy"], state["dz"])), c, m))
    return out


def static_cup():
    return [("adapter (316L, from 4 in bar)", cached("adapter", adapter), STEEL, "316L"),
            ("adapter pins (3)", cached("pins", pins), STEEL_DK, "416"),
            ("radial O-ring AS568-235 (FKM)", cached("oring", oring_r), FKM, "FKM")]


STATION_NAMES = ["lid station: fork's lower plate and dowel", "lid station: fork's top plate",
                 "lid station: fork's back plate", "lid station: arm and gusset", "lid station: post",
                 "lid station: foot"]
GRAY = (0.35, 0.36, 0.38)


def static_lid():
    """The lid, its pins, O-ring and check valve (items 0-3), then the lid station (4-9), in the lid's frame."""
    return ([("lid (6061)", cached("lid", lid_body), ALU, "6061"), ("lid pins (3)", cached("pins", pins), STEEL_DK, "416"),
             ("lid O-ring AS568-235 (FKM)", cached("oring", oring_r), FKM, "FKM"),
             ("check valve R11 (envelope)", cached("valve", check_valve), STEEL, "316")] +
            [(STATION_NAMES[i], sh, GRAY, "6061") for i, sh in enumerate(cached("station", lid_station))])


N_LID = 4   # static_lid()[:N_LID] is the lid with what travels on it; the rest is the station


def in_cup_frame(items):
    """Lid-frame items placed at the lid station in front of the cone."""
    ls = R.LID_STATION
    return [(n, sh.translate((0, ls["y"], ls["z"])), c, m) for n, sh, c, m in items]


def obstacle():
    """The 160 mm case: something low in front of the cone (the hose loop on the floor, say), from short_obstacle's
    y forward, short_obstacle's height above the floor. Its size is a guess until item 1 is measured."""
    y0, h = R.LID_STATION["short_obstacle"]
    return [("low obstacle in front (160 mm case)", box_span(-300, 300, -700, y0, P.Z_FLOOR, P.Z_FLOOR + h),
             (0.8, 0.3, 0.3), "steel")]


# --------------------------------------------------------------------------------------------- checks
def vol(s):
    try:
        return float(s.Volume())
    except Exception:   # noqa: BLE001
        return float("nan")


def overlap(a, b):
    bb1, bb2 = a.BoundingBox(), b.BoundingBox()
    if (bb1.xmax < bb2.xmin or bb2.xmax < bb1.xmin or bb1.ymax < bb2.ymin or bb2.ymax < bb1.ymin
            or bb1.zmax < bb2.zmin or bb2.zmax < bb1.zmin):
        return 0.0
    try:
        return vol(a.intersect(b))
    except Exception:   # noqa: BLE001
        return float("nan")


def gap_between(a, b):
    try:
        return float(a.distance(b))
    except Exception:   # noqa: BLE001
        return float("nan")


def mass_table(items):
    rows = []
    for n, s, c, m in items:
        v = vol(s)
        rows.append(dict(part=n, material=m, volume_cm3=round(v / 1e3, 1), mass_kg=round(v * 1e-9 * DENS.get(m, 7900), 3)))
    return rows


def path_states():
    """Remove (in order); refit runs the same states backwards. The tool comes in open and 4.5 mm low along its own
    axis, lifts its ribs into two of the collar's notches and closes; the collar turns 45 -> 0 deg (the helix lowers
    the pot 6 mm and the robot follows it); the pot drops straight down; then it slides out toward the robot."""
    f, c = R.FINGERTIP, R.COL
    tw = c["twist_deg"]
    st = []

    def open_t(yaw, dyl, dz):
        return dict(gap=f["open_gap"], yaw=yaw, dy_local=dyl, dz=dz)

    def shut_t(yaw):
        return dict(gap=f["closed_gap"], yaw=yaw, dy_local=0.0, dz=0.0)

    for dyl in np.linspace(-260.0, 0.0, 9):
        st.append(dict(step="tool in", twist=tw, dz=0.0, dy=0.0, tool=open_t(tw - 22.5, float(dyl), -f["engage_dz"])))
    for dzt in np.linspace(-f["engage_dz"], 0.0, 4)[1:]:
        st.append(dict(step="tool up", twist=tw, dz=0.0, dy=0.0, tool=open_t(tw - 22.5, 0.0, float(dzt))))
    for phi in np.linspace(tw, 0.0, 19):
        st.append(dict(step="unlock", twist=float(phi), dz=pot_dz(float(phi)), dy=0.0, tool=shut_t(float(phi) - 22.5)))
    z0 = pot_dz(0.0)
    for dz in np.linspace(z0, -R.DROP, 7)[1:]:
        st.append(dict(step="drop", twist=0.0, dz=float(dz), dy=0.0, tool=shut_t(-22.5)))
    for dy in np.linspace(0, R.PULL_OUT_Y, 9)[1:]:
        st.append(dict(step="slide out", twist=0.0, dz=-R.DROP, dy=float(dy), tool=shut_t(-22.5)))
    return st


def closed_tool(yaw=-22.5):
    return dict(gap=R.FINGERTIP["closed_gap"], yaw=yaw, dy_local=0.0, dz=0.0)


def transfer_states():
    """From the end of the slide out (under the station) straight up to the drop's height under the lid."""
    ls = R.LID_STATION
    return [dict(step="rise to the lid", twist=0.0, dz=float(dz), dy=ls["y"], tool=closed_tool())
            for dz in np.linspace(-R.DROP, ls["z"] - R.DROP, 10)[1:]]


def lid_states():
    """At the lid, in its frame: the pot rises into it (the drop backwards), then the collar turns 0 -> 45 deg (the
    unlock backwards). The tool stays closed: it brought the pot up from the cone."""
    names = {"drop": "up into the lid", "unlock": "lock the lid"}
    return [dict(s, step=names[s["step"]]) for s in reversed(path_states()) if s["step"] in names]


def refit_lane_states():
    """Refit: the clean pot comes down in front of the station, at y = y - approach, to the lane's height, and slides
    in under the station to y = -260 (from there on it is the slide out backwards, swept at the cone)."""
    ls = R.LID_STATION
    y0 = ls["y"] - ls["approach"]
    st = [dict(step="refit: down in front", twist=0.0, dz=float(dz), dy=y0, tool=closed_tool())
          for dz in np.linspace(ls["z"] + 80.0, -R.DROP, 7)]
    st += [dict(step="refit: in under the station", twist=0.0, dz=-R.DROP, dy=float(y), tool=closed_tool())
           for y in np.linspace(y0, ls["y"], 5)[1:]]
    return st


def short_states():
    """The 160 mm case: slide out only short_slide, rise short_rise in front of the cone, go forward under the
    station, then rise to the lid. Refit comes in at the same height: down in front of the station only to z1 (the
    refit lane's states above it), in under the station to y1, then this path's rise and slide backwards."""
    ls = R.LID_STATION
    y1, z1 = ls["short_slide"], -R.DROP + ls["short_rise"]
    y0 = ls["y"] - ls["approach"]
    st = [dict(step="short: slide out", twist=0.0, dz=-R.DROP, dy=float(y), tool=closed_tool())
          for y in np.linspace(0.0, y1, 6)[1:]]
    st += [dict(step="short: rise", twist=0.0, dz=float(z), dy=y1, tool=closed_tool())
           for z in np.linspace(-R.DROP, z1, 5)[1:]]
    st += [dict(step="short: forward", twist=0.0, dz=z1, dy=float(y), tool=closed_tool())
           for y in np.linspace(y1, ls["y"], 5)[1:]]
    st += [dict(step="short: rise to the lid", twist=0.0, dz=float(z), dy=ls["y"], tool=closed_tool())
           for z in np.linspace(z1, ls["z"] - R.DROP, 4)[1:]]
    st += [dict(step="short refit: in under the station", twist=0.0, dz=z1, dy=float(y), tool=closed_tool())
           for y in np.linspace(y0, ls["y"], 5)[:-1]]
    return st


SKIP = {("adapter (316L, from 4 in bar)", "adapter pins (3)"), ("lid (6061)", "lid pins (3)")}


def sweep(states, statics, label):
    out = []
    for stt in states:
        mv = moving(stt)
        hits = []
        for n, s, _, _ in mv:
            if n.startswith("weld"):
                continue
            for ns, ss, _, _ in statics:
                v = overlap(s, ss)
                if v > 1e-3:
                    hits.append(dict(moving=n, static=ns, overlap_mm3=round(v, 3)))
        # the tool against the pot and collar it carries (the ribs sit in the notches, the ledges under the collar)
        tool = [x for x in mv if x[0].startswith(TOOL_PREFIX)]
        pot = [x for x in mv if not x[0].startswith(TOOL_PREFIX + ("weld",))]
        for n, s, _, _ in tool:
            for n2, s2, _, _ in pot:
                v = overlap(s, s2)
                if v > 1e-3:
                    hits.append(dict(moving=n, static=n2, overlap_mm3=round(v, 3)))
        t = stt.get("tool") or {}
        out.append(dict(at=label, step=stt["step"], twist_deg=round(stt["twist"], 2), dz=round(stt["dz"], 2),
                        dy=round(stt["dy"], 1), tool_yaw=round(t.get("yaw", 0.0), 1),
                        tool_dy=round(t.get("dy_local", 0.0), 1), tool_dz=round(t.get("dz", 0.0), 2),
                        gap=t.get("gap"), hits=hits))
    return out


def lidded_exit(lid):
    """With the lid locked on, the pot lifts 0.5 mm (the flange then has 0.5 mm to each of the fork's plates) and
    slides out toward the arm (-y) with the lid and its valve, the tool still closed on the collar at 45 deg, until
    the flange is clear of the fork; the station stays."""
    travel, fork = lid[:N_LID], lid[N_LID:]
    f, tw, lift = R.FINGERTIP, R.COL["twist_deg"], R.LID_STATION["lift"]
    out = []
    for dy in np.linspace(0.0, -R.LID_STATION["exit"], 9):
        dy = float(dy)
        tool = dict(gap=f["closed_gap"], yaw=tw - 22.5, dy_local=0.0, dz=0.0)
        mv = moving(dict(twist=tw, dz=lift, dy=dy, tool=tool))
        mv += [(n, s.translate((0, dy, lift)), c, m) for n, s, c, m in travel]
        hits = []
        for n, s, _, _ in mv:
            if n.startswith("weld"):
                continue
            for ns, ss, _, _ in fork:
                v = overlap(s, ss)
                if v > 1e-3:
                    hits.append(dict(moving=n, static=ns, overlap_mm3=round(v, 3)))
        out.append(dict(at="lid station", step="lidded pot out", twist_deg=round(tw, 2), dz=lift, dy=round(dy, 1),
                        tool_yaw=round(tw - 22.5, 1), tool_dy=0.0, tool_dz=0.0, gap=f["closed_gap"], hits=hits))
    return out


def stand_sweep():
    """At the pot stand, in its frame: the full pot with its lid (collar at 45 deg) goes down into one nest and the
    clean pot (collar at 0 deg) comes up out of the other, each held by the closed tool."""
    stand = [(f"pot stand {i}", sh, GRAY, "6061") for i, sh in enumerate(cached("stand", pot_stand))]
    lid = static_lid()[:N_LID]
    h, px = -R.POT["z_bot"], R.POT_STAND["pitch"] / 2
    out = []
    for nest, x, tw in (("full", -px, R.COL["twist_deg"]), ("clean", px, 0.0)):
        for up in np.linspace(60.0, 0.0, 5):
            dz = h + float(up)
            mv = moving(dict(twist=tw, dz=dz, dy=0.0, tool=closed_tool(tw - 22.5)))
            if nest == "full":
                mv += [(n, sh.translate((0, 0, dz)), c, m) for n, sh, c, m in lid]
            hits = []
            for n, sh, _, _ in mv:
                if n.startswith("weld"):
                    continue
                for ns, ss, _, _ in stand:
                    v = overlap(sh.translate((x, 0, 0)), ss)
                    if v > 1e-3:
                        hits.append(dict(moving=n, static=ns, overlap_mm3=round(v, 3)))
            out.append(dict(at="pot stand", step=f"{nest} pot: into its nest" if nest == "full"
                            else "clean pot: out of its nest", twist_deg=tw, dz=round(float(up), 1), dy=0.0,
                            tool_yaw=tw - 22.5, tool_dy=0.0, tool_dz=0.0, gap=R.FINGERTIP["closed_gap"], hits=hits))
    if out and out[-1]["step"].startswith("clean"):   # the clean pot leaves: list its states bottom-up
        k = len(out) // 2
        out = out[:k] + out[k:][::-1]
    return out


def short_margin(states, obs):
    """Smallest gap from the pot, collar and tool to the low obstacle along the 160 mm path, and to the floor."""
    floor = [x for x in machine() if x[0] == "concrete floor"][0][1]
    best = dict(to_obstacle=1e9, to_obstacle_at="", to_floor=1e9)
    for stt in states:
        for n, sh, _, _ in moving(stt):
            if n.startswith(("weld", "catch", "liner")):
                continue
            g = gap_between(sh, obs)
            if g < best["to_obstacle"]:
                best.update(to_obstacle=g, to_obstacle_at=f"{n}, {stt['step']}")
            best["to_floor"] = min(best["to_floor"], gap_between(sh, floor))
    return {k: (round(v, 1) if isinstance(v, float) else v) for k, v in best.items()}


def clearances():
    """Smallest gaps along the path between the parts that come closest, and the seated ones by arithmetic."""
    res = {}
    st = path_states()
    pins_s = cached("pins", pins)
    ad = cached("adapter", adapter)
    mach = {n: s for n, s, _, _ in machine()}
    floor = mach["concrete floor"]
    cpl = mach["water couplings and hoses (estimated)"]
    worst = dict(pins_to_collar=1e9, collar_to_adapter=1e9, pot_to_floor=1e9, tool_to_couplings=1e9,
                 tool_to_floor=1e9)
    for stt in st[::2] + [st[-1]]:
        mv = {n: s for n, s, _, _ in moving(stt)}
        if stt["step"] in ("unlock", "drop"):
            worst["pins_to_collar"] = min(worst["pins_to_collar"], gap_between(pins_s, mv["twist collar"]))
            worst["collar_to_adapter"] = min(worst["collar_to_adapter"], gap_between(ad, mv["twist collar"]))
        worst["pot_to_floor"] = min(worst["pot_to_floor"], gap_between(mv["pot body (spigot ring + tube + end cap)"], floor))
        for n in ("2F-85 body", "UR wrist 3", "fingertip L", "fingertip R"):
            if n in mv:
                worst["tool_to_couplings"] = min(worst["tool_to_couplings"], gap_between(mv[n], cpl))
                worst["tool_to_floor"] = min(worst["tool_to_floor"], gap_between(mv[n], floor))
    res["along_the_path_mm"] = {k: round(v, 2) for k, v in worst.items()}
    a, p, c = R.AD, R.POT, R.COL
    res["seated_mm"] = dict(
        collar_OD_to_couplings_radial=round(R.MACHINE["couplings"]["r_in"] - c["wall_od"] / 2, 1),
        pot_bottom_to_floor=round(p["z_bot"] - P.Z_FLOOR, 1),
        pot_bottom_to_floor_while_sliding_out=round(p["z_bot"] - R.DROP - P.Z_FLOOR, 1),
        spigot_top_to_adapter_bottom_while_sliding=round(a["z_mouth_end"] - (p["z_top"] - R.DROP), 2),
        collar_top_to_pin_bottom_while_sliding=round((a["z_pin"] - a["pin_d"] / 2) - (c["z_top"] - R.DROP), 2),
        seat_gap_hanging=p["seat_gap"], shoulder_to_adapter_bottom=round(a["z_mouth_end"] - p["z_shoulder_top"], 2),
        collar_wall_to_pin_band_radial=round((c["wall_id"] - a["pin_band_od"]) / 2, 2),
        ledge_to_retaining_ring_radial=round(R.FINGERTIP["closed_gap"] / 2 + R.FINGERTIP["ledge_dr"]
                                             - p["circlip"]["od"] / 2, 2),
        pad_to_tube_radial=round(R.FINGERTIP["closed_gap"] / 2 - p["tube_od"] / 2, 2),
    )
    a_h, a_d, a_p = slot_angles()
    d0, d1, ds = depths()
    res["slot"] = dict(mean_r=R_SLOT, helix_end_deg=round(a_h, 2), dwell_end_deg=round(a_d, 2), pocket_deg=a_p,
                       helix_angle_deg=round(math.degrees(math.atan((d1 - d0) / (R_SLOT * math.radians(a_h)))), 2),
                       depth_helix_start=d0, depth_helix_end=d1, depth_seated=ds,
                       drop_needed_spigot=round(p["z_top"] - a["z_mouth_end"], 2),
                       drop_needed_collar=round(c["z_top"] - (a["z_pin"] - a["pin_d"] / 2), 2), drop_used=R.DROP)
    return res


def main():
    t0 = time.time()
    res = {}
    stat = static_cup()
    mach = machine()
    seated = moving(dict(twist=R.COL["twist_deg"], dz=0.0, dy=0.0))
    lid = static_lid()              # the lid and the station, in the lid's frame
    station = in_cup_frame(lid)     # the same, at the machine
    tool = [x for x in moving(dict(twist=45.0, dz=0.0, dy=0.0, tool=dict(gap=79.0, yaw=22.5, dy_local=0.0, dz=0.0)))
            if x[0].startswith(TOOL_PREFIX)]
    stand = [(f"pot stand {i}", s, GRAY, "6061") for i, s in enumerate(cached("stand", pot_stand))]

    # ---- exports
    asm = cq.Assembly(name="twist_collar_cup")
    used = set()
    near = [x for x in mach if not x[0].startswith(("base rail", "blue cabinet", "chamber", "concrete"))]
    for n, s, c, m in near + stat + seated + station:
        nm = "".join(ch if ch.isalnum() else "_" for ch in n)[:60]
        k = 1
        while nm in used:
            k += 1
            nm = f"{nm[:56]}_{k}"
        used.add(nm)
        asm.add(s, name=nm, color=cq.Color(*c))
    asm.save(str(OUT / "twist_collar_cup.step"))
    exports = {"adapter": stat[0][1], "adapter_pins": stat[1][1], "oring_AS568-235": stat[2][1],
               "pot_body": seated[0][1], "retaining_ring": seated[1][1], "collar": cached("collar", collar_home),
               "lid": lid[0][1], "lid_fork": lid[N_LID][1].fuse(*[x[1] for x in lid[N_LID + 1:N_LID + 3]]),
               "lid_station": lid[N_LID][1].fuse(*[x[1] for x in lid[N_LID + 1:]]),
               "fingertip": cached(("tips", 79.0), lambda: fingertips(79.0))[1],
               "pot_stand": stand[0][1].fuse(*[s for _, s, _, _ in stand[1:]])}
    for k, s in exports.items():
        cq.exporters.export(s, str(OUT / "cad" / f"{k}.step"))
        cq.exporters.export(s, str(OUT / "cad" / f"{k}.stl"), tolerance=0.05, angularTolerance=0.2)
    print(f"exported ({time.time() - t0:.0f} s)", flush=True)

    # ---- masses
    res["mass"] = dict(cup_static=mass_table(stat), pot=mass_table(seated), lid=mass_table(lid[:N_LID]),
                       tooling=mass_table(tool), lid_station=mass_table(lid[N_LID:]), pot_stand=mass_table(stand))
    m_pot = sum(r["mass_kg"] for r in res["mass"]["pot"])
    m_lid = sum(r["mass_kg"] for r in res["mass"]["lid"])
    m_tips = sum(r["mass_kg"] for r in res["mass"]["tooling"] if r["part"].startswith("fingertip"))
    res["mass"]["summary_kg"] = dict(pot_empty_with_puck_liner_collar=round(m_pot, 3), lid=round(m_lid, 3),
                                     fingertips_pair=round(m_tips, 3),
                                     adapter_with_pins_oring=round(sum(r["mass_kg"] for r in res["mass"]["cup_static"]), 3))

    # ---- overlaps, seated and locked
    rows = []
    cup = stat + seated
    for i, (ni, si, _, _) in enumerate(cup):
        for nj, sj, _, _ in cup[i + 1:] + mach:
            if ni.startswith("weld") or nj.startswith("weld") or (ni, nj) in SKIP:
                continue
            v = overlap(si, sj)
            if v > 1e-3:
                rows.append(dict(a=ni, b=nj, overlap_mm3=round(v, 3)))
    res["static_interferences"] = rows
    lrows = []   # the lid, its pins, O-ring and valve in the fork, against each other and the fork's plates and dowel
    for i, (ni, si, _, _) in enumerate(lid):
        for nj, sj, _, _ in lid[i + 1:]:
            if (ni, nj) in SKIP or (ni.startswith("lid station") and nj.startswith("lid station")):   # one weldment
                continue
            v = overlap(si, sj)
            if v > 1e-3:
                lrows.append(dict(a=ni, b=nj, overlap_mm3=round(v, 3)))
    res["lid_static_interferences"] = lrows
    print(f"static done ({time.time() - t0:.0f} s): {rows} {lrows}", flush=True)

    # ---- the remove-and-refit sweeps of the fixed cell
    sw = sweep(path_states(), stat + mach + station, "cone")
    print(f"cone sweep done ({time.time() - t0:.0f} s)", flush=True)
    sw += sweep(transfer_states(), stat + mach + station, "cone to lid")
    sw += sweep(lid_states(), lid, "lid station")
    sw += lidded_exit(lid)
    print(f"lid sweeps done ({time.time() - t0:.0f} s)", flush=True)
    sw += sweep(refit_lane_states(), mach + station, "refit lane")
    obs = obstacle()
    sw += sweep(short_states(), stat + mach + station + obs, "160 mm case")
    sw += stand_sweep()
    res["sweep"] = sw
    normal = [x for x in path_states() if x["step"] == "slide out"]
    res["short_case"] = dict(obstacle=dict(near_edge_y=R.LID_STATION["short_obstacle"][0],
                                           height_over_floor=R.LID_STATION["short_obstacle"][1]),
                             margins_mm=short_margin(short_states(), obs[0][1]),
                             normal_slide_hits=sorted({h["moving"] for x in sweep(normal, obs, "normal slide")
                                                       for h in x["hits"]}))
    print(f"short case: {res['short_case']} ({time.time() - t0:.0f} s)", flush=True)
    res["sweep_summary"] = dict(states=len(sw), states_with_hits=sum(1 for s in sw if s["hits"]),
                                pairs=sorted({(s["at"], h["moving"], h["static"]) for s in sw for h in s["hits"]}))
    print(f"sweeps done ({time.time() - t0:.0f} s): {res['sweep_summary']}", flush=True)
    res["clearances"] = clearances()
    res["runtime_s"] = round(time.time() - t0, 1)
    (OUT / "checks.json").write_text(json.dumps(res, indent=1, default=str))
    write_md(res)
    print(json.dumps(res["mass"]["summary_kg"]), json.dumps(res["clearances"], indent=1))


def write_md(res):
    L = ["# Twist-collar cup: CAD checks", "", "Written by `robot/cad_r.py` from `robot/params_r.py`.", ""]
    L += ["## Masses", "", "| Part | Material | Mass (kg) |", "|---|---|---:|"]
    for grp in ("cup_static", "pot", "lid", "lid_station", "pot_stand"):
        for r in res["mass"][grp]:
            if r["part"].startswith("weld"):
                continue
            L.append(f"| {r['part']} | {r['material']} | {r['mass_kg']:.3f} |")
    s = res["mass"]["summary_kg"]
    L += ["", f"Pot, empty, with puck, liner, collar and ring: **{s['pot_empty_with_puck_liner_collar']:.2f} kg**; "
          f"lid {s['lid']:.2f} kg; fingertips {s['fingertips_pair']:.2f} kg the pair (6061); the adapter that stays on "
          f"the machine {s['adapter_with_pins_oring']:.2f} kg.", ""]
    L += ["## Seated and locked: overlaps between parts", ""]
    if res["static_interferences"]:
        L += ["| A | B | overlap (mm³) |", "|---|---|---:|"] + [f"| {r['a']} | {r['b']} | {r['overlap_mm3']} |"
                                                              for r in res["static_interferences"]]
    else:
        L.append("None: every cup part against every other and against the machine (the pins pressed into their "
                 "holes are left out).")
    ss = res["sweep_summary"]
    ls = R.LID_STATION
    sc = res["short_case"]
    L += ["", "## The remove-and-refit sweeps (fixed arm, lid station at the machine)", "",
          f"{ss['states']} states, {ss['states_with_hits']} with an overlap. **At the cone:** the tool comes in open "
          "and 4.5 mm low, lifts its ribs into the collar's notches and closes; the collar turns 45 → 0° while the "
          f"helix lowers the pot 6 mm; the pot drops to {R.DROP} mm below seated; it slides out to y = "
          f"{R.PULL_OUT_Y:.0f}, under the lid station (its lid's axis at y = {ls['y']:.0f}, {ls['z']:.0f} mm above "
          "the adapter's frame). Each state checks the pot, collar, ring, puck, liner, fingertips, 2F-85, tool "
          "changer and wrist against the adapter, its pins and O-ring, the cone, the KF hardware and side port, the "
          "couplings, rails, cabinet, chamber, floor and the station with a lid in it, and the tool against the pot "
          f"it carries. **Cone to lid:** the pot rises {ls['z']:.0f} mm under the lid. **At the lid station:** it "
          "rises into the lid and the collar turns 0 → 45°; then the lidded pot lifts "
          f"{ls['lift']} mm and slides {ls['exit']:.0f} mm out of the fork with its valve. **Refit lane:** the "
          f"clean pot comes down {ls['approach']:.0f} mm in front of the station and slides in under it; from y = "
          f"{ls['y']:.0f} on, refit is the cone's states backwards. **160 mm case:** slide out "
          f"{-ls['short_slide']:.0f} mm, rise {ls['short_rise']:.0f} mm, go forward under the station, rise to the "
          "lid; refit comes in under the station at that height, drops in front of the cone and slides in; all "
          f"against a low obstacle from y = {sc['obstacle']['near_edge_y']:.0f} forward, "
          f"{sc['obstacle']['height_over_floor']:.0f} mm tall (a guess until measuring-sheet item 1 is taken). "
          "**Pot stand:** the full lidded pot goes down into one nest, the clean pot comes up out of the other.", "",
          f"In the 160 mm case the closest the pot, collar or tool comes to the obstacle is "
          f"{sc['margins_mm']['to_obstacle']} mm ({sc['margins_mm']['to_obstacle_at']}); the normal 260 mm slide "
          "would run " + (", ".join(sc["normal_slide_hits"]) or "nothing") + " into it.", "",
          "The lid sitting in its station, against the fork's plates and dowel (its pins pressed into their holes left "
          "out): " + ("; ".join(f"{r['a']} × {r['b']} ({r['overlap_mm3']} mm³)" for r in res["lid_static_interferences"])
                      or "no overlaps") + ".", "",
          "| At | Step | Collar (°) | Pot dz | Pot dy | Tool yaw | Tool dy | Tool dz | Gap | Overlaps |",
          "|---|---|---:|---:|---:|---:|---:|---:|---:|---|"]
    for s in res["sweep"]:
        h = "; ".join(f"{x['moving']} × {x['static']} ({x['overlap_mm3']} mm³)" for x in s["hits"]) or "none"
        L.append(f"| {s['at']} | {s['step']} | {s['twist_deg']} | {s['dz']} | {s['dy']} | {s['tool_yaw']} | "
                 f"{s['tool_dy']} | {s['tool_dz']} | {s['gap']} | {h} |")
    L += ["", "## Clearances (mm)", "", "```json", json.dumps(res["clearances"], indent=1), "```", ""]
    (OUT / "checks.md").write_text("\n".join(L))


if __name__ == "__main__":
    main()
