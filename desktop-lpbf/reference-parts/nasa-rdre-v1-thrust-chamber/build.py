"""NASA MSFC 7K lbf-class rotating detonation rocket engine (RDRE), variant 1 thrust chamber (MER05415-001):
outer body chamber, inner body chamber and 30 deg plug nozzle, LPBF GRCop-84 / GRCop-42. Reconstruction for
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
S = [
    Source("S1", "Current State of NASA Continuously Rotating Detonation Cycle Engine Development (AIAA paper)",
           "NASA Marshall Space Flight Center, IN Space LLC, Purdue University", "2022",
           "https://ntrs.nasa.gov/citations/20220018157",
           "US government work, NTRS determination GOV_PERMITTED (public use permitted)",
           "Table 1 chamber geometry; Fig. 4 exploded CAD of V1 (MER05415-001); Tables 3-4 hot-fire record"),
    Source("S2", "NASA's Rotating Detonation Rocket Engine Development", "NASA Marshall Space Flight Center", "2025",
           "https://ntrs.nasa.gov/citations/20250000643", "NASA technical report (cited only)",
           "later 10K lbf hardware and 1250 psia subscale test, for context"),
]
d = {
    # Table 1 of S1 (stated)
    "inner_body_dia": Dim(5.59 * IN, "S1 Table 1 (stated 5.59 in)", "+-0.005 in (3 decimals printed)"),
    "annulus_gap": Dim(0.33 * IN, "S1 Table 1 (stated 0.33 in)", "+-0.005 in"),
    "face_to_throat": Dim(2.736 * IN, "S1 Table 1, L' (stated 2.736 in)", "+-0.0005 in"),
    "overall_length": Dim(8.218 * IN, "S1 Table 1 (stated 8.218 in)", "+-0.0005 in",
                          note="taken as injector face to plug tip"),
    "expansion_ratio": Dim(5.0, "S1 Table 1", "+-0.05", unit="-",
                           note="check: pi/4*Do^2 / annulus area = 5.00 with Do = Di + 2 gap"),
    "plug_half_angle": Dim(30.0, "S1 Table 3 part name 'Aerospike 30 Cone' (MER05419), read as a 30 deg half angle; "
                                 "Fig. 4 cone length about 0.9 x its base diameter agrees", "+-3 deg", unit="deg"),
    # read off Fig. 4 (rendered CAD, perspective; scaled from the stated bore) -- grade C
    "outer_wall": Dim(0.55 * IN, "Fig. 4 of S1, scaled from the 6.25 in bore", "+-0.15 in"),
    "flange_od": Dim(9.25 * IN, "Fig. 4 of S1, flange OD about 1.5 x the bore", "+-0.5 in"),
    "flange_thk": Dim(0.40 * IN, "Fig. 4 of S1", "+-0.1 in"),
    "flange_bolts": Dim(16, "Fig. 4 of S1, 8-9 holes visible on the near half", "+-2", unit="count"),
    "bolt_hole": Dim(0.39 * IN, "est.: clearance for 3/8 in bolts", "+-0.05 in"),
    "boss_count": Dim(16, "Fig. 4 of S1, calorimeter manifold blocks round the outer body", "+-2", unit="count"),
    "boss_w": Dim(0.55 * IN, "Fig. 4 of S1", "+-0.15 in"),
    "boss_h": Dim(0.45 * IN, "Fig. 4 of S1", "+-0.15 in"),
    "inner_bore": Dim(3.1 * IN, "Fig. 4 of S1, bore about 0.55 x the inner body OD", "+-0.3 in"),
    # plausible internal channels (S1 shows none in section)
    "chan_count_outer": Dim(96, "plausible, not published", "unknown", unit="count"),
    "chan_count_inner": Dim(80, "plausible, not published", "unknown", unit="count"),
    "chan_w": Dim(1.0, "plausible (typical of LPBF GRCop chambers), not published", "unknown"),
    "chan_h": Dim(2.0, "plausible, not published", "unknown"),
    "hot_wall": Dim(1.0, "plausible, not published", "unknown"),
}
Di = d["inner_body_dia"].value
G = d["annulus_gap"].value
Do = Di + 2 * G
Lt = d["face_to_throat"].value
Ltot = d["overall_length"].value
ha = math.radians(d["plug_half_angle"].value)
cone_len = (Di / 2) / math.tan(ha)
cone_start = Ltot - cone_len  # the inner body runs past the throat plane up to here (derived)
At = math.pi / 4 * (Do**2 - Di**2)
eps_check = (math.pi / 4 * Do**2) / At

# ---- outer body: annular ring, bore Do, flange at the throat end, manifold bosses, plausible channels
t = d["outer_wall"].value
ob = cq.Workplane("XY").circle(Do / 2 + t).circle(Do / 2).extrude(Lt)
fl = (cq.Workplane("XY").workplane(offset=Lt - d["flange_thk"].value)
      .circle(d["flange_od"].value / 2).circle(Do / 2).extrude(d["flange_thk"].value))
ob = ob.union(fl)
bc = (d["flange_od"].value + Do + 2 * t) / 4  # bolt circle between the wall and the rim (est.)
ob = ob.cut(cq.Workplane("XY").polarArray(bc, 0, 360, int(d["flange_bolts"].value))
            .circle(d["bolt_hole"].value / 2).extrude(Lt + 1))
boss = (cq.Workplane("XY").workplane(offset=0.15 * Lt)
        .polarArray(Do / 2 + t + d["boss_h"].value / 2 - 0.5, 11.25, 360, int(d["boss_count"].value))
        .rect(d["boss_h"].value, d["boss_w"].value).extrude(0.6 * Lt))
ob = ob.union(boss)
r_ch = Do / 2 + d["hot_wall"].value + d["chan_h"].value / 2
ch = (cq.Workplane("XY").workplane(offset=3.0)
      .polarArray(r_ch, 0, 360, int(d["chan_count_outer"].value))
      .rect(d["chan_h"].value, d["chan_w"].value).extrude(Lt - 6.0))
ob = ob.cut(ch)

# ---- inner body: cylinder Di from the face to the cone start, central bore, plausible channels under the hot wall
ib = cq.Workplane("XY").circle(Di / 2).circle(d["inner_bore"].value / 2).extrude(cone_start)
r_ci = Di / 2 - d["hot_wall"].value - d["chan_h"].value / 2
chi = (cq.Workplane("XY").workplane(offset=3.0)
       .polarArray(r_ci, 0, 360, int(d["chan_count_inner"].value))
       .rect(d["chan_h"].value, d["chan_w"].value).extrude(cone_start - 6.0))
ib = ib.cut(chi)

# ---- plug nozzle: 30 deg half-angle cone on the inner body
plug = cq.Workplane("XZ").polyline([(0, cone_start), (Di / 2, cone_start), (0, Ltot)]).close().revolve(360, (0, 0, 0), (0, 1, 0))

assy = cq.Workplane("XY").add(cq.Compound.makeCompound([ob.val(), ib.val(), plug.val()]))

part = Part(
    slug="nasa-rdre-v1-thrust-chamber",
    name="NASA 7K lbf RDRE, variant 1 thrust chamber (outer body, inner body, 30 deg plug)",
    catalog_id="nasa-rdre-v1-v2-thrust-chamber-grcop",
    material="GRCop-84",
    process="LPBF",
    grade="B",
    grade_reason="the gas-side geometry (bore, gap, face-to-throat, length, expansion ratio) is stated in S1 Table 1; "
                 "the outside (wall, flange, bosses) is scaled from S1 Fig. 4 (C); internal channels are plausible (D).",
    sources=S,
    dims=d,
    plausible=["coolant channels in the outer and inner bodies (count, 1 x 2 mm section, 1 mm hot wall): S1 says "
               "the bodies are channel-cooled (calorimeter outer body; inner body water-cooled) but shows no section",
               "the inner body running 0.64 in past the throat plane before the cone starts, so that the plug tip "
               "falls at the stated overall length"],
    pins_down=[f"annulus: inner body {Di / IN:.2f} in, outer bore {Do / IN:.2f} in (derived), gap {G / IN:.2f} in",
               f"throat at the annulus exit: area {At / IN**2:.2f} in^2; with L* = 2.9 in this gives a chamber "
               f"volume of {2.9 * At / IN**2:.1f} in^3 against the 17.8 in^3 stated (S1)",
               f"expansion ratio of the plug: pi/4 Do^2 / At = {eps_check:.2f}, matching the stated 5.0, so the "
               "external expansion ends at the outer body's bore",
               "face to throat 2.736 in and overall length 8.218 in"],
    still_guessed=["outer wall thickness, flange OD and thickness, bolt count, manifold boss count and size (Fig. 4 is "
                   "a perspective render with no scale)", "the inner body's bore",
                   "the injector (MER05650, Alloy 718 or GRCop-42) is not drawn"],
    min_wall=d["hot_wall"].value,
    min_hole=d["chan_w"].value,
    section_axis="y",
    view=(1.0, -1.2, 0.7),
    role="Ground-test thrust chamber of NASA MSFC's rotating detonation rocket engine (RDRE): LOX with hydrogen or "
         "methane detonates in the 0.33 in annulus between the outer and inner bodies, and the 30 deg plug nozzle "
         "expands the flow. 18 starts and 802 s of hot fire in 2022 (S1).",
    method="""
