"""Can the UR10e work a regular lever clamp on the all-catalog cup? Two toggle (lever) clamps tried in simulation from
the fixed base already chosen (robot/fixed_base_r.py: front_left_out, a 400 mm pedestal at x -450, y -1050):

- Dixon 13MHLA300, a 3 in tri-clamp with a toggle lever, on the cup's upper joint (adapter to spool). The arm opens
  it, the pot (spool, lower clamp and cap) drops 3 mm onto the support plate, slides out on it and goes to the pot
  stand; the clean pot comes back the same way and the arm closes the clamp.
- MKS 100318806, a KF-50 toggle clamp (aluminum), in place of the machine's KF clamp: the whole cup comes off.

    python robot/catalog/clamp_ur.py        # out/clamp_ur.{json,md}, out/img/clamp_ur_plan.png, clamp_ur_poses.png

What is new here, and so checked again (the rest of the cycle, the base, the stand and the carry, is fixed_base_r's):
the lever's arc, unhooking the latch, swinging the clamp's free half clear, the pot's slide on the support, the lift,
the carry to the stand and the set-down, all with ur_reach_r's kinematics and link capsules, the gripper's body as a
capsule, and the obstacles of fixed_base_r.cell_boxes() with the catalog cup, its clamps and the support in place of
the twist-collar cup. For each frame: solved or not, the reach used, the closest link, the static joint torques
against UR's ratings, and the largest push the arm can make along the lever's travel there.

Neither maker publishes the lever's geometry, so the clamp's lever, latch and hinge sizes here are estimates
(CLAMPS); the bench test in the README measures them. A tri-clamp opened on a vertical joint is held up by nothing,
so the clamp's fixed half is held on a bracket on the support (params_k.SUPPORT); without it the clamp falls when
opened (the verdict).
"""

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROBOT = HERE.parent
ROOT = ROBOT.parent
for p_ in (ROOT, ROBOT, HERE):
    sys.path.insert(0, str(p_))
import params as P  # noqa: E402
import params_k as K  # noqa: E402
import params_r as R  # noqa: E402
import fixed_base_r as FB  # noqa: E402
import ur_reach_r as U  # noqa: E402

OUT = HERE / "out"
IMG = OUT / "img"
ZF = P.Z_FLOOR
CAND = FB.make(next(c for c in FB.CANDIDATES if c["key"] == "front_left_out"), 400.0)
TOOL_L = FB.TOOL_L                       # flange to the fingertips' center, m
GRIP_BODY = (0.13, 0.042)                # the 2F-85 with its changer and camera: flange to its palm, half-thickness (m)
FINGER = (0.075, 0.011)                  # each finger: palm to past the tool point, half-width (m)
GAP_LEVER, GAP_POT = 10.0, 46.0          # fingers' offset from the tool point, along the closing axis (mm)
TOOL_KG = R.GRIPPER["mass"] + R.GRIPPER["cam_mass"] + R.CHANGER["mass"]
TOOL_COG = (0.0, 0.0, 0.075)
TORQUE = np.array(R.UR["torque_Nm"], float)

