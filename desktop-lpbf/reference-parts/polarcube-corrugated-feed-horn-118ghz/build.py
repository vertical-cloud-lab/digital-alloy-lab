"""PolarCube 118.75 GHz conical corrugated feed horn with a bent WR-8 transition, LPBF AlSi10Mg (issue 430).
Stated: length ~32 mm, aperture diameter 5.5 lambda (measured 13.98 mm), 17.3 deg bent rectangular-to-circular
transition. Corrugation depth and pitch are plausible values from quarter-wave design rules.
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
    Source("S1", "Prelaunch Performance of the 118.75 GHz PolarCube 3U Temperature Sounding Radiometer (URSI GASS 2017)",
           "University of Colorado Boulder", "2017", "https://www.ursi.org/proceedings/procGA17/papers/Paper_F26-3(2512).pdf",
           "copyrighted, cited only (no images used)",
           "horn length about 32 mm, aperture 5.5 wavelengths, 17.3 deg bent transition, 110-127 GHz, 3D printed aluminum"),
    Source("S2", "An All-Metal, 3-D-Printed CubeSat Feed Horn: assessment at 118.7503 GHz on a robotic antenna range",
           "NIST (IEEE Antennas & Propagation Magazine)", "2017-04", "https://www.nist.gov/publications/assessment-3d-printed-aluminum-corrugated-feed-horn-1187503-ghz",
           "NIST page; full text not retrievable here (cited only)",
           "AlSi10Mg powder-bed fusion; measured aperture diameter 13.98 mm and gain 20.32 dB (via search summary of the paper)"),
]
d = {
    "wavelength": Dim(lam, "derived: c / 118.7503 GHz", "exact", note="free-space"),
    "horn_length_total": Dim(32.0, "S1 (stated, 'about 32 mm')", "+-1"),
    "aperture_dia": Dim(13.98, "S2 (measured 13.98 mm; S1 gives 5.5 lambda = 13.9 mm)", "+-0.1"),
    "throat_dia": Dim(3.0, "est.: circular guide above TE11 cutoff (about 59 GHz-mm / r) with margin", "+-0.5"),
    "wr8_a": Dim(2.032, "WR-8 inner width (standard, 0.080 in)", "+-0.01"),
    "wr8_b": Dim(1.016, "WR-8 inner height (standard, 0.040 in)", "+-0.01"),
    "bend_angle": Dim(17.3, "S1 (stated, bent rectangular-to-circular transition)", "+-0.5", unit="deg"),
    "slot_depth_aperture": Dim(lam / 4, "quarter-wave design rule at the aperture end", "+-0.1",
                               note="plausible: the paper's HFSS-optimized depths are not retrievable"),
    "slot_depth_throat": Dim(lam / 2, "half-wave rule at the throat end (mode converter), plausible", "+-0.2"),
    "pitch": Dim(0.80, "plausible, about lambda/3", "+-0.15"),
    "slot_width": Dim(0.50, "plausible, tooth 0.30 mm", "+-0.1"),
    "outer_skin": Dim(0.9, "est.: wall behind the slot bottoms", "+-0.3"),
    "body_len": Dim(6.0, "est.: block carrying the transition", "+-3"),
    "flange_dia": Dim(19.05, "assumed UG-387/U-style round flange (0.75 in), 4 holes", "assumed"),
    "flange_thk": Dim(2.5, "assumed", "+-0.5"),
}
Lh = d["horn_length_total"].value - d["body_len"].value  # cone length; body + cone = stated 32 mm
r0 = d["throat_dia"].value / 2
ra = d["aperture_dia"].value / 2
pitch, sw = d["pitch"].value, d["slot_width"].value
n = int((Lh - 2.0) // pitch)
dep0, dep1 = d["slot_depth_throat"].value, d["slot_depth_aperture"].value
skin = d["outer_skin"].value
Rb = 6.0  # block radius


def rin(z):
    return r0 + (ra - r0) * z / Lh


# inner void profile (r, z), z=0 at the throat plane, +z toward the aperture
pts = [(0, -d["body_len"].value - 1)]
pts += [(r0, -d["body_len"].value - 1), (r0, 0)]
for i in range(n):
    z0 = 1.0 + i * pitch
    z1 = z0 + sw
    f = i / max(n - 1, 1)
    dep = dep0 + (dep1 - dep0) * f
    pts += [(rin(z0), z0), (rin(z0) + dep, z0), (rin(z1) + dep, z1), (rin(z1), z1)]
pts += [(rin(Lh), Lh), (0, Lh)]
void = cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))
outer_pts = [(0, -d["body_len"].value), (Rb, -d["body_len"].value), (Rb, 0), (dep0 + r0 + skin, 0),
             (rin(Lh) + dep1 + skin, Lh), (0, Lh)]
outer = cq.Workplane("XZ").polyline(outer_pts).close().revolve(360, (0, 0, 0), (0, 1, 0))
body = outer.cut(void)

# bent WR-8 stub: axis tilted 17.3 deg about X, through the throat plane, entering from -z
th = math.radians(d["bend_angle"].value)
stub_len = 8.0
guide_dir = cq.Vector(0, math.sin(th), -math.cos(th))
pl = cq.Plane(origin=(0, 0, -d["body_len"].value + 2), xDir=(1, 0, 0), normal=(0, math.sin(th) * -1, -math.cos(th)))
# flange and stub built along local z, then positioned
fl = cq.Workplane(pl).circle(d["flange_dia"].value / 2).extrude(d["flange_thk"].value)
stub = cq.Workplane(pl).rect(6.0, 4.0).extrude(stub_len - 4)
guide = cq.Workplane(pl).workplane(offset=-3).rect(d["wr8_a"].value, d["wr8_b"].value).extrude(stub_len + 6)
hole = cq.Workplane(pl).polarArray(7.0, 45, 360, 4).circle(0.55).extrude(d["flange_thk"].value + 1)
solid = body.union(fl).union(stub)
# keep the circular throat open: cut the rect guide, and a short circular bore from guide to the throat
solid = solid.cut(guide).cut(hole)
solid = solid.cut(cq.Workplane("XY").workplane(offset=-d["body_len"].value + 1.5).circle(r0).extrude(d["body_len"].value - 1.5 + 0.5))

part = Part(
    slug="polarcube-corrugated-feed-horn-118ghz",
    name="PolarCube 118.75 GHz corrugated feed horn with bent WR-8 transition",
    catalog_id="polarcube-corrugated-feed-horn-118ghz",
    material="AlSi10Mg", process="LPBF",
    grade="C",
    grade_reason="overall length, aperture and the 17.3 deg bend are stated (S1, S2); WR-8 section and flange are "
                 "standards (assumed); corrugation depth, pitch and count are quarter-wave design rules, not the "
                 "paper's optimized values (D).",
    sources=S, dims=d,
    plausible=[f"{n} corrugation slots, depth tapering from lambda/2 (throat) to lambda/4 (aperture), 0.5 mm wide on a 0.8 mm pitch",
               "the transition from WR-8 to the circular throat (a straight tilted stub and a circular bore, not a smooth taper)",
               "the outer body shape and the UG-387-style flange (the real horn's mounting is not shown in what was retrieved)"],
    pins_down=[f"wavelength {lam:.3f} mm at 118.7503 GHz; aperture 13.98 mm = {13.98 / lam:.2f} lambda (stated 5.5)",
               "overall length about 32 mm; 17.3 deg bend; WR-8 input is 2.032 x 1.016 mm"],
    still_guessed=["actual slot depths and pitch (HFSS-optimized in the paper), throat diameter, outer envelope",
                   "which WR-8 flange the real part has"],
    min_wall=sw * 0.6, min_hole=d["wr8_b"].value,
    section_axis="x", view=(1.2, -1.2, 0.8),
    role="Feed of the 118.75 GHz oxygen-line temperature-sounding radiometer on a 3U CubeSat (PolarCube); illuminates "
         "an 8 cm offset scanning reflector. Printed in AlSi10Mg, then measured at NIST's robotic antenna range.",
    method=f"""
