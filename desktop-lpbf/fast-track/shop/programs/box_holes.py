#!/usr/bin/env python3
"""The purge box's holes on the VF-4 (issue 486; every-step video beats 2.0119 and 2.0120), each program checked on a
voxel model (mill4.py).

The box (parts.csv E1) is Saginaw's SCE-16EL1208SSLP, bought: 304 stainless, 14 ga (1.905), 16 x 12 x 8 in. outside.
The shop plan (../README.md, "Milled pieces") cuts its holes on the VF-4: the door off and clamped flat, the body on
its side for each wall with a backing block inside; holes under 7 mm drilled, the rest interpolated with a 1/4 in.
end mill; a hydraulic knockout set is the hand fallback. Six programs, one per face:

    O51001 door   O51002 floor   O51003 front wall   O51004 back wall   O51005 left wall   O51006 right wall

Where the holes come from (`--extract` writes out/box-holes.json; the programs read only that file):
  1. Every hole ft_model cuts in the box's body and door, in each box state (S2, FT-0, FT-1): the cylindrical faces
     of the cut solids that Saginaw's as-bought solids (ef_saginaw) don't have. FT-1 has them all: S2 lacks the
     camera and light ports (monitoring starts at FT-0), and no hole moves between states.
  2. Holes for screws the model draws, or the BOM counts, but doesn't cut (bom-full/holes.md):
     - the window stack's 8 x M3 x 20 flat heads at r 55 (fab MK-02a holes A: "through flange, ring and door into
       MK-02c's taps");
     - MK-19b's 4 x M3 round the camera port, at r 21.5 and 45 + 90 k deg (mon_parts MK19B, mk19b_frame);
     - MK-21a's 4 x M3 round each light port, at (+-17, +-17) on the wall (mon_parts MK21);
     - the lid switch's 2 x M4 x 40 through the latch-side (front) wall (ef_safety: the D4NS-2CF's lower lobes, 20
       apart on its datum; ef_parts.box_interlock places it).
  3. The two latch cutouts for the latches #350 moved to the door's front corners (ef_saginaw LATCHES): Saginaw's
     0.792 in. square, R0.197 corners. ef_saginaw cuts them into its "as-bought" door, so step 1 can't see them.
Not programmed, because nothing defines them yet: the key bracket's 2 holes in the door (the bracket isn't in
fab/parts.py: drill through its foot on assembly), the fan bracket's feet (E7: not drawn), G9's door vent (not
designed), and the box's relief valve and pressure transmitter (not chosen).

Found while doing this (out/box.json "conflicts"): Saginaw's own latch cutout, which stays in the door, is only half
inside the Ø94 window bore. Its outer half reaches r 58.2 from the window's center, under the window ring MK-02a's
gasket face (r 47-60), and the stack's 8 x M3 hole at 225 deg breaks into it.

Frames. Hole positions are in ft_model's frame. Each setup maps them to its G54 with a rotation (checked proper:
no mirror) and a corner of the box's outer faces. The outside face is always up (+Z), Z0 on it.

    /tmp/venv/bin/python desktop-lpbf/fast-track/shop/programs/box_holes.py --extract   # CadQuery: ft_model, 3 states
    /tmp/venv/bin/python desktop-lpbf/fast-track/shop/programs/box_holes.py             # numpy, scipy, matplotlib
      -> box/O5100x_BOX-*.nc, out/box.json, out/box.md, out/box-backplot/*.png, box/box-holes.png
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
FT = HERE.parents[1]
OUTD = HERE / "box"
OUTJ = HERE / "out"
PLOTS = OUTJ / "box-backplot"
HOLES_JSON = OUTJ / "box-holes.json"
IN = 25.4

# ----------------------------------------------------------------------------------------------------------------------
# step 1-3: the hole list (CadQuery)
# ----------------------------------------------------------------------------------------------------------------------
NAMES = {   # diameter (0.01 mm) -> what goes in it (ft_model's comments, parts.csv, bom-full)
    516: "thermocouple union, 13/64 in. (box-air TC, Swagelok SS-100-61BT)",
    1600: "M16 cable gland",
    1950: "1/2 in. exhaust bulkhead union (Brennan N2700-LN-08-08-SS)",
    1460: "3/8 in. feed bulkhead union (Brennan N2700-LN-06-06-SS)",
    2550: "M25 gland, the dump's water lines (E8)",
    2000: "rod hole (MK-07 gland under it)",
    550: "M5 gland screw (MK-07, inside its face seal)",
    9400: "window bore (MK-02a/b/c stack)",
}


def _cyl_faces(shape):
    out = []
    for f in shape.Faces():
        if f.geomType() != "CYLINDER":
            continue
        c = f._geomAdaptor().Cylinder()
        ax = c.Axis()
        loc, d = ax.Location(), ax.Direction()
        bb = f.BoundingBox()
        out.append(dict(r=c.Radius(), p=(loc.X(), loc.Y(), loc.Z()), u=(d.X(), d.Y(), d.Z()),
                        bb=(bb.xmin, bb.ymin, bb.zmin, bb.xmax, bb.ymax, bb.zmax)))
    return out


def extract():
    sys.path.insert(0, str(FT / "cad"))
    sys.path.insert(0, str(FT / "fab"))
    import cadquery as cq
    import ft_model as M
    import ef_saginaw as EFS
    import ef_safety as SF
    import parts as FP
    MOP = M.MOP

    found = {}
    states = {}
    for state in ("S2", "FT-0", "FT-1"):
        parts = M.build(state)
        body = [p for p in parts if p.name.startswith("Saginaw SCE-16EL1208SSLP 304 box")][0].shape
        door = [p for p in parts if p.name.startswith("Box door (the lid)")][0].shape
        L = M.levels(state)
        xc, yc = M.P["deck_c"]
        T = cq.Vector(xc, yc, L["floor_top"])
        sag = EFS.saginaw_16el1208sslp(EFS.LATCHES, EFS.KEEP_STUDS)
        n_state = 0
        for nm, cut, raw in (("body", body, sag["body"].translate(T)), ("door", door, sag["door"].translate(T))):
            key = lambda c: (round(c["r"], 2), tuple(round(v, 1) for v in c["bb"]))  # noqa: E731
            k0 = {key(c) for c in _cyl_faces(raw)}
            for c in _cyl_faces(cut):
                if key(c) in k0:
                    continue
                if nm == "door" and abs(c["r"] - EFS.S["latch_cut"][1]) < 1e-3:
                    continue           # pieces of Saginaw's latch cutout's R5 corners the window bore cuts through
                u = tuple(round(v, 6) for v in c["u"])
                ax = max(range(3), key=lambda k: abs(u[k]))
                inplane = tuple(round(c["p"][k], 2) for k in range(3) if k != ax)
                hk = (nm, ax, inplane, round(2 * c["r"], 2))
                bb = c["bb"]
                found.setdefault(hk, dict(states=set(), lo=bb[ax], hi=bb[ax + 3]))
                found[hk]["states"].add(state)
                n_state += 1
        states[state] = dict(levels={k: v for k, v in L.items() if isinstance(v, (int, float))})
        if state == "FT-1":
            body_bb, door_bb = body.BoundingBox(), door.BoundingBox()
    # the faces' extents: the body's outer faces and the door's (FT-1's; the box doesn't move between states)
    body, door = body_bb, door_bb
    L = M.levels("FT-1")
    t = M.P["box_t"]
    box = dict(x=(body.xmin, body.xmax), y=(body.ymin, body.ymax), floor_out=L["under"], floor_in=L["floor_top"],
               rim=L["rim"], t=t, door_x=(door.xmin, door.xmax), door_y=(door.ymin, door.ymax),
               door_out=L["roof_out"], door_in=L["roof_in"], door_pan=door.zmax - door.zmin,
               door_bottom=door.zmin)
    walls = {"x-": ("left", box["x"][0]), "x+": ("right", box["x"][1]), "y-": ("front", box["y"][0]),
             "y+": ("back", box["y"][1])}
    holes = []
    for (nm, ax, inplane, d), v in sorted(found.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[0][2])):
        if nm == "door":
            face = "door"
        elif ax == 2:
            face = "floor"
        else:
            # which wall: the side of the box's center the hole's faces lie on
            mid = 0.5 * (v["lo"] + v["hi"])
            cen = 0.5 * (box["x"][0] + box["x"][1]) if ax == 0 else 0.5 * (box["y"][0] + box["y"][1])
            face = walls[("x" if ax == 0 else "y") + ("+" if mid > cen else "-")][0]
        c = [0.0, 0.0, 0.0]
        k = 0
        for i in range(3):
            if i != ax:
                c[i] = inplane[k]
                k += 1
        name = NAMES.get(int(round(d * 100)), "hole")
        if abs(d - 28.0) < 1e-6:
            name = "camera port (MK-19b)" if face == "door" else "light port (MK-21a, %s)" % (
                "MON2" if face == "left" else "MON3")
        holes.append(dict(face=face, kind="round", d=d, c=c, axis=ax, name=name, source="ft_model (cut)",
                          states=sorted(v["states"])))
    # step 2: fastener holes the model doesn't cut
    wx, wy = FP.WX, FP.WY
    for k in range(8):
        a = math.radians(45.0 * k)
        holes.append(dict(face="door", kind="round", d=3.4, c=[wx + FP.STK_R * math.cos(a), wy + FP.STK_R * math.sin(a), 0.0],
                          axis=2, name="window stack M3 x 20 flat head, clearance (fab MK-02a holes A, at %d deg)" % (45 * k),
                          source="fab/parts.py MK-02a holes A (STK_R %.1f about the window's center)" % FP.STK_R,
                          states=["S2", "FT-0", "FT-1"]))
    cam = M.camera_geometry("FT-1", "t3")
    W = cam["W"]
    _, _, phase = MOP.mk19b_frame(cam)
    xw, _, _ = MOP.mk19b_frame(cam)
    ang0 = math.degrees(math.atan2(xw[1], xw[0]))
    rs = MOP.MK19B["screws_r"]
    for k in range(4):
        a = math.radians(ang0 + phase + 45 + 90 * k)
        holes.append(dict(face="door", kind="round", d=3.4, c=[W[0] + rs * math.cos(a), W[1] + rs * math.sin(a), 0.0],
                          axis=2, name="MK-19b M3, clearance (camera port block, %.0f deg)" % (math.degrees(a) % 360),
                          source="cad/vendor/monitoring/mon_parts.py MK19B screws_r, mk19b_frame",
                          states=["FT-0", "FT-1"]))
    lg = M.light_geometry("FT-1")
    s = MOP.MK21["screws"]
    for key_, face, axw in (("MON2", "left", 1), ("MON3", "front", 0)):
        p = lg[key_]["port_in"]
        for sx in (-1, 1):
            for sz in (-1, 1):
                c = [0.0, 0.0, p[2] + sz * s]
                c[axw] = p[axw] + sx * s
                holes.append(dict(face=face, kind="round", d=3.4, c=c, axis=0 if face == "left" else 1,
                                  name="MK-21a M3, clearance (light port block, %s)" % key_,
                                  source="cad/vendor/monitoring/mon_parts.py MK21 screws (+-%.0f, +-%.0f)" % (s, s),
                                  states=["FT-0", "FT-1"]))
    xs = M.P["deck_c"][0] + 160.0                       # ft_model: EFP.box_interlock(xc + 160, y0 - t, roof_out)
    datum = L["roof_out"] - 22.0 - SF.SW["top"]
    for hx, hz in SF.SW["holes"][:2]:                   # the lower lobes, 20 apart on the datum (M4)
        holes.append(dict(face="front", kind="round", d=4.5, c=[xs - hx, 0.0, datum + hz], axis=1,
                          name="lid switch D4NS-2CF, M4 x 40 clearance (lower lobe)",
                          source="cad/vendor/enclosure-frame/ef_safety.py SW holes; ef_parts.box_interlock at x %.1f, "
                                 "datum z %.2f" % (xs, datum), states=["S2", "FT-0", "FT-1"]))
    # step 3: the latch cutouts (Saginaw's, at the moved latches)
    xc, yc = M.P["deck_c"]
    a_, r_ = EFS.S["latch_cut"]
    for ly in EFS.LATCHES:
        holes.append(dict(face="door", kind="square", d=a_, r=r_, c=[ly + xc, -EFS.S["latch"][0] + yc, 0.0], axis=2,
                          name="latch cutout, SCE-DLSBB moved to the door's corner (STEP y %+.0f)" % ly,
                          source="cad/vendor/enclosure-frame/ef_saginaw.py LATCHES, latch_cut (0.792 in. square, "
                                 "R0.197)", states=["S2", "FT-0", "FT-1"]))
    saginaw_latch = dict(c=[EFS.S["latch"][1] + xc, -EFS.S["latch"][0] + yc], a=a_, r=r_)
    # Saginaw's ground stud on the hinge (back) wall: a feature above that wall's face in its setup
    g2 = EFS.saginaw_16el1208sslp(EFS.LATCHES, EFS.KEEP_STUDS)["ground_stud_wall"].translate(
        cq.Vector(xc, yc, L["floor_top"])).BoundingBox()
    out = dict(source="ft_model S2, FT-0, FT-1 (cad/ft_model.py), fab/parts.py, mon_parts.py, ef_safety.py, "
                      "ef_saginaw.py", box=box, holes=holes, saginaw_latch=saginaw_latch,
               window=dict(c=[wx, wy], ring_r=60.0, bore_r=47.0, stk_r=FP.STK_R),
               ground_stud_wall=[g2.xmin, g2.ymin, g2.zmin, g2.xmax, g2.ymax, g2.zmax])
    HOLES_JSON.write_text(json.dumps(out, indent=1))
    print("wrote", HOLES_JSON, len(holes), "holes")


# ----------------------------------------------------------------------------------------------------------------------
# tools for 304 (estimates from the makers' published ranges for 304 with carbide and cobalt; not read today)
# ----------------------------------------------------------------------------------------------------------------------
import mill4 as M4  # noqa: E402
import haas_post as HP  # noqa: E402

SS_TOOLS = {
    # 1/4 in. 4-flute AlTiN carbide for stainless: 80 m/min (about 260 SFM), 0.0008 in. a tooth
    "SS-EM": dict(name="1/4 in. (6.35 mm) 4-flute carbide end mill for stainless, AlTiN, 3/4 in. flutes, center "
                       "cutting", shape="endmill", d=6.35, flutes=4, rpm=4000, ipt=0.0008, length=30.0, edge=19.05),
    # the library's T7 spot drill at a 304 speed (about 20 m/min at Ø3 of its cone)
    "SS-SPOT": dict(name="1/2 in. 90 deg carbide spot drill, at 304 speed", shape="chamfer", d=12.7, rpm=1500,
                    mm_rev=0.03, length=40.0, angle=90.0),
}
for _d, _fl in ((3.4, 39.0), (4.5, 47.0), (5.159, 62.0), (5.5, 57.0)):
    # cobalt (HSS-E, 8 % Co) 135 deg split-point jobber drills: 11 m/min, 0.015 x D a rev
    SS_TOOLS["SS-DR%.3g" % _d] = dict(
        name="%s cobalt jobber drill, 135 deg split point, for stainless" % (
            "13/64 in. (5.16 mm)" if abs(_d - 5.159) < 1e-3 else "%.1f mm" % _d),
        shape="drill", d=_d, rpm=int(round(11000 / math.pi / _d / 10.0)) * 10, mm_rev=round(0.015 * _d, 3),
        length=_fl + 6.0, edge=_fl, angle=135.0)
M4.EXTRA.update(SS_TOOLS)
SMALL = 7.0                   # the shop plan: drill under 7 mm, interpolate the rest
HELIX = 0.6                   # mm of Z a turn
BELOW = 0.4                   # the end mill's tip below the sheet's inside face, into the backing board
CLEAR = 25.0                  # rapids this far over the face
BOARD = 19.0                  # the backing board's thickness: 3/4 in. MDF, under the face being cut


def drill_key(d):
    for k, v in SS_TOOLS.items():
        if v["shape"] == "drill" and abs(v["d"] - d) < 0.02:
            return k
    raise KeyError(d)


def load():
    return json.loads(HOLES_JSON.read_text())


# ----------------------------------------------------------------------------------------------------------------------
# the setups: model frame -> machine (G54), outside face up
# ----------------------------------------------------------------------------------------------------------------------
def setups(B):
    bx, t = B["box"], B["box"]["t"]
    x0, x1 = bx["x"]
    y0, y1 = bx["y"]
    zf = bx["floor_out"]
    dx0, dx1 = bx["door_x"]
    dy0, dy1 = bx["door_y"]
    S = {}
    # rows: machine X, Y, Z as unit vectors in the model frame; o: the model point at G54 X0 Y0 Z0
    S["door"] = dict(onum="O51001", R=[(1, 0, 0), (0, 1, 0), (0, 0, 1)], o=(dx0, dy0, bx["door_out"]),
                     size=(dx1 - dx0, dy1 - dy0),
                     hold=["THE DOOR OFF [PULL THE TWO HINGES' L-PINS], ITS LATCH TAKEN OFF, FACE UP ON A 3/4 IN. MDF "
                           "BOARD INSIDE THE PAN [THE PAN IS 19.05 DEEP INSIDE: SHIM THE BOARD SO THE FACE BEARS ON IT], "
                           "THE BOARD CLEAR OF THE HINGE LEAVES AND THE GROUND STUD [Y 0-215 IN G54]",
                           "FOUR TOE CLAMPS ON THE FACE NEAR ITS CORNERS, OVER THE BOARD AND 20 OR MORE FROM ANY HOLE; "
                           "DOUBLE-SIDED TAPE ON THE BOARD UNDER THE D94 BORE'S SLUG"],
                     g54="G54: X0 = THE OUTSIDE OF THE RETURN AT THE DOOR'S END NEARER THE CAMERA PORT [MODEL -X], "
                         "Y0 = THE OUTSIDE OF THE LATCH EDGE'S RETURN, Z0 = THE DOOR'S FACE. THE LATCH EDGE TOWARD "
                         "THE OPERATOR, THE HINGE EDGE AWAY",
                     g54_short="X0 the outside of the return at the door's end nearer the camera port (model -x), Y0 "
                               "the outside of the latch edge's return, Z0 the face; latch edge toward the operator",
                     backing=("z", bx["door_in"] - BOARD, bx["door_in"], (dx0 + 4, dx1 - 4), (dy0 + 4, dy0 + 215)))
    S["floor"] = dict(onum="O51002", R=[(-1, 0, 0), (0, 1, 0), (0, 0, -1)], o=(x1, y0, zf), size=(x1 - x0, y1 - y0),
                      hold=["THE BODY UPSIDE DOWN [OPEN SIDE ON THE TABLE, ON TWO PARALLELS], THE FLOOR UP; A BACKING "
                            "STACK INSIDE FROM THE TABLE TO THE FLOOR'S INSIDE UNDER THE ROD HOLE [100 X 100, CLEAR OF "
                            "THE PANEL STUDS]; CLAMP THE FLANGE TO THE TABLE"],
                      g54="G54: X0 = THE BOX'S RIGHT END [+X WALL, OUTSIDE], Y0 = THE FRONT [LATCH-SIDE] WALL, "
                          "OUTSIDE, Z0 = THE FLOOR'S OUTSIDE. THE FRONT WALL TOWARD THE OPERATOR, THE RIGHT END AT "
                          "THE LEFT",
                      g54_short="X0 the right (+x) wall's outside, Y0 the front (latch-side) wall's outside, Z0 the "
                                "floor's outside; upside down, front wall toward the operator",
                      backing=("z", zf + t, zf + t + BOARD, (-50.0, 50.0), (-50.0, 50.0)))
    S["front"] = dict(onum="O51003", R=[(1, 0, 0), (0, 0, 1), (0, -1, 0)], o=(x0, y0, zf), size=(x1 - x0, 203.2),
                      hold=["THE BODY ON ITS BACK WALL [HINGE WALL] ON TWO PARALLELS CLEAR OF THE GROUND STUD, THE "
                            "FRONT WALL UP; A BACKING BLOCK INSIDE AGAINST THE FRONT WALL UNDER EACH GROUP OF HOLES, "
                            "PROPPED FROM THE BACK WALL"],
                      g54="G54: X0 = THE BOX'S LEFT END [-X WALL, OUTSIDE], Y0 = THE FLOOR'S OUTSIDE, Z0 = THE FRONT "
                          "WALL'S OUTSIDE. THE FLOOR TOWARD THE OPERATOR",
                      g54_short="X0 the left (-x) wall's outside, Y0 the floor's outside, Z0 the front wall's "
                                "outside; on its back wall, floor toward the operator",
                      backing=("y", y0 + t, y0 + t + BOARD, None, None))
    S["back"] = dict(onum="O51004", R=[(-1, 0, 0), (0, 0, 1), (0, 1, 0)], o=(x1, y1, zf), size=(x1 - x0, 203.2),
                     hold=["THE BODY ON ITS FRONT WALL ON TWO PARALLELS, THE BACK [HINGE] WALL UP; A BACKING BLOCK "
                           "INSIDE AGAINST THE BACK WALL UNDER EACH GROUP OF HOLES, PROPPED FROM THE FRONT WALL, CLEAR "
                           "OF SAGINAW'S GROUND STUD INSIDE THAT WALL [X 295-302, Y 166-173 IN G54]"],
                     g54="G54: X0 = THE BOX'S RIGHT END [+X WALL, OUTSIDE], Y0 = THE FLOOR'S OUTSIDE, Z0 = THE BACK "
                         "WALL'S OUTSIDE. THE FLOOR TOWARD THE OPERATOR, THE RIGHT END AT THE LEFT",
                     g54_short="X0 the right (+x) wall's outside, Y0 the floor's outside, Z0 the back wall's outside; "
                               "on its front wall, floor toward the operator",
                     backing=("y", y1 - t - BOARD, y1 - t, None, None))
    S["left"] = dict(onum="O51005", R=[(0, -1, 0), (0, 0, 1), (-1, 0, 0)], o=(x0, y1, zf), size=(y1 - y0, 203.2),
                     hold=["THE BODY STANDING ON ITS RIGHT END [406 TALL], THE LEFT WALL UP; A BACKING BLOCK INSIDE "
                           "AGAINST THE LEFT WALL UNDER EACH GROUP OF HOLES, ON A STRUT FROM THE RIGHT WALL; CLAMP THE "
                           "BODY TO AN ANGLE PLATE BY ITS FLOOR"],
                     g54="G54: X0 = THE BACK [HINGE] WALL'S OUTSIDE, Y0 = THE FLOOR'S OUTSIDE, Z0 = THE LEFT WALL'S "
                         "OUTSIDE. THE FLOOR TOWARD THE OPERATOR, THE BACK WALL AT THE LEFT",
                     g54_short="X0 the back (hinge) wall's outside, Y0 the floor's outside, Z0 the left wall's "
                               "outside; standing on its right end, floor toward the operator",
                     backing=("x", x0 + t, x0 + t + BOARD, None, None))
    S["right"] = dict(onum="O51006", R=[(0, 1, 0), (0, 0, 1), (1, 0, 0)], o=(x1, y0, zf), size=(y1 - y0, 203.2),
                      hold=["THE BODY STANDING ON ITS LEFT END [406 TALL], THE RIGHT WALL UP; A BACKING BLOCK INSIDE "
                            "AGAINST THE RIGHT WALL UNDER EACH GROUP OF HOLES, ON A STRUT FROM THE LEFT WALL; CLAMP THE "
                            "BODY TO AN ANGLE PLATE BY ITS FLOOR"],
                      g54="G54: X0 = THE FRONT [LATCH-SIDE] WALL'S OUTSIDE, Y0 = THE FLOOR'S OUTSIDE, Z0 = THE RIGHT "
                          "WALL'S OUTSIDE. THE FLOOR TOWARD THE OPERATOR, THE FRONT WALL AT THE LEFT",
                      g54_short="X0 the front (latch-side) wall's outside, Y0 the floor's outside, Z0 the right "
                                "wall's outside; standing on its left end, floor toward the operator",
                      backing=("x", x1 - t - BOARD, x1 - t, None, None))
    for k, s in S.items():
        R = np.array(s["R"], float)
        assert abs(np.linalg.det(R) - 1.0) < 1e-9, k          # a rotation, not a mirror
        s["face"] = k
    return S


def to_machine(s, P):
    R = np.array(s["R"], float)
    return (np.asarray(P, float) - np.asarray(s["o"], float)) @ R.T


def mount_fn(s):
    return lambda P, a: to_machine(s, P)


def face_holes(B, face):
    """the face's holes with their machine XY (sorted for short moves: by X then Y in a serpentine)"""
    s = setups(B)[face]
    out = []
    t = B["box"]["t"]
    for h in B["holes"]:
        if h["face"] != face:
            continue
        c = list(h["c"])
        ax = h["axis"]
        # put the center on the outside face (its in-plane coordinates are what matter)
        c[ax] = s["o"][ax]
        q = to_machine(s, [c])[0]
        assert abs(q[2]) < 1e-6, (face, h["name"], q)
        out.append(dict(h, X=float(q[0]), Y=float(q[1]), c_face=c))
    return out


