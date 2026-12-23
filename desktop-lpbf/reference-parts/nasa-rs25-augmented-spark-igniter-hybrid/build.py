"""NASA MSFC / DMG MORI / UAH bimetallic RS-25 augmented spark igniter (ASI) prototype, hybrid DED/CNC (blown-
powder laser DED of Inconel 625 on a C18150 copper-alloy inner body, machined in the same setup), hot-fired 33
times in July 2017; the LPBF Inconel 625 regen-cooled ASIs of the same program are noted. Reconstruction for
issue 430. Every number is a Dim with its source; run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
# ---- local helpers (kept in this file per the worker brief; _lib/refpart.py is shared and not edited) ----
def ring(n, r, phase_deg=0.0):
    """n points on a circle of radius r (mm), starting at phase_deg."""
    return [(r * math.cos(math.radians(phase_deg + 360.0 * i / n)),
             r * math.sin(math.radians(phase_deg + 360.0 * i / n))) for i in range(int(n))]


def cyl(r, h, base, direction=(0, 0, 1)):
    """A solid cylinder of radius r and length h from `base` along `direction`."""
    return cq.Solid.makeCylinder(r, h, cq.Vector(*base), cq.Vector(*direction))


def group(solids):
    """One compound of many tool solids, so a pattern costs one boolean."""
    return cq.Compound.makeCompound(list(solids))


def plenum(r_out, z0, h, r_in=0.0, posts=(), post_r=0.0):
    """A disc or annular cavity between z0 and z0 + h, with the element posts left standing (excluded)."""
    s = cq.Solid.makeCylinder(r_out, h, cq.Vector(0, 0, z0))
    if r_in > 0:
        s = s.cut(cq.Solid.makeCylinder(r_in, h, cq.Vector(0, 0, z0)))
    if posts:
        s = s.cut(group(cyl(post_r, h + 2, (x, y, z0 - 1)) for x, y in posts))
    return s


def annuli(pts, r_in, r_out, z0, h):
    """Annular slots (the fuel gap round each coaxial post), one solid per element."""
    return group(cyl(r_out, h, (x, y, z0)).cut(cyl(r_in, h + 2, (x, y, z0 - 1))) for x, y in pts)


def revolve_profile(pts):
    """Revolve an (r, z) polyline about the z axis (XZ workplane: local y is global z)."""
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))


PX = IN / 60.0  # mm per pixel in S1 Fig. 36 (left, the sectioned unit): 600 px = 10 in tall, 420 px = 7 in flange
S = [
    Source("S1", "Additive Manufacturing of Liquid Rocket Engine Combustion Devices: A Summary of Process "
                 "Developments and Hot-Fire Testing Results (AIAA-2018-4625)", "NASA Marshall Space Flight Center",
           "2018", "https://ntrs.nasa.gov/citations/20180006344",
           "US government work, NTRS determination PUBLIC_USE_PERMITTED",
           "Table 4 (ASI hot-fire record); pp. 27-30 text; Fig. 34 (LPBF regen-cooled ASI); Fig. 35 (build); "
           "Fig. 36 (sectioned first build and the hot-fire unit: all proportions); Fig. 38"),
    Source("S3", "NASA Tests First 3-D Printed Rocket Engine Part Made with Two Different Alloys",
           "NASA Marshall Space Flight Center", "2017-09-18",
           "https://www.nasa.gov/humans-in-space/nasa-tests-first-3-d-printed-rocket-engine-part-made-with-two-"
           "different-alloys/", "US government work (public domain)",
           "stated size: about 10 in tall and 7 in at its widest diameter; one part instead of four brazed and "
           "welded parts; more than 30 low-pressure hot fires in July 2017"),
]
d = {
    "height": Dim(10.0 * IN, "S3 (stated: about 10 in tall)", "+-0.25 in"),
    "flange_od": Dim(7.0 * IN, "S3 (stated: 7 in at its widest diameter)", "+-0.25 in",
                     note="both stated sizes give the same 60 px/in in S1 Fig. 36, a consistency check"),
    "tube_od": Dim(70 * PX, "S1 Fig. 36, torch tube 70 px", "+-0.08 in"),
    "tube_bore": Dim(50 * PX, "S1 Fig. 36 section, bore 50 px", "+-0.08 in"),
    "exit_bore": Dim(55 * PX, "S1 Fig. 36 section, bore widens toward the exit", "+-0.1 in"),
    "tube_len": Dim((630 - 342) * PX, "S1 Fig. 36, tube from the exit to the boss", "+-0.1 in"),
    "thread_len": Dim(70 * PX, "S1 Fig. 36, threaded end", "+-0.1 in"),
    "boss_d": Dim(120 * PX, "S1 Fig. 36, boss under the hub", "+-0.15 in"),
    "hub_d": Dim(330 * PX, "S1 Fig. 36 and Fig. 36 right, lower hub of the flange", "+-0.15 in"),
    "hub_bottom": Dim((630 - 300) * PX, "S1 Fig. 36, hub underside", "+-0.08 in"),
    "plate_bottom": Dim((630 - 245) * PX, "S1 Fig. 36, flange plate underside", "+-0.08 in"),
    "plate_top": Dim((630 - 228) * PX, "S1 Fig. 36, flange plate top", "+-0.08 in"),
    "rim_lip": Dim(0.15 * IN, "S1 Fig. 36, raised lip at the flange rim", "+-0.05 in"),
    "neck_d": Dim(75 * PX, "S1 Fig. 36, neck between flange and head", "+-0.1 in"),
    "head_bottom": Dim((630 - 185) * PX, "S1 Fig. 36, underside of the head block", "+-0.08 in"),
    "head_w": Dim(220 * PX, "S1 Fig. 36, head block 220 px wide", "+-0.1 in"),
    "head_d": Dim(3.0 * IN, "S1 Fig. 36 right (other side of the head, oblique), est.", "+-0.4 in"),
    "head_chamfer": Dim(0.6 * IN, "S1 Fig. 36, chamfer on one top edge", "+-0.15 in"),
    "plug_port": Dim(35 * PX, "S1 Fig. 36, threaded spark-plug port on the axis", "+-0.08 in"),
    "plug_port_depth": Dim(60 * PX, "S1 Fig. 36", "+-0.1 in"),
    "ox_port": Dim(45 * PX, "S1 Fig. 36, second threaded port on the head top, 82 px off the axis", "+-0.08 in"),
    "ox_port_offset": Dim(82 * PX, "S1 Fig. 36", "+-0.08 in"),
    "manifold_slot_d": Dim(130 * PX, "S1 Fig. 36, dark horizontal slot below the copper insert", "+-0.15 in"),
    "chamber_top": Dim((630 - 150) * PX, "S1 Fig. 36, top of the igniter chamber bore", "+-0.1 in"),
    "dome_cavity_d": Dim(0.75 * IN, "S1 Fig. 36, copper-lined cavity above the bore (est.)", "+-0.15 in"),
    "fuel_port": Dim(0.56 * IN, "S1 Fig. 36 right, threaded hole on the head's side face (est. size)", "+-0.1 in"),
    "fuel_orifices": Dim(8, "est.: S1 says the hot-fire unit adds fuel orifices in the internal geometry; count "
                            "not given", "unknown", unit="count"),
    "fuel_orifice_d": Dim(1.5, "est.", "+-0.5"),
    "flange_holes": Dim(2, "S1 Fig. 36 right, two holes in the flange top beside the neck", "exact", unit="count"),
}
H = d["height"].value
Rt, rb = d["tube_od"].value / 2, d["tube_bore"].value / 2
z_tube = d["tube_len"].value
prof = [(rb, 0), (Rt - 0.06 * IN, 0), (Rt - 0.06 * IN, d["thread_len"].value), (Rt, d["thread_len"].value),
        (Rt, z_tube), (d["boss_d"].value / 2, z_tube), (d["boss_d"].value / 2, d["hub_bottom"].value),
        (d["hub_d"].value / 2, d["hub_bottom"].value), (d["hub_d"].value / 2, d["plate_bottom"].value),
        (d["flange_od"].value / 2, d["plate_bottom"].value),
        (d["flange_od"].value / 2, d["plate_top"].value + d["rim_lip"].value),
        (d["flange_od"].value / 2 - 0.3 * IN, d["plate_top"].value + d["rim_lip"].value),
        (d["flange_od"].value / 2 - 0.3 * IN, d["plate_top"].value),
        (d["neck_d"].value / 2 + 0.35 * IN, d["plate_top"].value),
        (d["neck_d"].value / 2, d["plate_top"].value + 0.35 * IN),
        (d["neck_d"].value / 2, d["head_bottom"].value + 0.1), (rb, d["head_bottom"].value + 0.1)]
body = revolve_profile(prof)
hw, hd = d["head_w"].value, d["head_d"].value
zh = d["head_bottom"].value
head = cq.Workplane("XY").box(hw, hd, H - zh, centered=(True, True, False)).translate((0, 0, zh))
head = head.edges("|Y and >Z and <X").chamfer(d["head_chamfer"].value)
body = body.union(head)
# internal: torch bore with a widening exit, igniter chamber up into the head, copper-lined dome cavity,
# spark-plug port on the axis, oxidizer port and its manifold slot, fuel port, fuel manifold and orifices
body = body.cut(revolve_profile([(0, -1), (d["exit_bore"].value / 2, -1), (d["exit_bore"].value / 2, 5.0),
                                 (rb, d["thread_len"].value + 10.0), (rb, d["chamber_top"].value),
                                 (0, d["chamber_top"].value)]))
zc = d["chamber_top"].value
body = body.cut(revolve_profile([(0, zc - 1), (rb, zc - 1), (d["dome_cavity_d"].value / 2, zc + 8),
                                 (d["dome_cavity_d"].value / 2 * 0.5, H - d["plug_port_depth"].value),
                                 (0, H - d["plug_port_depth"].value)]))
body = body.cut(cq.Workplane("XY").add(cyl(d["plug_port"].value / 2, d["plug_port_depth"].value + 1,
                                           (0, 0, H - d["plug_port_depth"].value))))
ox = d["ox_port_offset"].value
body = body.cut(cq.Workplane("XY").add(cyl(d["ox_port"].value / 2, H - zc + 1, (ox, 0, zc))))
body = body.cut(cq.Workplane("XY").add(cyl(d["manifold_slot_d"].value / 2, 0.15 * IN, (0, 0, zc - 0.1 * IN))))
zf = zc + 0.55 * IN
body = body.cut(plenum(0.80 * IN, zf - 0.12 * IN, 0.24 * IN, r_in=0.58 * IN))
body = body.cut(cq.Workplane("XY").add(cyl(d["fuel_port"].value / 2, hd / 2 - 0.6 * IN, (0, -hd / 2 - 0.1, zf),
                                           (0, 1, 0))))
body = body.cut(cq.Workplane("XY").add(cyl(0.12 * IN, 0.3 * IN, (0, -0.85 * IN, zf), (0, 1, 0))))
body = body.cut(group(cyl(d["fuel_orifice_d"].value / 2, 0.3 * IN, (0.5 * IN * math.cos(a), 0.5 * IN * math.sin(a), zf),
                          (-math.cos(a), -math.sin(a), 0))
                      for a in [2 * math.pi * i / d["fuel_orifices"].value for i in range(int(d["fuel_orifices"].value))]))
body = body.cut(group(cyl(0.15 * IN, 1.5 * IN, (x, 0, d["hub_bottom"].value - 1)) for x in (-1.6 * IN, 1.6 * IN)))

part = Part(
    slug="nasa-rs25-augmented-spark-igniter-hybrid",
    name="NASA MSFC / DMG MORI / UAH bimetallic RS-25 augmented spark igniter, hybrid DED/CNC (2017)",
    catalog_id="nasa-rs25-augmented-spark-igniter-hybrid",
    material="IN625",
    process="hybrid DED/CNC (blown-powder laser DED + machining)",
    grade="C",
    grade_reason="overall height (10 in) and flange diameter (7 in) are stated (S3) and agree with each other in the "
                 "S1 Fig. 36 section photo (60 px/in both ways), so every visible feature is scaled from that "
                 "photo (+-0.1 in); the fuel manifold, orifices and the head's depth are estimates.",
    sources=S,
    dims=d,
    plausible=["head depth (3.0 in) and the fuel-side port, fuel manifold and eight fuel orifices (S1 shows the "
               "sectioned unit had none; the hot-fire unit's are not shown)", "two flange holes taken as through "
               "holes", "threads drawn as plain diameters"],
    pins_down=["10 in tall, 7 in flange (S3)", "layout from the S1 Fig. 36 section: head block with two threaded "
               "top ports and a copper-lined igniter chamber, neck, dished flange with a rim lip over a 5.5 in hub, "
               "1.17 in torch tube with a 0.83 in bore and a threaded end",
               "bimetal: C18150 copper alloy round the igniter chamber, Inconel 625 elsewhere (S1, S3)"],
    still_guessed=["the head's depth and side-face features", "the copper/Inconel boundary (one solid here)",
                   "internal close-out volumes S1 mentions"],
    min_wall=2.0,
    min_hole=d["fuel_orifice_d"].value,
    section_axis="y",
    section_at=0.0,
    view=(1.0, -1.3, 0.6),
    role="Augmented spark igniter for the RS-25 (SLS core-stage engine): GOX and hydrogen meet a spark in a small "
         "copper-lined chamber and the torch tube carries the flame into the main chamber or a preburner; each "
         "RS-25 has three, so every SLS flight needs twelve. This prototype grew the Inconel 625 body onto a "
         "C18150 inner body by blown-powder DED on a DMG MORI LT4300 mill-turn and machined it in the same setup, "
         "replacing four brazed and welded parts; it lit within 60 ms in all 33 low-pressure tests (S1, S3). The "
         "same program fired five LPBF Inconel 625 regen-cooled ASIs 76 times (S1 Table 4, Fig. 34).",
    method="""
