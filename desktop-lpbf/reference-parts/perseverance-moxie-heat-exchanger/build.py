"""Perseverance MOXIE heat exchanger: a palm-size nickel-superalloy plate printed in one piece with internal gas
channels (six units, printed at Caltech, HIPed). Outline scaled from JPL's X-ray image PIA24100 with an assumed
110 mm plate length; channels read from the X-ray (about 50 parallel fins) and the cut-open photo PIA24171. Issue 430.
Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "NASA's Perseverance Rover Bringing 3D-Printed Metal Parts to Mars", "NASA JPL", "2020-10",
           "https://www.jpl.nasa.gov/news/nasas-perseverance-rover-bringing-3d-printed-metal-parts-to-mars/",
           "NASA/JPL-Caltech; JPL image use policy allows any use with credit (Caltech copyright, not public domain)",
           "six palm-size nickel-alloy plates, each printed as one piece at Caltech (the conventional design needs two "
           "welded halves), hot isostatic pressed; X-ray used to confirm channels were free of powder"),
    Source("S2", "PIA24100: X-ray image of a 3D-printed MOXIE part", "NASA/JPL-Caltech", "2020-10",
           "https://mars.nasa.gov/resources/25328/x-ray-image-of-3d-printed-moxie-part/", "NASA/JPL-Caltech; JPL image use policy allows any use with credit (Caltech copyright, not public domain)",
           "plate outline, header regions and about 50 parallel channels, scaled from an assumed 110 mm plate length"),
    Source("S3", "PIA24171: Close-up of 3D printed MOXIE heat exchanger", "NASA/JPL-Caltech", "2020-10",
           "https://www.jpl.nasa.gov/images/pia24171-close-up-of-3d-printed-moxie-heat-exchanger/", "NASA/JPL-Caltech; JPL image use policy allows any use with credit (Caltech copyright, not public domain)",
           "a cut-open plate showing ribbed channels, two through holes and a port"),
]
PX = 0.1  # mm per pixel of the X-ray image: plate 1100 px long -> 110 mm ("palm-size", about 1.3 x a 85 mm palm)
Hpx = 670


def mm(pt):
    return ((pt[0] - 95) * PX, (Hpx - pt[1]) * PX)


d = {
    "plate_len": Dim(110.0, "S1 'palm-size' (a palm is about 85 mm wide; the plate is about 1.8:1), assumed", "+-20"),
    "plate_w": Dim(61.0, "from S2 aspect ratio at the assumed length", "+-12"),
    "plate_thk": Dim(8.0, "assumed; not published", "+-3"),
    "n_channels": Dim(48, "S2: about 50 parallel fins counted over the channel field", "+-4", unit="count"),
    "chan_pitch": Dim(0.96, "S2: field height 47 mm / 49 fins, at the assumed plate length", "+-0.2"),
    "chan_w": Dim(0.56, "plausible (rib 0.4 mm); the photo shows coarser, ridged channels", "+-0.2"),
    "chan_h": Dim(1.5, "plausible", "+-0.7"),
    "port_dia": Dim(4.0, "S2: the two small round ports, scaled", "+-1"),
}
T = d["plate_thk"].value
outline_px = [(95, 235), (235, 225), (280, 130), (330, 92), (1000, 78), (1060, 62), (1130, 70), (1185, 130), (1195, 230),
              (1190, 590), (1150, 610), (400, 640), (330, 655), (250, 670), (140, 650), (100, 570)]
plate = cq.Workplane("XY").polyline([mm(p) for p in outline_px]).close().extrude(T)
z0 = (T - d["chan_h"].value) / 2
ch = d["chan_h"].value


def rect_px(x0, y0, x1, y1):  # image-pixel rectangle to a solid cavity
    a, b = mm((x0, y1)), mm((x1, y0))
    return cq.Workplane("XY").box(b[0] - a[0], b[1] - a[1], ch, centered=False).translate((a[0], a[1], z0))


cav = rect_px(125, 262, 455, 585).union(rect_px(970, 135, 1165, 598))  # header regions (open volumes with the field)
n = int(d["n_channels"].value)
fx0, fx1 = mm((455, 0))[0], mm((980, 0))[0]
y_top, y_bot = mm((0, 600))[1], mm((0, 115))[1]
for i in range(n):
    y = y_top + 1.0 + i * d["chan_pitch"].value
    cav = cav.union(cq.Workplane("XY").box(fx1 - fx0 + 1.0, d["chan_w"].value, ch, centered=False).translate((fx0 - 0.5, y, z0)))
solid = plate.cut(cav)
# a short pillar field in the headers to hold the roofs (plausible; X-ray shows smooth headers)
for p in [mm((300, 300)), mm((300, 450)), mm((1060, 250)), mm((1060, 450))]:
    solid = solid.union(cq.Workplane("XY").workplane(offset=z0).center(*p).circle(1.5).extrude(ch))
# the two end ports
for p in [mm((130, 265)), mm((1150, 560))]:
    solid = solid.cut(cq.Workplane("XY").center(*p).circle(d["port_dia"].value / 2).extrude(T))

part = Part(
    slug="perseverance-moxie-heat-exchanger",
    name="Perseverance MOXIE heat exchanger plate (outline and channel field from JPL X-ray PIA24100)",
    catalog_id="perseverance-moxie-heat-exchanger",
    material="nickel superalloy (grade not stated)", process="LPBF", grade="C",
    grade_reason="outline, header regions, port positions and the channel count are read from NASA/JPL images (S2, S3) "
                 "scaled from an assumed 110 mm plate length; thickness, channel height and width are plausible (D).",
    sources=S, dims=d,
    plausible=["plate thickness 8 mm, channel height 1.5 mm and width 0.56 mm, the pillars in the headers",
               "the plate length of 110 mm (the only scale cue is 'palm-size')"],
    pins_down=["plate outline, two ports, header regions, about 50 parallel channels (S2)",
               "one piece in nickel alloy, printed at Caltech, six built, HIPed (S1)"],
    still_guessed=["alloy, absolute size, internal height, the second flow path (the photo suggests a ridged, two-sided plate)"],
    min_wall=d["chan_pitch"].value - d["chan_w"].value, min_hole=d["chan_w"].value,
    section_axis="z", section_at=T / 2, view=(0.5, -1.2, 1.1),
    role="Heat exchanger in MOXIE (the Mars oxygen experiment on Perseverance): recovers heat between the hot "
         "product gas and the incoming Martian air before the electrolyzer. Printed as one piece instead of two welded.",
    method="""