# ----------------------------------------------------------------------------------------------------------------------
# the programs
# ----------------------------------------------------------------------------------------------------------------------
def order(pts):
    """nearest-neighbor order from the first point"""
    rest = list(pts)
    if not rest:
        return []
    cur = min(rest, key=lambda p: (p["X"], p["Y"]))
    out = [cur]
    rest.remove(cur)
    while rest:
        cur = min(rest, key=lambda p: math.hypot(p["X"] - out[-1]["X"], p["Y"] - out[-1]["Y"]))
        out.append(cur)
        rest.remove(cur)
    return out


def helix_hole(p, X, Y, d, t, f_edge):
    """helical interpolation of a round hole with the 1/4 in. end mill, climb (G03), then a full turn at depth"""
    r_t = SS_TOOLS["SS-EM"]["d"] / 2
    rp = d / 2 - r_t
    f = f_edge * rp / (d / 2)                     # the center's feed for the edge's chip load on an inside arc
    zb = -(t + BELOW)
    p.g0(x=X + rp, y=Y)
    p.g0(z=1.0)
    p.g1(z=0.5, f=f)
    z = 0.5
    while z > zb + 1e-9:
        z = max(z - HELIX, zb)
        p.arc(X + rp, Y, -rp, 0.0, cw=False, z=z, f=f)
    p.arc(X + rp, Y, -rp, 0.0, cw=False, f=f)
    p.g1(z=1.0, f=f)
    p.g0(z=CLEAR)
    return 2 * math.pi * rp * (math.ceil((0.5 - zb) / HELIX) + 1)


