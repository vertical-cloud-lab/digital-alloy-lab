"""PolarCube 118.75 GHz conical corrugated feed horn with a 17 deg tilted WR-08 transition, LPBF AlSi10Mg (issue 430).
Grade B for the conical section: the NIST / IEEE AP Magazine article (S1) gives a dimensioned drawing (aperture
13.91 mm, 24.5 deg flare, 32 mm aperture to cone apex) and the corrugation design (depth about 0.28 lambda, pitch
about lambda/3). The transition block, outer body and flange are estimates or standards.
Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

C_MM_GHZ = 299.792
lam = C_MM_GHZ / 118.7503  # 2.525 mm
S = [
    Source("S1", "An All-Metal, 3-D-Printed CubeSat Feed Horn: an assessment of performance conducted at 118.7503 GHz "
           "using a robotic antenna range (IEEE Antennas & Propagation Magazine 59(2), April 2017, "
           "doi:10.1109/MAP.2017.2655574)", "NIST and University of Colorado Boulder", "2017-04",
           "https://www.nist.gov/publications/assessment-3d-printed-aluminum-corrugated-feed-horn-1187503-ghz",
           "copyrighted (IEEE), cited only; full text read from NIST's publication link on 2026-12-13",
           "Fig. 2b dimensioned drawing (13.91 mm aperture, 24.5 deg cone angle, 32 mm aperture to apex), corrugation "
           "depth about 0.28 lambda and spacing about lambda/3 with a 30 deg chamfer, WR-08 feed with a 17 deg tilt, "
           "AlSi10Mg PBF built cone axis vertical with no supports, bead blast Ra 300 to 125 microinch, tapped flange "
           "holes, measured aperture 13.98 mm, gain 20.32 dB +-0.5 dB; Fig. 2a photo"),
    Source("S2", "Prelaunch Performance of the 118.75 GHz PolarCube 3U Temperature Sounding Radiometer (URSI GASS 2017)",
           "University of Colorado Boulder", "2017", "https://www.ursi.org/proceedings/procGA17/papers/Paper_F26-3(2512).pdf",
           "copyrighted, cited only (no images used)",
           "horn length about 32 mm, aperture 5.5 wavelengths, 17.3 deg bent transition, 110-127 GHz, 3D printed aluminum"),
]
d = {
    "wavelength": Dim(lam, "derived: c / 118.7503 GHz", "exact", note="free-space"),
    "aperture_dia": Dim(13.91, "S1 Fig. 2b (dimensioned; measured 13.98 mm after printing)", "+-0.07"),
    "cone_angle": Dim(24.5, "S1 Fig. 2b (full cone angle; with the 13.91 mm aperture it puts the apex 32.0 mm "
                      "behind the aperture, matching the drawing's 32 mm)", "+-0.5", unit="deg"),
    "apex_length": Dim(32.0, "S1 Fig. 2b 'length (aperture-to-cone apex) L = 32 mm' (stated)", "+-0.5"),
    "slot_depth": Dim(0.28 * lam, "S1 'corrugations were optimized to a depth of ~0.28 lambda' (stated)", "+-0.05"),
    "pitch": Dim(lam / 3, "S1 'with a spacing of ~lambda/3' (stated)", "+-0.03"),
    "slot_width": Dim(0.56, "est.: two thirds of the pitch (tooth 0.28 mm); not stated", "+-0.1"),
    "throat_dia": Dim(2.2, "est.: circular guide feeding the cone, TE11 cutoff about 80 GHz, below the 110 GHz band "
                      "edge (S2)", "+-0.3"),
    "wr8_a": Dim(2.032, "WR-08 inner width (standard, 0.080 in; S1 names WR-08)", "+-0.01"),
    "wr8_b": Dim(1.016, "WR-08 inner height (standard, 0.040 in)", "+-0.01"),
    "tilt": Dim(17.0, "S1 'tilt angle of 17 deg' (S2 gives 17.3 deg)", "+-0.5", unit="deg"),
    "skin": Dim(0.9, "est.: wall behind the slot bottoms", "+-0.3"),
    "collar_len": Dim(12.0, "S1 Fig. 2a photo: the top part of the horn is a plain cylinder (scaled roughly)", "+-4"),
    "transition_len": Dim(5.0, "est.: tilted rectangular guide between the circular throat guide and the flange", "+-2"),
    "flange_w": Dim(19.05, "est.: Fig. 2a shows a small square flange block with four screws; UG-387 size (0.75 in)",
                    "+-2"),
    "flange_thk": Dim(3.5, "est.", "+-1"),
    "bolt_circle": Dim(14.29, "UG-387 bolt circle (0.5625 in, standard; S1 says the screw holes were tapped)", "+-0.1"),
    "tap_drill": Dim(2.26, "4-40 UNC tap drill (standard for UG-387; assumed)", "+-0.1"),
}
lam_ = lam
ha = math.radians(d["cone_angle"].value / 2)
ra = d["aperture_dia"].value / 2
r0 = d["throat_dia"].value / 2
L_apex = ra / math.tan(ha)  # check against the stated 32 mm
z_throat_from_apex = r0 / math.tan(ha)
Lf = L_apex - z_throat_from_apex  # flare length, throat (z = 0) to aperture
pitch, sw, dep = d["pitch"].value, d["slot_width"].value, d["slot_depth"].value
skin = d["skin"].value
n = int((Lf - 0.6) // pitch)


def rin(z):
    return r0 + z * math.tan(ha)


# inner void profile (r, z) in the horn frame: z = 0 at the throat, +z toward the aperture
zs0 = Lf - n * pitch  # first slot so the last tooth ends at the aperture
pts = [(0, -4.0), (r0, -4.0), (r0, 0.0)]
for i in range(n):
    z0 = zs0 + i * pitch
    z1 = z0 + sw
    pts += [(rin(z0), z0), (rin(z0) + dep, z0), (rin(z0) + dep, z1), (rin(z1), z1)]
pts += [(ra, Lf), (0, Lf)]
void = cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))

r_coll = ra + dep + skin
zc = Lf - d["collar_len"].value
outer_pts = [(0, -3.0), (r0 + 2.4, -3.0), (r0 + 2.4, 0.0), (r0 + dep + skin, 0.0), (rin(zc) + dep + skin, zc),
             (r_coll, zc), (r_coll, Lf), (0, Lf)]
outer = cq.Workplane("XZ").polyline(outer_pts).close().revolve(360, (0, 0, 0), (0, 1, 0))

# tilted transition and flange: the rectangular guide runs along g, 17 deg off the horn axis
th = math.radians(d["tilt"].value)
g = cq.Vector(0, math.sin(th), -math.cos(th))
P0 = cq.Vector(0, 0, -3.0)
Lt = d["transition_len"].value
P1 = P0 + g * Lt
pl0 = cq.Plane(origin=P0.toTuple(), xDir=(1, 0, 0), normal=g.toTuple())
pl1 = cq.Plane(origin=P1.toTuple(), xDir=(1, 0, 0), normal=g.toTuple())
block = cq.Workplane(pl0).workplane(offset=-2.0).rect(6.0, 5.0).extrude(Lt + 2.0)
fw, ft = d["flange_w"].value, d["flange_thk"].value
flange = cq.Workplane(pl1).rect(fw, fw).extrude(ft).edges(cq.selectors.ParallelDirSelector(g)).fillet(1.5)
solid = outer.union(block).union(flange).cut(void)
# guides: circular throat guide along -z from the throat; rectangular WR-08 guide along g through the flange
solid = solid.cut(cq.Workplane("XY").workplane(offset=-3.8).circle(r0).extrude(4.3))
solid = solid.cut(cq.Workplane(pl0).workplane(offset=-0.9).rect(d["wr8_a"].value, d["wr8_b"].value).extrude(Lt + ft + 2))
holes = [(d["bolt_circle"].value / 2 * math.cos(math.radians(a)), d["bolt_circle"].value / 2 * math.sin(math.radians(a)))
         for a in (45, 135, 225, 315)]
solid = solid.cut(cq.Workplane(pl1).workplane(offset=-0.5).pushPoints(holes).circle(d["tap_drill"].value / 2)
                  .extrude(ft + 1))

part = Part(
    slug="polarcube-corrugated-feed-horn-118ghz",
    name="PolarCube 118.75 GHz corrugated feed horn with tilted WR-08 transition",
    catalog_id="polarcube-corrugated-feed-horn-118ghz",
    material="AlSi10Mg", process="LPBF",
    grade="B",
    grade_reason="the conical section follows S1's dimensioned drawing (13.91 mm aperture, 24.5 deg flare, 32 mm to the "
                 "apex) and its stated corrugation depth (0.28 lambda) and spacing (lambda/3); the slot-to-tooth ratio, "
                 "throat diameter, transition block, outer collar and flange are estimates or standards.",
    sources=S, dims=d,
    plausible=[f"slot width 0.56 mm and tooth 0.28 mm (ratio not stated); the 30 deg chamfer S1 mentions for mode "
               f"conversion is not modeled (rectangular slots)",
               "the transition: a straight 2.2 mm circular guide, then the WR-08 guide tilted 17 deg (a mitered "
               "junction, not the real smooth transition)",
               "the outer body (cone-following skin with a 12 mm plain collar) and the square UG-387-size flange"],
    pins_down=[f"wavelength {lam:.3f} mm at 118.7503 GHz; aperture 13.91 mm design, 13.98 mm measured = {13.98 / lam:.2f} "
               f"lambda; full cone angle 24.5 deg; apex 32 mm behind the aperture (computed {L_apex:.1f} mm)",
               f"{n} corrugations, {dep:.2f} mm deep on a {pitch:.3f} mm pitch (0.28 lambda and lambda/3, S1)",
               "WR-08 input (2.032 x 1.016 mm) tilted 17 deg to the horn axis; built cone-axis vertical, no supports; "
               "bead blasted from Ra 7.6 um to 3.2 um (300 to 125 microinch); flange holes tapped (S1)"],
    still_guessed=["slot width and the chamfered mode-converter teeth", "throat diameter and the transition's real shape",
                   "outer envelope, flange shape and the side boss seen in S1's photo"],
    min_wall=d["pitch"].value - d["slot_width"].value, min_hole=d["wr8_b"].value,
    section_axis="x", section_at=0.0, view=(1.2, -1.2, 0.8),
    role="Feed of the 118.75 GHz oxygen-line temperature-sounding radiometer on the 3U CubeSat PolarCube; it "
         "illuminates the spinning offset reflector (8 cm projected aperture, 38.03 dB feed-plus-reflector gain). Printed "
         "in AlSi10Mg by powder bed fusion, then measured at NIST's robotic antenna range (gain 20.32 dB +-0.5 dB).",
    method=f"""