1. Stated: length about 32 mm, aperture 5.5 lambda (13.9 mm; measured 13.98 mm), 17.3 deg bent rectangular-to-circular
   transition, 110-127 GHz, AlSi10Mg by powder-bed fusion (S1, S2).
2. Waveguide: WR-8 inner size 2.032 x 1.016 mm (standard); flange assumed UG-387/U-style, 19.05 mm round.
3. Corrugations: quarter-wave slots. Depth tapers from lambda/2 = {lam / 2:.2f} mm at the throat to lambda/4 = {lam / 4:.2f} mm
   at the aperture; slot 0.5 mm wide, tooth 0.3 mm, pitch 0.8 mm; {n} slots on a straight cone from a 3.0 mm throat
   to the 13.98 mm aperture. None of this is the paper's optimized geometry.
""",
    section_suggestion="the aperture-end 14 mm of the cone (the finest, quarter-wave corrugations) at full size standing on the Ø25 sleeve",
    print_note=f"""
The horn is about 19 mm across the flange and 35 mm long including the flange stub (32 mm horn and body), longer than the 15 mm builds of the D40 and D25 beds, so
FT-1 can print it only lying down on the T3 plate (11 mm builds: it fits flat at full size) or at a smaller scale.
At 118.75 GHz the corrugations sit right at FT-1's resolution: 0.3 mm teeth and 0.5 mm slots against a 76 um spot
and 30 um layers, and the WR-8 guide (2.03 x 1.02 mm) is a channel FT-1 can only just clear of powder. Lying down,
the slots face sideways and the cone's inner surface is built on overhangs, which will roughen it far beyond the
~1-2 um the RF design wants. Use as a test for corrugation resolution and surface finish, not as RF hardware; a
scaled-up copy (design frequency divided by the scale) would be an RF-testable stand-in, e.g. a horn for 24 GHz at
5x.""",
    notes="Images from the papers are copyrighted and are not included.",
)
if __name__ == "__main__":
    finish(part, solid, HERE, tol=0.05, angtol=0.2)
