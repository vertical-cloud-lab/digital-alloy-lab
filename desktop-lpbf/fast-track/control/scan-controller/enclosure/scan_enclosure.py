#!/usr/bin/env python3
"""FT-1 scan controller enclosure (issue 551): a Hammond 1590D die-cast aluminum box with the board on standoffs,
connector cutouts in one long wall, a bent aluminum hood with EMC cable glands over the pluggable terminals, a ground
stud and engraved labels. scan_enclosure_extra.py adds the other two options, the placement in FT-1 with its clash
check, and the renders.

    python scan_enclosure.py build                 # out/*.step, out/*.stl, out/enclosure.json
    python scan_enclosure.py options               # out/options.json and the three options' concept models
    python scan_enclosure.py place                 # out/placement.json: FT-1 positions, clashes, clearances
    xvfb-run -a python scan_enclosure.py render    # img/*.png
    xvfb-run -a python scan_enclosure.py video     # img/video/*.png, 1920 x 1080

Box frame (mm): origin at the box's outside bottom center, +x along its length, +y across it with the connector
("front") wall at y = -W/2, +z up, lid on top. Board frame: KiCad's (origin at the board's top-left corner, +x right,
+y down, connector edge at y = h). KiCad's 3D models have +y up (model Y = -footprint y).

Labels on numbers: "drawing" = Hammond's dimensioned drawing (data sheet); "KiCad model" = KiCad 9's stock 3D model of
the footprint the board uses (read on this runner); "plan" = the board plan in ../kicad/design.py; "est." = estimate.
"""
from __future__ import annotations

import json
import math
import os
import pathlib
import sys

import cadquery as cq

HERE = pathlib.Path(__file__).resolve().parent
SC = HERE.parent                                    # control/scan-controller
FT = HERE.parents[2]                                # desktop-lpbf/fast-track
sys.path.insert(0, str(FT / "cad"))
sys.path.insert(0, str(FT.parent / "cad"))
from vendor.electronics import connectors as CON    # noqa: E402
from vendor.electronics import geom as G            # noqa: E402

V = cq.Vector
OUT = HERE / "out"
IMG = HERE / "img"
SCRATCH = pathlib.Path(os.environ.get("SCX_SCRATCH", "/tmp/scx"))
KICAD_STEP = SC / "kicad" / "out" / "scan-controller.step"
KICAD3D = pathlib.Path(os.environ.get("KICAD9_3DMODEL_DIR", "/usr/share/kicad/3dmodels"))
AL = "#c3c7cc"                                       # natural die-cast aluminum, for the renders

# --------------------------------------------------------------------------------------------------------------------
# Hammond 1590D (drawing "1590D", mm, read 2026-12-17)
# --------------------------------------------------------------------------------------------------------------------
HB = dict(
    model="Hammond 1590D", L=187.75, W=119.5, H=56.0,        # outside, box + lid
    floor=2.5, lid_t=1.9, lid_total=4.0,                     # floor; lid plate; lid plate + lip
    in_floor=(178.86, 111.61), in_rim=(183.25, 115.00),      # inside length x width at the floor and at the rim
    in_h=51.0,
    screws=[(sx * 89.0, sy * 55.0) for sx in (-1, 1) for sy in (-1, 1)] + [(0.0, -55.0), (0.0, 55.0)],  # 178 x 110
    boss_r=55.0 - 100.11 / 2,                                # 4.94: the mid bosses leave 100.11 clear
    lid_lip=(182.00, 111.24),                                # the lid's lip outline (drawing), wall 2.0 (est.)
    screw="6-32 UNC pan head, 6 (supplied)", lid_hole=4.0,
    r_out=6.0,                                               # outside corner radius (est. from the drawing's view)
    material="die-cast aluminum, natural finish (Hammond: diecast aluminum alloy; A380 class, est.)",
)
H_BODY = HB["H"] - HB["lid_t"]                               # the rim, 54.1 above the bottom
SLOPE_Y = ((HB["in_rim"][1] - HB["in_floor"][1]) / 2) / (H_BODY - HB["floor"])   # inside draft per mm of z
SLOPE_X = ((HB["in_rim"][0] - HB["in_floor"][0]) / 2) / (H_BODY - HB["floor"])
RHO_AL = 2.74e-3                                             # g/mm3, A380 (published); 5052 is 2.68 (published)

# --------------------------------------------------------------------------------------------------------------------
# The board (plan; ../kicad/design.py and ../design/board_spec.json override these when they load)
# --------------------------------------------------------------------------------------------------------------------
STANDOFF = 8.0                                               # M3 x 8 hex standoffs, F-F, 5.5 AF
Z_B0 = HB["floor"] + STANDOFF                                # board bottom 10.5, top 12.1 (box frame)
GAP = 1.0                                                    # board edge to the front wall's inside (plan)

# edge parts: KiCad 9 stock models of the footprints in design.py. face = the mating plane's distance in front of pin
# row 1 (D-sub: its flange's front face), pin1 = pin 1's x offset from the part's center (D-sub), body = (width,
# height above the board) of the header's model
EDGE = {
    "J2": dict(label="XY2-100 HEAD", what="DB-25 female, right angle (CONNFLY DS1037-25FNAKT74-0CC)", kind="dsub",
               model="Connector_Dsub.3dshapes/DSUB-25_Socket_Horizontal_P2.77x2.84mm_EdgePinOffset9.90mm_Housed_"
                     "MountingHolesOffset11.32mm.step",
               x=37.0, face=13.1, pin1=16.62, zc=6.25, shell=(37.9, 7.9), flange=(53.1, 12.5)),
    "J3": dict(label="LASER", what="4-pin 3.81 mm pluggable header, right angle (KF2EDGR-3.81-4P)", kind="term",
               model="Connector_Phoenix_MC.3dshapes/PhoenixContact_MC_1,5_4-G-3.81_1x04_P3.81mm_Horizontal.step",
               x=99.0, face=8.0, n=4, pitch=3.81, body=(16.63, 7.55), gland="EMC"),
    "J4": dict(label="STATUS IN", what="5-pin 3.81 mm pluggable header, right angle (KF2EDGR-3.81-5P)", kind="term",
               model="Connector_Phoenix_MC.3dshapes/PhoenixContact_MC_1,5_5-G-3.81_1x05_P3.81mm_Horizontal.step",
               x=128.5, face=8.0, n=5, pitch=3.81, body=(20.44, 7.55), gland="EMC"),
    "J1": dict(label="24 V", what="2-pin 5.08 mm pluggable header, right angle (KF2EDGR-5.08-2P)", kind="term",
               model="Connector_Phoenix_MSTB.3dshapes/PhoenixContact_MSTBA_2,5_2-G-5,08_1x02_P5.08mm_Horizontal.step",
               x=150.5, face=10.0, n=2, pitch=5.08, body=(12.16, 8.6), gland="nylon"),
}
PICO = dict(model="Module.3dshapes/RaspberryPi_Pico.step", x=139.2, y=15.5, usb_zc=2.2, usb=(7.9, 2.65))
BOARD = dict(w=166.0, h=100.0, t=1.6, notch=dict(cx=83.0, cy=100.2, r=6.0),
             holes=[(5.0, 5.0), (5.0, 93.0), (161.0, 93.0), (106.0, 5.0)],
             tall=[dict(ref="PS1", what="B0505S-1WR3 (SIP-4)", x=68.0, y=50.0, w=11.6, d=6.0, h=10.2),
                   dict(ref="PS2", what="B0512S-1WR3 (SIP-4)", x=110.0, y=50.0, w=11.6, d=6.0, h=10.2),
                   dict(ref="C1", what="33 uF 100 V electrolytic, 10 x 12.5 (est.)", x=141.1, y=36.4, dia=10.0,
                        h=12.5)])


