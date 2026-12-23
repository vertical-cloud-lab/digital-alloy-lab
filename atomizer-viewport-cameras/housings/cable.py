#!/usr/bin/env python3
"""The top unit's camera cable (#147): where it runs, and whether Raspberry Pi's own 500 mm cable reaches.

The cable runs from the Pi 5's CAM/DISP 0 port (the screen's cable is in CAM/DISP 1, as on the melt chamber Pi in the
22 Dec photos), out through the top of the screen box, across to the arm's rod just short of its clamp, along the top of
the rod, and over the camera pod's lid into the Camera Module 3. Its center line is a polyline in world coordinates (the
machine model's, mm, z up from the floor, the operator at -y), each stretch named; every corner is rounded to a gentle
bend (BEND_R) where the stretches either side leave room, and the tighter ones are listed.

    python cable.py         # prints the stretches, the total and what is left of 500 mm; writes exports/cable.json

The Pi's port is placed from Raspberry Pi's drawing of the 5 in Touch Display 2 (product brief RP-010430-MM-1, page 4):
outline 91.46 x 143.4 (portrait), the Pi's four stand-offs 49 x 58 apart and centered across it, the lower pair 33.91
above its bottom edge, their ends (the Pi's underside) 14.92 behind the glass. The Pi sits as in the photos: its USB-C
end toward the screen's own connector (the portrait's bottom), its components away from the screen. Its ports are from
Raspberry Pi's drawing of the Pi 5, as in ../quickstart (CAM/DISP 0 53.5 to 56.4 mm from the USB-C end, 0.7 to 16 mm
in from the HDMI edge; the cable goes in from the HDMI side).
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

# Touch Display 2, 5 in (the drawing above): portrait frame, origin at the outline's center, X right and Y up as seen
# from the front, Z out of the screen
TD2_W, TD2_H = 91.46, 143.4
TD2_PI_Z = 14.92                    # the Pi's underside (the stand-offs' ends), behind the glass
TD2_HOLE_Y0 = -TD2_H / 2 + 33.91    # the lower pair of stand-offs
PI_BOARD = 1.6
# the Pi's CAM/DISP 0 port, its mouth, in the portrait frame: the HDMI edge is on the left seen from the front, and the
# USB-C end (3.5 mm past the lower holes) toward the bottom; the port's center is 8.35 in from the HDMI edge
CAM0_MOUTH_P = np.array([-28.0 + 8.35, TD2_HOLE_Y0 - 3.5 + 53.5, -(TD2_PI_Z + PI_BOARD + 1.25)])
ETH_TOP_Z = -(TD2_PI_Z + PI_BOARD + 16.0)      # the Ethernet jack's top, the tallest part the cable passes


def display_axes(orient: str) -> np.ndarray:
    """3 x 3: columns are the portrait frame's X, Y, Z in the display frame (x to the operator's right, y up, z toward
    the operator). "portrait": as in the photos, USB and Ethernet up. "landscape": turned a quarter clockwise, seen
    from the front, so the Pi's HDMI edge (and so the camera port) is at the top and its USB and Ethernet at the right."""
    if orient == "portrait":
        return np.eye(3)
    return np.array([[0.0, 1, 0], [-1, 0, 0], [0, 0, 1]])


def in_box(orient: str, box_top: float, back: float) -> list[np.ndarray]:
    """The cable's path inside the box, in the display frame, from the Pi's port to the box's top: box_top is the top's
    outside (y), back the z the cable climbs at (behind the Pi's tallest parts)."""
    A = display_axes(orient)
    m = A @ CAM0_MOUTH_P
    out = A @ np.array([0.0, -1.0, 0.0])                    # the way the port's mouth faces (toward the USB-C end)
    p1 = m + out * 2.7                                      # the cable's stiffened end, straight
    p2 = np.array([p1[0], p1[1], back])                     # off the board, behind the Pi's parts
    if orient == "portrait":
        return [m, p1, p2, np.array([p2[0], box_top, back])]
    # landscape: the port's mouth faces left with the ribbon on edge (its width up and down); it climbs to the top with
    # its width across, so it makes a quarter twist on the way back from the board (about 18 mm)
    return [m, p1, p2, np.array([p2[0], box_top, back])]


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


def route(g: dict | None = None, frame: np.ndarray | None = None, orient: str = "landscape",
          flip: bool = H.T_CAM_FLIP, box_top: float | None = None, back: float | None = None):
    """[(name, [points])]: the stretches in order from the camera to the Pi, in world coordinates. frame: the display
    frame's 4 x 4 placement (default: the box at the cabinet's front edge beside the dock, display_frame())."""
    g = g or H.top_geometry()
    frame = display_frame(orient) if frame is None else frame
    m_pod = H.frame_matrix(g["board"], g["ex"], g["ey"], g["ez"])
    pod = to_world(m_pod, pod_path(g, flip))
    leave, past = to_world(m_pod, [np.array([0.0, rod_leave(g), ROD_TOP]), past_clamp(g)])
    if box_top is None:
        box_top = (TD2_W if orient == "landscape" else TD2_H) / 2 + H.FIT + BOX_BORDER
    back = (ETH_TOP_Z - 3.5) if back is None else back
    inside = to_world(frame, in_box(orient, box_top, back))[::-1]       # from the box's top down to the port
    return [("in the pod", pod), ("along the rod", [pod[-1], leave]), ("rod to box", [leave, past, inside[0]]),
            ("in the box", inside)]