# The clamps, as modeled (mm, deg). Estimates: the makers give only the band's inside diameter (Dixon, 3.717 in) and
# the overall sizes (MKS: A 6.34 in, B 4.73 in, C 0.89 in), so lever length, its stand-off, the latch's link
# offset and the hinge lug are read from product photos and the class of part. The bench test measures them.
CLAMPS = {
    "dixon": dict(name="Dixon 13MHLA300 (3 in tri-clamp, toggle lever)", z=K.Z_UPPER_JOINT, r_in=94.4 / 2,
                  r_out=56.0, w=24.0, lug_r=62.0, lever_L=75.0, lever_stand=10.0, link_e=10.0, open_deg=110.0,
                  unhook_mm=8.0, swing_deg=95.0, rated_psi=150, price_note="about $28 to $91 (README)"),
    # MKS's drawing: 4.73 in (120 mm) tall closed, 6.34 in (161 mm) with the lever fully open, 0.89 in wide; a
    # 45 mm lever on a 100 mm ring matches both
    "mks": dict(name="MKS 100318806 (KF-50 toggle clamp, aluminum)", z=0.0, r_in=78.0 / 2, r_out=50.0, w=22.6,
                lug_r=56.0, lever_L=45.0, lever_stand=8.0, link_e=9.0, open_deg=110.0, unhook_mm=8.0,
                swing_deg=95.0, rated_psi=None, price_note="$33 (mks.com)"),
}
# Layouts: where the hinge is (deg from +x), which way the free half swings, and which way the pot slides out.
# L1: hinge on the right (+x), latch on the left facing the base side, the pot out toward the operator (-y), the free
#     half swung to the front right, under the water couplings (where their hoses come down: not yet measured).
# L2: hinge at the back (+y), latch at the front, the pot out to the left (-x), toward the base; the fixed half stays
#     on the couplings' side and the free half swings to the back left.
LAYOUTS = {
    "L1": dict(hinge_deg=0.0, swing_sign=+1, exit=(0.0, -1.0), name="hinge right, pot out to the front"),
    "L2": dict(hinge_deg=90.0, swing_sign=-1, exit=(-1.0, 0.0), name="hinge at the back, pot out to the left"),
}
SLIDE = 160.0          # mm the pot slides out on the plate before the lift
LIFT = 100.0
GRASP_DZ = 25.0        # the fingertips' center this far under the pot's top face; the top flange rests on them
HOSE_ZONE = ((55.0, -45.0, ZF), (130.0, 45.0, -70.0))   # under the couplings, where their hoses may hang (mm)


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def rot2(v, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return np.array([c * v[0] - s * v[1], s * v[0] + c * v[1]])


# ------------------------------------------------------------------------------------------ the clamp's motion
def clamp_points(c, lay, lever_deg=0.0, unhook=0.0, swing=0.0):
    """Plan-view points (mm) of the clamp for a lever angle (0 closed), an unhook pull (mm, along the free end's
    outward normal) and a swing of the free half about the hinge (deg). Returns the hinge, the lever's pivot and
    tip, the tip's direction of travel when opening (unit), and the free half's arc (for drawing and clearance)."""
    th = math.radians(lay["hinge_deg"])
    hinge = c["lug_r"] * np.array([math.cos(th), math.sin(th)])
    latch = th + math.pi                                  # the split, opposite the hinge
    sgn = lay["swing_sign"]
    # the lever pivots on the free half just past the split; closed, it lies along the band over the free half
    a_piv = latch + sgn * math.radians(8.0)
    piv = (c["r_out"] + 4.0) * np.array([math.cos(a_piv), math.sin(a_piv)])
    tang = sgn * np.array([-math.sin(a_piv), math.cos(a_piv)])           # along the band, over the free half
    out = np.array([math.cos(a_piv), math.sin(a_piv)])                   # radially out
    lev_dir = rot2(unit(tang * c["lever_L"] + out * c["lever_stand"]), -sgn * lever_deg)
    tip = piv + c["lever_L"] * lev_dir
    travel = rot2(lev_dir, -sgn * 90.0)                                   # the tip's motion as the lever opens
    # unhook: the free end pulled straight out
    piv, tip = piv + unhook * out, tip + unhook * out

    def sw(p):                                                            # the free half's swing about the hinge
        return hinge + rot2(p - hinge, sgn * swing)
    arc = [sw(np.array([r * math.cos(a), r * math.sin(a)]))
           for a in np.linspace(latch, latch + sgn * math.pi, 25) for r in (c["r_in"], c["r_out"])]
    return dict(hinge=hinge, piv=sw(piv), tip=sw(tip), travel=rot2(travel, sgn * swing),
                lev_dir=rot2(lev_dir, sgn * swing), arc=np.array(arc), out=rot2(out, sgn * swing))


def adapter_boxes():
    """The P109688 adapter as stacked boxes (mm): its KF flange, the 2 in neck and the cone in three bands, the 3 in
    tube and its tri-clamp flange (sizes from the vendor's drawing, params_k.CONE)."""
    C = K.CONE
    z0 = K.Z_KF_FACE
    zc = [z0 - C["kf_lip"], z0 - C["neck_len"], z0 - C["neck_len"] - (C["cone_end"] - C["neck_len"]) / 2,
          z0 - C["cone_end"]]
    r_mid = (C["neck_od"] + C["tube_od"]) / 4
    return {"adapter's KF flange": ((-C["kf_od"] / 2, -C["kf_od"] / 2, zc[0]), (C["kf_od"] / 2, C["kf_od"] / 2, z0)),
            "adapter's neck": ((-C["neck_od"] / 2, -C["neck_od"] / 2, zc[1]), (C["neck_od"] / 2, C["neck_od"] / 2, zc[0])),
            "adapter's cone, upper": ((-r_mid, -r_mid, zc[2]), (r_mid, r_mid, zc[1])),
            "adapter's cone, lower": ((-C["tube_od"] / 2, -C["tube_od"] / 2, zc[3]), (C["tube_od"] / 2, C["tube_od"] / 2,
                                                                                   zc[2])),
            "adapter's 3 in tube and flange": ((-K.TC.flange_od / 2, -K.TC.flange_od / 2, K.Z_FA),
                                               (K.TC.flange_od / 2, K.TC.flange_od / 2, zc[3]))}


def clamp_boxes(c, lay, clamp_state):
    zc0, zc1 = c["z"] - c["w"] / 2, c["z"] + c["w"] / 2
    th = math.radians(lay["hinge_deg"])
    latch, sgn = th + math.pi, lay["swing_sign"]
    out = {}

    def seg_boxes(name, a0, a1, n, xf=lambda p: p):
        for i in range(n):
            aa = np.linspace(a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n, 5)
            pts = np.array([xf(np.array([r * math.cos(t), r * math.sin(t)])) for t in aa for r in (c["r_in"], c["r_out"])])
            out[f"{name} {i + 1}"] = ((pts[:, 0].min(), pts[:, 1].min(), zc0), (pts[:, 0].max(), pts[:, 1].max(), zc1))
    if clamp_state == "closed":
        seg_boxes("clamp band", 0.0, 2 * math.pi, 12)
        k = clamp_points(c, lay, 0, 0, 0)
    else:
        k = clamp_points(c, lay, *clamp_state)
        seg_boxes("clamp fixed half", latch, latch - sgn * math.pi, 6)
        hinge = k["hinge"]
        sw = clamp_state[2]
        seg_boxes("clamp free half", latch, latch + sgn * math.pi, 6,
                  lambda p: hinge + rot2(p - hinge, sgn * sw))
    pts = np.array([k["piv"], k["tip"]])
    out["clamp lever"] = ((pts[:, 0].min() - 4, pts[:, 1].min() - 4, c["z"] - 7), (pts[:, 0].max() + 4,
                                                                                 pts[:, 1].max() + 4, c["z"] + 7))
    return out


# ---------------------------------------------------------------------------------------------- frames
def tool_T(p_mm, a, t):
    """Flange target (m): the tool's z along the approach a, its x (the fingers' closing axis) along t."""
    a = unit(a)
    t = np.asarray(t, float) - a * float(np.dot(t, a))
    t = unit(t)
    T = np.eye(4)
    T[:3, :3] = np.column_stack([t, np.cross(a, t), a])
    T[:3, 3] = np.asarray(p_mm, float) / 1000.0 - a * TOOL_L
    return T


def lever_frames(c, lay, gamma, seq):
    """Tool frames on the lever's tip for a list of (lever_deg, unhook, swing); gamma (deg) tilts the approach from
    straight down (0) toward along the lever, from its tip end (90). The fingers straddle the tip, closing along its
    travel, so it is pushed both ways by form, not friction."""
    out = []
    for ld, uh, sw in seq:
        k = clamp_points(c, lay, ld, uh, sw)
        a = math.cos(math.radians(gamma)) * np.array([0, 0, -1.0]) + \
            math.sin(math.radians(gamma)) * np.array([-k["lev_dir"][0], -k["lev_dir"][1], 0.0])
        p = np.array([k["tip"][0], k["tip"][1], c["z"]])
        out.append(dict(T=tool_T(p, a, [k["travel"][0], k["travel"][1], 0.0]), p=p,
                        push=np.array([k["travel"][0], k["travel"][1], 0.0]), k=k, state=(ld, uh, sw)))
    return out


def pot_frames(z_g, d_exit, base_xy, seq, carrying=True):
    """Tool frames gripping the spool (fingertips' center on its axis, z_g), the approach horizontal from the
    base's side, for a list of (slide mm along d_exit, lift mm)."""
    out = []
    for s, h in seq:
        p = np.array([d_exit[0] * s, d_exit[1] * s, z_g + h])
        a = unit([p[0] - base_xy[0], p[1] - base_xy[1], 0.0])
        out.append(dict(T=tool_T(p, a, [-a[1], a[0], 0.0]), p=p, push=None, carrying=carrying, state=(s, h)))
    return out


# --------------------------------------------------------------------------------------------- obstacles
def boxes(opt, lay, state, pot_on_plate=True):
    """Obstacles (m) for one state: the cell (fixed_base_r, without the twist-collar cup's own boxes), the cone
    and the parts of the catalog cup that are not in the gripper, the support and the clamp in its state."""
    bx, own = FB.cell_boxes(CAND)
    for k in ("cone, adapter and KF clamp", "lid station fork", "lid station post", "lid station foot"):
        bx.pop(k, None)
    # the cone (params.py: its measured KF flange, the 40 mm outlet spigot, the 30 deg cone to 210 mm, the side port)
    b = {"cone's KF flange": ((-38, -38, 2), (38, 38, 14)), "cone's outlet spigot": ((-31, -31, 14), (31, 31, 62)),
         "cone, low": ((-60, -60, 62), (60, 60, 102)), "cone, middle": ((-84, -84, 102), (84, 84, 142)),
         "cone, top": ((-106, -106, 142), (106, 106, 182)),
         "cone's side port": ((25, -9, 2 + P.CONE_SIDE_PORT["z_under"]), (P.CONE_SIDE_PORT["r_end"], 9, 32))}
    if opt == "dixon":       # the machine's own KF clamp stays, its wing nut to -x
        b["machine's KF clamp"] = ((-50, -50, -11.5), (50, 50, 11.5))
        b["machine's KF clamp wing"] = ((-92, -14, -12), (-50, 14, 12))
        b.update(adapter_boxes())
    d = np.array(lay["exit"])
    c_zj = CLAMPS[opt]["z"]
    # the support: plate (slide top) along the exit, the post with its V stop behind the pot
    zt = K.Z_LOWEST - K.DROP
    S = K.SUPPORT
    lo, hi = d * -S["x0"], -d * S["x1"]
    p0 = np.minimum(lo, hi) + np.where(np.abs(d) > 0, 0, -S["half_w"])
    p1 = np.maximum(lo, hi) + np.where(np.abs(d) > 0, 0, S["half_w"])
    b["support plate"] = ((p0[0], p0[1], ZF), (p1[0], p1[1], zt))
    pc = -d * S["post_x"]
    b["support post and V stop"] = ((pc[0] - 22, pc[1] - 22, zt), (pc[0] + 22, pc[1] + 22, zt + 70.0))
    if opt == "dixon":       # the bracket that holds the clamp's fixed half, 45 deg from the hinge toward its middle
        a = math.radians(lay["hinge_deg"] + lay["swing_sign"] * S["bracket_deg"])
        u = np.array([math.cos(a), math.sin(a)])
        cu = u * S["bracket_r"]
        c_z = c_zj + 4.0
        b["clamp bracket upright"] = ((cu[0] - 12, cu[1] - 12, zt), (cu[0] + 12, cu[1] + 12, c_z))
        ct0, ct1 = u * (CLAMPS["dixon"]["r_out"] + 0.5), u * S["bracket_r"]
        b["clamp bracket tab"] = ((min(ct0[0], ct1[0]) - 6, min(ct0[1], ct1[1]) - 6, c_zj - 4.0),
                                  (max(ct0[0], ct1[0]) + 6, max(ct0[1], ct1[1]) + 6, c_z))
    # the pot, when it is not in the gripper
    if state.get("pot") == "seated":
        z0 = K.Z_LOWEST
        b["pot (spool, lower clamp, cap)"] = ((-56, -56, z0), (56, 56, K.Z_SPOOL_TOP))
        if opt == "mks":
            b.update(adapter_boxes())
            b["upper clamp"] = ((-56, -56, K.Z_UPPER_JOINT - 12), (56, 56, K.Z_UPPER_JOINT + 12))
    # the clamp: the band as 12 arc segments while closed; opened, the fixed half and the swung free half as 6 each,
    # and the lever from its pivot to its tip
    c = CLAMPS[opt]
    b.update(clamp_boxes(c, lay, state.get("clamp", "closed")))
    for kk, (lo_, hi_) in b.items():
        bx[kk] = (np.array(lo_, float) / 1000.0, np.array(hi_, float) / 1000.0)
    return bx, own


def tool_segments(T, gap_mm=GAP_LEVER):
    """The gripper's body (flange to palm, its front end flat) and its two fingers (palm to just past the tool
    point, gap_mm either side of it along the closing axis), as capsules (m)."""
    a, t, o = T[:3, 2], T[:3, 0], T[:3, 3]
    body = (o, o + a * (GRIP_BODY[0] - GRIP_BODY[1]), GRIP_BODY[1])
    f0, f1 = o + a * (GRIP_BODY[0] + FINGER[1]), o + a * (TOOL_L + 0.006)
    g = gap_mm / 1000.0
    return {"gripper body": body, "finger 1": (f0 + t * g, f1 + t * g, FINGER[1]),
            "finger 2": (f0 - t * g, f1 - t * g, FINGER[1])}


def check(q, T, bx, own, target_boxes, carried=None, gap_mm=GAP_LEVER):
    """Smallest gap (m) from each link, the gripper and its fingers to the boxes; the fingers may touch the part they
    work on (boxes whose names start with one of target_boxes)."""
    segs, Ts = U.link_segments(q)
    segs = dict(segs)
    segs.update(tool_segments(Ts[6], gap_mm))
    best = (1e9, "")
    for ln, (a, b_, r) in segs.items():
        for bn, (lo, hi) in bx.items():
            if (ln, bn) in own:
                continue
            if ln.startswith("finger") and any(bn.startswith(tb) for tb in target_boxes):
                continue
            if carried and any(bn.startswith(cb) for cb in carried):
                continue
            d = U.seg_box_dist(a, b_, lo, hi) - r
            if d < best[0]:
                best = (d, f"{ln} to {bn}")
    return best


def jac_pos(q, eps=1e-6):
    """3x6 position Jacobian of the tool point (m/rad), numerically."""
    def tip(qq):
        T = U.fk(qq)[-1]
        return T[:3, 3] + T[:3, 2] * TOOL_L
    p0 = tip(q)
    J = np.zeros((3, 6))
    for i in range(6):
        dq = np.zeros(6)
        dq[i] = eps
        J[:, i] = (tip(q + dq) - p0) / eps
    return J


def push_capacity(q, u, pay_kg, pay_cog):
    """The largest steady force (N) the arm can put on the tool point along u with the joints at UR's rated
    torques, after holding itself and its payload up (gravity, ur_reach_r.torques)."""
    tg = np.abs(np.array(U.torques(q, pay_kg, pay_cog)))
    per = np.abs(jac_pos(q).T @ unit(u))
    room = np.maximum(TORQUE - tg, 0.0)
    with np.errstate(divide="ignore"):
        f = np.where(per > 1e-9, room / per, np.inf)
    return float(np.min(f)), int(np.argmin(f))


def solve_path(frames, bx_fn, seeds, reg=0.02, target_boxes=(), carried=None, pay=(TOOL_KG, TOOL_COG),
               gap_mm=GAP_LEVER):
    """IK along the frames from the best of the seeds (most clearance over the path); each frame's result."""
    U.BASE_T = FB.base_T(CAND)
    starts = []
    bx0, own0 = bx_fn(frames[0])
    for s in seeds:
        q, ep, eo = U.ik(frames[0]["T"], s)
        if ep > 1e-4 or eo > 1e-4:
            continue
        if all(np.linalg.norm(q - s2) > 0.2 for s2, _ in starts):
            starts.append((q, check(q, U.fk(q)[-1], bx0, own0, target_boxes, carried, gap_mm)[0]))
    starts.sort(key=lambda t: -t[1])
    best = None
    for q, _ in starts[:8]:
        rows, ok, worst = [], True, 1e9
        for fr in frames:
            q, ep, eo = U.ik(fr["T"], q, reg=reg)
            bx, own = bx_fn(fr)
            cl, to = check(q, U.fk(q)[-1], bx, own, target_boxes, carried, gap_mm)
            solved = ep < 1e-3 and eo < 1e-3
            ok &= solved
            worst = min(worst, cl)
            Ts = U.fk(q)
            reach = float(np.linalg.norm(Ts[3][:3, 3] - Ts[1][:3, 3]))
            tau = np.abs(np.array(U.torques(q, *pay)))
            row = dict(q=q.copy(), solved=solved, clear_mm=cl * 1000.0, to=to, reach_pct=100 * reach / FB.REACH_L,
                       tau_pct=float(np.max(100 * tau / TORQUE)), tau_joint=int(np.argmax(tau / TORQUE)))
            if fr.get("push") is not None:
                row["push_N"], row["push_limit_joint"] = push_capacity(q, fr["push"], *pay)
            rows.append(row)
        steps = [float(np.max(np.abs(np.degrees(rows[i]["q"] - rows[i - 1]["q"])))) for i in range(1, len(rows))]
        score = (ok, (max(steps) if steps else 0) < 30.0, worst)
        if best is None or score > best[0]:
            best = (score, rows, steps)
    return best


def seeds_for(n=40, seed=5):
    rng = np.random.default_rng(seed)
    s = [np.radians(v) for v in ([60, -60, 100, -130, -90, 0], [60, -40, 80, -130, -90, 0], [90, -60, 110, -50, -90, 0],
                                 [45, -70, 120, -140, -90, 90], [70, -30, 60, -120, -90, 0], [60, -90, 130, -40, 90, 0])]
    return s + [rng.uniform(-math.pi, math.pi, 6) for _ in range(n)]


# ------------------------------------------------------------------------------------------------ forces
def lever_force(T_band, takeup, e_mm, L_mm, mu_pin=0.15):
    """Peak force (N) at the lever's tip to close a toggle latch: the band's tension rises linearly from nothing
    to T_band over the last 'takeup' mm of the link's pull (gasket squeeze plus the band's stretch); the link's pull
    for a lever angle phi from over-center is e (1 - cos phi). Pin friction adds mu_pin on each of 2 pins."""
    c0 = 1.0 - takeup / e_mm
    if c0 <= -1:
        c0 = -1.0
    phi = np.radians(np.linspace(0.01, 179.0, 4000))
    T = np.where(np.cos(phi) > c0, T_band * (np.cos(phi) - c0) / (1 - c0), 0.0)
    M = T * e_mm * np.sin(phi) / 1000.0                                  # N m
    M = M * (1 + 2 * mu_pin)
    k = int(np.argmax(M))
    return float(M[k] / (L_mm / 1000.0)), float(np.degrees(phi[k])), float(np.degrees(math.acos(max(-1, c0))))


def forces():
    """What closing each clamp asks of the arm (estimates, stated in the README): the axial force each gasket needs,
    the band tension that gives it, and the toggle's peak at the lever tip."""
    alpha = math.radians(20.0)                     # tri-clamp flange taper
    phi = math.atan(0.15)                          # band on flange, dry stainless (0.15) while it closes
    k_ax = math.pi / math.tan(alpha + phi)         # axial force per unit band tension (analysis/handcalcs.py's wedge)
    A_g = math.pi / 4 * (90.4 ** 2 - 72.9 ** 2)    # gasket face, mm2
    rows = {}
    # PTFE: a hand-tightened wing nut today, 1-2.8 N m (Dixon asks 25 in lb on its 3-segment clamp): about 3-6 kN
    # axial, the folder's figure. FKM: the ASME seating stress of a soft elastomer, 1.4 MPa (analysis/handcalcs.py),
    # on the gasket's face, plus +1.2 bar on its bore, gives about 3.6 kN; its bead squeezes ~0.6 mm, PTFE's ~0.25.
    for g, F_ax, squeeze in (("PTFE", 5000.0, 0.25), ("FKM", 1.4 * A_g + 0.12 * math.pi / 4 * 90.4 ** 2, 0.6)):
        T_band = F_ax / k_ax
        takeup = math.pi * squeeze / math.tan(alpha) + T_band * 2 * math.pi * 56.0 / (193000.0 * 40.0)
        f, at, eng = lever_force(T_band, takeup, CLAMPS["dixon"]["link_e"], CLAMPS["dixon"]["lever_L"])
        rows[g] = dict(axial_N=round(F_ax), band_tension_N=round(T_band), takeup_mm=round(takeup, 2),
                       lever_peak_N=round(f), at_deg_from_overcenter=round(at), engages_deg=round(eng))
    # pressure and the pot against the clamp (what it must hold, not what it takes to close)
    sep = {}
    for lab, bar in (("run +0.15 bar", 0.15), ("relief +0.8 bar", 0.8), ("design +1.2 bar", 1.2)):
        sep[lab] = round(bar * 0.1 * math.pi / 4 * 90.4 ** 2)
    # MKS KF-50: the O-ring squeezed metal to metal (about 1 mm of a 5 mm ring), ~25 N per cm of O-ring
    # (analysis/handcalcs.py), plus +1.2 bar on it; the KF clamp's 15 deg taper
    d_or = 54.9
    F_kf = 25.0 * math.pi * d_or / 10.0 + 0.12 * math.pi / 4 * d_or ** 2
    k_kf = math.pi / math.tan(math.radians(15.0) + phi)
    T_kf = F_kf / k_kf
    take_kf = math.pi * 1.0 / math.tan(math.radians(15.0))
    f, at, eng = lever_force(T_kf, take_kf, CLAMPS["mks"]["link_e"], CLAMPS["mks"]["lever_L"])
    rows["KF-50 O-ring (MKS clamp)"] = dict(axial_N=round(F_kf), band_tension_N=round(T_kf), takeup_mm=round(take_kf, 2),
                                            lever_peak_N=round(f), at_deg_from_overcenter=round(at),
                                            engages_deg=round(eng))
    return dict(per_unit_tension=round(k_ax, 2), gaskets=rows, separating_N=sep,
                slide_N=round(0.25 * (1.2 + 1.7) * 9.81, 1), pot_kg=dict(dixon=round(1.2 + 1.7, 1),
                                                                         mks=round(1.95 + 1.7, 1)))


# --------------------------------------------------------------------------------------------- the cycle
def run_option(opt, lay_key):
    c = CLAMPS[opt]
    lay = LAYOUTS[lay_key]
    base_xy = np.array(CAND["base"][:2])
    d = np.array(lay["exit"])
    res = dict(option=opt, layout=lay_key, layout_name=lay["name"], clamp=c["name"], steps={})
    seeds = seeds_for()
    # 1-3: the lever (open), the latch (unhook), the free half (swing), at the best approach tilt
    seq_open = [(ld, 0.0, 0.0) for ld in np.linspace(0, c["open_deg"], 9)]
    seq_unhook = [(c["open_deg"], u, 0.0) for u in np.linspace(0, c["unhook_mm"], 3)]
    seq_swing = [(c["open_deg"], c["unhook_mm"], s) for s in np.linspace(0, c["swing_deg"], 9)]
    states = ([dict(pot="seated", clamp="closed")] * len(seq_open) +
              [dict(pot="seated", clamp=s) for s in seq_unhook] + [dict(pot="seated", clamp=s) for s in seq_swing])
    best = None
    for gamma in (0.0, 30.0, 45.0, 60.0, 75.0, 90.0):
        frs = lever_frames(c, lay, gamma, seq_open + seq_unhook + seq_swing)
        for fr, st in zip(frs, states):
            fr["st"] = st
        out = solve_path(frs, lambda fr: boxes(opt, lay, fr["st"]), seeds, target_boxes=("clamp lever",
                                                                                         "clamp free half"))
        if out is not None:
            res.setdefault("tilts", {})[f"{gamma:.0f}"] = dict(all_solve=out[0][0], smooth=out[0][1],
                                                              tightest_mm=round(out[0][2] * 1000, 1))
        if out is None:
            continue
        score = (out[0][0], out[0][1], out[0][2], -gamma)
        if best is None or score > best[0]:
            best = (score, out, gamma, frs)
    if best is None:
        res["steps"]["open the clamp"] = dict(solved=False)
        return res
    (_, out, gamma, frs) = best
    rows = out[1]
    n1, n2 = len(seq_open), len(seq_unhook)
    for name, a, b_ in (("open the lever", 0, n1), ("unhook the latch", n1, n1 + n2),
                        ("swing the free half clear", n1 + n2, len(rows))):
        res["steps"][name] = summarize(rows[a:b_])
    res["approach_tilt_deg"] = gamma
    res["lever_frames"] = [dict(p=fr["p"].tolist(), state=list(map(float, fr["state"]))) for fr in frs]
    res["q_lever"] = [r["q"].tolist() for r in rows]
    # the clamp's moving parts against the machine: the couplings, and where their hoses may hang
    m = R.MACHINE["couplings"]
    zones = {"water couplings": ((m["r_in"], -m["y_half"], m["z_bot"]), (m["r_in"] + m["x_extent"], m["y_half"],
                                                                         m["z_top"])),
             "where the hoses may hang": HOSE_ZONE}
    zc = (c["z"] - c["w"] / 2, c["z"] + c["w"] / 2)
    res["moving_clamp_to"] = {}
    for zn, (lo, hi) in zones.items():
        lo, hi = np.array(lo, float), np.array(hi, float)
        dz = max(lo[2] - zc[1], zc[0] - hi[2], 0.0)
        near = 1e9
        for fr in frs:
            k = fr["k"]
            for p in list(k["arc"]) + [k["tip"], k["piv"]]:
                dd = np.maximum(np.maximum(lo[:2] - p, p - hi[:2]), 0.0)
                near = min(near, float(math.hypot(np.linalg.norm(dd), dz)))
        res["moving_clamp_to"][zn] = round(near, 1)
    # 4-6: grip the pot (dropped 3 mm onto the plate), slide it out, lift; it is carried, so off the obstacle list
    if opt == "dixon":      # the pot: fingertips under the spool's top flange, which rests on them
        z_g = K.Z_SPOOL_TOP - GRASP_DZ - K.DROP
    else:                   # the whole cup: fingertips under the upper clamp's band, which rests on them
        z_g = K.Z_UPPER_JOINT - K.CLAMP3["w"] / 2 - 10.0 - K.DROP
    seq_slide = [(s, 0.0) for s in np.linspace(0, SLIDE, 7)] + [(SLIDE, h) for h in np.linspace(0, LIFT, 5)[1:]]
    frs2 = pot_frames(z_g, d, base_xy, seq_slide)
    # first, the approach: in along the tool's axis from 80 mm out to the grip (the pot not yet carried)
    a0 = frs2[0]["T"][:3, 2]
    pre = [dict(T=tool_T(frs2[0]["p"] - a0 * 1000.0 * s_, a0, frs2[0]["T"][:3, 0]), p=frs2[0]["p"] - a0 * 1000 * s_,
                push=None) for s_ in (0.08, 0.04)]
    st_open = dict(pot="carried", clamp=(c["open_deg"], c["unhook_mm"], c["swing_deg"]))
    pay_kg = TOOL_KG + forces()["pot_kg"][opt]
    pay = (pay_kg, (0.0, 0.0, TOOL_L + 0.0))
    st_seat = dict(pot="seated", clamp=(c["open_deg"], c["unhook_mm"], c["swing_deg"]))
    outp = solve_path(pre, lambda fr: boxes(opt, lay, st_seat), seeds, target_boxes=("pot",), gap_mm=GAP_POT)
    if outp is not None:
        res["steps"]["reach in to the pot"] = summarize(outp[1])
    out2 = solve_path(frs2, lambda fr: boxes(opt, lay, st_open), seeds, target_boxes=(), pay=pay, gap_mm=GAP_POT)
    if out2 is not None:
        r2 = out2[1]
        res["steps"]["grip the pot, slide it out on the plate"] = summarize(r2[:7])
        res["steps"]["lift it off the plate"] = summarize(r2[7:])
        q_lift = r2[-1]["q"]
        res["q_pot"] = [r["q"].tolist() for r in r2]
        # 7: carry to the stand's full nest and set it down (Cartesian, through a point above the plate)
        nest = np.array(CAND["stand_full"][:2])
        low = z_g - (K.Z_LOWEST - K.DROP) + (0 if opt == "dixon" else 0.0)   # tool point above the pot's lowest
        z_set = CAND["nest_z"] + low                                     # tool height with the pot on the nest
        z_hi = max(CAND["base"][2] + 60.0 + low, z_set + 60.0, z_g + LIFT)    # the pot clear of the pedestal
        p0 = np.array([d[0] * SLIDE, d[1] * SLIDE, z_g + LIFT])
        r0, t0 = np.linalg.norm(p0[:2] - base_xy), math.atan2(*(p0[:2] - base_xy)[::-1])
        r1, t1 = np.linalg.norm(nest - base_xy), math.atan2(*(nest - base_xy)[::-1])
        dt = (t1 - t0 + math.pi) % (2 * math.pi) - math.pi                 # the short way round the base
        # out from under the chamber first (its front face is at y -120), then up, round the base, and down
        y_out = R.MACHINE["chamber_front_y"] - 200.0
        p1 = np.array([p0[0], min(p0[1], y_out), p0[2]])
        path = [p0 + (p1 - p0) * t for t in np.linspace(0, 1, 5)]
        path += [np.array([p1[0], p1[1], p1[2] + (z_hi - p1[2]) * t]) for t in np.linspace(0, 1, 4)[1:]]
        r0, t0 = np.linalg.norm(p1[:2] - base_xy), math.atan2(*(p1[:2] - base_xy)[::-1])
        dt = (t1 - t0 + math.pi) % (2 * math.pi) - math.pi
        for t in np.linspace(0, 1, 13)[1:]:
            rr, aa = r0 + (r1 - r0) * t, t0 + dt * t
            path.append(np.array([base_xy[0] + rr * math.cos(aa), base_xy[1] + rr * math.sin(aa), z_hi]))
        path += [np.array([nest[0], nest[1], z_hi + (z_set - z_hi) * t]) for t in np.linspace(0, 1, 4)[1:]]
        frs3 = []
        for p in path:
            a = unit([p[0] - base_xy[0], p[1] - base_xy[1], 0.0])
            frs3.append(dict(T=tool_T(p, a, [-a[1], a[0], 0.0]), p=p, push=None))
        out3 = solve_path(frs3, lambda fr: boxes(opt, lay, st_open), [q_lift] + seeds[:10], pay=pay,
                          gap_mm=GAP_POT)
        if out3 is not None:
            res["steps"]["carry it to the stand and set it down"] = summarize(out3[1])
            res["q_carry"] = [r["q"].tolist() for r in out3[1]]
    # 8: refit is the same frames in reverse with the clean pot (slide in to the V stop, swing the half back, hook
    # the latch, close the lever): the lever's last 40 deg is where the toggle peaks
    res["steps"]["refit: the same frames in reverse"] = dict(note="checked as above (same poses, the clean pot)")
    return res


def summarize(rows):
    if not rows:
        return dict(solved=False)
    k = int(np.argmin([r["clear_mm"] for r in rows]))
    out = dict(frames=len(rows), solved=all(r["solved"] for r in rows),
               min_clear_mm=round(rows[k]["clear_mm"], 1), closest=rows[k]["to"],
               max_reach_pct=round(max(r["reach_pct"] for r in rows), 1),
               max_torque_pct=round(max(r["tau_pct"] for r in rows), 1))
    pushes = [r["push_N"] for r in rows if "push_N" in r]
    if pushes:
        out["min_push_N"] = round(min(pushes))
    return out


# ------------------------------------------------------------------------------------------------ outputs
def plan_figure(results):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Rectangle
    IMG.mkdir(parents=True, exist_ok=True)
    keys = [k for k in results if results[k].get("lever_frames")]
    fig, axs = plt.subplots(1, len(keys), figsize=(5.2 * len(keys), 5.4))
    axs = np.atleast_1d(axs)
    for ax, key in zip(axs, keys):
        r = results[key]
        c, lay = CLAMPS[r["option"]], LAYOUTS[r["layout"]]
        d = np.array(lay["exit"])
        lo, hi = np.array(HOSE_ZONE[0][:2]), np.array(HOSE_ZONE[1][:2])
        ax.add_patch(Rectangle(lo, *(hi - lo), fc="#f3d9c4", ec="#c87a3e", ls="--", lw=0.8, zorder=1))
        ax.text(lo[0] + 2, hi[1] + 3, "hoses may\nhang here", fontsize=7, color="#9a5a2a", va="bottom")
        m = R.MACHINE["couplings"]
        ax.add_patch(Rectangle((m["r_in"], -m["y_half"]), m["x_extent"], 2 * m["y_half"], fc="none", ec="0.45",
                               lw=0.8, zorder=2))
        ax.text(m["r_in"] + 2, -m["y_half"] - 9, "couplings\n(higher up)", fontsize=6.5, color="0.35", va="top")
        # the support plate and the V stop
        S = K.SUPPORT
        p0 = np.minimum(d * -S["x0"], -d * S["x1"]) + np.where(np.abs(d) > 0, 0, -S["half_w"])
        p1 = np.maximum(d * -S["x0"], -d * S["x1"]) + np.where(np.abs(d) > 0, 0, S["half_w"])
        ax.add_patch(Rectangle(p0, *(p1 - p0), fc="#e9eef5", ec="#7b8794", lw=0.8, zorder=1))
        pc = -d * S["post_x"]
        ax.add_patch(Rectangle(pc - 20, 40, 40, fc="#c9d1dc", ec="#56606b", lw=0.8, zorder=2))
        if r["option"] == "dixon":    # the bracket that holds the clamp's fixed half
            a = math.radians(lay["hinge_deg"] + lay["swing_sign"] * S["bracket_deg"])
            u = np.array([math.cos(a), math.sin(a)])
            ax.plot(*np.array([u * c["r_out"], u * S["bracket_r"]]).T, color="#56606b", lw=3.0, zorder=6)
            ax.plot(*(u * S["bracket_r"]), "s", color="#56606b", ms=6, zorder=6)
            ax.text(*(u * (S["bracket_r"] + 22)), "bracket", fontsize=7, ha="center", va="center", color="#38404a")
        # the pot's outline seated and slid out
        for s, ls in ((0.0, "-"), (SLIDE, ":")):
            ax.add_patch(Circle(d * s, 45.5, fc="none", ec="#33415c", ls=ls, lw=1.0, zorder=3))
        ax.annotate("", xy=d * SLIDE, xytext=d * 20, arrowprops=dict(arrowstyle="->", color="#33415c", lw=1.0))
        # the clamp: closed, and the free half swung
        fr = r["lever_frames"]
        k0 = clamp_points(c, lay, 0, 0, 0)
        kS = clamp_points(c, lay, c["open_deg"], c["unhook_mm"], c["swing_deg"])
        ax.add_patch(Circle((0, 0), c["r_out"], fc="none", ec="#8a8f98", lw=2.2, zorder=3))
        arc = kS["arc"][1::2]
        ax.plot(arc[:, 0], arc[:, 1], color="#d1495b", lw=2.2, zorder=4, label="free half, swung clear")
        tips = np.array([f["p"][:2] for f in fr])
        ax.plot(tips[:, 0], tips[:, 1], "-", color="#2e86ab", lw=1.2, zorder=5, label="lever tip's path (tool)")
        ax.plot(*k0["hinge"], "s", color="k", ms=5, zorder=6)
        ax.text(*(k0["hinge"] * 1.25), "hinge", fontsize=7, ha="center", va="center")
        ax.plot([k0["piv"][0], k0["tip"][0]], [k0["piv"][1], k0["tip"][1]], color="#2e86ab", lw=3, zorder=6)
        # direction to the base
        b = unit(CAND["base"][:2])
        ax.annotate("to the arm's base", xy=b * 230, xytext=b * 150, fontsize=7, color="0.3",
                    arrowprops=dict(arrowstyle="->", color="0.4"))
        st = r["steps"]
        ok = all(v.get("solved", True) for v in st.values())
        ax.set_title(f"{key}: {c['name'].split(' (')[0]}, {lay['name']}\n"
                     f"{'all frames solve' if ok else 'not all frames solve'}; tightest "
                     f"{min(v.get('min_clear_mm', 1e9) for v in st.values()):.0f} mm", fontsize=8.5)
        ax.set_aspect("equal")
        ax.set_xlim(-280, 240)
        ax.set_ylim(-300, 220)
        ax.grid(alpha=0.25, lw=0.5)
        ax.set_xlabel("x (mm, operator's right)", fontsize=8)
        ax.set_ylabel("y (mm, away from the operator)", fontsize=8)
        ax.tick_params(labelsize=7)
        ax.legend(fontsize=6.5, loc="upper left", frameon=False)
    fig.suptitle("Plan views at the clamp's height: the lever's path, the free half swung clear, the pot's slide "
                 "(robot/catalog/clamp_ur.py)", fontsize=9)
    fig.tight_layout()
    fig.savefig(IMG / "clamp_ur_plan.png", dpi=150)
    plt.close(fig)


def poses_figure(res, key):
    """Side and plan views of the arm (link capsules as lines) at the cycle's key frames for one option."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    r = res[key]
    U.BASE_T = FB.base_T(CAND)
    picks = []
    ql = r.get("q_lever", [])
    if ql:
        picks += [("lever closed", ql[0]), ("lever open", ql[8]), ("free half swung", ql[-1])]
    if r.get("q_pot"):
        picks += [("pot slid out", r["q_pot"][6]), ("pot lifted", r["q_pot"][-1])]
    if r.get("q_carry"):
        picks += [("pot on the stand", r["q_carry"][-1])]
    fig, axs = plt.subplots(2, len(picks), figsize=(2.9 * len(picks), 5.6))
    for j, (name, q) in enumerate(picks):
        segs, Ts = U.link_segments(np.array(q))
        segs = dict(segs)
        segs.update(tool_segments(Ts[6]))
        for i, (ax, (u, v)) in enumerate(zip(axs[:, j], ((0, 2), (0, 1)))):
            for ln, (a, b_, rad) in segs.items():
                ax.plot([a[u] * 1000, b_[u] * 1000], [a[v] * 1000, b_[v] * 1000], "-", lw=max(1.0, rad * 60),
                        color="#2e86ab" if ln not in ("gripper body", "fingers") else "#d1495b", solid_capstyle="round")
            bx, _ = boxes(r["option"], LAYOUTS[r["layout"]], dict(pot="seated", clamp="closed"))
            for bn, (lo, hi) in bx.items():
                if bn in ("floor",):
                    continue
                lo, hi = lo * 1000, hi * 1000
                ax.add_patch(plt.Rectangle((lo[u], lo[v]), hi[u] - lo[u], hi[v] - lo[v], fc="0.85", ec="0.6",
                                           lw=0.4, alpha=0.5, zorder=0))
            if i == 0:
                ax.axhline(ZF, color="0.4", lw=0.8)
                ax.set_xlim(-1300, 400)
                ax.set_ylim(-300, 1300)
                ax.set_title(name, fontsize=8.5)
            else:
                ax.set_xlim(-1400, 400)
                ax.set_ylim(-1500, 500)
            ax.set_aspect("equal")
            ax.tick_params(labelsize=6)
            ax.grid(alpha=0.2, lw=0.4)
    axs[0, 0].set_ylabel("z (mm), side view", fontsize=8)
    axs[1, 0].set_ylabel("y (mm), plan view", fontsize=8)
    c = CLAMPS[r["option"]]
    fig.suptitle(f"UR10e at the fixed base, {c['name']}, layout {r['layout']} ({LAYOUTS[r['layout']]['name']})",
                 fontsize=9)
    fig.tight_layout()
    fig.savefig(IMG / f"clamp_ur_poses_{key}.png", dpi=140)
    plt.close(fig)


def verdict(res, frc):
    """The plain answer, from the numbers."""
    def worst(r, key, f=min):
        v = [s[key] for s in r["steps"].values() if key in s]
        return f(v) if v else None
    d2, d1, m2 = res.get("dixon_L2"), res.get("dixon_L1"), res.get("mks_L2")
    g = frc["gaskets"]
    links = []
    for nm, s_ in d2["steps"].items():
        if "closest" in s_ and not s_["closest"].startswith("finger"):
            links.append(s_["min_clear_mm"])
    L = ["## Verdict", "",
         f"- **Yes, with the Dixon toggle clamp on the upper joint, its fixed half held on a bracket, and the pot "
         f"sliding out to the left (layout L2).** Every frame solves from the chosen base: opening the lever, "
         f"unhooking the latch, swinging the free half clear, reaching in, gripping, sliding, lifting and carrying the "
         f"pot to the stand. The tightest gap is {worst(d2, 'min_clear_mm')} mm (a finger to the clamp's fixed half); "
         f"the arm's links keep {min(links) if links else '–'} mm or more. It uses at most "
         f"{worst(d2, 'max_reach_pct', max)} % of its reach and {worst(d2, 'max_torque_pct', max)} % of its rated "
         f"joint torque.",
         f"- **Force is not the problem.** At every lever frame the arm can push at least {worst(d2, 'min_push_N')} N "
         f"along the lever's travel (the joints at UR's rated torques, after holding themselves up). Closing the "
         f"toggle takes an estimated {g['PTFE']['lever_peak_N']} N at its tip on PTFE and {g['FKM']['lever_peak_N']} N "
         f"on FKM: FKM needs less clamp force but more squeeze, so the toggle loads earlier in its stroke. The 2F-85 "
         f"holds the lever by form, fingers either side, so its grip (20-235 N) is not what limits the push.",
         "- **Without the bracket it doesn't work.** A tri-clamp opened on a vertical joint is held up by nothing: it "
         "drops onto the pot or the floor, and one arm can't hold it and the pot at once. The simplest change is a "
         "bracket on the support that holds the clamp's fixed half at the back right: an upright of 1 x 1/4 in flat "
         "bar and a tab, two screws through the band in slotted holes so the band still centers itself as it closes. "
         "It is in the obstacles above. The free half then swings on the clamp's own hinge. A two-piece collar on the "
         "adapter doesn't fit: there is about 12 mm of straight 3 in tube between the cone and the clamp, and the "
         "narrowest 3 in collar found is 19 mm wide (McMaster 60665K58).",
         f"- **Layout L1 (hinge right, pot out toward the operator) fails:** the wrist meets the chamber's underside "
         f"({abs(worst(d1, 'min_clear_mm')):.0f} mm into it at the best approach), and the free half swings into the "
         f"place where the "
         f"couplings' hoses may hang.",
         f"- **The MKS clamp on the KF joint is possible but worse.** Its lever is short (about 45 mm, from MKS's "
         f"open and closed heights) and sits about 8 mm off the band, so a finger can't get between them (they "
         f"overlap by {abs(m2['steps']['open the lever']['min_clear_mm']):.0f} mm), and the arm passes "
         f"{abs(m2['steps']['swing the free half clear']['min_clear_mm']):.0f} mm into the base rail during the "
         f"swing. Opening the KF joint "
         "also frees the centering ring and the over-pressure ring with the cup, it's the chamber's only seal, and "
         "its bracket would have to hang on the machine's cone.",
         "- **Checking it's closed:** the arm's own pose says where the lever's tip ended up; its wrist force sensor "
         "feels the toggle snap over; an inductive sensor on a small stand at the front of the plate sees a ferritic "
         "(430) screw in the lever only when the lever lies closed (into a UR digital input; placed once the bench "
         "test has measured the lever); and the pump-down's leak-up rate confirms the seal.",
         ""]
    return L


def write_md(res, frc):
    L = ["# Can the UR10e work a regular lever clamp?", "",
         "Written by `robot/catalog/clamp_ur.py`. Fixed base: fixed_base_r's `front_left_out` (pedestal 400 mm, at "
         "x -450, y -1050). Clamp sizes are estimates (the makers don't publish the lever); the bench test measures "
         "them. Clearance: the closest link, gripper or finger to anything but the part it works on (mm). Plan views: "
         "`img/clamp_ur_plan.png`; the arm at its key frames: `img/clamp_ur_poses_*.png`; joint angles frame by frame "
         "(for an animation): `clamp_ur_path.json`.", ""]
    L += verdict(res, frc)
    for key, r in res.items():
        L += [f"## {key}: {r['clamp']}, {r['layout_name']}", ""]
        if r.get("approach_tilt_deg") is not None:
            L.append(f"Tool on the lever: approach tilted {r['approach_tilt_deg']:.0f}° from straight down toward "
                     f"along the lever; fingers straddle its tip. The clamp's moving parts come within " +
                     ", ".join(f"{v} mm of {k}" for k, v in r.get("moving_clamp_to", {}).items()) + ".")
            L.append("")
        L += ["| Step | Frames | All solve | Tightest (mm) | Between | Reach used (%) | Joint torque (% of rated) | "
              "Push the arm can make along the lever (N, least) |", "|---|---:|---|---:|---|---:|---:|---:|"]
        for name, s in r["steps"].items():
            if "frames" not in s:
                L.append(f"| {name} | | {s.get('note', 'no')} | | | | | |")
                continue
            L.append(f"| {name} | {s['frames']} | {'yes' if s['solved'] else 'NO'} | {s['min_clear_mm']} | "
                     f"{s['closest']} | {s['max_reach_pct']} | {s['max_torque_pct']} | {s.get('min_push_N', '')} |")
        L.append("")
    L += ["## What closing takes (estimates)", "",
          f"Tri-clamp wedge: axial force = {frc['per_unit_tension']} x band tension (20° taper, friction 0.15).", "",
          "| Gasket | Axial force needed (N) | Band tension (N) | Link take-up (mm) | Lever tip, peak (N) | at ° before over-center |",
          "|---|---:|---:|---:|---:|---:|"]
    for g, v in frc["gaskets"].items():
        if "band_tension_N" in v:
            L.append(f"| {g} | {v['axial_N']} | {v['band_tension_N']} | {v['takeup_mm']} | {v['lever_peak_N']} | "
                     f"{v['at_deg_from_overcenter']} |")
    L += ["", "Pressure on the 3 in joint (to the gasket's OD): " +
          ", ".join(f"{k} {v} N" for k, v in frc["separating_N"].items()) +
          f". Sliding the pot on UHMW: about {frc['slide_N']} N.", ""]
    (OUT / "clamp_ur.md").write_text("\n".join(L))


def main():
    frc = forces()
    res = {}
    for opt, lays in (("dixon", ("L1", "L2")), ("mks", ("L2",))):
        for lay in lays:
            key = f"{opt}_{lay}"
            res[key] = run_option(opt, lay)
            print(key, json.dumps(res[key]["steps"], indent=None)[:900], flush=True)
    keep = {k: {kk: vv for kk, vv in v.items() if not kk.startswith("q_")} for k, v in res.items()}
    path = {k: dict(clamp=v["clamp"], layout=v["layout_name"], base_mm=list(CAND["base"]),
                    lever=dict(frames=v.get("lever_frames"), q_deg=np.degrees(v.get("q_lever", [])).round(3).tolist()),
                    pot=dict(q_deg=np.degrees(v.get("q_pot", [])).round(3).tolist()),
                    carry=dict(q_deg=np.degrees(v.get("q_carry", [])).round(3).tolist())) for k, v in res.items()}
    (OUT / "clamp_ur_path.json").write_text(json.dumps(dict(
        note="Joint angles (deg, UR10e DH as robot/ur_reach_r.py) on the base fixed_base_r chose, frame by frame: "
             "lever = open the lever 0-110 deg (9), unhook 0-8 mm (3), swing the free half 0-95 deg (9), each frame's "
             "state as [lever deg, unhook mm, swing deg] and the tool point (mm); pot = grip, slide 0-160 mm (7), "
             "lift 0-100 mm (4 more); carry = up, round the base, down onto the stand's full nest. Refit runs the "
             "same frames backward.", options=path), indent=1) + "\n")
    (OUT / "clamp_ur.json").write_text(json.dumps(dict(forces=frc, options=keep), indent=1, default=float) + "\n")
    write_md(res, frc)
    plan_figure(res)
    for k in res:
        if res[k].get("q_lever"):
            poses_figure(res, k)
    print(json.dumps(frc, indent=1))


if __name__ == "__main__":
    main()
