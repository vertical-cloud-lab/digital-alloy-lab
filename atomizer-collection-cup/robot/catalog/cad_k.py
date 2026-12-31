"""CadQuery model of the all-catalog cup on the measured cone, and the fit checks.

    python robot/catalog/cad_k.py        # STEP files, out/fit.{json,md}, out/img/fit_section.png

Parts (sizes in params_k.py, each with its source): the Ideal Vacuum P109688 adapter (KF-50 to 3 in tri-clamp, drawn
from the vendor's dimensioned drawing), two 3 in tri-clamp gaskets and clamps, the Zoro 3 x 4 in spool and the
McMaster 4322K224 end cap; the optional catch puck and liner; and the support under the pot that lets one arm (or
one hand) work the upper clamp. The machine (the cone with its measured KF flange and side port, the KF joint, the
estimated water couplings, the base rails, the cabinet, the chamber and the floor) is robot/cad_r.py's machine().

Checks: nothing overlaps when seated; the clearances to the floor, the couplings and the side port; and a sweep of
the pot coming off (clamp off, a 3 mm drop onto the support, a slide to the left as the robot does it, a lift)
against the adapter, the machine and the support. By hand there is no support: the pot drops 12 mm to the floor and
slides out whichever way is clear.
"""

import json
import math
import sys
from dataclasses import replace
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
ROBOT = HERE.parent
ROOT = ROBOT.parent
for p_ in (ROOT, ROOT / "cad", ROBOT, HERE):
    sys.path.insert(0, str(p_))
import params as P  # noqa: E402
import params_k as K  # noqa: E402
import parts as PT  # noqa: E402

OUT = HERE / "out"
(OUT / "cad").mkdir(parents=True, exist_ok=True)
(OUT / "img").mkdir(parents=True, exist_ok=True)

STEEL, STEEL_DK, PTFE_C, FKM_C = PT.STEEL, PT.STEEL_DK, (0.95, 0.95, 0.93), PT.FKM
UHMW = (0.93, 0.93, 0.88)
ALU = (0.72, 0.75, 0.80)
TAN15, TAN20 = math.tan(math.radians(15.0)), math.tan(math.radians(20.0))
TCK = replace(P.TC3, ring_thk=K.TC_GAP, clamp_od=K.CLAMP3["od"], clamp_w=K.CLAMP3["w"])


# ------------------------------------------------------------------------------------------- profiles
def tc_flange_pts(face_z, down):
    """Outer corner points of a 3 in tri-clamp flange whose face is at face_z (down=True: the flange faces down and
    its tube runs up). From the face out to the OD, the 20 deg back taper, to the hub."""
    s = 1.0 if down else -1.0
    trf, trh = K.TC.flange_od / 2, K.TC.hub_od / 2
    t3 = K.TC.lip - (trf - trh) * TAN20
    return [(trf, face_z), (trf, face_z + s * t3), (trh, face_z + s * K.TC.lip),
            (K.CONE["tube_od"] / 2, face_z + s * (K.TC.lip + 1.5))]


def adapter_profile(recess=False):
    """Ideal Vacuum P109688 (vendor drawing KF-04-433): KF-50 flange, 2 in tube, cone, 3 in tube, 3 in ferrule.
    recess=True cuts the KF face's centering-ring recess (52.2 across, P.JOINT.recess_depth deep) for the CAD; the
    thermal model leaves it out, as the folder's does."""
    c = K.CONE
    top, zf = K.Z_KF_FACE, K.Z_FA
    rf, lip, rh = c["kf_od"] / 2, c["kf_lip"], P.JOINT.hub_od / 2
    t_edge = lip - (rf - rh) * TAN15
    rn, rbn = c["neck_od"] / 2, c["neck_bore"] / 2
    rt, rbt, w = c["tube_od"] / 2, c["bore"] / 2, c["wall"]
    z_n, z_c = top - c["neck_len"], top - c["cone_end"]
    outer = [(rf, top), (rf, top - t_edge), (rh, top - lip), (rn, top - lip - 1.5), (rn, z_n), (rt, z_c)]
    outer += list(reversed(tc_flange_pts(zf, down=True)))
    inner = [(rbt, zf), (rbt, z_c - w * 0.18), (rbn, z_n - w * 0.18), (rbn, top)]
    if recess:
        rr, rd = c["kf_recess_d"] / 2, P.JOINT.recess_depth
        inner = inner[:-1] + [(rbn, top - rd), (rr, top - rd), (rr, top)]
        outer = outer[1:]
        return [(rr, top), (rf, top)] + outer + inner[:-1]
    return outer + inner