1. S1 (the IEEE AP Magazine article, read from NIST's publication link) gives the conical section as a dimensioned
   drawing (Fig. 2b): aperture 13.91 mm, cone angle 24.5 deg, aperture to cone apex 32 mm. The three agree: a 12.25 deg
   half angle and a 6.955 mm aperture radius put the apex {L_apex:.2f} mm behind the aperture.
2. Corrugations from S1's text: depth about 0.28 lambda = {dep:.3f} mm and spacing about lambda/3 = {pitch:.3f} mm at
   118.7503 GHz; {n} slots fill the flare from a 2.2 mm throat (est.) to the aperture. The slot width (0.56 mm) is
   an estimate; S1's 30 deg chamfer for mode conversion is not modeled.
3. Feed: WR-08 (2.032 x 1.016 mm, standard) entering 17 deg off the horn axis (S1; S2 says 17.3 deg) through a short
   circular guide; UG-387 bolt circle with 4-40 tapped holes (S1 says the holes were tapped). Outer body, collar and
   flange block are estimates from S1's Fig. 2a photo.
""",
    section_suggestion="the aperture-end 14 mm of the horn (the plain collar and the last 16 corrugations) at full size, "
                       "standing on the D40 plate",
    print_note=f"""
The whole horn is about 40 mm long with a 19 mm flange, taller than FT-1's 15 mm D40 builds standing up and wider
than the 11 mm T3 builds lying down, so print the aperture end: the top 14 mm (collar plus about 16 corrugations) at
full size, standing aperture-up on the D40 plate as S1's horn was built (cone axis vertical, no supports). The
0.28 mm teeth are near FT-1's 0.2-0.4 mm wall thresholds and the 0.56 mm slots are near its 0.4-0.8 mm channel
thresholds, against a 76 um spot and 30 um layers, so this is a direct test of corrugation resolution; S1's own
print needed bead blasting to bring the surface to Ra 3.2 um. A 5x scale-up (a horn for about 24 GHz) would be an
RF-testable stand-in.""",
    notes="Images from the papers are copyrighted and are not included.",
)
if __name__ == "__main__":
    print(f"apex length {L_apex:.2f} mm (stated 32), flare {Lf:.2f} mm, {n} slots")
    finish(part, solid, HERE, tol=0.02, angtol=0.15)
