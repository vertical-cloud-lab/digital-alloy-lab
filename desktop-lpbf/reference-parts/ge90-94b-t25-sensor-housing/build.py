"""GE90-94B T25 sensor housing (cobalt-chrome, LPBF; the first 3D printed part FAA-cleared to fly in a GE commercial
engine, 2015). Reconstruction for issue 430, redrawn from GE's two published photos of the part (S1): the full sensor
assembly in a 3/4 view and a close-up of the strut with its part marking. Scale from the flange bolt holes (assumed
1/4 in bolt clearance) cross-checked against the electrical connector.
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

# Photo A = S1 assembly photo (540 x 360 px, 3/4 view); photo B = S1 header photo (1349 x 654 px, strut front view).
# In photo A the flange's four holes are 20.5 px across (major axis of each ellipse) on a 146 px pattern (in-plane
# side; the other side is foreshortened to 68 px, so the flange is seen about 62 deg off its normal) and the larger
# connector's thread is 42 px across. A 1/4 in bolt clearance hole (6.6 mm) gives 0.32 mm/px; a MIL-DTL-38999 shell
# size 9 connector (0.625 in thread) would give 0.38 mm/px. We use the mean, 0.35 mm/px, +-25 %.
PX = 0.35
FS = 1 / math.cos(math.radians(28))  # axial lengths in photo A are foreshortened by cos 28 deg (axis 28 deg off the image plane)
S = [
    Source("S1", "The FAA cleared the first 3D printed part to fly in GE jet engines", "GE Reports", "2015-04-14",
           "https://www.ge.com/news/reports/the-faa-cleared-the-first-3d-printed-part-to-fly-2",
           "copyrighted, cited only (photo copies in the private vendor cache, not committed)",
           "text: fist-sized, cobalt-chrome, houses the T25 sensor at the high-pressure compressor inlet, shields its "
           "electronics from icing and airflow. Photo A (tumblr_inline_nmtag9spfU1qzgziy_540.jpg): the whole sensor "
           "assembly, 3/4 view, with the four-hole flange, connector boss with two connectors, strut, shield and tip "
           "duct. Photo B (header, tumblr_inline_nmtaf2ahkG1qzgziy_540.jpg): front view of the strut and its marking "
           "'SENSOR, T25 / RMTAERO 60678 / 350-719-502-0'"),
    Source("S5", "GE Begins Retrofitting 400 GE90 Jet Engines With First Ever 3D Printed Component, A Sensor Housing",
           "3DPrint.com", "2015", "https://3dprint.com/58327/ge90-3d-print-sensor-housing/", "copyrighted, cited only",
           "function: shields the T25 sensor electronics from icing and airflow (was S2 in the first version of this file)"),
]
d = {
    "hole_dia": Dim(20.5 * PX, "S1 photo A, 20.5 px; scale from the assumed 1/4 in bolt clearance and the connector", "+-25 %",
                    note="sets the scale with the connector: 0.35 mm/px"),
    "hole_pitch": Dim(146 * PX, "S1 photo A, 146 px between holes on the in-plane side; pattern taken as square", "+-25 %"),
    "lobe_r": Dim(7.5, "S1 photo A, each lobe about twice the hole diameter across", "+-2 mm"),
    "flange_core": Dim(50.0, "S1 photo A, the scallops between lobes reach about 8 mm inside the lobe tips (core about 50 mm)", "+-25 %"),
    "flange_t": Dim(6.0, "S1 photo A, flange edge about 17 px", "+-2 mm"),
    "boss_dia": Dim(77 * PX, "S1 photo A, round connector boss 77 px across", "+-25 %"),
    "boss_h": Dim(16.0, "S1 photo A, boss height above the flange (est. from the shading)", "+-5 mm"),
    "conn_bore": Dim(11.0, "est.: seat for the 42 px (about 14.7 mm) connector; the connector itself is not part of the housing", "+-3 mm"),
    "conn2_dia": Dim(43 * PX, "S1 photo A, side boss for the second connector, 43 px", "+-25 %"),
    "conn2_ang": Dim(50.0, "S1 photo A, second connector axis about 50 deg off the housing axis", "+-10 deg", unit="deg"),
    "body_w": Dim(113 * PX, "S1 photo A, racetrack body 113 px long behind the flange", "+-25 %"),
    "body_t": Dim(22.0, "est.: racetrack body thickness about half its length (photo A shading)", "+-5 mm"),
    "body_len": Dim(0.47 * 113 * PX, "S1 photo B, body 0.47 of its width (230 of 490 px), times body_w", "+-25 %"),
    "blade_w": Dim(0.73 * 113 * PX, "S1 photo B, blade 0.73 of the body width (360 of 490 px)", "+-25 %"),
    "blade_t": Dim(12.0, "est.: blade thickness (edge-on face not measurable)", "+-4 mm"),
    "overall_flow_len": Dim(341 * PX, "S1 photo A, flange center to tip 300 px, divided by cos 28 deg", "+-25 %"),
    "tip_len": Dim(52.0, "S1 photo A, shield and tip duct about 150 px along the axis (foreshortened)", "+-30 %"),
    "duct_w": Dim(24.0, "S1 photo A, rectangular tip duct (est. from 70 px, foreshortened)", "+-30 %"),
    "duct_h": Dim(16.0, "S1 photo A, tip duct depth (est.)", "+-30 %"),
    "wall": Dim(1.5, "est.: thinnest wall of the tip duct and shield", "+-0.5 mm"),
    "core_bore": Dim(8.0, "est.: wire and sensor-element bore from the connector boss to the tip", "+-3 mm"),
    "shield_ang": Dim(35.0, "S1 photo A, the swept shield crosses the strut at about 35 deg", "+-10 deg", unit="deg"),
}
v = lambda k: float(d[k].value)
p, tf = v("hole_pitch"), v("flange_t")
# z = housing axis: flange from z = 0 to tf, connector side +z, flow side (strut) -z
flange = cq.Workplane("XY").rect(v("flange_core"), v("flange_core")).extrude(tf).edges("|Z").fillet(8.0)
for sx in (-1, 1):
    for sy in (-1, 1):
        flange = flange.union(cq.Workplane("XY").center(sx * p / 2, sy * p / 2).circle(v("lobe_r")).extrude(tf))
for sx in (-1, 1):
    for sy in (-1, 1):
        flange = flange.cut(cq.Workplane("XY").workplane(offset=-1).center(sx * p / 2, sy * p / 2)
                            .circle(v("hole_dia") / 2).extrude(tf + 2))
body = flange
# connector boss (outer side) with a chamfered top
boss = (cq.Workplane("XY").workplane(offset=tf).circle(v("boss_dia") / 2).extrude(v("boss_h"))
        .faces(">Z").edges().chamfer(3.0))
body = body.union(boss)
# side boss for the second connector, angled out from the main boss
a2 = math.radians(v("conn2_ang"))
side = (cq.Workplane("XY").circle(v("conn2_dia") / 2).extrude(16.0)
        .rotate((0, 0, 0), (1, 0, 0), v("conn2_ang")).translate((0, -v("boss_dia") / 2 + 3, tf + 4)))
body = body.union(side)
# racetrack body and blade (flow side)
bw, bt, bl = v("body_w"), v("body_t"), v("body_len")
rt = cq.Workplane("XY").slot2D(bw, bt).extrude(-bl)
body = body.union(rt)
L_flow = v("overall_flow_len") - tf / 2
tl = v("tip_len")
blade_len = L_flow - bl - tl
blade = (cq.Workplane("XY").workplane(offset=-bl).slot2D(v("blade_w"), v("blade_t")).extrude(-(blade_len + tl * 0.5)))
body = body.union(blade)
# tip duct: open rectangular duct across the flow (open in +-y), at the end of the blade
z_tip = -(bl + blade_len + tl)
duct = cq.Workplane("XY").workplane(offset=z_tip).center(v("blade_w") * 0.25, 0).rect(v("duct_w"), v("duct_h")).extrude(tl * 0.55)
duct = duct.cut(cq.Workplane("XZ").workplane(offset=-v("duct_h")).center(v("blade_w") * 0.25, z_tip + tl * 0.275)
                .rect(v("duct_w") - 2 * v("wall"), tl * 0.55 - 2 * v("wall")).extrude(2 * v("duct_h")))
body = body.union(duct)
# swept shield: a 2 mm plate crossing the blade at about 35 deg on the -x side of the tip
shield = (cq.Workplane("XY").box(2.0, v("duct_h") + 6, tl * 0.75)
          .rotate((0, 0, 0), (0, 1, 0), v("shield_ang"))
          .translate((-v("blade_w") * 0.30, 0, z_tip + tl * 0.62)))
body = body.union(shield)
# bores: connector seats in the bosses, central wire bore down to the tip duct
body = body.cut(cq.Workplane("XY").workplane(offset=tf + v("boss_h") - 12).circle(v("conn_bore") / 2).extrude(13))
body = body.cut(cq.Workplane("XY").workplane(offset=z_tip + tl * 0.4).circle(v("core_bore") / 2)
                .extrude(-z_tip - tl * 0.4 + tf + v("boss_h") - 10))
body = body.cut(cq.Workplane("XY").workplane(offset=4.0).circle(v("core_bore") / 2 * 0.9).extrude(13.0)
                .rotate((0, 0, 0), (1, 0, 0), v("conn2_ang")).translate((0, -v("boss_dia") / 2 + 3, tf + 4)))

part = Part(
    slug="ge90-94b-t25-sensor-housing",
    name="GE90-94B T25 sensor housing (four-lobe flange, connector boss, racetrack body, blade, shield and tip duct)",
    catalog_id="ge90-94b-t25-sensor-housing", material="cobalt-chrome", process="LPBF",
    grade="C",
    grade_reason="shape and proportions from GE's two published photos of the part (S1 photos A and B), scaled from the "
                 "flange bolt holes taken as 1/4 in bolt clearance and cross-checked against the electrical connector "
                 "(a MIL-DTL-38999 size 9 shell would make it 17 % larger): +-25 %. Stated: cobalt-chrome, fist-sized, "
                 "function and location. Scaled from the photos: hole size and pitch, flange, boss, body, blade and "
                 "overall length. Estimated: the body and blade thickness, the tip duct and shield details, every "
                 "internal bore and wall (the inside is not visible).",
    sources=S, dims=d,
    plausible=["the internal bores (connector seats, the 8 mm wire and element bore to the tip)",
               "the tip duct's exact form and the shield's curvature (drawn as a straight 2 mm plate at 35 deg)",
               "body and blade thickness"],
    pins_down=["the topology: a four-lobe bolted flange with a round connector boss carrying two angled connectors on "
               "the outer side, and on the flow side a racetrack body, a flat blade, a swept shield and an open tip "
               "duct (S1 photos)", "proportions of flange, boss, body, blade and length (+-10-15 % on the ratios)",
               "absolute size, about 66 x 66 mm flange and about 140 mm long, to +-25 % (rests on the assumed bolt size)"],
    still_guessed=["the absolute scale (the bolt and connector sizes are assumed, not stated)",
                   "the internal sensor cavity, anti-icing features and wall thicknesses",
                   "the exact twist of the shield and the tip duct's openings"],
    min_wall=v("wall"), min_hole=v("hole_dia"), section_axis="x", view=(1, -1, 0.5),
    role="Houses the T25 sensor (compressor inlet temperature and pressure) at the inlet to the GE90-94B's high-pressure "
         "compressor and shields its electronics from icing and the airflow. It bolts to the engine case through a four-"
         "hole flange; the sensing strut reaches into the core flow and two connectors on the outer boss feed the "
         "engine control. In 2015 it was the first 3D printed part FAA-certified to fly in a GE commercial engine, "
         "retrofitted to more than 400 GE90-94B engines (S1).",
    method="""