def square_hole(p, X, Y, a, r, t, f_edge):
    """a rounded-square cutout (side a, corner r) with the 1/4 in. end mill: helix in its middle, out to the contour,
    once round it climbing (CCW), retract on the wall"""
    r_t = SS_TOOLS["SS-EM"]["d"] / 2
    h = a / 2 - r_t                               # the tool center's half-side
    rc = r - r_t                                  # the tool center's corner radius
    assert rc > 0
    zb = -(t + BELOW)
    rh = 1.5
    f = f_edge
    p.g0(x=X + rh, y=Y)
    p.g0(z=1.0)
    p.g1(z=0.5, f=f * 0.5)
    z = 0.5
    while z > zb + 1e-9:
        z = max(z - HELIX, zb)
        p.arc(X + rh, Y, -rh, 0.0, cw=False, z=z, f=f * 0.5)
    p.g1(x=X + h, y=Y, f=f * 0.5)
    p.g1(y=Y + h - rc, f=f)
    p.arc(X + h - rc, Y + h, -rc, 0.0, cw=False, f=f * rc / r)
    p.g1(x=X - h + rc, f=f)
    p.arc(X - h, Y + h - rc, 0.0, -rc, cw=False, f=f * rc / r)
    p.g1(y=Y - h + rc, f=f)
    p.arc(X - h + rc, Y - h, rc, 0.0, cw=False, f=f * rc / r)
    p.g1(x=X + h - rc, f=f)
    p.arc(X + h, Y - h + rc, 0.0, rc, cw=False, f=f * rc / r)
    p.g1(y=Y, f=f)
    p.g1(z=1.0, f=f)
    p.g0(z=CLEAR)