BOX_BORDER = 5.0        # the bezel's border round the display (the door casing's)
BOX_FOOT = 4.0          # the foot under the box, on the cabinet top
BOX_FACE = 2.5          # the bezel's face, in front of the glass
BOX_X0 = -42.0          # the box's left side, just right of the dock (whose right-hand tab ends at x = -44.6)
BOX_Y0 = 166.0          # the bezel's face: 1 mm behind the cabinet's front edge (y = 165)


def display_frame(orient: str = "landscape") -> np.ndarray:
    """The display frame (origin at the glass's center, x right, y up, z toward the operator) for a box standing on
    the cabinet top at its front edge, just right of the dock, the screen facing the operator."""
    w, h = (TD2_H, TD2_W) if orient == "landscape" else (TD2_W, TD2_H)
    ow = w + 2 * H.FIT + 2 * BOX_BORDER
    o = np.array([BOX_X0 + ow / 2, BOX_Y0 + BOX_FACE, H.M["cabinet_top"] + BOX_FOOT + BOX_BORDER + H.FIT + h / 2])
    return H.frame_matrix(o, np.array([1.0, 0, 0]), np.array([0, 0, 1.0]), np.array([0, -1.0, 0]))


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
            tight.append(dict(at=names[i - 1] + " / " + names[i], turn_deg=round(math.degrees(th)), r_mm=round(r, 1)))
    poly = float(seg.sum())
    return dict(stretches_mm={k: round(v, 1) for k, v in by.items()}, polyline_mm=round(poly, 1),
                center_line_mm=round(poly - cut, 1), tight_bends=tight)


def budget(stretches, slack: float = AIM_SLACK) -> dict:
    L = length(stretches)
    usable = CABLE - IN_PI - IN_CAM
    need = L["center_line_mm"] + slack
    return dict(**L, aim_slack_mm=slack, needed_mm=round(need, 1), cable_mm=CABLE, usable_mm=usable,
                spare_mm=round(usable - need, 1), reaches=bool(usable >= need))


CABLE_COL = (0.86, 0.55, 0.18)      # the flat cable's amber

# the Pi on the display's back, in the portrait frame: housings.pi5()'s x (its USB-C end to its USB and Ethernet end)
# up the portrait, its y (from the HDMI edge) to the right, its parts (+z) away from the glass; its board's USB-C end
# 3.5 mm below the lower stand-offs (the Pi 5's holes are 3.5 mm in from that end, 58 mm apart)
PI_IN_PORTRAIT = np.array([[0.0, 1, 0, 0], [1, 0, 0, TD2_HOLE_Y0 - 3.5 + 42.5], [0, 0, -1, -TD2_PI_Z], [0, 0, 0, 1]])


def td2() -> "H.cq.Workplane":
    """Touch Display 2, 5 in, in its portrait frame (the drawing on page 4 of the brief): the 0.7 mm cover glass,
    91.46 x 143.4 with 5 mm corners; the panel and its steel back, 72.96 x 122.74, 12.8 mm up from the glass's bottom
    edge, 6.4 mm deep (14.92 - 8.5); the four stand-offs to 14.92 behind the glass."""
    d = H.rbox(0, 0, TD2_W, TD2_H, -0.7, 0.0, 5.0)
    y0 = -TD2_H / 2 + 12.8
    d = d.union(H.box(-72.96 / 2, 72.96 / 2, y0, y0 + 122.74, -6.42, -0.7))
    for x in (-24.5, 24.5):
        for y in (TD2_HOLE_Y0, TD2_HOLE_Y0 + 58.0):
            d = d.union(H.cyl(5.0, -TD2_PI_Z, -6.4, x, y))
    return d


def screen_pieces(g: dict | None = None, orient: str = "landscape") -> list:
    """The Touch Display 2 and the Pi 5 on its back, at the cabinet's front edge beside the dock (display_frame), in
    the top unit's frame. The printed box round them is the 5 in box's (its own request); this places what it holds."""
    g = g or H.top_geometry()
    A = np.eye(4)
    A[:3, :3] = display_axes(orient)
    m = display_frame(orient) @ A
    m[:3, 3] -= g["base"]
    return [H.Piece("touch_display_5in", "top", H.moved(td2().val(), m), "bought", H.BLACK,
                    f"Raspberry Pi Touch Display 2, 5 in, {orient}, its face toward the operator", "box"),
            H.Piece("pi5_top", "top", H.moved(H.pi5().val(), m @ PI_IN_PORTRAIT), "bought", H.PCB,
                    "Pi 5 + Active Cooler on the display's back (camera in CAM/DISP 0, the display in CAM/DISP 1)",
                    "box")]