def plan():
    """The board plan: design.py's numbers (board size, notch, holes, part positions), then board_spec.json's final
    placement if the main agent has published one."""
    p = dict(json.loads(json.dumps(BOARD)), edge=json.loads(json.dumps(EDGE)), pico=dict(PICO), source="defaults")
    try:
        sys.path.insert(0, str(SC / "kicad"))
        import design as D                                        # noqa: PLC0415
        p["w"], p["h"] = float(D.BOARD_W), float(D.BOARD_H)
        p["notch"] = dict(D.NOTCH)
        p["holes"] = [tuple(h) for h in D.HOLES]
        for part in D.PARTS:
            if part.ref in p["edge"] and part.pos:
                p["edge"][part.ref]["x"] = float(part.pos[0])
            if part.ref == "A1" and part.pos:
                p["pico"]["x"], p["pico"]["y"] = float(part.pos[0]), float(part.pos[1])
            for t in p["tall"]:
                if part.ref == t["ref"] and part.pos:
                    t["x"], t["y"] = float(part.pos[0]), float(part.pos[1])
        p["source"] = "kicad/design.py"
    except Exception as e:  # noqa: BLE001
        p["source"] = f"defaults (design.py not loaded: {e.__class__.__name__})"
    try:
        # the placed board (footprint origins = pin 1 for the edge parts; bboxes are courtyards)
        pl = json.load(open(SC / "kicad" / "out" / "placement.json"))
        rows = {r["ref"]: r for r in pl.get("parts", [])}
        for ref, e in p["edge"].items():
            r = rows.get(ref)
            if not r or abs(float(r.get("rot", 0.0))) > 0.1:
                continue
            e["pin_y"] = float(r["y"])
            e["x"] = (float(r["x"]) - e["pin1"]) if e["kind"] == "dsub" else (float(r["x"]) + (e["n"] - 1) * e["pitch"] / 2)
        if "A1" in rows:
            p["pico"]["x"], p["pico"]["y"] = float(rows["A1"]["x"]), float(rows["A1"]["y"])
        for t in p["tall"]:
            r = rows.get(t["ref"])
            if r and r.get("bbox"):
                b = r["bbox"]
                t["x"], t["y"] = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        p["source"] += " + kicad/out/placement.json"
    except Exception:  # noqa: BLE001
        pass
    try:
        bs = json.load(open(SC / "design" / "board_spec.json"))
        fin = bs.get("placement") or bs.get("final_placement")
        if isinstance(fin, dict):
            for ref, v in fin.items():
                if ref in p["edge"] and isinstance(v, dict) and "x" in v:
                    p["edge"][ref]["x"] = float(v["x"])
            p["source"] += " + board_spec.json placement"
    except Exception:  # noqa: BLE001
        pass
    return p


# --------------------------------------------------------------------------------------------------------------------
# Frames
# --------------------------------------------------------------------------------------------------------------------
def wall_y_in(z):
    """|y| of the long walls' inside face at height z (the casting's draft opens it toward the rim)."""
    return HB["in_floor"][1] / 2 + (z - HB["floor"]) * SLOPE_Y


def wall_x_in(z):
    return HB["in_floor"][0] / 2 + (z - HB["floor"]) * SLOPE_X


def zt(p):
    return Z_B0 + p["t"]


def board_y0(p):
    """Box y of the board's connector edge: GAP inside the front wall's inside face at the board's top."""
    return -(wall_y_in(zt(p)) - GAP)


def b2b(p, x, y):
    """Board (KiCad) x, y -> box x, y."""
    return (x - p["w"] / 2, board_y0(p) + (p["h"] - y))


def edge_pin_y(p, e):
    """Board y of an edge part's pin row 1: the D-sub's flange front on the wall's inside face; the headers' mating
    faces on the board edge."""
    if "pin_y" in e:
        return e["pin_y"]
    return (p["h"] + GAP - e["face"]) if e["kind"] == "dsub" else (p["h"] - e["face"])


def edge_center(p, ref):
    e = p["edge"][ref]
    x, _ = b2b(p, e["x"], 0.0)
    z = zt(p) + (e["zc"] if e["kind"] == "dsub" else e["body"][1] / 2 + 0.4)
    return x, z


# --------------------------------------------------------------------------------------------------------------------
# Small helpers
# --------------------------------------------------------------------------------------------------------------------
def rrect(lx, ly, r, z0, h, cx=0.0, cy=0.0):
    w = cq.Workplane("XY").rect(lx, ly).extrude(h)
    if r > 0:
        w = w.edges("|Z").fillet(r)
    return w.val().translate(V(cx, cy, z0))