def spool_profile(zt=None):
    zt = K.Z_SPOOL_TOP if zt is None else zt
    zb = zt - K.SPOOL["L"]
    rbt = K.SPOOL["bore"] / 2
    up = tc_flange_pts(zt, down=False)
    lo = list(reversed(tc_flange_pts(zb, down=True)))
    return [(rbt, zt)] + up + lo + [(rbt, zb)]


def cap_profile(zc=None):
    zc = K.Z_CAP_FACE if zc is None else zc
    trf, trh = K.TC.flange_od / 2, K.TC.hub_od / 2
    t3 = K.TC.lip - (trf - trh) * TAN20
    return [(0, zc), (trf, zc), (trf, zc - t3), (trh, zc - K.TC.lip), (trh - 0.5, zc - K.CAP["t"]), (0, zc - K.CAP["t"])]


def gasket_profile(z_top, kind="PTFE"):
    g = K.GASKETS[kind]
    return [(g["id"] / 2, z_top - K.TC_GAP), (g["od"] / 2, z_top - K.TC_GAP), (g["od"] / 2, z_top), (g["id"] / 2, z_top)]


def puck_profile(h, z0=None):
    z0 = K.Z_CAP_FACE + 0.2 if z0 is None else z0
    R, c = K.PUCK["d"] / 2, K.PUCK["chamfer"]
    return [(0, z0), (R - c, z0), (R, z0 + c), (R, z0 + h - c), (R - c, z0 + h), (0, z0 + h)]


def liner_profile(z0):
    lo, li = K.LINER["od"] / 2, K.LINER["od"] / 2 - K.LINER["wall"]
    z1 = K.Z_SPOOL_TOP - K.LINER["gap_top"]
    return [(li, z0), (lo, z0), (lo, z1), (li, z1)]


# ---------------------------------------------------------------------------------------------- parts
def clamp3(z_mid, wing_deg=180.0, open_deg=0.0):
    """A 3 in single-pin tri-clamp: the folder's hinged-clamp model at 3 in sizes, its wing nut at wing_deg."""
    return PT.kf_clamp(TCK, z_mid, hinge_angle=wing_deg - 180.0, open_deg=open_deg)


