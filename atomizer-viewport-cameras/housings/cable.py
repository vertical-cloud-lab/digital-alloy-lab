#!/usr/bin/env python3
"""The top unit's camera cable (#147): where it runs, and whether Raspberry Pi's own 500 mm cable reaches.

The cable runs from the Pi 5's CAM/DISP 0 port (the screen's cable is in CAM/DISP 1, as on the melt chamber Pi in the
22 Dec photos), out through the top of the screen box, across to the arm's rod just short of its clamp, along the top of
the rod, and over the camera pod's lid into the Camera Module 3. Its center line is a polyline in world coordinates (the
machine model's, mm, z up from the floor, the operator at -y), each stretch named; every corner is rounded to a gentle
bend (BEND_R) where the stretches either side leave room, and the tighter ones are listed.

    python cable.py         # prints the stretches, the total and what is left of 500 mm; writes exports/cable.json

The Pi's port comes from the screen box (housings.t5_box and t5_layout): the 5 in Touch Display 2 lies sideways in the
door casing's bezel, and the Pi 5 sits on the display's stand-offs with its USB-C end toward the display's own
connector, as in the 22 Dec photos, its HDMI edge up and its USB and Ethernet at the right. CAM/DISP 0 is a vertical
socket 53.5 to 56.4 mm from the Pi's USB-C end and 0.7 to 16 mm in from its HDMI edge (Raspberry Pi's drawing of the
Pi 5), so the ribbon leaves it square to the board, toward the box's back, on edge; it turns flat on its way up to the
slot in the box's top.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

import housings as H

HERE = Path(__file__).resolve().parent

CABLE = 500.0           # Raspberry Pi Camera Cable Standard - Mini, 500 mm: the longest Raspberry Pi makes for the Pi 5
IN_PI, IN_CAM = 4.0, 5.0     # how far each end goes into its connector (est.): 22-way 0.5 mm at the Pi, 15-way 1 mm
BEND_R = 5.0            # a gentle bend: 5 mm inside radius or more (est.; Raspberry Pi gives none, only "don't fold")
AIM_SLACK = 30.0        # spare length in the loop between the rod and the box, so the arm can be re-aimed (est.)

# The screen box (housings.t5_box: the 5 in Touch Display 2, landscape, in the door casing's bezel, the Pi 5 on the
# display's stand-offs, its HDMI edge up and its USB and Ethernet at the right). Box frame: origin at the rim's center
# (the bezel's back face), x to the operator's right, y up, z toward the operator; the box's back wall is at
# z = -H.T5_DEPTH (27 since the Active Cooler was drawn in, 23 Dec).
BOX_OH = H.TD2_5["h"] + 2 * H.FIT + 2 * H.D_BORDER        # the box's outside height: its top at y = BOX_OH / 2
SLOT_Z = H.T5_CAM_SLOT_Z     # the slot in the box's top wall over CAM/DISP 0, this far behind the rim


def cam0_top() -> np.ndarray:
    """The top of the Pi's CAM/DISP 0 socket, in the box frame: a vertical socket, so the ribbon leaves it square to
    the board, toward the box's back."""
    (x0, y0, z0), (x1, y1, z1) = H.t5_layout()["cam0"]
    return np.array([(x0 + x1) / 2, (y0 + y1) / 2, min(z0, z1)])


def in_box(exit: str) -> list[np.ndarray]:
    """The cable from CAM/DISP 0 to where it leaves the box, in the box frame. "top": 2.5 mm straight out of the
    socket, then up and back to a slot in the top wall over the socket, making its quarter twist on the way (the socket
    holds it on edge; it leaves the top flat). "back": straight out through the back wall, then up the box's back to
    its top edge; kept for comparison only, since the box has no slot there any more (the Active Cooler's intake grille
    is beside it, and a slot would let the box's warm air out next to it)."""
    c = cam0_top()
    p1 = c + np.array([0.0, 0.0, -2.5])
    if exit == "top":
        return [c, p1, np.array([c[0], BOX_OH / 2 - H.WALL - 4.0, SLOT_Z]), np.array([c[0], BOX_OH / 2 + 1.5, SLOT_Z])]
    zb = -H.T5_DEPTH - 3.0
    return [c, np.array([c[0], c[1], zb]), np.array([c[0], BOX_OH / 2 + 1.5, zb])]