def frustum(a0, b0, z0, a1, b1, z1):
    """A ruled loft between two centered rectangles (the drafted inside of the casting)."""
    def wire(a, b, z):
        return cq.Wire.makePolygon([V(-a / 2, -b / 2, z), V(a / 2, -b / 2, z), V(a / 2, b / 2, z), V(-a / 2, b / 2, z)],
                                   close=True)
    return cq.Solid.makeLoft([wire(a0, b0, z0), wire(a1, b1, z1)], ruled=True)


def text_solid(txt, size, depth, bold=True):
    w = cq.Workplane("XY").text(txt, size, depth, kind="bold" if bold else "regular", font="DejaVu Sans",
                                halign="center", valign="center", combine=False)
    vals = w.vals()
    return vals[0] if len(vals) == 1 else cq.Compound.makeCompound(vals)


def engrave(body, txt, size, origin, xdir, normal, depth=0.4):
    """Cut txt into a face: origin on the face, normal out of it, xdir = the text's reading direction."""
    t = text_solid(txt, size, depth + 0.6).translate(V(0, 0, -depth))
    return body.cut(G.place(t, origin, xdir, normal))


def d_cut(top, h, depth, y_out, xc, zc, side_deg=10.0):
    """A D-sub 'D' cutter through a wall normal to y, wide side up, from y_out going +y (into the box) by depth."""
    bot = top - 2 * h * math.tan(math.radians(side_deg))
    pts = [(-top / 2, h / 2), (top / 2, h / 2), (bot / 2, -h / 2), (-bot / 2, -h / 2)]
    s = cq.Workplane("XZ").polyline(pts).close().extrude(-depth).val()        # XZ normal is -y: extrude(-d) goes +y
    return s.translate(V(xc, y_out, zc))


def load_model(rel):
    """A KiCad library STEP as one shape, cached as BREP under SCX_SCRATCH (each STEP takes a few seconds)."""
    path = KICAD3D / rel
    if not path.exists():
        return None
    key = SCRATCH / "kicad3d" / (path.stem + ".brep")
    key.parent.mkdir(parents=True, exist_ok=True)
    if key.exists():
        return cq.Shape.importBrep(str(key))
    s = cq.importers.importStep(str(path)).val()
    s.exportBrep(str(key))
    return s


# --------------------------------------------------------------------------------------------------------------------
# The box, its lid and its cutouts
# --------------------------------------------------------------------------------------------------------------------
def box_body():
    """The 1590D body: straight outside (the real one has a slight outside draft too), drafted inside, six screw
    bosses full height (r 4.94 from the drawing's 100.11 clear width), 6-32 tapped holes 12 deep."""
    L, W = HB["L"], HB["W"]
    outer = rrect(L, W, HB["r_out"], 0.0, H_BODY)
    inner = frustum(*HB["in_floor"], HB["floor"], HB["in_rim"][0] + 0.02, HB["in_rim"][1] + 0.02, H_BODY + 0.01)
    body = outer.cut(inner)
    bosses = G.comp([G.cyl(HB["boss_r"], (x, y, HB["floor"] - 0.5), "z", H_BODY - HB["floor"] + 0.5)
                     for x, y in HB["screws"]]).intersect(outer)
    body = body.fuse(bosses).clean()
    taps = G.comp([G.cyl(1.35, (x, y, H_BODY - 12.0), "z", 12.5) for x, y in HB["screws"]])    # #36 drill, 2.7
    return body.cut(taps)


def lid():
    L, W = HB["L"], HB["W"]
    plate = rrect(L, W, HB["r_out"], H_BODY, HB["lid_t"])
    lx, ly = HB["lid_lip"]
    lip_h = HB["lid_total"] - HB["lid_t"]
    lip = rrect(lx, ly, 3.0, H_BODY - lip_h, lip_h).cut(rrect(lx - 4.0, ly - 4.0, 1.0, H_BODY - lip_h - 1, lip_h + 2))
    lip = lip.cut(G.comp([G.cyl(HB["boss_r"] + 0.5, (x, y, H_BODY - lip_h - 1), "z", lip_h + 2)
                          for x, y in HB["screws"]]))
    holes = G.comp([G.cyl(HB["lid_hole"] / 2, (x, y, H_BODY - 1), "z", HB["lid_t"] + 2) for x, y in HB["screws"]])
    return plate.fuse(lip).cut(holes).clean()


def lid_screws():
    """6-32 x 1/2 in. pan heads (supplied with the box): head 6.6 x 2.4 (est.)."""
    out = []
    for x, y in HB["screws"]:
        out += [G.cyl(3.3, (x, y, HB["H"]), "z", 2.4), G.cyl(1.7, (x, y, HB["H"] - 12.7), "z", 12.7)]
    return G.comp(out)


SPOT = dict(w=62.0, h=18.0, depth=2.0, r=2.0)      # outside spot-face at the DB-25: leaves ~1.4 mm of wall (est.)
HOOD = dict(t=1.5, depth=32.0, z0=4.0, z1=36.0, tab=10.0, gland_z=20.0, gland_hole=16.3)
STUD = dict(x=-78.0, z=40.0, d=5.0, L=20.0)        # M5 ground stud through the front wall
FLOOR_HOLES = [(sx * 60.0, sy * 25.0) for sx in (-1, 1) for sy in (-1, 1)]
ETH = dict(y=25.0, z=30.0, w=16.5, h=14.0)         # left end wall: engraved outline, drill when the module is fitted


def openings(p):
    """Every opening the box gets, with what it is for (box frame). Used for the cutters, the hood and the JSON."""
    out = {}
    for ref, e in p["edge"].items():
        x, z = edge_center(p, ref)
        if e["kind"] == "dsub":
            # D cutout sized to pass the mating plug's (male) shell, 10-degree sides (est., MIL-DTL-24308 B-size
            # practice); 4-40 jack posts at 47.04 c/c through 3.2 mm holes clamp the flange to the wall
            out[ref] = dict(kind="dsub", x=x, z=z, top=41.0, h=11.0, holes_cc=47.04, hole_d=3.2,
                            what=e["what"], label=e["label"])
        else:
            # the plug passes the wall: the header's width (KiCad model) + 1.0 a side, 11 tall (plug ~9, est.)
            w = round(e["body"][0] + 2.0, 1)
            out[ref] = dict(kind="term", x=x, z=z, w=w, h=11.0, what=e["what"], label=e["label"], gland=e["gland"])
    px, py = b2b(p, p["pico"]["x"], p["pico"]["y"])
    out["USB"] = dict(kind="usb", wall="right end (+x)", y=round(py, 2), z=round(zt(p) + p["pico"]["usb_zc"], 2),
                      w=12.0, h=9.0, what="Pico 2 micro-USB: a cable with a slim micro-B overmold (11 x 8 or less, "
                                          "straight for 10 mm or more) reaches the receptacle 10.9 mm in. A panel-mount "
                                          "extension's straight male plug does not fit the 6.9 mm inside")
    return out