1. Gas-side geometry from S1 Table 1 (stated): inner body diameter, annulus gap, face-to-throat length L', overall
   length and expansion ratio. The outer bore is derived (Di + 2 gap = 6.25 in). Two checks hold: the annulus
   area times L* (2.9 in) gives 17.8 in^3, the stated chamber volume, and the full circle at the outer bore over
   the annulus area gives the stated expansion ratio of 5.0. So the throat is the annulus itself (contraction
   ratio 1) and the plug expands to the outer body's lip.
2. The outside of the outer body and the inner body's bore are read off S1 Fig. 4 (an exploded render, no scale),
   scaled from the 6.25 in bore: grade C, about +-10 %.
3. The plug is a 30 deg half-angle cone (S1's part name "Aerospike 30 Cone"); its tip is put at the stated overall
   length, which leaves 0.64 in of inner body past the throat plane.
4. Coolant channels are drawn as a plausible pattern only (S1 has no channel section): 96 and 80 channels of
   1 x 2 mm under a 1 mm hot wall.
""",
    section_suggestion="a 10 mm-tall, 100 mm-long arc of the outer body's channel wall (bore radius 79.4 mm) on the T3 plate",
    print_note="""
At 211 mm across and 209 mm long the assembly is far beyond FT-1 (best whole-part scale about 0.05). Two
useful prints:
- **Channel-wall coupon, full size:** a 100 mm arc of the outer body, 10 mm tall, with the 1 x 2 mm channels and
  1 mm hot wall, on the T3 plate. Flow-test it for powder clearance (S1's V2 inner body burned through where
  powder clogged a channel: test 013).
- **The plug nozzle at 0.15 scale** (21 mm base, 18 mm tall) on the Ø25 sleeve, as a geometry check of a steep
  cone with no supports.
GRCop-84 is not an FT-1 alloy yet; AlSi10Mg or 316L stand in for geometry checks.
""",
    images=[("ref-ntrs-20220018157-fig4.png", "S1", "US government work, public use permitted (NTRS GOV_PERMITTED)",
             "S1 Fig. 4, the V1 chamber assembly per MER05415-001, exploded")],
)

if __name__ == "__main__":
    finish(part, assy, HERE, tol=0.1, angtol=0.3)