def box_frame(g: dict, shift=(0.0, 0.0)) -> np.ndarray:
    """The box frame's placement in world coordinates (housings.t5_place, plus the base's position), moved by shift
    (x, y) on the cabinet top."""
    m = H.t5_place(g).copy()
    m[:3, 3] += g["base"] + np.array([shift[0], shift[1], 0.0])
    return m


def to_world(frame: np.ndarray, pts) -> list[np.ndarray]:
    return [frame[:3, :3] @ np.asarray(p, float) + frame[:3, 3] for p in pts]


def pod_path(g: dict, flip: bool) -> list[np.ndarray]:
    """From the Camera Module 3's connector, out over the pod's lid and down onto the rod's top, in the pod's frame
    (board front face at z = 0, +y along the rod, +z out of the lid)."""
    s = 1.0 if flip else -1.0                               # the connector's edge: toward the rod when turned over
    rod_top = ROD_TOP                                       # the cable, lying on the rod
    sock = H.POD_SOCK_TOP if flip else (-2.5 + H.POD_OW / 2 + 21.5)
    return [np.array([0.0, s * 14.54, 2.25]), np.array([0.0, s * 15.2, 2.25]), np.array([0.0, s * 15.2, 8.0]),
            np.array([0.0, sock + 4.0, 8.0]), np.array([0.0, sock + 16.0, rod_top])]


ROD_TOP = H.T_SOCK_Z + H.T_ROD[0] / 2 + 1.6        # the cable's center line on the rod's top, in the pod's frame (z)
CLAMP_R = 10.0                                     # the arm's clamp round the rod (housings.top_unit draws it 20 across)


def clamp_front(g: dict) -> float:
    """The clamp's front end along the rod, in the pod's frame (y)."""
    s0 = H.POD_SOCK_TOP + 0.7 - H.T_ROD_IN
    return s0 + H.T_ROD[1] - H.T_GRIP - 11.0


def rod_leave(g: dict) -> float:
    """Where the cable leaves the rod, in the pod's frame (y): 8 mm short of the clamp's front end."""
    return clamp_front(g) - 8.0


def past_clamp(g: dict) -> np.ndarray:
    """The cable's way past the clamp, in the pod's frame: under it and on the box's side (+x), clear of its 20 mm
    body (the clamp's post and the arm go up from it, so under is free)."""
    return np.array([CLAMP_R + 2.0, clamp_front(g), H.T_SOCK_Z - CLAMP_R + 1.5])


def route(g: dict | None = None, exit: str = "top", flip: bool = H.T_CAM_FLIP, shift=(0.0, 0.0)):
    """[(name, [points])]: the stretches in order from the camera to the Pi, in world coordinates. exit: where the
    cable leaves the screen box ("top" or "back", in_box); shift: the box moved on the cabinet top (x, y)."""
    g = g or H.top_geometry()
    m_pod = H.frame_matrix(g["board"], g["ex"], g["ey"], g["ez"])
    pod = to_world(m_pod, pod_path(g, flip))
    leave, past = to_world(m_pod, [np.array([0.0, rod_leave(g), ROD_TOP]), past_clamp(g)])
    inside = to_world(box_frame(g, shift), in_box(exit))[::-1]          # from where it leaves the box to the socket
    return [("in the pod", pod), ("along the rod", [pod[-1], leave]), ("rod to box", [leave, past, inside[0]]),
            ("in the box", inside)]


def length(stretches) -> dict:
    """The center line's length: the polyline with each corner rounded to BEND_R, or as tight as the two stretches
    beside it allow (half the shorter one); the corners tighter than BEND_R are listed."""
    pts = [stretches[0][1][0]]
    names = []
    for name, ps in stretches:
        for p in ps[1:]:
            if np.linalg.norm(p - pts[-1]) > 1e-6:
                pts.append(p)
                names.append(name)
    pts = np.array(pts)
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    by = {}
    for n, L in zip(names, seg):
        by[n] = by.get(n, 0.0) + float(L)
    cut, tight = 0.0, []
    for i in range(1, len(pts) - 1):
        a, b = pts[i] - pts[i - 1], pts[i + 1] - pts[i]
        th = math.acos(max(-1.0, min(1.0, a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))))
        if th < 1e-3:
            continue
        r = min(BEND_R, 0.5 * min(seg[i - 1], seg[i]) / math.tan(th / 2))
        cut += 2 * r * math.tan(th / 2) - r * th
        if r < BEND_R - 0.05:
            tight.append(dict(at=names[i - 1] + " / " + names[i], turn_deg=round(math.degrees(th)),
                              r_mm=round(float(r), 1)))
    poly = float(seg.sum())
    return dict(stretches_mm={k: round(v, 1) for k, v in by.items()}, polyline_mm=round(poly, 1),
                center_line_mm=round(float(poly - cut), 1), tight_bends=tight)