def support():
    """The support under the pot, laid out for the robot (layout L2 in clamp_ur.py: the pot slides out to the left,
    -x, toward the arm). A UHMW plate on the floor, its top DROP under the seated pot's lowest point (the lower clamp's
    band, which hangs 4.85 mm below the cap): when the upper clamp opens, the pot drops onto it on that band, out of
    the adapter's gasket groove, and slides out on it. Refit: slide in to the V stop (the pot's axis then on the
    cone's, to about 1 mm), and the upper clamp's taper lifts the pot DROP off the plate as it closes. Face the plate
    to 9.1 mm for the cone's 240 (a 4 mm shim at 244: sheet item 2).

    Also on it: the bracket that holds the toggle clamp's fixed half at the back right (two screws in slotted holes
    through the band, so the band can still center itself as it closes), and the alarm thermocouple's leaf in a
    groove along the plate's middle, drawn seated (its tip on the cap's center). The lower clamp's band presses the
    leaf into its groove as the pot slides over it either way, so the removal sweep leaves it out."""
    S = K.SUPPORT
    zf = P.Z_FLOOR
    z_top = K.Z_LOWEST - K.DROP
    plate = (cq.Workplane("XY").box(S["x1"] - S["x0"], 2 * S["half_w"], z_top - zf).val()
             .translate(((S["x0"] + S["x1"]) / 2, 0, (z_top + zf) / 2)))
    px, py, pz = S["post"]
    post = cq.Workplane("XY").box(px, py, pz).val().translate((S["post_x"], 0, z_top + pz / 2))
    # the V block reaches from the post toward the pot over the lower clamp and meets the spool's tube above it: a
    # 90 deg V whose apex sits r * sqrt(2) + 1.4 from the axis, so the tube is 1 mm off each face when seated
    apex = K.SPOOL["od"] / 2 * math.sqrt(2) + 1.0 * math.sqrt(2)
    block = cq.Workplane("XY").box(42, 64, 24).val().translate((S["post_x"] - 31, 0, z_top + 50))
    vee = (cq.Workplane("XY").polyline([(apex - 60, -60), (apex, 0), (apex - 60, 60)]).close().extrude(40).val()
           .translate((0, 0, z_top + 30)))
    post = post.fuse(block.cut(vee))
    # the bracket: an upright of 1 x 1/4 in flat bar at 45 deg, and a tab to the clamp band's middle height
    a = math.radians(S["bracket_deg"])
    w, t = S["bracket"]
    z_hi = K.Z_UPPER_JOINT + S["tab"][2] / 2
    up = (cq.Workplane("XY").box(t, w, z_hi - z_top).val()
          .translate((S["bracket_r"], 0, (z_hi + z_top) / 2)).rotate((0, 0, 0), (0, 0, 1), S["bracket_deg"]))
    r_band = K.CLAMP3["od"] / 2
    tl, tw, tt = S["tab"]
    tab = (cq.Workplane("XY").box(S["bracket_r"] - r_band, tw, tt).val()
           .translate(((S["bracket_r"] + r_band) / 2, 0, K.Z_UPPER_JOINT))
           .rotate((0, 0, 0), (0, 0, 1), S["bracket_deg"]))
    bracket = up.fuse(tab)
    # the alarm's leaf, drawn seated (its tip on the cap's bottom): flat in the groove, an 11 deg rise, a downturn
    L_ = S["leaf"]
    zg = z_top - L_["groove"][1] + L_["t"]                 # the leaf's top when it lies in the groove
    pts = [(L_["x_fix"], zg), (L_["x_rise"], zg), (L_["x_tip"], K.Z_CAP_BOT), (L_["x_end"], K.Z_CAP_BOT - 3.0)]
    leaf = None
    for (xa, za), (xb, zb) in zip(pts, pts[1:]):
        ln = math.hypot(xb - xa, zb - za)
        seg = (cq.Workplane("XY").box(ln, L_["w"], L_["t"]).val()
               .rotate((0, 0, 0), (0, 1, 0), -math.degrees(math.atan2(zb - za, xb - xa)))
               .translate(((xa + xb) / 2, 0, (za + zb) / 2 - L_["t"] / 2)))
        leaf = seg if leaf is None else leaf.fuse(seg)
    gw, gd = L_["groove"]
    plate = plate.cut(cq.Workplane("XY").box(L_["x_end"] + 4 - S["x0"], gw, gd).val()
                      .translate(((L_["x_end"] + 4 + S["x0"]) / 2, 0, z_top - gd / 2)))
    return [("support: slide plate (UHMW)", plate, UHMW, "UHMW"), ("support: post with V stop (6061)", post, ALU, "6061"),
            ("support: clamp bracket (6061)", bracket, ALU, "6061"),
            ("support: alarm thermocouple's leaf (spring steel)", leaf, STEEL_DK, "301")]


def cup_parts(gasket_top="PTFE", gasket_bot="PTFE", puck_h=0.0, liner=False, wing_upper=180.0, wing_lower=180.0):
    out = [("P109688 adapter (KF-50 to 3 in TC)", PT.revolve(adapter_profile(recess=True)), STEEL, "304")]
    out.append((f"upper gasket ({gasket_top})", PT.revolve(gasket_profile(K.Z_FA, gasket_top)),
                FKM_C if gasket_top == "FKM" else PTFE_C, gasket_top))
    out.append(("upper clamp (3 in)", clamp3(K.Z_UPPER_JOINT, wing_upper), STEEL, "304"))
    out += pot_parts(gasket_bot, puck_h, liner, wing_lower)
    return out