def program(B, face):
    s = setups(B)[face]
    t = B["box"]["t"]
    hs = face_holes(B, face)
    small = [h for h in hs if h["kind"] == "round" and h["d"] < SMALL]
    big = [h for h in hs if h["kind"] == "round" and h["d"] >= SMALL]
    sq = [h for h in hs if h["kind"] == "square"]
    title = "SAGINAW BOX %s: %d HOLES" % (face.upper() if face in ("door", "floor") else face.upper() + " WALL",
                                         len(hs))
    lst = []
    for h in hs:
        if h["kind"] == "square":
            lst.append("%.2f SQ R%.1f AT X%.2f Y%.2f" % (h["d"], h["r"], h["X"], h["Y"]))
        else:
            lst.append("D%.2f AT X%.2f Y%.2f" % (h["d"], h["X"], h["Y"]))
    hdr = ["PIECE E1, SAGINAW SCE-16EL1208SSLP: 304 STAINLESS, 14 GA [%.3f]. %s. QTY 1. HOLES FROM CAD/FT_MODEL.PY "
           "[ITS CUTS], FAB/PARTS.PY, MON_PARTS.PY AND EF_SAFETY.PY [THE SCREWS' CLEARANCE HOLES]: SHOP/PROGRAMS/"
           "OUT/BOX-HOLES.JSON" % (t, face.upper())]
    hdr += s["hold"]
    hdr += [s["g54"], "HOLES: " + "; ".join(lst),
            "DRILL UNDER 7 MM [SPOT, THEN A COBALT 135 DEG DRILL], INTERPOLATE THE REST WITH THE 1/4 IN. STAINLESS END "
            "MILL: HELIX %.1f A TURN TO %.1f UNDER THE SHEET [INTO THE BOARD], A FULL TURN AT DEPTH, CLIMB. SPEEDS ARE "
            "ESTIMATES FOR 304; FLOOD COOLANT. DEBURR BOTH SIDES AT THE BENCH" % (HELIX, BELOW)]
    p = M4.Prog(s["onum"], "BOX-" + face.upper(), title, header=hdr)
    p.writer = "BOX_HOLES.PY"
    if small:
        osm = order(small)
        p.tool("SS-SPOT", osm[0]["X"], osm[0]["Y"], CLEAR, op="spot %d holes D2.0 x 90 deg [Z-1.0], to start the drills"
               % len(small), rpm=SS_TOOLS["SS-SPOT"]["rpm"])
        p.drill([(h["X"], h["Y"]) for h in osm], 1.0, -1.0, f=SS_TOOLS["SS-SPOT"]["rpm"] * SS_TOOLS["SS-SPOT"]["mm_rev"],
                zi=CLEAR)
        for d in sorted({round(h["d"], 3) for h in small}):
            grp = order([h for h in small if abs(h["d"] - d) < 1e-3])
            k = drill_key(d)
            v = SS_TOOLS[k]
            tip = v["d"] / 2 / math.tan(math.radians(v["angle"] / 2))
            zb = -(t + BELOW + tip)
            p.tool(k, grp[0]["X"], grp[0]["Y"], CLEAR, op="drill %d x D%.2f through [Z%.2f: the full diameter %.1f "
                   "under the sheet]" % (len(grp), d, zb, BELOW), rpm=v["rpm"])
            p.drill([(h["X"], h["Y"]) for h in grp], 1.0, zb, f=v["rpm"] * v["mm_rev"], zi=CLEAR)
    if big or sq:
        em = SS_TOOLS["SS-EM"]
        f_edge = em["rpm"] * em["flutes"] * em["ipt"] * IN
        ob = order(big + sq)
        first = ob[0]
        r0 = (first["d"] / 2 - em["d"] / 2) if first["kind"] == "round" else 1.5
        p.tool("SS-EM", first["X"] + r0, first["Y"], CLEAR, op="interpolate %d holes%s" % (
            len(big), (" and %d latch cutouts" % len(sq)) if sq else ""), rpm=em["rpm"])
        for h in ob:
            if h["kind"] == "round":
                p.comment("D%.2f %s" % (h["d"], h["name"]))
                helix_hole(p, h["X"], h["Y"], h["d"], t, f_edge)
            else:
                p.comment("%.2f SQ R%.2f %s" % (h["d"], h["r"], h["name"]))
                square_hole(p, h["X"], h["Y"], h["d"], h["r"], t, f_edge)
    return p, hs