def budget(stretches, slack: float = AIM_SLACK) -> dict:
    L = length(stretches)
    usable = CABLE - IN_PI - IN_CAM
    need = L["center_line_mm"] + slack
    return dict(**L, aim_slack_mm=slack, needed_mm=round(need, 1), cable_mm=CABLE, usable_mm=usable,
                spare_mm=round(usable - need, 1), reaches=bool(usable >= need))


CABLE_COL = (0.86, 0.55, 0.18)      # the flat cable's amber

def cable_piece(g: dict | None = None, exit: str = "top", dia: float = 3.0) -> "H.Piece":
    """The cable's center line as a thin round bar (for the renders and the lid's swing; the real cable is a flat strip
    11.5 to 16 mm wide), in the top unit's frame (world, less the base's position)."""
    g = g or H.top_geometry()
    o = g["base"]
    pts = [p - o for _, ps in route(g, exit) for p in ps]
    pts = [p for i, p in enumerate(pts) if i == 0 or np.linalg.norm(p - pts[i - 1]) > 1e-6]
    bar = None
    for a, b in zip(pts[:-1], pts[1:]):
        seg = H._seg(a, b, dia).union(H._ball(b, dia))
        bar = seg if bar is None else bar.union(seg)
    return H.Piece("camera_cable", "top", bar.val(), "bought", CABLE_COL,
                   "Raspberry Pi Camera Cable Standard - Mini, 500 mm (drawn as its center line)", "cable")


def report(g=None) -> dict:
    """The cable's budget for each way out of the box, with the camera turned over or not."""
    g = g or H.top_geometry()
    out = {}
    for exit in ("top", "back"):
        for flip in (True, False):
            out[f"out of the box's {exit}, camera {'turned over' if flip else 'as before'}"] = budget(
                route(g, exit, flip))
    return out


def alternatives(g=None, exit: str = "top") -> dict:
    """If the cable came up short: shortening the rod (the clamp, and where the cable leaves the rod, move toward the
    pod), moving the box along the cabinet's front edge, moving the base so the box can sit straight behind the clamp,
    or hanging the box on the rod's back end."""
    g = g or H.top_geometry()
    m_pod = H.frame_matrix(g["board"], g["ex"], g["ey"], g["ez"])
    L1, L2 = H.T_ARMS
    out = {"shorter rod": {}}
    for d in (25.0, 50.0):
        st = route(g, exit)
        leave, past = to_world(m_pod, [np.array([0.0, rod_leave(g) - d, ROD_TOP]),
                                       past_clamp(g) - np.array([0.0, d, 0.0])])
        st[1] = ("along the rod", [st[1][1][0], leave])
        st[2] = ("rod to box", [leave, past, st[2][1][-1]])
        reach = float(np.linalg.norm(g["j2"] - g["ey"] * d - g["j0"]))
        bend = math.degrees(math.pi - math.acos((L1 ** 2 + L2 ** 2 - reach ** 2) / (2 * L1 * L2)))
        out["shorter rod"][f"{d:.0f} mm"] = dict(spare_mm=budget(st)["spare_mm"], arm_reach_mm=round(reach),
                                                  arm_max_mm=round(L1 + L2), knee_bend_deg=round(bend))
    out["box moved along the front edge"] = {f"{dx:+.0f} mm": budget(route(g, exit, shift=(dx, 0.0)))["spare_mm"]
                                             for dx in (-10.0, 10.0, 20.0)}
    port = to_world(box_frame(g), [cam0_top()])[0]
    past = to_world(m_pod, [past_clamp(g)])[0]
    dx = float(past[0] - port[0])                    # the box's port straight behind the clamp: the base moved aside
    out["base moved, box behind the clamp"] = dict(box_moved_mm=round(dx), spare_mm=budget(route(
        g, exit, shift=(dx, 0.0)))["spare_mm"])
    # the box hung on the rod's back end, behind the clamp: the cable leaves the rod as before, about 40 mm to the box
    # and about 35 mm inside it to the Pi's port
    st = route(g, exit)
    on_arm = length(st[:2])["center_line_mm"] + 40.0 + 35.0
    out["box on the rod's back end"] = dict(spare_mm=round(CABLE - IN_PI - IN_CAM - on_arm - AIM_SLACK, 1))
    return out