def pot_parts(gasket_bot="PTFE", puck_h=0.0, liner=False, wing_lower=180.0):
    out = [("spool 3 x 4 in", PT.revolve(spool_profile()), STEEL, "304"),
           (f"lower gasket ({gasket_bot})", PT.revolve(gasket_profile(K.Z_SPOOL_BOT, gasket_bot)),
            FKM_C if gasket_bot == "FKM" else PTFE_C, gasket_bot),
           ("lower clamp (3 in)", clamp3(K.Z_LOWER_JOINT, wing_lower), STEEL, "304"),
           ("end cap 4322K224", PT.revolve(cap_profile()), STEEL, "304")]
    z0 = K.Z_CAP_FACE + 0.2
    if puck_h > 0:
        out.append(("catch puck (304)", PT.revolve(puck_profile(puck_h, z0)), PT.STEEL_HOT, "304"))
        z0 += puck_h + 0.2
    if liner:
        out.append(("liner (304)", PT.revolve(liner_profile(z0)), (0.70, 0.72, 0.76), "304"))
    return out


# --------------------------------------------------------------------------------------------- checks
def gap(a, b):
    try:
        return float(a.distance(b))
    except Exception:   # noqa: BLE001
        return float("nan")


def overlap(a, b):
    try:
        return float(a.intersect(b).Volume())
    except Exception:   # noqa: BLE001
        return float("nan")


def machine_items():
    import cad_r as CR
    return CR.machine()


def fit_checks():
    mach = machine_items()
    cup = cup_parts()
    sup = support()
    m = {n: s for n, s, c, mt in mach}
    cpl = m["water couplings and hoses (estimated)"]
    floor = m["concrete floor"]
    port = m["cone outlet side port"]
    kf_clamp = m["joint: KF clamp"]
    c = {n: s for n, s, col, mt in cup}
    res = {"seated_overlaps": []}
    for n, s, col, mt in cup:
        for mn, ms, mc, mm in mach:
            v = overlap(s, ms)
            if v > 1e-3:
                res["seated_overlaps"].append([n, mn, round(v, 2)])
    res["gaps_mm"] = {
        "lower clamp to floor": round(gap(c["lower clamp (3 in)"], floor), 1),
        "end cap to floor": round(gap(c["end cap 4322K224"], floor), 1),
        "upper clamp to couplings (estimated envelope)": round(gap(c["upper clamp (3 in)"], cpl), 1),
        "adapter to couplings": round(gap(c["P109688 adapter (KF-50 to 3 in TC)"], cpl), 1),
        "adapter to side port": round(gap(c["P109688 adapter (KF-50 to 3 in TC)"], port), 1),
        "upper clamp to KF clamp": round(gap(c["upper clamp (3 in)"], kf_clamp), 1),
        "lower clamp to the support (seated: the drop)": round(gap(c["lower clamp (3 in)"], sup[0][1]), 1),
        "spool to the V stop (seated)": round(gap(c["spool 3 x 4 in"], sup[1][1]), 1),
        "upper clamp to the bracket's tab (seated; screwed to it)": round(gap(c["upper clamp (3 in)"], sup[2][1]), 1),
    }
    # the removal sweep: the upper clamp is off; the pot (spool, both gaskets, lower clamp, cap) drops onto the plate,
    # slides to the left (-x, the robot's layout L2) and is lifted once it is clear. The alarm's leaf is sprung and
    # the lower clamp presses it into its groove, so it is left out; the bracket's tab holds the upper clamp, which
    # stays.
    upper_gasket = next(s for n, s, col, mt in cup if n.startswith("upper gasket"))
    pot = [s for n, s, col, mt in pot_parts()] + [upper_gasket]
    statics = [(n, s) for n, s, col, mt in mach if "floor" not in n] + [("adapter", c["P109688 adapter (KF-50 to 3 in TC)"])]
    statics += [(n, s) for n, s, col, mt in sup if "leaf" not in n]
    states = [(0.0, -K.DROP * f) for f in (0.5, 1.0)]
    states += [(-y, -K.DROP) for y in range(10, 161, 10)]
    states += [(-160.0, -K.DROP + dz) for dz in (20.0, 60.0, 100.0)]
    worst, rows = {}, []
    for dy, dz in states:
        moved = [s.translate((dy, 0, dz)) for s in pot]
        row = {"dy": dy, "dz": dz, "overlaps": []}
        for sn, ss in statics:
            for k, s in enumerate(moved):
                v = overlap(s, ss)
                if v > 1e-3:
                    row["overlaps"].append([sn, k, round(v, 2)])
        g_ad = min(gap(s, c["P109688 adapter (KF-50 to 3 in TC)"]) for s in moved)
        g_fl = min(gap(s, floor) for s in moved)
        g_cp = min(gap(s, cpl) for s in moved)
        row.update(adapter=round(g_ad, 2), floor=round(g_fl, 1), couplings=round(g_cp, 1))
        rows.append(row)
        for k_, v_ in (("adapter", g_ad), ("floor", g_fl), ("couplings", g_cp)):
            worst[k_] = min(worst.get(k_, 1e9), v_)
    res["removal"] = dict(states=len(states), overlaps=sum(len(r["overlaps"]) for r in rows),
                          closest_mm={k: round(v, 2) for k, v in worst.items()}, rows=rows)
    return res, cup, sup


