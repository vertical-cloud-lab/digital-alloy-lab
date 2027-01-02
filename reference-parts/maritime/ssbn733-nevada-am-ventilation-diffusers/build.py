"""Ventilation diffuser for the Ohio-class submarine USS Nevada (SSBN 733), one of ten AM diffusers installed, called
'the first significant Navy procurement of metal additive parts' (2025). Grade D: no photo, dimensions, alloy or
process is published, so this is a typical round multi-cone supply-air diffuser for a 6 in duct, every dimension an
estimate. Issue 574. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
S = [
    Source("S1", "Navy's MIB Program Celebrates Year of Focused Effort to Strengthen Maritime Industrial Capability and Capacity",
           "Maritime Industrial Base Program via DVIDS", "2025-10-02",
           "https://www.dvidshub.net/news/549872/navys-mib-program-celebrates-year-focused-effort-strengthen-maritime-industrial-capability-and-capacity",
           "US-gov public domain", "'installation of 10 additively manufactured diffusers on USS Nevada (SSBN 733)'"),
    Source("S2", "Navy removes bureaucratic barriers to accelerate 3D printing and accelerate sub ...", "US Navy (navy.mil)", "2026-08-21",
           "https://www.navy.mil/Press-Office/Press-Releases/display-pressreleases/Article/4580193/navy-removes-bureaucratic-barriers-to-accelerate-3d-printing-and-accelerate-sub/",
           "US-gov public domain", "AM metal parts in service aboard USS Washington and USS Nevada (parts not named)"),
    Source("S3", "NSWCPD Honors Employees at Third Quarter Awards Ceremony", "NAVSEA (NSWC Philadelphia Division)", "2025-06-11",
           "https://www.navsea.navy.mil/Media/News/Article-View/Article/4213160/nswcpd-honors-employees-at-third-quarter-awards-ceremony/",
           "US-gov public domain", "'Ventilation Diffusors' provisioned among the first metal AM parts in the supply system (link to Nevada inferred)"),
]
d = {
    "neck_od": Dim(6 * IN, "est.: a 6 in round supply duct, common for compartment terminals", "+-50 mm"),
    "neck_h": Dim(45.0, "est.: collar that slips over the duct", "+-15 mm"),
    "face_od": Dim(10 * IN, "est.: face about 1.7x the neck, typical of round multi-cone diffusers", "+-60 mm"),
    "depth": Dim(40.0, "est.: cone stack below the ceiling line", "+-15 mm"),
    "n_cones": Dim(3, "est.: outer cone and two inner cones", "+-1", unit="cones"),
    "sheet_t": Dim(2.0, "est.: printed cone wall (sheet-metal diffusers use 1-1.5 mm)", "+-0.8 mm"),
    "n_vanes": Dim(4, "est.: radial vanes tying the cones together", "+-2", unit="vanes"),
    "hub_d": Dim(24.0, "est.: center disc with a hole for the hanger rod or screw", "+-8 mm"),
    "hole": Dim(6.5, "est.: M6 clearance", "+-1 mm"),
    "screw_holes": Dim(4.5, "est.: four #8 screw holes in the collar", "+-1 mm"),
}
v = lambda k: float(d[k].value)
Rn, Rf, t = v("neck_od") / 2, v("face_od") / 2, v("sheet_t")
H, hn = v("depth"), v("neck_h")
# z = 0 is the face (bottom); the neck collar rises from z = H to H + hn
neck = cq.Workplane("XY").workplane(offset=H - 1).circle(Rn).circle(Rn - t).extrude(hn + 1)
cones = []
n = int(v("n_cones"))
for k in range(n):
    f = k / n
    r_top = Rn - t - f * (Rn - v("hub_d") / 2 - 6)  # top edge radius
    r_bot = Rf - f * (Rf - v("hub_d") / 2 - 10)
    z_top = H if k == 0 else H - 8 - 6 * k
    prof = (cq.Workplane("XZ").polyline([(r_top, z_top), (r_top + t, z_top), (r_bot + t, 0.0), (r_bot, 0.0)]).close()
            .revolve(360, (0, 0, 0), (0, 1, 0)))
    cones.append(prof)
body = neck
for c in cones:
    body = body.union(c)
hub = cq.Workplane("XY").circle(v("hub_d") / 2).extrude(H - 8)
body = body.union(hub)
nv = int(v("n_vanes"))
vanes = None
for k in range(nv):
    vane = (cq.Workplane("XY").center((Rf + v("hub_d") / 2) / 2 - 2, 0).rect(Rf - v("hub_d") / 2, t).extrude(H)
            .rotate((0, 0, 0), (0, 0, 1), 360.0 * k / nv + 45))
    vanes = vane if vanes is None else vanes.union(vane)
# trim the vanes to the envelope under the outer cone
env = (cq.Workplane("XZ").polyline([(0, 0), (Rf + t, 0), (Rn, H), (0, H)]).close().revolve(360, (0, 0, 0), (0, 1, 0)))
body = body.union(vanes.intersect(env))
body = body.cut(cq.Workplane("XY").workplane(offset=-1).circle(v("hole") / 2).extrude(H + 2))
pts = [(Rn * math.cos(math.radians(a)), Rn * math.sin(math.radians(a))) for a in (0, 90, 180, 270)]
for x, y in pts:
    body = body.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(v("screw_holes") / 2, 3 * t, cq.Vector(x, y, H + hn - 12) - cq.Vector(x, y, 0).normalized() * 1.5 * t,
                                                                 cq.Vector(x, y, 0).normalized())))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug="ssbn733-nevada-am-ventilation-diffusers", sources=S, dims=d,
    name="Ventilation diffuser (one of ten), USS Nevada (SSBN 733): metal AM, typical round multi-cone diffuser",
    catalog_id="ssbn733-nevada-am-ventilation-diffusers",
    material="316L",
    process="Metal AM (process not stated)",
    grade="D",
    grade_reason="no photo, dimension, alloy or process is published (S1-S3); the shape is a typical round multi-cone "
                 "supply diffuser for a 6 in duct.",
    plausible=["round multi-cone diffuser, 6 in neck, 10 in face, three cones, four vanes, center hub",
               "2 mm printed walls", "316L as a stand-in alloy (not stated)"],
    pins_down=["ten AM diffusers installed on USS Nevada (SSBN 733), the first significant Navy procurement of metal AM "
               "parts (S1); AM metal parts in service on Nevada (S2)"],
    still_guessed=["the whole geometry", "alloy and process", "whether these are the 'Ventilation Diffusors' NSWCPD provisioned (S3)"],
    min_wall=2.0, min_hole=4.5,
    section_axis="y", section_at=0.0, view=(0.6, -1.0, -0.5),
    role="Supply-air diffuser at the end of a ventilation duct in the compartments of an Ohio-class ballistic missile "
         "submarine (est. from the part name).",
    method="Nothing about the shape is published. A round multi-cone ceiling diffuser stands in: a collar for a 6 in duct, "
           "three nested cones flaring to a 10 in face, four radial vanes and a center hub. The similar MDMC covers for USS "
           "Kentucky (separate part) are louvered disks about 5-6 in across, which suggests the Nevada parts may be smaller.",
    section_suggestion="the whole diffuser (254 mm) is far wider than T3; a full-size 100 x 45 mm wedge of the cone stack, 11 mm of its depth, fits T3",
    print_note="About 254 x 254 x 85 mm. The whole diffuser fits FT-1 only at about 0.14x on D40; a full-size wedge of the "
               "cone stack tests 2 mm cone walls at 30-45 deg overhang, the hard part of printing a diffuser.",
    notes="A placeholder until a photo or drawing appears: replace the stand-in with the real shape then.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