# masses, g (est. unless noted): the 3/8 in x 10 in steel rod (computed); the pod and lid (13.5 cm3 of ASA), the
# Camera Module 3 and set screw; the screen box: about 390 g with its Touch Display 2, Pi, Active Cooler, bezel and
# magnets (housings.t5_stability)
M_ROD = 7.85e-3 * math.pi / 4 * H.T_ROD[0] ** 2 * H.T_ROD[1]
M_POD = 20.0
M_BOX = 390.0
MAG_RATED = 80.0        # kg, the Neoteck's 176 lb, on thick steel
MAG_SHEET = (0.05, 0.15)     # the share of it a 1 to 2 mm painted sheet might give (est.); measure it
TIP_ARM = 0.030         # m: the magnet's pull acts at the base's center, 30 mm from the edge it would tip over (est.)


def loads(g=None) -> dict:
    """The arm's load as torque about the base's center (what the magnet holds) and about the knee (what the one
    locking knob holds): the camera on the rod as drawn; with the screen box hung on the rod's back end; and with the
    camera, Pi and screen as one unit over the lid."""
    g = g or H.top_geometry()
    gN = 9.81e-6                                    # N per g, per mm -> N m

    def torque(about, items):
        return sum(m * gN * float(np.hypot(*(p - about)[:2])) for m, p in items)
    rod_c = (g["rod0"] + g["rod1"]) / 2
    cases = {"as drawn (rod and camera pod)": [(M_ROD, rod_c), (M_POD, g["board"])],
             "screen box on the rod's back end": [(M_ROD, rod_c), (M_POD, g["board"]), (M_BOX, g["rod1"])],
             "camera, Pi and screen as one unit over the lid": [(M_ROD, rod_c), (M_POD + M_BOX, g["board"])]}
    hold = [MAG_RATED * f * 9.81 * TIP_ARM for f in MAG_SHEET]
    out = {}
    for k, items in cases.items():
        tb, tk = torque(g["base"], items), torque(g["knee"], items)
        out[k] = dict(on_base_Nm=round(tb, 2), on_knee_Nm=round(tk, 2),
                      magnet_margin=[round(h / tb, 1) for h in hold])
    out["masses_g"] = dict(rod=round(M_ROD), pod=M_POD, screen_box=M_BOX)
    out["magnet_hold_Nm"] = [round(h, 1) for h in hold]
    out["reach_mm"] = dict(pod=round(float(np.hypot(*(g["board"] - g["base"])[:2]))),
                           rod_back_end=round(float(np.hypot(*(g["rod1"] - g["base"])[:2]))))
    return out


def summary(g=None) -> dict:
    """The drawn route's budget, for parts.json."""
    g = g or H.top_geometry()
    st = route(g)
    return dict(part="Raspberry Pi Camera Cable Standard - Mini, 500 mm", way="out of the box's top, along the rod",
                **budget(st), route={n: [np.round(p, 1).tolist() for p in ps] for n, ps in st})


if __name__ == "__main__":
    g = H.top_geometry()
    res = report(g)
    for k, v in res.items():
        print(f"{k:34s} {v['stretches_mm']}  line {v['center_line_mm']}  need {v['needed_mm']}  spare {v['spare_mm']}"
              f"  tight {[(t['at'], t['r_mm']) for t in v['tight_bends']]}")
    alt, ld = dict(top=alternatives(g, "top"), back=alternatives(g, "back")), loads(g)
    print(json.dumps(alt, indent=1))
    print(json.dumps(ld, indent=1))
    pts = {name: [np.round(p, 1).tolist() for p in ps] for name, ps in route(g)}
    (HERE / "exports").mkdir(exist_ok=True)
    (HERE / "exports" / "cable.json").write_text(json.dumps(dict(
        drawn=dict(layout="out of the box's top, camera turned over", **budget(route(g)), route=pts),
        cable=dict(part="Raspberry Pi Camera Cable Standard - Mini, 500 mm", nominal_mm=CABLE, in_pi_mm=IN_PI,
                   in_camera_mm=IN_CAM, bend_r_mm=BEND_R, aim_slack_mm=AIM_SLACK),
        layouts=res, alternatives=alt, loads=ld), indent=1) + "\n")
