"""Valve manifold body for the aircraft carrier Enterprise (CVN 80), printed by DM3D Technology (laser-powder DED) for
Newport News Shipbuilding and installed in a pump room in 2025. Grade C: the 5 ft length and 1,000 lb assembly mass
are stated; the header, the four valve bosses and the four outlet nozzles are scaled from HII's photo of the
installed manifold. Issue 574. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
from marine_shapes import ASME_B16_5_CL150, flange  # noqa: E402

FT = 304.8
S = [
    Source("S1", "HII Installs First Additively Manufactured Valve Manifold Assembly on Aircraft Carrier at Newport News Shipbuilding",
           "HII", "2025-03-04",
           "https://hii.com/news/hii-installs-first-additively-manufactured-valve-manifold-assembly-on-aircraft-carrier-at-newport-news-shipbuilding",
           "copyrighted, cited only",
           "'approximately five feet long and 1,000 pounds'; single source of fluid to multiple points; pump room of CVN 80; "
           "photo DCS_25_18_83 (the installed manifold side-on, 5443 x 3629 px) used for the layout and proportions"),
    Source("S2", "DM3D powers first 3D printed valve manifold assembly installed on US Navy aircraft carrier",
           "DM3D Technology (via Aviation Pros)", "2025-03-18",
           "https://www.aviationpros.com/aircraft-maintenance-technology/engines-parts/press-release/55275393/dm3d-powers-first-3d-printed-valve-manifold-assembly-installed-on-us-navy-aircraft-carrier",
           "copyrighted, cited only", "DM3D's DMD (laser-powder DED) process"),
    Source("S3", "HII installs first additively manufactured valve manifold on US Navy aircraft carrier", "Metal AM", "2025-03-06",
           "https://www.metal-am.com/hii-installs-first-additively-manufactured-valve-manifold-on-us-navy-aircraft-carrier/",
           "copyrighted, cited only", "about 1.5 m and 450 kg; DED; the same HII photos"),
    Source("S4", "Navy Expands 3D Printing to Frontline Fleet Operations in 2025", "NSWC Carderock / NAVSEA via DVIDS",
           "2026-01-21", "https://www.dvidshub.net/news/556479/navy-expands-3d-printing-frontline-fleet-operations-2025",
           "US-gov public domain", "1.5 m, 450 kg (992 lb)"),
]
# Scale (S1 photo DCS_25_18_83, downscaled to 1000 px wide): the header runs from its closed left end (x = 98 px) to
# the face of its right-hand flange (x = 880 px), 782 px for the stated 5 ft (1,524 mm): about 1.95 mm/px at the
# header's axis. The camera is nearer the right end (valve spacings read 131, 149 and 173 px left to right), so the
# valves are drawn equally spaced and the end gaps are corrected for the perspective. +-15 % on scaled lengths.
MMPX = 5 * FT / 782
d = {
    "length": Dim(5 * FT, "S1 (stated: approximately five feet), S3/S4 (1.5 m); taken as closed end to inlet flange face", "+-80 mm"),
    "mass_assembly": Dim(450.0, "S1 (stated: 1,000 lb), S4 (450 kg); includes the four bonnets, yokes and trim", "+-10 %", unit="kg"),
    "header_od": Dim(273.0, "S1 photo: header about 142 px tall (277 mm); drawn as NPS 10 OD (ASME B36.10, 273 mm)", "+-25 mm"),
    "wall": Dim(25.0, "est.: set so the body is about 70 % of the stated assembly mass in steel (the rest is bonnets and trim)", "+-8 mm"),
    "n_valves": Dim(4, "S1 photo: four globe valves on top, four outlet nozzles below", "exact", unit="valves"),
    "pitch": Dim(300.0, "S1 photo: valve centers 453 px apart over three gaps, perspective-corrected", "+-30 mm"),
    "x_first": Dim(330.0, "S1 photo: 139 px from the closed end to the first valve, on the far (smaller) side of the frame", "+-40 mm"),
    "boss_d": Dim(250.0, "S1 photo: valve bonnet flanges about 135 px across (263 mm); bosses drawn a little smaller", "+-25 mm"),
    "boss_rise": Dim(25.0, "S1 photo: the bonnet flanges sit just above the header's top line", "+-10 mm"),
    "bonnet_bore": Dim(150.0, "est.: opening for the valve disc and bonnet", "+-25 mm"),
    "stud_bc": Dim(215.0, "est.: bonnet stud circle inside the 250 mm boss", "+-15 mm"),
    "n_studs": Dim(8, "S1 photo: 8-10 bonnet studs per valve", "+-2", unit="studs"),
    "stud_hole": Dim(17.5, "est.: tap drill for 3/4 in studs", "+-3 mm"),
    "nozzle_od": Dim(150.0, "S1 photo: outlet nozzles about 78 px across", "+-20 mm"),
    "seat_d": Dim(100.0, "est.: 4 in outlet port, the valve seat at the bottom of the header", "+-15 mm"),
    "outlet_face_z": Dim(240.0, "S1 photo: outlet flange joints about 110-125 px below the header axis", "+-25 mm"),
    "outlet_nps": Dim(4.0, "est.: outlet flanges about 110 px (215 mm) across; drawn as ASME B16.5 Class 150 NPS 4 (229 mm)", "+-1 size (NPS 3 to 5)", unit="in"),
    "inlet_fl_od": Dim(360.0, "S1 photo: inlet flange about 180 px across", "+-30 mm"),
    "inlet_fl_t": Dim(35.0, "est.", "+-8 mm"),
    "inlet_bc": Dim(318.0, "est.: 12 bolts (S1 photo shows about 8 on the visible half)", "+-15 mm"),
    "inlet_holes": Dim(22.0, "est.: 7/8 in bolts", "+-3 mm"),
    "end_t": Dim(40.0, "est.: closed left end under a blue protective cap in S1's photo", "+-10 mm"),
}
v = lambda k: float(d[k].value)
L, Ro = v("length"), v("header_od") / 2
Ri = Ro - v("wall")
tf = v("inlet_fl_t")
xs = [v("x_first") + i * v("pitch") for i in range(int(v("n_valves")))]
# header on X from 0 (closed end) to L (inlet flange face)
header = cq.Workplane("YZ").circle(Ro).extrude(L - tf).faces("<X").edges().fillet(30.0)
inlet_fl = cq.Workplane("YZ").workplane(offset=L - tf).circle(v("inlet_fl_od") / 2).extrude(tf)
body = header.union(inlet_fl)
ztop = Ro + v("boss_rise")
bosses = [cq.Workplane("XY").center(x, 0).circle(v("boss_d") / 2).extrude(ztop) for x in xs]
fo = ASME_B16_5_CL150[v("outlet_nps")]
zf = v("outlet_face_z")
nozzles = [cq.Workplane("XY").workplane(offset=-zf + fo[1]).center(x, 0).circle(v("nozzle_od") / 2).extrude(zf - fo[1]) for x in xs]
oflanges = [flange(fo[0], v("seat_d"), fo[1], fo[2], fo[3], fo[4]).translate((x, 0, -zf)) for x in xs]
for s in bosses + nozzles + oflanges:
    body = body.union(s)
# inside: header bore from the closed end to the inlet face; bonnet openings; seat ports down the nozzles
body = body.cut(cq.Workplane("YZ").workplane(offset=v("end_t")).circle(Ri).extrude(L))
for x in xs:
    body = body.cut(cq.Workplane("XY").workplane(offset=Ri - 5).center(x, 0).circle(v("bonnet_bore") / 2).extrude(ztop))
    body = body.cut(cq.Workplane("XY").workplane(offset=-zf - 1).center(x, 0).circle(v("seat_d") / 2).extrude(zf - Ri + 6))
    n = int(v("n_studs"))
    pts = [(x + v("stud_bc") / 2 * math.cos(2 * math.pi * (k + 0.5) / n), v("stud_bc") / 2 * math.sin(2 * math.pi * (k + 0.5) / n)) for k in range(n)]
    body = body.cut(cq.Workplane("XY").workplane(offset=ztop - 40).pushPoints(pts).circle(v("stud_hole") / 2).extrude(41))
# inlet flange bolt holes
pts = [(v("inlet_bc") / 2 * math.cos(2 * math.pi * (k + 0.5) / 12), v("inlet_bc") / 2 * math.sin(2 * math.pi * (k + 0.5) / 12)) for k in range(12)]
body = body.cut(cq.Workplane("YZ").workplane(offset=L - tf - 1).pushPoints(pts).circle(v("inlet_holes") / 2).extrude(tf + 2))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug="hii-nns-dm3d-cvn80-valve-manifold", sources=S, dims=d,
    name="Valve manifold body, aircraft carrier Enterprise (CVN 80): laser-powder DED by DM3D for Newport News Shipbuilding",
    catalog_id="hii-nns-dm3d-cvn80-valve-manifold",
    material="HSLA steel",
    process="Laser-powder DED (DM3D DMD), machined",
    grade="C",
    grade_reason="length and assembly mass stated (S1, S3, S4); the header, four valve bosses, four outlet nozzles and the "
                 "inlet flange are scaled from HII's photo (S1). The alloy is not stated: steel is assumed for the mass check.",
    plausible=["valve discs seat on the outlet ports at the bottom of the header (stem through the top boss)", "25 mm walls",
               "ASME B16.5 Class 150 NPS 4 outlet flanges; 12-bolt inlet flange", "closed left end",
               "steel (the alloy is not stated; HSLA steel used for the mass)"],
    pins_down=["about 1.5 m long, about 450 kg as an assembly, DED by DM3D, installed in a pump room of CVN 80 in 2025 (S1-S4)",
               "a straight header with four bolted-bonnet globe valves on top, four flanged outlets below, a flanged inlet at one "
               "end and a closed other end (S1 photo)"],
    still_guessed=["wall thickness, ports and internal trim", "the alloy", "the welded T-bar and lug on the front (not drawn)"],
    min_wall=25.0, min_hole=17.5,
    section_axis="y", section_at=0.0, view=(0.35, -1.0, 0.45),
    role="Distribution manifold in a pump room of a Ford-class carrier: one supply header feeding four valved outlets; the "
         "first AM valve manifold on a carrier, and the pattern for CVN 81's manifolds (S1).",
    method="Scaled from HII's photo DCS_25_18_83 (S1), downscaled to 1000 px: the header spans 782 px from its closed end to "
           "the inlet flange face, taken as the stated 5 ft (1,524 mm), so 1.95 mm/px at the header axis. The header is about "
           "142 px tall (drawn as an NPS 10 pipe OD, 273 mm). The four valve centers span 453 px over three gaps; the gaps grow "
           "left to right (131, 149, 173 px) because the camera is nearer the right end, so the valves are drawn at an equal "
           "300 mm pitch and the end gaps corrected the same way (330 mm to the closed end, 260 mm to the flange). Bonnet "
           "flanges read about 135 px across and the outlet nozzles about 78 px, with their flange joints 110-125 px below the "
           "header axis. The wall (25 mm) makes the steel body about 70 % of the stated 450 kg, leaving the rest for four "
           "bonnets, yokes, stems and discs.",
    section_suggestion="an 11 mm slab across one valve station (boss, header wall and seat port), trimmed to 108 x 47 mm, fits T3 at full size; the whole body does not fit even at 0.1x",
    print_note="At 1.5 m and several hundred kilograms this is a DED part, not an FT-1 one. On FT-1: the whole body at about "
               "0.07x on T3 (about 105 x 40 mm), or a full-size 108 x 47 x 11 mm slab through one valve station's wall, which "
               "tests a 25 mm DED-scale wall section at LPBF resolution.",
    notes="Nothing in the sources ties the pump room to the reactor plant; the fluid is not named. Only the printed body is "
          "modeled: bonnets, yokes, stems, the blue end cap and the welded T-bar are not.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.3, angtol=0.2)
