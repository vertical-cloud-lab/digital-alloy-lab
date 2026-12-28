"""Safran Helicopter Engines Aneto-1K (Leonardo AW189K): one of the 3D-printed injectors of its 'gyratory'
(spinning-flame) combustion chamber. Reconstruction for issue 430. No picture or dimension of the Aneto parts is
public; the injector is drawn by analogy with the printed spinning-flame injector in Fig. 10 of Safran's ERF 2016
paper (S2, copyrighted, cited only), scaled up for the bigger engine (estimate). The printed diffuser-vane
internals are not drawn. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Safran uses 3D printed parts in new 3000 shp Aneto helicopter engine", "3D Printing Industry",
           "2017-10-05",
           "https://3dprintingindustry.com/news/safran-use-3d-printed-parts-new-3000-shaft-horse-power-helicopter-engine-122274/",
           "copyrighted, cited only",
           "Tech 3000 parts: 'gyratory' combustion chamber with 3D-printed injectors in heat-resistant alloy, new "
           "inlet guide-vane system, diffuser vanes with 3D-printed internal components; 25 % better power-to-weight"),
    Source("S2", "The Safran Helicopter Engine Spinning Flame Combustor Concept to Meet Customer Needs",
           "Safran Helicopter Engines, 42nd European Rotorcraft Forum, Lille", "2016",
           "https://dspace-erf.nlr.nl/server/api/core/bitstreams/af0d0c39-2cde-40ad-9cdf-3193f03e8251/content",
           "copyrighted, cited only",
           "Fig. 10 photo of an AM spinning-flame injector (two-bolt flange, tube with windows, dome with a tilted "
           "atomizer face); dual-circuit injectors, tangential fuel and air injection"),
    Source("S3", "Safran Aneto", "Wikipedia (citing Aviation Week 2017-10-03 and EASA TCDS E.009)", "2026",
           "https://en.wikipedia.org/wiki/Safran_Aneto", "CC BY-SA 4.0 (text)",
           "AM parts in the gyratory combustion chamber and the inlet guide vane system; engine layout (axial + "
           "centrifugal compressor, reverse-flow annular combustor)"),
]
K = 1.3  # est.: linear scale of the Aneto injector against the Arrano one (about 2.2x the engine air flow)
TUBE = 27.8  # mm, the Arrano injector tube from S2 Fig. 10 with M5 flange bolts (see safran-arrano-fuel-injector-nozzle)
d = {
    "scale_vs_arrano": Dim(K, "est.: Aneto-1K about 1.8 MW against the Arrano's 0.85 MW; injector size taken to grow "
                              "with the square root of the air flow at a similar injector count", "+-25 %", unit="-"),
    "tube_od": Dim(round(K * TUBE, 1), "S2 Fig. 10 shape (Arrano injector, 27.8 mm est.) x the scale", "+-35 %"),
    "tube_wall": Dim(1.8, "est.", "+-0.6"),
    "height": Dim(round(K * 52.3, 1), "S2 Fig. 10 proportions x the scale", "+-35 %"),
    "flange_len": Dim(round(K * 59.2, 1), "S2 Fig. 10 proportions x the scale", "+-35 %"),
    "flange_w": Dim(round(K * 26.0, 1), "est.", "+-35 %"),
    "flange_t": Dim(4.0, "est.", "+-1"),
    "bolt_hole": Dim(6.4, "est.: M6 clearance (scaled from the Arrano's assumed M5)", "+-1"),
    "bolt_spacing": Dim(round(K * 44.0, 1), "S2 Fig. 10 proportions x the scale", "+-35 %"),
    "window_count": Dim(4, "S2 Fig. 10 (Arrano injector), two visible", "+-1", unit="count"),
    "window_h": Dim(round(K * 11.5, 1), "S2 Fig. 10 proportions x the scale", "+-35 %"),
    "window_w": Dim(round(K * 12.0, 1), "S2 Fig. 10 proportions x the scale", "+-35 %"),
    "window_z": Dim(round(K * 22.5, 1), "S2 Fig. 10 proportions x the scale", "+-35 %"),
    "face_tilt": Dim(40.0, "S2 Fig. 10 (tangential injection)", "+-10 deg", unit="deg"),
    "face_dia": Dim(round(K * 19.5, 1), "S2 Fig. 10 proportions x the scale", "+-35 %"),
    "atomizer_boss": Dim(round(K * 9.5, 1), "S2 Fig. 10 proportions x the scale", "+-35 %"),
    "air_annulus_od": Dim(round(K * 15.0, 1), "S2 Fig. 10 proportions x the scale", "+-35 %"),
    "fuel_stem": Dim(7.0, "plausible", "unknown"),
    "fuel_bore": Dim(2.0, "plausible", "unknown"),
    "start_bore": Dim(1.2, "plausible: second (start) fuel circuit; S2 says the injectors are dual-circuit", "unknown"),
    "orifice": Dim(1.0, "plausible", "unknown"),
}
Rt = d["tube_od"].value / 2
Ht = d["height"].value
z_dome = Ht - Rt
V = cq.Vector
b = math.radians(d["face_tilt"].value)
n = V(math.sin(b), 0, math.cos(b))
O = V(0, 0, z_dome)
h = math.sqrt(Rt**2 - (d["face_dia"].value / 2) ** 2)
F = O + n * h


def along_n(r, t0, t1, r_in=None, off=V(0, 0, 0)):
    wp = cq.Workplane(cq.Plane(origin=F + off + n * t0, xDir=V(0, 1, 0), normal=n)).circle(r)
    if r_in:
        wp = wp.circle(r_in)
    return wp.extrude(t1 - t0)


fl = (cq.Workplane("XY").slot2D(d["flange_len"].value, d["flange_w"].value).extrude(d["flange_t"].value)
      .faces(">Z").workplane().pushPoints([(-d["bolt_spacing"].value / 2, 0), (d["bolt_spacing"].value / 2, 0)])
      .hole(d["bolt_hole"].value))
body = fl.union(cq.Workplane("XY").circle(Rt).extrude(z_dome))
body = body.union(cq.Workplane("XY").sphere(Rt).translate((0, 0, z_dome)).intersect(
    cq.Workplane("XY").workplane(offset=z_dome).circle(Rt + 1).extrude(Rt + 1)))
body = body.cut(cq.Workplane("XY").workplane(offset=d["flange_t"].value).circle(Rt - d["tube_wall"].value)
                .extrude(z_dome - d["flange_t"].value))
for i in range(int(d["window_count"].value)):
    w = (cq.Workplane("XY").box(10.0, d["window_w"].value, d["window_h"].value)
         .edges("|X").fillet(2.5).translate((Rt, 0, Ht - d["window_z"].value))
         .rotate((0, 0, 0), (0, 0, 1), 45 + 90 * i))
    body = body.cut(w)
body = body.cut(cq.Workplane(cq.Plane(origin=F, xDir=V(0, 1, 0), normal=n)).rect(100, 100).extrude(50))
body = body.union(cq.Workplane("XY").circle(d["fuel_stem"].value / 2).extrude(z_dome + 3.0))
body = body.cut(along_n(d["air_annulus_od"].value / 2, -15.0, 1.0, r_in=d["atomizer_boss"].value / 2))
# main circuit: axial bore -> swirl chamber -> orifice; start circuit: a second, smaller bore beside it
body = body.cut(cq.Workplane("XY").workplane(offset=-1.0).circle(d["fuel_bore"].value / 2).extrude(z_dome + 4.0))
body = body.cut(along_n(2.0, -11.0, -1.5))
body = body.cut(along_n(d["orifice"].value / 2, -1.6, 1.0))
body = body.cut(cq.Workplane("XY").workplane(offset=-1.0).center(0, 2.0).circle(d["start_bore"].value / 2)
                .extrude(z_dome + 2.0))

part = Part(
    slug="safran-aneto-1k-injectors-diffuser-vanes",
    name="Safran Aneto-1K gyratory-combustor fuel injector (3D-printed; drawn by analogy with the Arrano injector)",
    catalog_id="safran-aneto-1k-injectors-diffuser-vanes",
    material="IN625",
    process="LPBF (process not named by Safran)",
    grade="D",
    grade_reason="no image or dimension of any Aneto printed part is public; the injector copies the topology of "
                 "Safran's printed spinning-flame injector (S2 Fig. 10, same combustor concept) at an estimated "
                 "1.3x scale; the diffuser-vane internals are not drawn.",
    sources=S,
    dims=d,
    plausible=["the whole shape (by analogy with the Arrano injector in S2 Fig. 10)", "the 1.3x scale",
               "the dual fuel circuit (S2: start injectors merged into the mains) drawn as a second bore",
               "material IN625 (S1: 'heat resistant materials')"],
    pins_down=["the Aneto-1K's gyratory combustion chamber has 3D-printed injectors (S1, S3)",
               "spinning-flame injectors are dual-circuit and inject fuel and air tangentially (S2)"],
    still_guessed=["everything dimensional", "injector count", "the 'diffuser vanes with 3D-printed internal "
                   "components' (S1): neither the diffuser type nor the printed parts are described anywhere public"],
    min_wall=0.4,  # between the main and start bores in the stem (plausible)
    min_hole=d["orifice"].value,
    section_axis="y",
    view=(-1.0, -1.2, 0.6),
    role="Fuel injector of the Aneto-1K turboshaft's gyratory (spinning-flame) reverse-flow annular combustion "
         "chamber, part of Safran's Tech 3000 technology set (S1); the Aneto-1K powers the Leonardo AW189K. "
         "Safran also prints internal parts of the engine's diffuser vanes, which are not described publicly and "
         "are not drawn here.",
    method="""
1. No geometry of the Aneto-1K's printed parts is public (S1, S3; Safran's Aneto page refused the research agent).
2. The Aneto uses the same spinning-flame combustor concept as the Arrano (S1, S2), so the injector copies the
   printed spinning-flame injector in S2 Fig. 10 (see the safran-arrano-fuel-injector-nozzle reconstruction).
3. Scale 1.3x the Arrano injector: the engine passes about 2.2x the air (1.8 MW against 0.85 MW), and the
   injector's linear size is taken to grow with the square root of that at a similar injector count (est.).
4. A second, 1.2 mm bore stands for the start circuit S2 says is merged into each main injector.
""",
    section_suggestion="the dome with its tilted face (36 mm across, top 15 mm) on the D40 plate",
    print_note="""
At about 77 x 36 x 68 mm the injector is too big for FT-1 whole; the 15 mm dome cap (36 mm across) just fits the
D40 plate's 35.8 mm usable diameter if trimmed to 35 mm, or print it at 0.95x. It is a topology study only: no
Aneto dimension is public.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.03, angtol=0.2)