def hood_span(op):
    """The hood's outer x range: the three terminal openings and their M16 glands' lock nuts (AF 22, 12.7 corner)."""
    xs = [op[r]["x"] for r in ("J3", "J4", "J1")]
    return min(xs) - 12.7 - 0.5 - HOOD["t"], max(xs) + 12.7 + 0.5 + HOOD["t"]


def hood_screw_x(op):
    hx0, hx1 = hood_span(op)
    return [hx0 + 6.0, (hx0 + hx1) / 2, hx1 - 6.0]


def cutters(p, op):
    W, L = HB["W"], HB["L"]
    yo = -W / 2 - 0.5
    cs = []
    for ref, g in op.items():
        if g["kind"] == "dsub":
            cs.append(d_cut(g["top"], g["h"], 8.0, yo, g["x"], g["z"]))
            for sx in (-1, 1):
                cs.append(G.cyl(g["hole_d"] / 2, (g["x"] + sx * g["holes_cc"] / 2, yo, g["z"]), "y", 8.0))
            # outside spot-face so the jack posts and the mating plug see a ~1.4 mm wall (est.)
            cs.append(G.rbox(g["x"] - SPOT["w"] / 2, g["x"] + SPOT["w"] / 2, -W / 2 - 1.0, -W / 2 + SPOT["depth"],
                             g["z"] - SPOT["h"] / 2, g["z"] + SPOT["h"] / 2, r=SPOT["r"], edges="|Y"))
        elif g["kind"] == "term":
            cs.append(G.rbox(g["x"] - g["w"] / 2, g["x"] + g["w"] / 2, yo, yo + 8.0, g["z"] - g["h"] / 2,
                             g["z"] + g["h"] / 2, r=1.0, edges="|Y"))
        elif g["kind"] == "usb":
            cs.append(G.rbox(L / 2 - 8.0, L / 2 + 1.0, g["y"] - g["w"] / 2, g["y"] + g["w"] / 2, g["z"] - g["h"] / 2,
                             g["z"] + g["h"] / 2, r=1.0, edges="|X"))
    for x in hood_screw_x(op):                                   # M3 tapped through (2.7 mm wall: ~5 threads)
        cs.append(G.cyl(1.25, (x, yo, HOOD["z1"] + HOOD["tab"] / 2), "y", 6.0))
    cs.append(G.cyl(2.75, (STUD["x"], yo, STUD["z"]), "y", 8.0))                       # M5 stud, 5.5 hole
    for x, y in FLOOR_HOLES:                                                            # 4 x 4.5 for M4
        cs.append(G.cyl(2.25, (x, y, -1.0), "z", HB["floor"] + 2.0))
    for hx, hy in p["holes"]:                                                           # standoff screws, M3 flat head
        x, y = b2b(p, hx, hy)
        cs.append(G.cyl(1.7, (x, y, -1.0), "z", HB["floor"] + 2.0))
        cs.append(G.cone(3.4, 1.6, (x, y, -0.01), "z", 1.8))
    return cs


def build_box(p, op, labels=True):
    body = box_body().cut(G.comp(cutters(p, op))).clean()
    lid_ = lid()
    if labels:
        W, L = HB["W"], HB["L"]
        yf = -W / 2
        d = op["J2"]
        body = engrave(body, "XY2-100  HEAD", 4.5, (d["x"], yf, d["z"] + SPOT["h"] / 2 + 4.0), (1, 0, 0), (0, -1, 0))
        body = engrave(body, "PE", 4.5, (STUD["x"], yf, STUD["z"] + 8.5), (1, 0, 0), (0, -1, 0))
        u = op["USB"]
        body = engrave(body, "USB", 4.0, (L / 2, u["y"], u["z"] + 9.0), (0, 1, 0), (1, 0, 0))
        # Ethernet knockout outline on the left end wall, engraved 0.4: drilled only when the W5500 module is fitted
        x0 = -L / 2
        ring = G.box(x0 - 0.5, x0 + 0.4, ETH["y"] - ETH["w"] / 2, ETH["y"] + ETH["w"] / 2, ETH["z"] - ETH["h"] / 2,
                     ETH["z"] + ETH["h"] / 2).cut(G.box(x0 - 1, x0 + 1, ETH["y"] - ETH["w"] / 2 + 0.6,
                                                        ETH["y"] + ETH["w"] / 2 - 0.6, ETH["z"] - ETH["h"] / 2 + 0.6,
                                                        ETH["z"] + ETH["h"] / 2 - 0.6))
        body = body.cut(ring)
        body = engrave(body, "ETH (opt.)", 3.5, (x0, ETH["y"], ETH["z"] + ETH["h"] / 2 + 4.0), (0, -1, 0), (-1, 0, 0))
        z = HB["H"]
        lid_ = engrave(lid_, "FT-1 SCAN CONTROLLER", 7.0, (0, 20.0, z), (1, 0, 0), (0, 0, 1))
        lid_ = engrave(lid_, "XY2-100   |   LASER GATE + 0-10 V   |   STATUS IN", 4.0, (0, 6.0, z), (1, 0, 0),
                       (0, 0, 1))
        lid_ = engrave(lid_, "24 V DC, 2.2 W max", 4.0, (0, -6.0, z), (1, 0, 0), (0, 0, 1))
        lid_ = engrave(lid_, "BYU Vertical Cloud Lab  -  digital-alloy-lab issue 551", 3.2, (0, -20.0, z), (1, 0, 0),
                       (0, 0, 1))
        lid_ = engrave(lid_, "CONNECTORS THIS SIDE", 3.2, (0, -44.0, z), (1, 0, 0), (0, 0, 1))
    return body, lid_