def write_step(cup, sup):
    asm = cq.Assembly(name="catalog_cup")
    for n, s, col, mt in cup + sup:
        asm.add(s, name=n.replace(" ", "_").replace("(", "").replace(")", "").replace(",", ""),
                color=cq.Color(*col))
    asm.save(str(OUT / "catalog_cup.step"))
    for n, s, col, mt in cup + sup:
        fn = n.split(" (")[0].replace(" ", "_").replace(":", "").replace("/", "-").replace("'", "")
        cq.exporters.export(cq.Workplane().add(s), str(OUT / "cad" / f"{fn}.step"))


def section_figure(res):
    """Half-section of the stack on the measured floor, with the heights that decide the fit."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MP
    ink, ink2, grid = "#191919", "#666666", "#e7e7e7"
    steel, gas_f, gas_p, alu, uh = "#b9bcc2", "#2b2b2b", "#f2f2ee", "#c9ced6", "#ecebe2"
    fig, ax = plt.subplots(figsize=(8.6, 9.6))
    z0 = P.Z_FLOOR
    H = lambda z: z - z0      # noqa: E731  height above the floor
    def poly(pts, fc, ec=ink, lw=0.8, mirror=True):
        for sgn in ((1, -1) if mirror else (1,)):
            ax.add_patch(MP([(sgn * r, H(z)) for r, z in pts], closed=True, fc=fc, ec=ec, lw=lw))
    # the cone's flange and outlet (measured), and the KF joint
    poly(PT.kf_flange_profile(P.CONE_KF, +K.G, down=False, tube_len=P.CONE_OUTLET_LEN, recess=False), "#d7d9dd")
    g = K.G
    poly([(P.JOINT.ring_id / 2, -g + 0.3), (P.JOINT.ring_od / 2, -g + 0.3), (P.JOINT.ring_od / 2, g - 0.3),
          (P.JOINT.ring_id / 2, g - 0.3)], "#8d9096")
    poly(adapter_profile(), steel)
    poly(gasket_profile(K.Z_FA, "PTFE"), gas_p)
    poly(spool_profile(), steel)
    poly(gasket_profile(K.Z_SPOOL_BOT, "PTFE"), gas_p)
    poly(cap_profile(), steel)
    for zj in (K.Z_UPPER_JOINT, K.Z_LOWER_JOINT):    # the clamps' bands, as rectangles in section
        w = K.CLAMP3["w"] / 2
        poly([(K.TC.flange_od / 2 - 3.0, zj - w), (K.CLAMP3["od"] / 2, zj - w), (K.CLAMP3["od"] / 2, zj + w),
              (K.TC.flange_od / 2 - 3.0, zj + w)], "#9da1a8")
    # the support, in section through the axis along x (the robot's layout L2: the pot slides out to the left): the
    # UHMW plate, the post and V stop on the right, the alarm's sprung leaf on the cap's center
    S = K.SUPPORT
    zr = K.Z_LOWEST - K.DROP
    ax.add_patch(MP([(-150, 0), (S["x1"], 0), (S["x1"], H(zr)), (-150, H(zr))], closed=True, fc=uh, ec=ink, lw=0.8))
    px, py, pz = S["post"]
    apex = K.SPOOL["od"] / 2 * math.sqrt(2) + 1.0 * math.sqrt(2)
    ax.add_patch(MP([(S["post_x"] - px / 2, H(zr)), (S["post_x"] + px / 2, H(zr)), (S["post_x"] + px / 2, H(zr) + pz),
                     (S["post_x"] - px / 2, H(zr) + pz)], closed=True, fc=alu, ec=ink, lw=0.8))
    ax.add_patch(MP([(apex, H(zr) + 38), (S["post_x"] - px / 2, H(zr) + 38), (S["post_x"] - px / 2, H(zr) + 62),
                     (apex, H(zr) + 62)], closed=True, fc=alu, ec=ink, lw=0.8))
    L_ = S["leaf"]
    zg = zr - L_["groove"][1] + L_["t"]
    ax.plot([L_["x_fix"], L_["x_rise"], L_["x_tip"], L_["x_end"]],
            [H(zg), H(zg), H(K.Z_CAP_BOT), H(K.Z_CAP_BOT - 3.0)], color="#4a4e55", lw=1.6, solid_capstyle="butt")
    ax.axhline(0, color=ink, lw=1.6)
    ax.fill_between([-150, 150], -12, 0, color="#cfcfcf", zorder=0)
    ax.text(-148, -9, "concrete floor", fontsize=8, color=ink2)
    # dimension annotations on the right
    def dim(z_a, z_b, x, label, side=1):
        ax.annotate("", (x, H(z_a)), (x, H(z_b)), arrowprops=dict(arrowstyle="<->", color=ink, lw=0.9))
        ax.text(x + side * 3, (H(z_a) + H(z_b)) / 2, label, fontsize=8.2, color=ink, va="center",
                ha="left" if side > 0 else "right")
    face = +K.G
    dim(face, z0, 132, f"{P.Z_JOINT_FACE:.0f}\nmeasured\n(photo\n{P.Z_JOINT_FACE_PHOTO:.0f})")
    dim(K.Z_KF_FACE, K.Z_FA, 98, f"{K.CONE['L']:.2f}\nP109688\n(vendor\ndrawing)")
    dim(K.Z_SPOOL_TOP, K.Z_SPOOL_BOT, 98, f"{K.SPOOL['L']:.1f}\n3 x 4 in\nspool")
    dim(K.Z_CAP_FACE, K.Z_CAP_BOT, 98, f"{K.CAP['t']:.2f} cap")
    s = K.stack()
    dim(K.Z_CAP_BOT, z0, -86, "", side=-1)
    ax.text(-89, 40, f"{s['cap_bottom']:.1f} under the cap", fontsize=8.2, color=ink, ha="right")
    ax.plot([-89, -86], [38, H(K.Z_CAP_BOT) + 1], color=ink2, lw=0.6)
    dim(K.Z_LOWEST, z0, -102, f"{s['lowest']:.1f} under\nthe clamp", side=-1)
    ax.text(-148, H(K.Z_UPPER_JOINT) + 16, "upper tri-clamp (toggle): the pot\ncomes off here (PTFE gasket)", fontsize=8,
            color=ink)
    ax.text(-148, H(K.Z_LOWER_JOINT) + 44, "lower tri-clamp: stays shut\n(PTFE gasket, next to the metal)", fontsize=8,
            color=ink)
    ax.text(-148, 92, f"support (robot), the plate under the pot: the pot\ndrops {K.DROP:.0f} mm onto it on the lower clamp, "
            "then slides\nout to the left. V stop on the right; the alarm's\nsprung leaf touches the cap's center", fontsize=7.2,
            color=ink2, va="bottom")
    cp = {"r_in": 62.0, "z_bot": -70.0}
    ax.add_patch(plt.Rectangle((cp["r_in"], H(cp["z_bot"])), 30, 80, fc="none", ec=ink2, ls="--", lw=0.9))
    ax.text(cp["r_in"] + 1, H(cp["z_bot"]) - 7, "water couplings\n(estimated)", fontsize=7.4, color=ink2)
    sp = P.CONE_SIDE_PORT
    ax.add_patch(plt.Rectangle((P.CONE_KF.tube_od / 2, H(g + sp["z_under"])), sp["r_end"] - P.CONE_KF.tube_od / 2,
                               sp["od"], fc="#d7d9dd", ec=ink, lw=0.8))
    ax.text(sp["r_end"] + 2, H(g + sp["z_under"]) + 4, "side port", fontsize=7.4, color=ink2)
    ax.set_xlim(-150, 150)
    ax.set_ylim(-14, 290)
    ax.set_aspect("equal")
    ax.set_xlabel("mm from the cone's axis", fontsize=8.5, color=ink2)
    ax.set_ylabel("mm above the floor", fontsize=8.5, color=ink2)
    ax.grid(True, color=grid, lw=0.5)
    ax.set_axisbelow(True)
    for sp_ in ("top", "right"):
        ax.spines[sp_].set_visible(False)
    ax.tick_params(colors=ink2, labelsize=8)
    ax.set_title("All-catalog cup on the measured cone, in section (mm)", fontsize=10.5, color=ink, loc="left")
    fig.tight_layout()
    fig.savefig(OUT / "img" / "fit_section.png", dpi=140)
    plt.close(fig)


def write_md(res):
    s, s244 = K.stack(), K.stack(P.Z_JOINT_FACE_PHOTO)
    L = ["# All-catalog cup: fit on the measured cone", "",
         "Written by `robot/catalog/cad_k.py`. Heights above the floor in mm, for the cone's sealing face at "
         f"{P.Z_JOINT_FACE:.0f} mm (Gage's safe value; the photo reads {P.Z_JOINT_FACE_PHOTO:.0f}).", "",
         "| | mm |", "|---|---:|",
         f"| Cone's face to the cap's bottom (4.0 KF ring + {K.CONE['L']:.2f} adapter + 1.6 + {K.SPOOL['L']:.1f} spool + "
         f"1.6 + {K.CAP['t']:.2f} cap) | {s['below_face']:.2f} |",
         f"| Cap's bottom above the floor | {s['cap_bottom']:.1f} ({s244['cap_bottom']:.1f} at 244) |",
         f"| Lower clamp's band above the floor (the lowest point) | {s['lowest']:.1f} ({s244['lowest']:.1f}) |",
         f"| The same after the {K.DROP:.0f} mm drop onto the support | {s['after_drop']:.1f} |",
         f"| Longest adapter that keeps 8 mm under the lower clamp | {K.max_cone_length():.1f} |", "",
         "## Clearances (CAD)", "", "| Pair | mm |", "|---|---:|"]
    L += [f"| {k} | {v} |" for k, v in res["gaps_mm"].items()]
    L += ["", f"Overlaps seated: {len(res['seated_overlaps'])}. " + (
        "; ".join(f"{a} / {b}: {v} mm3" for a, b, v in res["seated_overlaps"]) if res["seated_overlaps"] else ""), "",
        "## Taking the pot off", "",
        f"{res['removal']['states']} states: the upper clamp off, the pot dropping {K.DROP:.0f} mm onto the support, "
        "sliding 160 mm to the left (the robot's layout L2) and rising 100 mm. Overlaps: "
        f"{res['removal']['overlaps']}. Closest: " +
        ", ".join(f"{k} {v} mm" for k, v in res["removal"]["closest_mm"].items()) + ".", ""]
    (OUT / "fit.md").write_text("\n".join(L))
    print("\n".join(L))


def main():
    res, cup, sup = fit_checks()
    res["stack"] = K.stack()
    res["stack_244"] = K.stack(P.Z_JOINT_FACE_PHOTO)
    res["max_cone_length_mm"] = K.max_cone_length()
    (OUT / "fit.json").write_text(json.dumps(res, indent=1) + "\n")
    write_md(res)
    section_figure(res)
    write_step(cup, sup)


if __name__ == "__main__":
    if sys.argv[1:2] == ["fig"]:
        section_figure({})
    else:
        main()