1. The X-ray image PIA24100 (1280 x 720 px) is traced: the plate occupies about 1100 x 610 px, so with an assumed
   plate length of 110 mm one pixel is 0.1 mm. Outline points are the polygon in build.py (pixels, listed there).
2. Channel field: the X-ray shows about 50 parallel fins (about 9.6 px pitch) across the central region and smoother
   headers on both sides: drawn as 48 slots 0.56 mm wide and 1.5 mm tall, 52 mm long, joined to two header pockets.
3. Two round ports (4 mm) at the X-ray's two small circles. Plate 8 mm thick (assumed); channel layer in the middle.
""",
    section_suggestion="the channel field cut out of the plate (about 55 x 50 x 8 mm), full size, on the T3 plate",
    print_note="""
The whole plate is about 110 x 61 x 8 mm: 61 mm exceeds the T3 plate's usable 47 mm width, so print it at 0.8
scale, or cut a 52 x 47 x 8 mm piece through the channel field at full size. Channels 0.56 mm wide and 1.5 mm tall with
0.4 mm ribs are near FT-1's limits (0.4 mm walls, 0.8 mm powder-clearing threshold): the real part was X-rayed to confirm
the channels were clear of powder, so print the field piece and test powder removal and the pressure drop with air.
Printing the channels on edge (horizontal channels along the build) avoids a 52 mm flat roof; nickel superalloy is
not an FT-1 alloy yet.""",
    images=[("ref-jpl-pia24100-xray.jpg", "S2", "NASA/JPL-Caltech; JPL image use policy allows any use with credit (Caltech copyright, not public domain)", "X-ray image of the part (PIA24100)"),
            ("ref-jpl-pia24171-closeup.jpg", "S3", "NASA/JPL-Caltech; JPL image use policy allows any use with credit (Caltech copyright, not public domain)", "close-up of a cut-open plate (PIA24171), 1000 px")],
)
if __name__ == "__main__":
    finish(part, solid, HERE, tol=0.05, angtol=0.2)