# --------------------------------------------------------------------------------------------------------------------
# Hood, glands, ground stud, standoffs, screws
# --------------------------------------------------------------------------------------------------------------------
def hood(op, labels=True):
    """Bent 1.5 mm 5052 hood over LASER, STATUS IN and 24 V: open toward the wall, a 10 mm tab up the wall with three
    M3 screws, a conductive gasket (fabric-over-foam, est.) on its rear edges. An M16 gland on each plug's axis: EMC
    (nickel-plated brass, 360-degree shield contact) for LASER and STATUS IN, nylon for 24 V. To unplug: undo the
    three screws and slide the hood along the cables."""
    t, dep, z0, z1 = HOOD["t"], HOOD["depth"], HOOD["z0"], HOOD["z1"]
    x0, x1 = hood_span(op)
    yf = -HB["W"] / 2
    shell = G.box(x0, x1, yf - dep, yf, z0, z1).cut(G.box(x0 + t, x1 - t, yf - dep + t, yf + 1.0, z0 + t, z1 - t))
    shell = shell.fuse(G.box(x0, x1, yf - t, yf, z1 - 0.01, z1 + HOOD["tab"])).clean()
    shell = shell.cut(G.comp([G.cyl(1.7, (x, yf - t - 1, z1 + HOOD["tab"] / 2), "y", t + 2) for x in hood_screw_x(op)]))
    shell = shell.cut(G.comp([G.cyl(HOOD["gland_hole"] / 2, (op[r]["x"], yf - dep - 1, HOOD["gland_z"]), "y", t + 2)
                              for r in ("J3", "J4", "J1")]))
    if labels:
        for r in ("J3", "J4", "J1"):
            shell = engrave(shell, op[r]["label"], 3.6, (op[r]["x"], yf - dep, z1 - 4.0), (1, 0, 0), (0, -1, 0),
                            depth=0.3)
    glands = []
    for r in ("J3", "J4", "J1"):
        emc = op[r]["gland"] == "EMC"
        it = CON.cable_gland("M16", (4.0, 9.0) if emc else (5.0, 10.0), wall_t=t)
        glands.append((r, emc, it.placed((op[r]["x"], yf - dep, HOOD["gland_z"]), (1, 0, 0), (0, -1, 0))))
    screws = G.comp([G.cyl(2.75, (x, yf - t - 1.8, z1 + HOOD["tab"] / 2), "y", 1.8) for x in hood_screw_x(op)])
    return shell, glands, screws


def ground_stud():
    """M5 x 20 stainless stud through the front wall: hex head and star washer inside; outside a star washer, the
    ring lug of a 4 mm2 green/yellow bond to the cabinet's PE bar, and a flange nut."""
    x, z = STUD["x"], STUD["z"]
    yf = -HB["W"] / 2
    yi = -wall_y_in(z)
    stud = G.comp([G.cyl(2.5, (x, yi + 3.5, z), "-y", STUD["L"]), G.hexagon(8.0, (x, yi + 3.5, z), "-y", 3.5),
                   G.cyl(4.6, (x, yf, z), "-y", 0.8), G.hexagon(8.0, (x, yf - 2.0, z), "-y", 4.5)])
    lug = G.comp([G.tube(4.8, 2.7, (x, yf - 0.8, z), "-y", 1.2),
                  G.box(x - 22.0, x - 3.5, yf - 2.0, yf - 0.8, z - 3.0, z + 3.0),
                  G.cyl(2.6, (x - 22.0, yf - 1.4, z), "-x", 8.0)])
    try:
        wire = G.route([(x - 30.0, yf - 1.4, z), (x - 36.0, yf - 1.4, z), (x - 36.0, yf - 1.4, z - 30.0),
                        (x - 36.0, yf - 40.0, z - 36.0)], 4.4, 12.0).shape
    except Exception:  # noqa: BLE001
        wire = None
    return stud, lug, wire


def standoffs(p):
    so, sc = [], []
    for hx, hy in p["holes"]:
        x, y = b2b(p, hx, hy)
        so.append(G.hexagon(5.5, (x, y, HB["floor"]), "z", STANDOFF))
        sc.append(G.cone(3.0, 1.5, (x, y, 0.0), "z", 1.6))               # M3 x 6 flat head from below, flush
        sc.append(G.cyl(2.75, (x, y, zt(p)), "z", 1.9))                   # M3 x 6 pan head + washer on the board
    return G.comp(so), G.comp(sc)


def mount_screws():
    return G.comp([G.cyl(3.5, (x, y, HB["floor"]), "z", 2.8) for x, y in FLOOR_HOLES])


# --------------------------------------------------------------------------------------------------------------------
# The board: KiCad's STEP when it exists, else a stand-in built from KiCad's own part models at the planned positions
# --------------------------------------------------------------------------------------------------------------------
def board_standin(p):
    """{name: (shape, color key)} in the box frame."""
    w, h, t = p["w"], p["h"], p["t"]
    x0, y0 = -w / 2, board_y0(p)
    slab = G.box(x0, x0 + w, y0, y0 + h, Z_B0, Z_B0 + t)
    n = p["notch"]
    nx, ny = b2b(p, n["cx"], n["cy"])
    slab = slab.cut(G.cyl(n["r"], (nx, ny, Z_B0 - 1), "z", t + 2))
    slab = slab.cut(G.comp([G.cyl(1.6, (*b2b(p, hx, hy), Z_B0 - 1), "z", t + 2) for hx, hy in p["holes"]]))
    out = {"PCB %g x %g x %g (stand-in)" % (w, h, t): (slab, "pcb")}
    for ref, e in p["edge"].items():
        m = load_model(e["model"])
        pin1_x = e["x"] + e["pin1"] if e["kind"] == "dsub" else e["x"] - (e["n"] - 1) * e["pitch"] / 2
        py = edge_pin_y(p, e)
        bx, by = b2b(p, pin1_x, py)
        if m is not None:
            s = m.translate(V(bx, by, zt(p)))                              # model (X, Y) = (x_fp, -y_fp)
        else:
            s = G.box(bx - 2, bx + 15, by, by + e["face"], zt(p), zt(p) + 8)
        out[f"{ref} {e['what']}"] = (s, "steel" if e["kind"] == "dsub" else "term_green")
    m = load_model(PICO["model"])
    cx, cy = b2b(p, p["pico"]["x"], p["pico"]["y"])
    if m is not None:
        s = m.rotate(V(0, 0, 0), V(0, 0, 1), -90).translate(V(cx, cy, zt(p)))   # its USB (+Y) toward +x
    else:
        s = G.box(cx - 25.5, cx + 25.5, cy - 10.5, cy + 10.5, zt(p), zt(p) + 1.0)
    out["A1 Raspberry Pi Pico 2 (KiCad model of the Pico)"] = (s, "pcb_green")
    for tp in p["tall"]:
        x, y = b2b(p, tp["x"], tp["y"])
        if "dia" in tp:
            s = G.cyl(tp["dia"] / 2, (x, y, zt(p)), "z", tp["h"])
        else:
            s = G.box(x - tp["w"] / 2, x + tp["w"] / 2, y - tp["d"] / 2, y + tp["d"] / 2, zt(p), zt(p) + tp["h"])
        out[f"{tp['ref']} {tp['what']}"] = (s, "dark")
    return out


