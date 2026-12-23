"""Rolls-Royce Trent XWB-97 front bearing housing, titanium, Arcam EBM airfoils: 1.5 m diameter, 0.5 m thick,
48 airfoils ("aerofoils" in the sources, stated). Reconstruction for issue 430, grade C: the radii of the vane annulus, the bearing bore and
the inner rings are scaled from the University of Sheffield's photo of the flying-test-bed housing (axial view,
S4) using the stated 1.5 m diameter; axial positions and sections are estimates.
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

EST = "est.: plausible for this part type, not published"
S = [
    Source("S1", "Rolls-Royce to fly largest 3D printed part ever flown", "3D Printing Industry", "2015-02-19",
           "https://3dprintingindustry.com/news/rolls-royce-to-fly-largest-3d-printed-part-ever-flown-42795/",
           "copyrighted, cited only", "1.5 m across, 0.5 m thick, 48 airfoils ('48 aerofoils', stated); photo (not committed)"),
    Source("S4", "3D printing of critical aircraft structures (impact case study)", "University of Sheffield, Henry Royce "
           "Institute", "2021-11",
           "https://sheffield.ac.uk/royce-institute/impact-and-outreach/impact/case-studies/3d-printing-aircraft-structures",
           "copyrighted, cited only",
           "photo 'Trent XWB-97 flying test bed engine front bearing housing, showing 3D printed core inlet vane "
           "assembly' (3840 x 5315 px, axial view): radii of the vane annulus, the inner flanges and the bore"),
    Source("S5", "Rolls-Royce set to fly world's largest 3D printed aerospace part", "TCT Magazine", "2015-02",
           "https://www.tctmagazine.com/additive-manufacturing-3d-printing-news/rolls-royce-set-to-fly-worlds-largest-3d-"
           "printed-aerospace-part/", "copyrighted, cited only",
           "'1.5m diameter titanium structure with 0.5m-thick front bearing housing containing 48 aerofoils' made with Arcam's "
           "technology; research at Sheffield, piloting at the MTC; not planned for production"),
]
PX = 1500.0 / 3530.0  # mm per px in the S4 photo: the outer ring spans 3530 px top to bottom (the stated 1.5 m)
d = {
    "ring_od": Dim(1500.0, "S1, S5 (stated 1.5 m); the outer gas-path ring in S4, 3530 px top to bottom", "+-60 mm",
                   note="taken as the outer ring of the vane annulus; any flange under the handling frame is hidden"),
    "depth": Dim(500.0, "S1, S5 (stated 0.5 m thick)", "+-25 mm", note="axial depth of the whole housing"),
    "n_aerofoils": Dim(48, "S1, S5 (stated: 48 aerofoils); 48 vanes visible in S4", "exact", unit="count"),
    "hub_od": Dim(round(2690 * PX), "S4, vane-root ring 2690 px top to bottom (scaled from the 1.5 m ring)", "+-30 mm"),
    "bore": Dim(round(640 * PX), "S4, bearing bore 640 px", "+-15 mm"),
    "brg_od": Dim(round(990 * PX), "S4, slotted bearing-housing ring 990 px", "+-20 mm"),
    "flange1_d": Dim(round(2000 * PX), "S4, middle bolted flange ring about 2000 px across", "+-40 mm"),
    "flange2_d": Dim(round(1250 * PX), "S4, inner bolt ring about 1250 px across", "+-30 mm"),
    "ring_wall": Dim(10.0, EST, "+-4 mm"),
    "hub_wall": Dim(12.0, EST, "+-5 mm"),
    "vane_len": Dim(260.0, EST + " (axial length of the vane annulus, about half the depth)", "+-60 mm"),
    "chord": Dim(200.0, EST + " (about 2.3 pitches at mid-span; the vanes are strongly cambered in S4)", "+-60 mm"),
    "vane_t": Dim(10.0, EST + " (maximum thickness, solid vane)", "+-4 mm"),
    "camber": Dim(35.0, "est.: S4 shows strongly turned vanes (fan-exit de-swirl)", "+-15 deg", unit="deg"),
    "web_t": Dim(8.0, EST + " (conical bearing support)", "+-3 mm"),
    "n_bolts": Dim(36, "est.: S4 shows many more holes than drawn; one bolt circle stands for them", "", unit="count"),
}
R_o, R_h = d["ring_od"].value / 2, d["hub_od"].value / 2
depth, n = d["depth"].value, int(d["n_aerofoils"].value)
tw, hw, VL = d["ring_wall"].value, d["hub_wall"].value, d["vane_len"].value
chord, vt, cam = d["chord"].value, d["vane_t"].value, math.radians(d["camber"].value)

# outer ring with a rear flange, vane-root ring (axis Z, front face at z = 0)
outer = cq.Workplane("XY").circle(R_o).circle(R_o - tw).extrude(VL)
outer = outer.union(cq.Workplane("XY").workplane(offset=VL - 12).circle(R_o).circle(R_o - 40).extrude(12))
hub = cq.Workplane("XY").circle(R_h).circle(R_h - hw).extrude(VL)


def vane_profile(npt=9):
    """Cambered vane section in the (circumferential, axial) plane: circular-arc camber line, elliptic thickness."""
    rad = chord / 2 / math.sin(cam / 2)
    top, bot = [], []
    for i in range(npt + 1):
        s = i / npt
        a = -cam / 2 + cam * s
        cx, cz = rad * math.sin(a), rad * (math.cos(a) - math.cos(cam / 2))  # camber line, axial along cx
        t = vt / 2 * math.sqrt(max(0.0, 1 - (2 * s - 1) ** 2)) + 0.6
        nx, nz = -math.sin(a), -math.cos(a)  # normal to the arc
        top.append((cz + t * nz, cx + t * nx))
        bot.append((cz - t * nz, cx - t * nx))
    pts = top + bot[::-1]
    # (y = circumferential, z = axial) centered on the annulus' axial mid-length
    return [(y, z + VL / 2) for y, z in pts]


vane = (cq.Workplane("YZ").workplane(offset=R_h - hw / 2).polyline(vane_profile()).close()
        .extrude((R_o - tw / 2) - (R_h - hw / 2)))
body = outer.union(hub)
for i in range(n):
    body = body.union(vane.rotate((0, 0, 0), (0, 0, 1), 360.0 * i / n))

# inner structure: a conical web from the vane-root ring down to the bearing housing, two bolted flange rings
r_b, r_bo = d["bore"].value / 2, d["brg_od"].value / 2
z_web0, z_web1 = VL - 20, depth - 60
web = (cq.Workplane("XZ").polyline([(R_h - hw, z_web0), (R_h - hw, z_web0 + d["web_t"].value * 1.5),
                                    (r_bo, z_web1 + d["web_t"].value), (r_bo, z_web1)]).close()
       .revolve(360, (0, 0, 0), (0, 1, 0)))
brg = cq.Workplane("XY").workplane(offset=depth - 160).circle(r_bo).circle(r_b).extrude(160)
r1, r2 = d["flange1_d"].value / 2, d["flange2_d"].value / 2


def z_web(r):
    """Axial position of the conical web's front face at radius r."""
    return z_web0 + (R_h - hw - r) / (R_h - hw - r_bo) * (z_web1 - z_web0)