# ----------------------------------------------------------------------------------------------------------------------
# the check
# ----------------------------------------------------------------------------------------------------------------------
def face_slab(B, face):
    """(normal axis, outer face coordinate, sign of the outward normal, in-plane ranges) of the face's sheet"""
    bx = B["box"]
    if face == "door":
        return 2, bx["door_out"], +1, {0: bx["door_x"], 1: bx["door_y"]}
    if face == "floor":
        return 2, bx["floor_out"], -1, {0: bx["x"], 1: bx["y"]}
    zr = (bx["floor_out"], bx["rim"])
    return {"left": (0, bx["x"][0], -1, {1: bx["y"], 2: zr}), "right": (0, bx["x"][1], +1, {1: bx["y"], 2: zr}),
            "front": (1, bx["y"][0], -1, {0: bx["x"], 2: zr}), "back": (1, bx["y"][1], +1, {0: bx["x"], 2: zr})}[face]


def model(B, face, lo, hi, h):
    """grid, the sheet before (start) and after (target), and the backing board (fixture), in the model frame"""
    g = M4.Grid(lo, hi, h)
    X = g.coords()
    t = B["box"]["t"]
    ax, f0, sg, rng = face_slab(B, face)
    inner = f0 - sg * t
    a0, a1 = min(f0, inner), max(f0, inner)
    start = (X[ax] >= a0) & (X[ax] <= a1)
    for k, (u0, u1) in rng.items():
        start &= (X[k] >= u0) & (X[k] <= u1)
    target = start.copy()
    for hh in face_holes(B, face):
        c = hh["c_face"]
        ks = [k for k in range(3) if k != ax]
        if hh["kind"] == "round":
            d2 = sum((X[k] - c[k]) ** 2 for k in ks)
            target &= ~(d2 <= (hh["d"] / 2) ** 2)
        else:
            a, r = hh["d"] / 2, hh["r"]
            du, dv = np.abs(X[ks[0]] - c[ks[0]]), np.abs(X[ks[1]] - c[ks[1]])
            inside = (du <= a) & (dv <= a) & ~((du > a - r) & (dv > a - r) & ((du - (a - r)) ** 2 + (dv - (a - r)) ** 2 > r * r))
            target &= ~inside
    # the backing board behind the sheet
    s = setups(B)[face]
    bax, b0, b1, br0, br1 = s["backing"]
    k = "xyz".index(bax)
    fx = (X[k] >= b0) & (X[k] <= b1)
    if br0 is not None:
        fx &= (X[0] >= br0[0]) & (X[0] <= br0[1]) & (X[1] >= br1[0]) & (X[1] <= br1[1])
    else:
        for kk, (u0, u1) in rng.items():
            fx &= (X[kk] >= u0 + 4) & (X[kk] <= u1 - 4)
    fx &= ~start
    return g, start, target, fx