def ref_color(name):
    """Render colors for the KiCad STEP's parts (its colors don't survive the import): by reference prefix."""
    C = G.COLORS
    n = name.upper()
    if n.startswith("J2"):
        return C["steel"]
    if n.startswith(("J1", "J3", "J4")):
        return C["term_green"]
    if n.startswith("A1"):
        return C["pcb_green"]
    if n.startswith(("U", "PS", "Q", "L_", "L")):
        return C["dark"]
    if n.startswith("R"):
        return "#3b3f45"
    if n.startswith("C"):
        return "#b9925e"
    if n.startswith("D"):
        return "#d9d0b8"
    if n.startswith(("TP", "MH")):
        return "#c9a646"
    return "#8d9298"


def board_from_step(p):
    """KiCad's STEP placed in the box frame, one entry per reference designator (cq.Assembly.importStep), located by
    the board substrate's bounding box; None if the STEP isn't there or has no substrate of the board's size."""
    if not KICAD_STEP.exists():
        return None
    asm = cq.Assembly.importStep(str(KICAD_STEP))
    parts, sub = {}, None
    for c in asm.children:
        s = c.toCompound()
        if s is None or not s.Solids():
            continue
        bb = s.BoundingBox()
        if sub is None and abs(bb.zlen - p["t"]) < 0.25 and abs(bb.xlen - p["w"]) < 1.0 and abs(bb.ylen - p["h"]) < 1.5:
            sub = (c.name, bb)
        parts[c.name] = s
    if sub is None:
        print("KiCad STEP: no 1.6 mm substrate of the board's size; using the stand-in")
        return None
    bb = sub[1]
    # KiCad STEP: +y up, so the board's top-left corner (KiCad 0, 0) is at (xmin, ymax); its bottom at zmin
    x0, y0 = b2b(p, 0.0, 0.0)
    d = V(x0 - bb.xmin, y0 - bb.ymax, Z_B0 - bb.zmin)
    out = {}
    for name, s in parts.items():
        out["PCB (KiCad STEP)" if name == sub[0] else name] = (s.translate(d), "pcb" if name == sub[0]
                                                                 else ref_color(name))
    return out


# --------------------------------------------------------------------------------------------------------------------
# Assembly
# --------------------------------------------------------------------------------------------------------------------
NAMES = dict(body="Box: Hammond 1590D body (die-cast aluminum, natural)",
             lid="Lid: Hammond 1590D lid (die-cast aluminum, natural)",
             hood="Hood: bent 1.5 mm 5052 aluminum, 3 x M3 to the front wall")


def assembly(p=None, with_board=True, explode=0.0, labels=True, board=None):
    """{name: (shape, color hex)} in the box frame. explode (mm) lifts the lid and board apart and pulls the hood."""
    p = p or plan()
    op = openings(p)
    body, lid_ = build_box(p, op, labels=labels)
    C = G.COLORS
    up = lambda k: V(0, 0, k * explode)                                    # noqa: E731
    A = {NAMES["body"]: (body, AL),
         NAMES["lid"]: (lid_.translate(up(2.4)), AL),
         "Lid screws: 6-32 pan head, 6 (supplied with the box)": (lid_screws().translate(up(2.8)), C["dark"])}
    so, sc = standoffs(p)
    A["Standoffs: M3 x 8 hex, F-F, 5.5 AF, 4"] = (so.translate(up(0.7)), C["brass"])
    A["Standoff screws: M3 x 6 flat head (floor) + M3 x 6 pan head (board), 4 + 4"] = (sc.translate(up(0.7)),
                                                                                        C["dark"])
    A["Mounting screws: M4 x 12 pan head through the floor, 4"] = (mount_screws(), C["dark"])
    hs, glands, hsc = hood(op, labels=labels)
    pull = V(0, -1.4 * explode, 0)
    A[NAMES["hood"]] = (hs.translate(pull), AL)
    A["Hood screws: M3 x 6 pan head + external-tooth washer, 3"] = (hsc.translate(pull), C["dark"])
    for r, emc, it in glands:
        what = "M16 EMC cable gland, nickel-plated brass" if emc else "M16 cable gland, nylon"
        A[f"Gland {op[r]['label']}: {what}"] = (it.shape().translate(pull), "#b9a46a" if emc else C["dark"])
    st, lug, wire = ground_stud()
    A["Ground stud: M5 x 20 stainless, star washers, flange nut"] = (st, C["steel"])
    A["Ground lug: M5 ring lug, 4 mm2"] = (lug, C["copper"])
    if wire is not None:
        A["Bond wire: 4 mm2 green/yellow to the cabinet PE bar"] = (wire, C["pe_yellow"])
    if with_board:
        b = board if board is not None else (board_from_step(p) or board_standin(p))
        for k, (s, c) in b.items():
            A[f"Board: {k}"] = (s.translate(up(0.7)), C.get(c, c))
    return A, op