# the two bolted flange rings sit on the web (flat rings, 16 mm thick, straddling it)
f1 = cq.Workplane("XY").workplane(offset=z_web(r1) - 4).circle(r1 + 20).circle(r1 - 20).extrude(16)
f2 = cq.Workplane("XY").workplane(offset=z_web(r2) - 4).circle(r2 + 18).circle(r2 - 18).extrude(16)
body = body.union(web).union(brg).union(f1).union(f2)
holes = (cq.Workplane("XY").workplane(offset=z_web(r1) - 40)
         .polarArray(r1, 0, 360, int(d["n_bolts"].value)).circle(5.0).extrude(80))
body = body.cut(holes)

part = Part(
    slug="rr-trent-xwb-97-front-bearing-housing",
    name="Rolls-Royce Trent XWB-97 front bearing housing (1.5 m, 48 EBM titanium airfoils, flight-test article 2015)",
    catalog_id="rr-trent-xwb-97-front-bearing-housing", material="Ti-6Al-4V", process="EBM",
    grade="C",
    grade_reason="the outer diameter (1.5 m), depth (0.5 m) and 48 airfoils are stated (S1, S5); the vane-root, "
                 "flange and bearing-bore diameters are scaled from an axial photo of the flying-test-bed housing "
                 "(S4) against the 1.5 m ring (+-3 %); axial positions, vane chord, camber and thickness, wall "
                 "thicknesses and the conical support are estimates.",
    sources=S, dims=d,
    plausible=["vane section: a circular-arc camber line with 35 deg turning, 200 mm chord and 10 mm solid section",
               "axial layout: the vane annulus in the front 260 mm, a conical web to a bearing housing at the back",
               "one bolt circle of 36 holes stands for the many bolt rows, bosses and oil pipes in S4",
               "Ti-6Al-4V: the sources say titanium only"],
    pins_down=["1.5 m outer diameter, 0.5 m depth, 48 airfoils (stated)",
               "a vane annulus from about 1,143 to 1,500 mm diameter, i.e. vanes about 180 mm tall (S4, scaled)",
               "a bearing bore of about 270 mm inside a slotted housing of about 420 mm (S4, scaled)",
               "S4 calls the printed piece the core inlet vane assembly: the 48 airfoils and their rings"],
    still_guessed=["axial positions and lengths of everything inside the 0.5 m depth", "vane chord, camber and "
                   "thickness (hollow or solid)", "which parts of the housing are printed and which are machined "
                   "forgings joined to them", "bosses, oil and service passages, instrumentation"],
    min_wall=d["web_t"].value, min_hole=10.0, section_axis="y", view=(1, -1, 0.8),
    role="Front bearing housing of the Trent XWB-97 (A350-1000), behind the fan: the core flow passes through its 48 "
         "airfoils, which also carry the front bearing's loads out to the casing. Rolls-Royce flew it on its "
         "flying test bed in 2015 as the largest AM part flown in an engine at the time; it was not planned for "
         "production (S1, S5).",
    method="""
1. Outer diameter 1.5 m, depth 0.5 m and the 48 airfoils are stated (S1, S5).
2. S4 is a 3840 x 5315 px photo looking along the axis of the flying-test-bed housing in its handling frame. The
   camera is slightly off axis, so diameters were read top to bottom (vertical extents), where centers line up:
   outer ring 3530 px, vane-root ring 2690 px, slotted bearing ring 990 px, bore 640 px, plus two bolted flange
   rings (about 2000 and 1250 px). With 1,500 mm for the outer ring: 0.425 mm/px, so 1,143, 421, 272, 850 and
   531 mm.
3. The vane annulus is drawn in the front 260 mm of the 500 mm depth, the bearing housing at the back, joined by a
   conical web; these axial positions are estimates. The vanes are cambered solid sections (35 deg turning,
   200 mm chord, 10 mm thick), estimated from their look in S4.
""",
    section_suggestion="one vane with 15 mm stubs of the outer and vane-root rings, shortened to 104 mm, on the T3 plate",
    print_note="""
At 1.5 m across the housing is about 14x the T3 plate's length; a whole model fits only at about 0.03x, where the
vanes would be 0.3 mm thick. Print one vane at full size instead: its 180 mm span is longer than the plate, so
print a 100 mm span slice with stubs of both rings, lying on its side (11 mm tall), or its root fillet region on
the D40 plate. The real part is EBM titanium; an AlSi10Mg print is a shape check only.
""",
)
if __name__ == "__main__":
    finish(part, body, HERE, tol=1.5, angtol=0.5)