def boxes_for(B, face):
    ax, f0, sg, rng = face_slab(B, face)
    t = B["box"]["t"]
    nlo, nhi = (f0 - 4.0, f0 + 3.0) if sg > 0 else (f0 - 3.0, f0 + 4.0)
    if sg > 0:
        nlo = min(nlo, f0 - t - 3.0)
    else:
        nhi = max(nhi, f0 + t + 3.0)
    lo, hi = [0.0] * 3, [0.0] * 3
    lo[ax], hi[ax] = nlo, nhi
    for k, (u0, u1) in rng.items():
        lo[k], hi[k] = u0 - 2.0, u1 + 2.0
    out = [("whole %s" % face, tuple(lo), tuple(hi), 0.75)]
    for hh in face_holes(B, face):
        c = hh["c_face"]
        rr = (hh["d"] / 2 * (math.sqrt(2) if hh["kind"] == "square" else 1.0)) + 4.0
        lo2, hi2 = list(lo), list(hi)
        lo2[ax], hi2[ax] = (f0 - t - 2.0, f0 + 1.5) if sg > 0 else (f0 - 1.5, f0 + t + 2.0)
        for k in rng:
            lo2[k], hi2[k] = c[k] - rr, c[k] + rr
        res = 0.1 if hh["d"] < 30 else 0.2
        out.append(("%s D%.2f at X%.2f Y%.2f" % (hh["name"].split(",")[0], hh["d"], hh["X"], hh["Y"]), tuple(lo2),
                    tuple(hi2), res))
    return out


