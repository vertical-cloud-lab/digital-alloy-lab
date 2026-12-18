"""Water pump valve cover marked RIA158860 (CAGE 19204) for a Rock Island Arsenal boiler (plating) system, 3D printed in
metal, machined and tested by the RIA-JMTC Advanced Manufacturing Center of Excellence in under a week (2025).
Reconstruction for issue 575 from the two DVIDS photos, one of each face (S2 the outer face with the rib, ports and
center boss; S3 the flange face with the spigot ring, lettered bands and cavity). The scale comes from the threaded
ports seen inside the cavity in S3: their crests repeat every 5.0-5.2 px across a bore about 96 px wide, a
diameter-to-pitch ratio of about 18.5, which fits a 1-1/4 in NPT port (19.1).
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "RIA-JMTC's 3D printing revolutionizes military readiness, uniting the best and brightest in the "
                 "industry", "Rock Island Arsenal-Joint Manufacturing and Technology Center (via DVIDS)", "2025-03-06",
           "https://www.dvidshub.net/news/492379/ria-jmtcs-3d-printing-revolutionizes-military-readiness-uniting-best-and-brightest-industry",
           "US-gov public domain", "the story: a water pump for a critical plating system with a four-to-six-week "
                                   "lead time; printed, machined and tested in less than a week"),
    Source("S2", "RIA-JMTC's 3D printing revolutionizes military readiness, uniting the best and brightest in the "
                 "industry [Image 3 of 4] (DVIDS image 8905900)", "RIA-JMTC (via DVIDS)", "2025-01-15",
           "https://www.dvidshub.net/image/8905900", "US-gov public domain",
           "photo of the outer face from above (1000 x 1333 px thumbnail): flange with four bolt holes, domed face, a "
           "rib across it from a machined side port to a boss carrying a hex fitting with a plug, a machined center "
           "boss with a through bore; the outer layout is read from it"),
    Source("S3", "RIA-JMTC's 3D printing revolutionizes military readiness, uniting the best and brightest in the "
                 "industry (connected image; DVIDS image 8905896)", "RIA-JMTC (via DVIDS)", "2025-03-10",
           "https://www.dvidshub.net/image/8905896", "US-gov public domain",
           "photo of the flange face, square on (1000 x 1333 px thumbnail): machined rim, four bolt holes on "
           "machined pads, recessed as-printed bands with raised 'RIA158860' and '19204', a wide machined spigot "
           "ring, the as-printed cavity with a machined center boss and the two threaded ports; the scale and the "
           "flange-face layout are read from it"),
]
# Pixel coordinates are in S3's thumbnail, where the flange is 935 px across, centered at (477, 687). The ports'
# crests are measured on their far walls inside the cavity, which lie deeper than the flange face; with S3 framed
# like a phone's main camera at about 420 mm, that makes the flange face about 10 % closer, so 0.425 mm/px at the
# ports becomes about 0.385 mm/px at the face. Heights are not visible in either photo and are estimates.
d = {
    "scale": Dim(0.385, "S3: the ports' crests repeat every 5.0-5.2 px (autocorrelation down six columns of both "
                        "ports) across about 96 px; diameter over pitch 18.5 fits 1-1/4 in NPT (19.1; 1 in NPT is "
                        "15.1, 1-1/2 in 21.9), so 2.209 mm = 5.2 px at the ports, about 0.385 mm/px at the flange "
                        "face after the perspective allowance", "+-20 %", unit="mm/px",
                 note="a metric M27 x 1.5 port (18.0) would make the cover about 0.7x this size; the hex fitting and "
                      "the side port's opening in S2 agree with 1-1/4 in NPT once their height above the flange is "
                      "allowed for"),
    "od": Dim(360.0, "S3: the flange is 925-945 px across", "+-20 %"),
    "flange_t": Dim(18.0, "est.: flange for 3/4 in bolts on a 360 mm cover (not visible in a face-on photo)",
                    "+-40 %"),
    "bolt_circle": Dim(306.0, "S3: the four holes sit 385-407 px from the center (S2 agrees: four holes, 45 deg off "
                              "the rib)", "+-20 %"),
    "bolt_hole": Dim(20.8, "S3: the holes are about 54 px across (13/16 in clearance for 3/4 in bolts, est.)",
                     "+-20 %"),
    "pad_d": Dim(42.0, "S3: machined pads about 105-110 px across around each hole", "+-20 %"),
    "rim_r_in": Dim(160.0, "S3: the machined outer rim is about 50 px wide", "+-20 %"),
    "band_depth": Dim(3.0, "est.: the as-printed bands between the pads are recessed below the machined rim",
                      "+-2 mm"),
    "ring_r_out": Dim(128.0, "S3: the wide machined spigot ring's outer edge is 327-335 px from the center",
                      "+-20 %"),
    "ring_h": Dim(5.0, "est.: the spigot ring stands proud of the flange face to pilot into the pump body",
                  "+-3 mm"),
    "cavity_r": Dim(100.0, "S3: the as-printed cavity's rim is 262-292 px from the center (an 8 mm chamfer drawn "
                           "between)", "+-20 %"),
    "cavity_depth": Dim(24.0, "est.: depth of the cavity's wall below the flange face, before its sloped floor",
                        "+-40 %"),
    "floor_z": Dim(34.0, "est.: the cavity's floor at the center, leaving about 9 mm of wall under the dome",
                   "+-40 %"),
    "boss_in_d": Dim(88.0, "S3: the as-printed center boss inside the cavity is about 230 px across", "+-20 %"),
    "boss_in_z": Dim(12.0, "est.: the inner boss's machined face, below the flange face", "+-40 %"),
    "cbore_d": Dim(60.0, "S3: the machined counterbore in the inner boss is about 160 px across", "+-20 %"),
    "cbore_depth": Dim(8.0, "est.: counterbore depth", "+-50 %"),
    "bore_d": Dim(32.0, "S3: the through bore is about 85 px across (S2: about 35 mm)", "+-20 %"),
    "dome_h": Dim(30.0, "est.: the outer face rises as a shallow dome from the rim to the center (S2's shading)",
                  "+-50 %"),
    "dome_r": Dim(140.0, "S2: the dome's foot is a faint ring just inside the bolt holes, about 0.8 of the flange's "
                         "radius, leaving a flat rim for the bolts", "+-20 %"),
    "rib_w": Dim(70.0, "S2: the rib is about 185 px wide at its top, about 78 mm at the flange's scale, less for its "
                       "height above the flange (est. 10 %)", "+-25 %"),
    "rib_top": Dim(75.0, "est.: the rib's top above the flange face, enough to carry the ports with about 8 mm of "
                         "wall", "+-30 %"),
    "rib_len": Dim(165.0, "S2: the rib's end faces sit 0.91-0.95 of the flange's radius from the center", "+-20 %"),
    "rib_chamfer": Dim(10.0, "S2: the rib's top edges are broken by sloped faces", "+-50 %"),
    "boss_out_d": Dim(58.0, "S2: the machined center boss on the rib is about 125 px across", "+-20 %"),
    "boss_out_h": Dim(5.0, "est.: the center boss stands a little above the rib's top", "+-3 mm"),
    "port_d": Dim(44.5, "1-1/4 in NPT tap drill (the thread identified above); S2's side port opening reads about "
                        "45 mm once its height above the flange is allowed for", "+-20 %"),
    "port_z": Dim(45.0, "est.: port axis above the flange face, low in the end boss (S2) so it breaks into the "
                        "cavity's upper wall, where S3 shows the threads", "+-30 %"),
    "text_h": Dim(19.0, "S3: the raised characters are 50-55 px tall", "+-20 %"),
    "text_relief": Dim(1.5, "est.: raised lettering in the recessed bands, below the machined face", "+-1 mm"),
}
v = lambda k: float(d[k].value)
R, tf = v("od") / 2, v("flange_t")
rbc = v("bolt_circle") / 2
bolt_xy = [(rbc * math.cos(math.radians(a)), rbc * math.sin(math.radians(a))) for a in (45, 135, 225, 315)]

# z = 0 is the flange (mating) face, the outer face is toward +z; the rib and ports run along y (S3's up-down)
body = cq.Workplane("XY").circle(R).extrude(tf)
# outer dome: a spherical cap from the dome's foot radius at the flange's back face up to dome_h at the center
a, h = v("dome_r"), v("dome_h")
Rs = (a * a + h * h) / (2 * h)
cap = (cq.Workplane("XY").sphere(Rs).translate((0, 0, tf + h - Rs))
       .intersect(cq.Workplane("XY").workplane(offset=tf - 1).circle(a).extrude(h + 2)))
body = body.union(cap)
# rib across the outer face, its top edges chamfered, its ends machined flat
L, W, zt = v("rib_len"), v("rib_w"), v("rib_top")
rib = cq.Workplane("XY").workplane(offset=tf - 1).rect(W, 2 * L).extrude(zt - tf + 1)
rib = rib.edges("|Y and >Z").chamfer(v("rib_chamfer"))
body = body.union(rib)
body = body.union(cq.Workplane("XY").workplane(offset=zt - 1).circle(v("boss_out_d") / 2).extrude(v("boss_out_h") + 1))
# spigot ring proud of the flange face
body = body.union(cq.Workplane("XY").workplane(offset=-v("ring_h")).circle(v("ring_r_out"))
                  .circle(v("cavity_r") - 5).extrude(v("ring_h") + 1))
# cavity from the flange face: a cylinder, then a sloped floor to the center, with a chamfered rim
rc, zc, zf = v("cavity_r"), v("cavity_depth"), v("floor_z")
zr = -v("ring_h")
cav_prof = [(0, zr - 1), (rc + 8 + 1, zr - 1), (rc, zr + 8), (rc, zc), (55.0, zf), (0, zf)]
cavity = cq.Workplane("XZ").polyline(cav_prof).close().revolve(360, (0, 0, 0), (0, 1, 0))
body = body.cut(cavity)
# inner center boss rising from the cavity's floor, with its counterbore, and the through bore
zb = v("boss_in_z")
body = body.union(cq.Workplane("XY").workplane(offset=zb).circle(v("boss_in_d") / 2).extrude(zf - zb + 1))
body = body.cut(cq.Workplane("XY").workplane(offset=zb - 1).circle(v("cbore_d") / 2).extrude(v("cbore_depth") + 1))
body = body.cut(cq.Workplane("XY").workplane(offset=zr - 2).circle(v("bore_d") / 2).extrude(zt + 20))
# recessed as-printed bands between the machined bolt pads, then the bolt holes
band = cq.Workplane("XY").workplane(offset=-1).circle(v("rim_r_in")).circle(v("ring_r_out")).extrude(1 + v("band_depth"))
for x, y in bolt_xy:
    band = band.cut(cq.Workplane("XY").workplane(offset=-2).center(x, y).circle(v("pad_d") / 2).extrude(10))
body = body.cut(band)
for x, y in bolt_xy:
    body = body.cut(cq.Workplane("XY").workplane(offset=-1).center(x, y).circle(v("bolt_hole") / 2).extrude(tf + 2))
# the two ports, radial along the rib from its machined end faces into the cavity's upper wall
for sgn in (1, -1):
    port = (cq.Workplane("XZ", origin=(0, sgn * (L + 1), v("port_z"))).circle(v("port_d") / 2)
            .extrude(sgn * (L + 1 - 60)))
    body = body.cut(port)
# raised lettering on the band floors, reading correctly from the flange-face side (as S3 shows it):
# 'RIA158860' on S3's top band (model -y), '19204' on its bottom band (model +y)
fs = v("text_h") / 0.757 * 0.92  # a little smaller: the bundled font is wider than S3's (119 mm and 60 mm lines)
zfl = v("band_depth")
for txt, x, y in (("RIA158860", 5.0, -142.0), ("19204", 11.0, 149.0)):
    letters = (cq.Workplane("XY", origin=(0, 0, zfl)).transformed(rotate=(180, 0, 0)).center(x, -y)
               .text(txt, fs, v("text_relief"), kind="bold", halign="center", valign="center"))
    body = body.union(letters)

part = Part(
    slug="ria-jmtc-boiler-water-pump-valve-cover",
    name="Water pump valve cover (marked RIA158860, CAGE 19204) for an arsenal boiler (plating) system, 3D printed in "
         "metal, machined and tested by the RIA-JMTC Advanced Manufacturing Center of Excellence",
    catalog_id="ria-jmtc-boiler-water-pump-valve-cover", material="316L",
    process="Metal AM (process not stated; powder-bed texture), faces, bores and ports machined",
    grade="C",
    grade_reason="the plan layout of both faces is read from DVIDS's two face-on photos (S2, S3) and scaled from the "
                 "ports' thread, identified as 1-1/4 in NPT from its diameter-to-pitch ratio (+-20 %, including the "
                 "perspective allowance; a metric M27 x 1.5 port would make the cover 0.7x as large). Neither photo "
                 "shows heights: the flange, dome, rib, cavity and boss heights are estimates. The alloy is not "
                 "published: 316L, a common printed stainless for water service, is assumed for the mass.",
    sources=S, dims=d,
    plausible=["every height (flange, dome, rib, cavity depth and floor, inner boss)", "the dome's spherical shape "
               "and the cavity's sloped floor", "horizontal ports at one height (S3 shows only where they break "
               "into the cavity)", "the lettering's font and relief", "solid rib and bosses (the real part may be "
               "cored)"],
    pins_down=["a round flanged cover with four bolt holes on machined pads 45 deg off a diametral rib (S2, S3)",
               "on the flange face: a machined outer rim, recessed as-printed bands with raised 'RIA158860' and "
               "'19204', a wide machined spigot ring and an as-printed cavity with a machined center boss and bore "
               "(S3)", "on the outer face: a rib from a machined side port to a boss with a hex fitting and plug, and "
               "a machined center boss with a through bore (S2)", "two threaded ports into the cavity, about 1-1/4 "
               "in NPT (S3)", "printed, machined and tested in under a week, against a four-to-six-week lead time "
               "(S1, S2)"],
    still_guessed=["absolute size (thread identification and perspective, +-20 %)", "all heights", "the alloy and "
                   "process", "what the bore and the hex fitting carry (valve stem, gland or plug)"],
    min_wall=9.0, min_hole=v("bolt_hole"), section_axis="x",
    view=(1.0, -1.1, -0.9),
    role="End cover of a water pump valve in a boiler system that Rock Island Arsenal's production depends on (the "
         "story calls it a water pump for a critical plating system). The arsenal's AM Center of Excellence printed, "
         "machined and tested a replacement in under a week against a four-to-six-week lead time (S1, S2).",
    method="""