1. Stated (S3): about 10 in tall and 7 in across at the widest (the flange). In the S1 Fig. 36 section photo both
   give 60 px/in, so the photo is close to a true elevation.
2. Every visible feature is read off that photo at 60 px/in: torch tube, bore and exit, boss, hub, flange plate
   and lip, neck, head block and chamfer, the two top ports, the manifold slot, the chamber top.
3. The head's depth comes from the oblique photo of the hot-fire unit (S1 Fig. 36 right); the fuel port,
   manifold and orifices are estimates.
""",
    section_suggestion="the head block and igniter chamber region (93 x 76 mm) is too big; print a 35 mm-diameter, "
                       "15 mm slice of the torch tube and bore at full size on the D40 plate",
    print_note="""
At 178 mm across and 254 mm tall the igniter fits FT-1 only at about 0.08 scale. Useful full-size prints: a
15 mm-tall slice of the torch tube (29.7 mm OD, 21 mm bore) on the D40 plate, or a 0.2-scale head-and-neck model
for form. The real part is bimetallic (C18150 inside Inconel 625) by DED; FT-1 can only show the shape.
""",
    images=[("ref-ntrs-20180006344-fig36-asi.jpg", "S1", "US government work, public use permitted (NTRS)",
             "S1 Fig. 36: sectioned first build (left) and the hot-fire unit (right)")],
)

if __name__ == "__main__":
    finish(part, body, HERE, tol=0.05, angtol=0.25)