def drop_slugs(g, start, final, target, res):
    """the pieces a cut frees (a bore's slug, a cutout's corners) fall out: drop every piece of what is left that
    holds none of the finished sheet, then score what is left again. fell_out_cm3: finished sheet in a piece cut off
    from the sheet's largest piece (the sheet falling apart; 0 for holes)."""
    from scipy import ndimage
    lab, n = ndimage.label(final)
    vox = g.h ** 3 / 1000.0
    if n <= 1:
        res.update(slugs=0, slug_cm3=0.0, fell_out_cm3=0.0)
        return final
    keep = set(int(v) for v in np.unique(lab[final & target])) - {0}
    sizes = np.bincount(lab.ravel(), weights=(final & target).ravel().astype(float))
    sizes[0] = 0
    main = int(np.argmax(sizes))
    freed = final & ~np.isin(lab, sorted(keep))
    off = final & target & (lab != main)
    fin = final & ~freed
    left = fin & ~target
    ld = ndimage.distance_transform_edt(left, sampling=g.h) if left.any() else np.zeros(1)
    thick = left & (ld > 1.01 * g.h) if left.any() else left
    to_rm = start & ~target
    res.update(slugs=n - len(keep), slug_cm3=round(float(freed.sum() * vox), 4),
               fell_out_cm3=round(float(off.sum() * vox), 4),
               removed_pct=round(100.0 * float((to_rm & ~fin).sum()) / max(int(to_rm.sum()), 1), 1),
               left_cm3=round(float(left.sum() * vox), 4), left_thick_cm3=round(float(thick.sum() * vox), 4),
               left_max_mm=round(float(ld.max()), 2), left_at=M4.clusters(thick, g, ld))
    return fin


def run_face(B, face):
    s = setups(B)[face]
    prog, hs = program(B, face)
    OUTD.mkdir(exist_ok=True)
    PLOTS.mkdir(parents=True, exist_ok=True)
    fn = "%s_%s.nc" % (prog.onum, prog.name)
    text = prog.text(date="2026-12-18")
    (OUTD / fn).write_text(text)
    moves = M4.interp(text)
    checks = []
    for k, (label, lo, hi, h) in enumerate(boxes_for(B, face)):
        g, start, target, fx = model(B, face, lo, hi, h)
        res, final, _ = M4.simulate(text, prog.tools_by_h(), g, start, target, mount_fn(s), fixture=fx,
                                    expect="none: the holes are finished (deburr at the bench)", moves=moves)
        final = drop_slugs(g, start, final, target, res)
        res["check"] = label
        checks.append(res)
        if k == 0:
            ax = face_slab(B, face)[0]
            M4.backplot(PLOTS / fn.replace(".nc", ".png"), "%s %s: %s" % (prog.onum, "E1", prog.title), moves, g,
                        final, target, mount_fn(s), gouge=start & ~final & target, fixture=fx, top_axis=ax)
        del g, start, target, fx, final
    fine = checks[1:] or checks
    # the backing board's cut: how deep under the sheet (expected <= BELOW + a drill's tip)
    res = dict(face=face, file="box/" + fn, onum=prog.onum, lines=len(text.splitlines()), holes=len(hs),
               tools=["T%d %s" % (h, M4.tool(k)["name"]) for k, h in sorted(prog.tmap.items(), key=lambda kv: kv[1])],
               ops=prog.ops, run_min=round(M4.run_minutes(moves), 2), g54=s["g54_short"],
               removed_pct=round(min(c["removed_pct"] for c in fine), 1),
               gouge_cm3=round(sum(c["gouge_cm3"] for c in fine), 4),
               gouge_deep_cm3=round(sum(c["gouge_deep_cm3"] for c in fine), 4),
               gouge_max_mm=max(c["gouge_max_mm"] for c in fine),
               left_cm3=round(sum(c["left_cm3"] for c in fine), 4),
               left_thick_cm3=round(sum(c["left_thick_cm3"] for c in fine), 4),
               left_max_mm=max(c["left_max_mm"] for c in fine),
               rapid_hits=sum((c["rapid_hits"] for c in checks), []),
               holder_hits=sum((c["holder_hits"] for c in checks), []),
               backing_cut_cm3=round(max(c["fixture_cut_cm3"] for c in checks), 4),
               slug_cm3=round(sum(c["slug_cm3"] for c in fine), 3),
               fell_out_cm3=round(sum(c["fell_out_cm3"] for c in checks), 4),
               checks=checks,
               hole_list=[dict(name=h["name"], kind=h["kind"], d=round(h["d"], 3), X=round(h["X"], 3),
                               Y=round(h["Y"], 3), source=h["source"]) for h in hs])
    return res


def conflicts(B):
    """Saginaw's own latch cutout against the window stack (see the docstring)"""
    sl = B["saginaw_latch"]
    w = B["window"]
    cx, cy = sl["c"]
    a, r = sl["a"] / 2, sl["r"]
    wx, wy = w["c"]
    # the cutout's farthest point from the window's center: a corner arc's far side
    far = max(math.hypot(cx + sx * (a - r) - wx, cy + sy * (a - r) - wy) + r for sx in (-1, 1) for sy in (-1, 1))
    hits = []
    for h in B["holes"]:
        if h["face"] != "door" or h["kind"] != "round" or h["d"] > 10:
            continue
        du, dv = abs(h["c"][0] - cx), abs(h["c"][1] - cy)
        # signed distance from the hole's center to the rounded square
        qx, qy = du - (a - r), dv - (a - r)
        dist = math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - r
        if dist < h["d"] / 2:
            hits.append(dict(hole=h["name"], overlap_mm=round(h["d"] / 2 - dist, 2)))
    return [dict(what="Saginaw's own latch cutout (0.792 in. square at x %.2f, y %.2f) stays in the door: only part "
                      "of it is inside the D%.0f window bore; it reaches r %.1f from the window's center, under MK-02a's "
                      "gasket face (r %.0f-%.0f)" % (cx, cy, 2 * w["bore_r"], far, w["bore_r"], w["ring_r"]),
                 far_r=round(far, 2), screw_holes_breaking_in=hits)]