def cable_piece(g: dict | None = None, frame: np.ndarray | None = None, orient: str = "landscape",
                dia: float = 3.0) -> "H.Piece":
    """The cable's center line as a thin round bar (for the renders and the lid's swing; the real cable is a flat strip
    11.5 to 16 mm wide), in the top unit's frame (world, less the base's position)."""
    g = g or H.top_geometry()
    o = g["base"]
    pts = [p - o for _, ps in route(g, frame, orient) for p in ps]
    pts = [p for i, p in enumerate(pts) if i == 0 or np.linalg.norm(p - pts[i - 1]) > 1e-6]
    bar = None
    for a, b in zip(pts[:-1], pts[1:]):
        seg = H._seg(a, b, dia).union(H._ball(b, dia))
        bar = seg if bar is None else bar.union(seg)
    return H.Piece("camera_cable", "top", bar.val(), "bought", CABLE_COL,
                   "Raspberry Pi Camera Cable Standard - Mini, 500 mm (drawn as its center line)", "cable")


def report(g=None) -> dict:
    g = g or H.top_geometry()
    out = {}
    for orient in ("landscape", "portrait"):
        for flip in (True, False):
            out[f"{orient}, camera {'turned over' if flip else 'as before'}"] = budget(route(g, orient=orient,
                                                                                              flip=flip))
    return out


def alternatives(g=None) -> dict:
    """If the cable came up short: shortening the rod (the clamp, and where the cable leaves the rod, move toward the
    pod), moving the base so the box can sit straight behind the rod, or hanging the box on the rod's back end."""
    g = g or H.top_geometry()
    m_pod = H.frame_matrix(g["board"], g["ex"], g["ey"], g["ez"])
    L1, L2 = H.T_ARMS
    out = {"shorter rod": {}}
    for d in (25.0, 50.0):
        st = route(g)
        leave, past = to_world(m_pod, [np.array([0.0, rod_leave(g) - d, ROD_TOP]),
                                       past_clamp(g) - np.array([0.0, d, 0.0])])
        st[1] = ("along the rod", [st[1][1][0], leave])
        st[2] = ("rod to box", [leave, past, st[2][1][-1]])
        reach = float(np.linalg.norm(g["j2"] - g["ey"] * d - g["j0"]))
        bend = math.degrees(math.pi - math.acos((L1 ** 2 + L2 ** 2 - reach ** 2) / (2 * L1 * L2)))
        out["shorter rod"][f"{d:.0f} mm"] = dict(spare_mm=budget(st)["spare_mm"], arm_reach_mm=round(reach),
                                                  arm_max_mm=round(L1 + L2), knee_bend_deg=round(bend))
    global BOX_X0
    x0, BOX_X0 = BOX_X0, -42.0 - 48.8               # the box's port straight behind the rod: the base moved aside
    out["base moved, box behind the rod"] = dict(spare_mm=budget(route(g))["spare_mm"])
    BOX_X0 = x0
    # the box hung on the rod's back end, behind the clamp: the cable leaves the rod as before, about 40 mm to the box
    # and about 45 mm inside it to the Pi's port
    st = route(g)
    on_arm = length(st[:2])["center_line_mm"] + 40.0 + 45.0
    out["box on the rod's back end"] = dict(spare_mm=round(CABLE - IN_PI - IN_CAM - on_arm - AIM_SLACK, 1))
    return out


# masses, g (est. unless noted): the 3/8 in x 10 in steel rod (computed); the pod and lid (13.5 cm3 of ASA), the
# Camera Module 3 and set screw; the screen box: the 5 in Touch Display 2 (Raspberry Pi gives no weight; est. 110 g),
# the Pi 5 and Active Cooler (about 65 g), the printed box and bezel (about 120 g of PETG) and screws
M_ROD = 7.85e-3 * math.pi / 4 * H.T_ROD[0] ** 2 * H.T_ROD[1]
M_POD = 20.0
M_BOX = 300.0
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


if __name__ == "__main__":
    g = H.top_geometry()
    res = report(g)
    for k, v in res.items():
        print(f"{k:34s} {v['stretches_mm']}  line {v['center_line_mm']}  need {v['needed_mm']}  spare {v['spare_mm']}"
              f"  tight {[(t['at'], t['r_mm']) for t in v['tight_bends']]}")
    alt, ld = alternatives(g), loads(g)
    print(json.dumps(alt, indent=1))
    print(json.dumps(ld, indent=1))
    pts = {name: [np.round(p, 1).tolist() for p in ps] for name, ps in route(g)}
    (HERE / "exports").mkdir(exist_ok=True)
    (HERE / "exports" / "cable.json").write_text(json.dumps(dict(
        drawn=dict(layout="landscape, camera turned over", **budget(route(g)), route=pts),
        cable=dict(part="Raspberry Pi Camera Cable Standard - Mini, 500 mm", nominal_mm=CABLE, in_pi_mm=IN_PI,
                   in_camera_mm=IN_CAM, bend_r_mm=BEND_R, aim_slack_mm=AIM_SLACK),
        layouts=res, alternatives=alt, loads=ld), indent=1) + "\n")