1. S3 shows the flange face square on (925 x 945 px). Inside the cavity, both threaded ports show their crests on
   their far walls: the brightness down six columns repeats every 5.0-5.2 px, and the threaded bore is about 96 px
   across (the crests' arcs say it is tilted about 16 deg, so the pitch is about 5.2 px along its axis). Diameter
   over pitch is about 18.5: 1-1/4 in NPT gives 19.1, 1 in NPT 15.1, 1-1/2 in 21.9, M27 x 1.5 18.0. US boiler
   piping is NPT, so 1-1/4 in: 2.209 mm = 5.2 px at the ports.
2. The ports' far walls lie deeper than the flange face; for a phone camera framing a 360 mm part (about 420 mm
   away) the face is about 10 % closer, so about 0.385 mm/px at the face and a 360 mm flange. S2's hex fitting
   (a 2 in hex) and its side port's opening (about 45 mm, the 1-1/4 NPT tap drill) agree once their height above
   the flange is allowed for. The catalog row's earlier estimate (130-200 mm, from the hex fitting) is too small.
3. Plan layout from S3: bolt circle 306 mm (four 20.8 mm holes on 42 mm machined pads), machined rim from r = 160
   mm, recessed bands from 128 to 160 mm with the raised lettering, spigot ring from 100 to 128 mm, cavity 200 mm
   across, inner boss 88 mm with a 60 mm counterbore and a 32 mm bore. From S2: the rib 70 mm wide across the
   outer face, ending in machined faces at r = 165 mm, the ports along it, the 58 mm center boss on top.
4. Heights are estimates (neither photo shows them): 18 mm flange, 30 mm dome, rib top 75 mm above the flange
   face, spigot ring 5 mm proud, cavity 24 mm deep at its wall with a sloped floor to 34 mm.
5. The render looks at the flange face (S3's side), from below the model.
""",
    section_suggestion="a full-size strip of the flange face through the raised '19204' (x -43 to 65, y 131 to 178, "
                       "z up to 10 mm: rim, recessed band and 1.5 mm raised characters), 108 x 47 x 10 mm, flat on T3",
    print_note="""
At about 360 x 360 x 85 mm (and probably 20 kg in stainless) the cover is one of the largest parts in the catalog;
it fits FT-1 whole only at about an eighth of full size, which loses its features. The useful full-size piece is a
strip of the flange face through the raised '19204', 108 x 47 x 10 mm flat on the T3 plate: the machined rim, the
3 mm recessed band and the 19 mm raised characters. The real part's machined faces need stock on a print; the
lettering and recessed bands are left as printed.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.08, angtol=0.25)