def hole_map(B, results):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, FancyBboxPatch, Rectangle
    S = setups(B)
    faces = ["door", "floor", "front", "back", "left", "right"]
    fig, axs = plt.subplots(3, 2, figsize=(15, 15.5))
    for ax, face in zip(axs.ravel(), faces):
        s = S[face]
        w, hgt = s["size"]
        ax.add_patch(Rectangle((0, 0), w, hgt, fill=False, lw=1.2, color="0.3"))
        for h in face_holes(B, face):
            col = "#1f5fa8" if h["source"].startswith("ft_model") else "#c2521b"
            if h["kind"] == "round":
                ax.add_patch(Circle((h["X"], h["Y"]), h["d"] / 2, fill=False, lw=1.0, color=col))
                lab = "Ø%.1f" % h["d"] if h["d"] >= SMALL else ""
            else:
                a = h["d"]
                ax.add_patch(FancyBboxPatch((h["X"] - a / 2 + h["r"], h["Y"] - a / 2 + h["r"]), a - 2 * h["r"],
                                            a - 2 * h["r"], boxstyle="round,pad=%.3f" % h["r"], fill=False, lw=1.0,
                                            color=col))
                lab = "latch %.1f sq" % a
            if lab:
                ax.annotate("%s\n(%.1f, %.1f)" % (lab, h["X"], h["Y"]), (h["X"], h["Y"]), fontsize=6.5,
                            ha="center", va="center", color="0.1")
        if face == "door":
            sl = B["saginaw_latch"]
            q = to_machine(s, [[sl["c"][0], sl["c"][1], s["o"][2]]])[0]
            a = sl["a"]
            ax.add_patch(FancyBboxPatch((q[0] - a / 2 + sl["r"], q[1] - a / 2 + sl["r"]), a - 2 * sl["r"],
                                        a - 2 * sl["r"], boxstyle="round,pad=%.3f" % sl["r"], fill=True, lw=0.5,
                                        color="0.8", alpha=0.6))
            ax.annotate("Saginaw's latch cutout\n(as bought)", (q[0], q[1] - 16), fontsize=6, ha="center", color="0.4")
        ax.annotate("G54 X0 Y0", (0, 0), (8, -14), textcoords="offset points", fontsize=7, color="k")
        ax.plot([0], [0], "k+", ms=12)
        r = [x for x in results if x["face"] == face][0]
        import textwrap
        ax.set_title("%s %s: %d holes, %.1f min (model)\n%s" % (s["onum"], face, r["holes"], r["run_min"],
                                                                 textwrap.fill(s["g54_short"], 90)), fontsize=8.5)
        ax.set_xlim(-15, w + 15)
        ax.set_ylim(-20, hgt + 15)
        ax.set_aspect("equal")
        ax.set_xlabel("machine X (mm)", fontsize=8)
        ax.set_ylabel("machine Y (mm)", fontsize=8)
        ax.tick_params(labelsize=7)
    fig.suptitle("Saginaw SCE-16EL1208SSLP (E1): every hole, in each setup's G54, seen from outside\n(blue: "
                 "ft_model's cuts; orange: screw holes and latch cutouts the model doesn't cut; small holes unlabeled: "
                 "see out/box.md)", fontsize=10)
    fig.tight_layout()
    fig.savefig(OUTD / "box-holes.png", dpi=110)
    plt.close(fig)


def write_md(B, results, conf):
    L = ["# The box's holes: six VF-4 programs (issue 486)", "",
         "Written by [`../box_holes.py`](../box_holes.py) from [`box-holes.json`](box-holes.json). Every program is "
         "checked on a voxel model (mill4.py) and **proven only in simulation**. Positions are in each setup's G54, "
         "seen from outside. Hole map: [`../box/box-holes.png`](../box/box-holes.png).", "",
         "| Program | Face | Holes | Run (min, model) | Removed | Gouge deeper than a voxel | Left thicker than a voxel | "
         "Rapids, holder hits | Backing cut (cm3) |", "|---|---|---|---|---|---|---|---|---|"]
    for r in results:
        L.append("| [`%s`](../%s) | %s | %d | %.1f | %.1f %% | %.4f cm3 (max %.2f mm) | %.4f cm3 | %d, %d | %.2f |" % (
            r["onum"], r["file"], r["face"], r["holes"], r["run_min"], r["removed_pct"], r["gouge_deep_cm3"],
            r["gouge_max_mm"], r["left_thick_cm3"], len(r["rapid_hits"]), len(r["holder_hits"]), r["backing_cut_cm3"]))
    L += ["", "## Every hole", "", "| Program | Feature | Size | X | Y | From |", "|---|---|---|---|---|---|"]
    for r in results:
        for h in r["hole_list"]:
            size = ("%.2f sq, R5" % h["d"]) if h["kind"] == "square" else "Ø%.2f" % h["d"]
            L.append("| %s | %s | %s | %.2f | %.2f | %s |" % (r["onum"], h["name"], size, h["X"], h["Y"], h["source"]))
    L += ["", "## G54 for each setup", ""]
    for r in results:
        L.append("- **%s (%s):** %s." % (r["onum"], r["face"], r["g54"]))
    L += ["", "## Found", ""]
    for c in conf:
        L.append("- %s. Screw holes that break into it: %s." % (c["what"], ", ".join(
            "%s (%.2f mm)" % (x["hole"], x["overlap_mm"]) for x in c["screw_holes_breaking_in"]) or "none"))
    (OUTJ / "box.md").write_text("\n".join(L) + "\n")


def main(argv):
    if "--extract" in argv:
        extract()
        return 0
    B = load()
    want = [a for a in argv[1:] if not a.startswith("-")]
    results = []
    for face in ("door", "floor", "front", "back", "left", "right"):
        if want and face not in want:
            continue
        r = run_face(B, face)
        results.append(r)
        print("%-6s %s  %2d holes  %5.2f min  removed %5.1f %%  gouge deep %.4f cm3 (max %.2f mm)  left thick %.4f cm3 "
              "(max %.2f)  rapids %d  holder %d  backing cut %.3f cm3" % (
                  face, r["file"], r["holes"], r["run_min"], r["removed_pct"], r["gouge_deep_cm3"], r["gouge_max_mm"],
                  r["left_thick_cm3"], r["left_max_mm"], len(r["rapid_hits"]), len(r["holder_hits"]),
                  r["backing_cut_cm3"]), flush=True)
    conf = conflicts(B)
    jp = OUTJ / "box.json"
    old = []
    if want and jp.exists():
        old = [r for r in json.loads(jp.read_text())["programs"] if r["face"] not in want]
    allr = sorted(old + results, key=lambda r: r["onum"])
    jp.write_text(json.dumps(dict(programs=allr, conflicts=conf), indent=1))
    if len(allr) == 6:
        hole_map(B, allr)
        write_md(B, allr, conf)
    for c in conf:
        print("conflict:", c["what"], c["screw_holes_breaking_in"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