1. GE published two photos of the part (S1): photo A shows the whole sensor assembly in a 3/4 view, photo B the strut
   face-on with the part marking. Topology and proportions come from these (copies in the private cache, not
   committed).
2. Scale: in photo A the four flange holes are 20.5 px across on a 146 px square pattern, and the larger connector's
   thread is 42 px across. A 1/4 in bolt clearance hole (6.6 mm) gives 0.32 mm/px; a 38999 size 9 connector would give
   0.38 mm/px. The mean, 0.35 mm/px (+-25 %), is used.
3. The flange plane is seen about 62 deg off its normal (the hole pattern's other side shows 68 of 146 px), so axial
   lengths in photo A are divided by cos 28 deg: flange center to tip 300 px, about 119 mm.
4. Photo B fixes the body height (0.47 of its width) and the blade width (0.73 of the body width); the body width
   (113 px in photo A) sets both.
5. Not visible and estimated: body and blade thickness, internal bores, wall thickness, the shield's curvature and the
   tip duct's form.
""",
    section_suggestion="the four-lobe flange with the connector-boss root, an 11 mm slice at full size on the T3 plate (about 66 x 66 mm, too deep for T3's 51 mm: rotate 45 deg or use a 0.7x scale)",
    print_note="""
At about 66 x 66 x 140 mm the housing is far taller than FT-1's 11-15 mm builds. Useful prints: the flange alone (6 mm
thick, four 7.2 mm holes, scalloped lobes) at about 0.7x on the T3 plate, or a full-size 11 mm slice of the racetrack
body and blade root lying flat. The whole part fits only at about 0.1x. In AlSi10Mg it is a shape check only; the real
part is cobalt-chrome.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.2)