# --------------------------------------------------------------------------------------------------------------------
# Checks inside the box
# --------------------------------------------------------------------------------------------------------------------
def fit_checks(p, A, op):
    body, lid_ = A[NAMES["body"]][0], A[NAMES["lid"]][0]
    hood_s = A[NAMES["hood"]][0]
    lid_under = H_BODY - (HB["lid_total"] - HB["lid_t"])
    out = dict(clash_mm3=[], touching=[], checked_by_boolean=0)

    def clear_of_walls(bb, m=0.3):
        if bb.zmin < HB["floor"] + m or bb.zmax > lid_under - m:
            return False
        if max(abs(bb.xmin), abs(bb.xmax)) > wall_x_in(bb.zmin) - m:
            return False
        if max(abs(bb.ymin), abs(bb.ymax)) > wall_y_in(bb.zmin) - m:
            return False
        for bx, by in HB["screws"]:
            dx = max(bb.xmin - bx, 0.0, bx - bb.xmax)
            dy = max(bb.ymin - by, 0.0, by - bb.ymax)
            if math.hypot(dx, dy) < HB["boss_r"] + m:
                return False
        return True

    for k, (s, _) in A.items():
        if not k.startswith("Board:"):
            continue
        bb = s.BoundingBox()
        if clear_of_walls(bb):
            continue
        out["checked_by_boolean"] += 1
        for nm, other in (("box body", body), ("lid", lid_), ("hood", hood_s)):
            try:
                v = s.intersect(other).Volume()
            except Exception:  # noqa: BLE001
                v = -1.0
            if v > 1.0:
                out["clash_mm3"].append(dict(part=k[7:], against=nm, mm3=round(v, 2)))
            elif v > 1e-4:
                out["touching"].append(dict(part=k[7:], against=nm, mm3=round(v, 4)))
    nx, ny = b2b(p, p["notch"]["cx"], p["notch"]["cy"])
    out["notch_to_front_middle_boss_mm"] = round(p["notch"]["r"] - math.hypot(nx - 0.0, ny + 55.0) - HB["boss_r"], 2)
    out["board_side_to_corner_bosses_mm"] = round(89.0 - HB["boss_r"] - p["w"] / 2, 2)
    out["board_side_to_end_walls_mm"] = round(wall_x_in(Z_B0) - p["w"] / 2, 2)
    out["board_back_to_back_middle_boss_mm"] = round((55.0 - HB["boss_r"]) - (board_y0(p) + p["h"]), 2)
    tops = [s.BoundingBox().zmax for k, (s, _) in A.items() if k.startswith("Board:")]
    lid_under = H_BODY - (HB["lid_total"] - HB["lid_t"])
    out["tallest_part_top_z"] = round(max(tops), 2) if tops else None
    out["clearance_tallest_part_to_lid_lip_mm"] = round(lid_under - max(tops), 1) if tops else None
    out["usb_receptacle_to_outer_face_mm"] = round(HB["L"] / 2 - p["w"] / 2, 2)
    out["dsub_wall_at_spot_face_mm"] = round((HB["W"] / 2 - SPOT["depth"]) - wall_y_in(op["J2"]["z"]), 2)
    out["front_wall_at_hood_screws_mm"] = round(HB["W"] / 2 - wall_y_in(HOOD["z1"] + HOOD["tab"] / 2), 2)
    out["front_wall_at_ground_stud_mm"] = round(HB["W"] / 2 - wall_y_in(STUD["z"]), 2)
    return out


# --------------------------------------------------------------------------------------------------------------------
# Exports and the summary JSON
# --------------------------------------------------------------------------------------------------------------------
def safe(k):
    return "".join(ch if ch.isalnum() else "_" for ch in k)[:70].strip("_")


def to_assembly(A, name):
    asm = cq.Assembly(name=name)
    for k, (s, c) in A.items():
        if s is None:
            continue
        asm.add(s, name=safe(k), color=cq.Color(c) if isinstance(c, str) and c.startswith("#") else None)
    return asm


def export_step_stl(A, prefix, stl=True):
    OUT.mkdir(exist_ok=True)
    to_assembly(A, safe(prefix)).export(str(OUT / f"{prefix}.step"))
    if stl:
        cq.exporters.export(G.comp([s for s, _ in A.values() if s is not None]), str(OUT / f"{prefix}.stl"),
                            tolerance=0.1, angularTolerance=0.25)


MAX_MB = 10.0


def finish(path):
    """Zip a file over MAX_MB (the repo keeps each output under ~10 MB); returns the path kept."""
    import zipfile                                                         # noqa: PLC0415
    if path.stat().st_size <= MAX_MB * 1e6:
        return path
    z = path.with_name(path.name + ".zip")
    with zipfile.ZipFile(z, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        zf.write(path, arcname=path.name)
    path.unlink()
    print(f"zipped {path.name}: {z.stat().st_size / 1e6:.1f} MB")
    return z


def slim(A, min_mm=5.0):
    """The enclosure plus the board's substrate and every board part 5 mm or larger (connectors, Pico, converters,
    inductors, large ICs): what matters for fit, without the 0603/0805 passives that triple the file size."""
    out = {}
    for k, (s, c) in A.items():
        if s is None:
            continue
        if k.startswith("Board:") and "PCB" not in k:
            bb = s.BoundingBox()
            if max(bb.xlen, bb.ylen, bb.zlen) < min_mm:
                continue
        out[k] = (s, c)
    return out


def export_set(A, prefix, stl_tol=0.12):
    """STEP + STL of an assembly dict, each zipped if over MAX_MB."""
    OUT.mkdir(exist_ok=True)
    to_assembly(A, safe(prefix)).export(str(OUT / f"{prefix}.step"))
    finish(OUT / f"{prefix}.step")
    cq.exporters.export(G.comp([s for s, _ in A.values() if s is not None]), str(OUT / f"{prefix}.stl"),
                        tolerance=stl_tol, angularTolerance=0.3)
    finish(OUT / f"{prefix}.stl")


def masses(A):
    out = {}
    for key, nm in (("body", NAMES["body"]), ("lid", NAMES["lid"]), ("hood", NAMES["hood"])):
        out[key] = round(A[nm][0].Volume() * (2.68e-3 if key == "hood" else RHO_AL), 1)
    return out


def write_summary(p, op, mass, checks, placement=None):
    path = OUT / "enclosure.json"
    old = json.load(open(path)) if path.exists() else {}
    hx0, hx1 = hood_span(op)
    area_cm2 = 2 * (HB["L"] * HB["W"] + HB["L"] * HB["H"] + HB["W"] * HB["H"]) / 100.0
    d = dict(
        what="FT-1 scan controller enclosure (issue 551). Box frame: origin at the box's outside bottom center, +x "
             "along its length, connector wall at y = -59.75, +z up. Labels: drawing (Hammond data sheet), KiCad "
             "model, plan (kicad/design.py), est.",
        chosen=dict(model="Hammond 1590D, natural finish", hood="bent 1.5 mm 5052 hood with M16 glands over the "
                    "pluggable terminals", why="see README.md"),
        outside_mm=dict(L=HB["L"], W=HB["W"], H=HB["H"], basis="drawing",
                        front_projection_hood_and_glands=round(HOOD["depth"] + 23.5, 1),
                        front_projection_basis="hood 32 (est.) + M16 gland 23.5 (gland drawing)",
                        envelope_x=[-HB["L"] / 2 - 8.0, HB["L"] / 2],
                        envelope_y=[round(-HB["W"] / 2 - HOOD["depth"] - 23.5, 2), HB["W"] / 2],
                        envelope_z=[0.0, HB["H"] + 2.4]),
        inside_mm=dict(L_floor=HB["in_floor"][0], W_floor=HB["in_floor"][1], L_rim=HB["in_rim"][0],
                       W_rim=HB["in_rim"][1], H=HB["in_h"], clear_between_mid_bosses=100.11, basis="drawing"),
        wall_mm=dict(floor=HB["floor"], lid_plate=HB["lid_t"],
                     long_wall_at_floor=round((HB["W"] - HB["in_floor"][1]) / 2, 2),
                     long_wall_at_rim=round((HB["W"] - HB["in_rim"][1]) / 2, 2),
                     end_wall_at_floor=round((HB["L"] - HB["in_floor"][0]) / 2, 2),
                     end_wall_at_rim=round((HB["L"] - HB["in_rim"][0]) / 2, 2),
                     basis="drawing (outside taken straight: est.)"),
        material=HB["material"],
        conductivity_S_per_m=dict(value=1.4e7, range=[1.2e7, 1.6e7], basis="21-27 % IACS for A380/ADC12 (published);"
                                                                            " the fields model uses 1.4e7"),
        thermal=dict(board_power_W=dict(typ=1.5, max=2.2, basis="design/spec.md (estimate)"),
                     outside_area_cm2=round(area_cm2, 0), emissivity_natural_diecast=dict(value=0.1, basis="est."),
                     standoffs="4 x M3 x 8 brass hex (5.5 AF) to the 2.5 mm floor",
                     floor_contact="the box sits on its floor (bench) or is screwed by it to the cabinet's back panel "
                                   "(4 x M4)",
                     board_top_z=zt(p), board_bottom_z=Z_B0, lid_underside_z=H_BODY - (HB["lid_total"] - HB["lid_t"])),
        mass_g=dict(model=mass, total_est=round(sum(mass.values()) + 120.0, 0),
                    basis="model volumes x 2.74 g/cm3 (A380) or 2.68 (5052); total adds glands, screws and standoffs "
                          "(est. 120 g), not the board"),
        board=dict(w=p["w"], h=p["h"], standoff=STANDOFF, bottom_z=Z_B0, top_z=zt(p), gap_to_front_wall=GAP,
                   kicad_to_box="box_x = x - %.1f;  box_y = %.2f + (%.1f - y)" % (p["w"] / 2, board_y0(p), p["h"]),
                   source=("KiCad STEP " + str(KICAD_STEP.relative_to(SC))) if KICAD_STEP.exists()
                   else "stand-in: KiCad 9 library models placed per " + p["source"]),
        openings={k: {kk: (round(vv, 2) if isinstance(vv, float) else vv) for kk, vv in g.items()} for k, g in op.items()},
        spot_face_dsub=dict(SPOT, note="outside, so the jack posts and the mating plug's shell see a ~1.4 mm wall"),
        hood=dict(HOOD, x=[round(hx0, 2), round(hx1, 2)], screws_x=[round(x, 2) for x in hood_screw_x(op)],
                  glands="M16 x 1.5: EMC brass for LASER and STATUS IN (cable 4-9 mm), nylon for 24 V (5-10 mm)",
                  gasket="conductive fabric-over-foam on the rear edges (est.)"),
        ground_stud=dict(STUD, wall="front", note="M5, star washers both sides, 4 mm2 green/yellow to PE"),
        floor_mounting_holes=dict(xy=FLOOR_HOLES, d=4.5, screws="M4 x 12 pan head from inside, before the board"),
        ethernet_knockout=dict(ETH, wall="left end (-x)", note="engraved outline; drilled only with the W5500 module"),
        board_requests=dict(
            status="all adopted in kicad/design.py and the routed board (2026-12-17)",
            dsub="flange front face on the wall's inside: pin row 1 at board y = %.1f (KiCad model: flange front "
                 "13.1 mm in front of pin row 1)" % (p["h"] + GAP - 13.1),
            headers="mating faces at the board edge: J3, J4 pins at y 92.0, J1 at y 90.0 (KiCad models: 8.0 and 10.0)",
            notch="R6.0: clears the drawing's boss by %.2f mm (R5.5 left 0.24)" % checks.get(
                "notch_to_front_middle_boss_mm", float("nan")),
        ),
        fit_checks=checks,
    )
    if placement is not None:
        d["placement"] = placement
    elif "placement" in old:
        d["placement"] = old["placement"]
    OUT.mkdir(exist_ok=True)
    json.dump(d, open(path, "w"), indent=1)
    print(f"wrote {path}")
    return d


def cmd_build():
    p = plan()
    A, op = assembly(p)
    checks = fit_checks(p, A, op)
    mass = masses(A)
    write_summary(p, op, mass, checks)
    enc = {k: v for k, v in A.items() if not k.startswith("Board:")}
    for old in list(OUT.glob("scan-controller-enclosure.st*")) + list(OUT.glob("scan-controller-enclosure-with-board.st*")):
        old.unlink()
    export_set(enc, "scan-controller-enclosure")
    export_set(slim(A), "scan-controller-enclosure-with-board", stl_tol=0.2)
    for key in ("body", "lid", "hood"):
        cq.exporters.export(A[NAMES[key]][0], str(OUT / f"enclosure-{key}.stl"), tolerance=0.05, angularTolerance=0.15)
    print(json.dumps(dict(source=p["source"], mass=mass, checks=checks), indent=1))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "build"
    if cmd == "build":
        cmd_build()
    else:
        sys.path.insert(0, str(HERE))
        import scan_enclosure_extra as X   # noqa: PLC0415
        X.main(cmd, sys.argv[2:])
