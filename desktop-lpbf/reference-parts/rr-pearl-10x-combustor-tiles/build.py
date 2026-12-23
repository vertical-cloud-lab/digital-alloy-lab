"""Rolls-Royce Pearl 10X combustor tile, laser powder bed fusion at Rotherham, with cooling passages that turn the air
through 180 degrees. Reconstruction for issue 430 (grade D): topology from Rolls-Royce's tile patents (US patent
drawings, public domain) and trade press; every size is an estimate. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Rolls, Pratt Pushing Hard On Additive Manufacturing For Future", "Aviation Week", "2021",
           "https://aviationweek.com/mro/rolls-pratt-pushing-hard-additive-manufacturing-future",
           "copyrighted, cited only",
           "Rotherham facility prints Pearl 10X combustor tiles; complex perforated shapes; four lasers per machine, "
           "four sets of tiles at once; about 20 % better cooling than cast and laser-drilled tiles (RR estimate; via "
           "search summary)"),
    Source("S2", "Rolls-Royce acquires two further multi-laser SLM Solutions machines", "Metal AM", "2021",
           "https://www.metal-am.com/rolls-royce-acquires-two-further-multi-laser-slm-solutions-machines/",
           "copyrighted, cited only", "SLM 500 machines for 'complex combustor tiles, with cooling holes that turn "
           "air through 180 degrees' (via search summary)"),
    Source("S3", "US 12,359,811 B2, Tile for a gas turbine engine combustor", "Rolls-Royce plc (USPTO)", "2025-07-15",
           "https://patents.google.com/patent/US12359811B2/en", "US patent (public domain drawings)",
           "tile layout: base with hot- and cold-side surfaces, cooling channels from cold to hot side, rail "
           "structures on the cold side sealing the cavity to the liner (cambered edge sections at up to +-80 deg), "
           "attachment studs; FIG. 3-8 (schematic, not to scale)"),
    Source("S4", "US 8,661,826 B2, Combustion apparatus", "Rolls-Royce plc (USPTO)", "2014-03-04",
           "https://patents.google.com/patent/US8661826B2/en", "US patent (public domain drawings)",
           "double-wall tiled combustor; tiles 'preferably formed by an additive manufacturing technique such as ... "
           "powder bed processing', with pedestals and effusion holes; TBC over 0.3 mm"),
    Source("S5", "Pearl 10X", "Rolls-Royce", "2026", "https://www.rolls-royce.com/products-and-services/civil-aerospace/business-aviation/pearl-10x.aspx",
           "copyrighted, cited only", "3D-printed combustor tiles by additive layer manufacturing, a first for a "
           "Rolls-Royce production engine (Advance2 programme)"),
]
d = {
    "hot_radius": Dim(280.0, "est.: outer-liner hot-side radius for a Pearl-class (BR700-family) core combustor",
                      "+-60"),
    "arc_deg": Dim(18.0, "est.: 20 tiles per ring", "+-6 deg", unit="deg"),
    "axial_len": Dim(75.0, "est.", "+-25"),
    "base_t": Dim(3.0, "est.: thick enough for a U-turn passage inside the base", "+-1"),
    "rail_h": Dim(5.0, "est.: cavity height to the liner (S3: rails seal the cavity)", "+-2"),
    "rail_w": Dim(2.0, "est.", "+-0.5"),
    "stud_dia": Dim(6.0, "est.: M6 studs (S3: studs attach the tile to the liner)", "+-1"),
    "stud_len": Dim(14.0, "est.", "+-4"),
    "chan_dia": Dim(0.8, "est.: typical effusion passage", "+-0.3"),
    "chan_leg": Dim(3.0, "est.: upstream leg inside the base before the 180 deg turn", "+-1.5"),
    "exit_angle": Dim(30.0, "est.: film exit angle to the hot surface", "+-10 deg", unit="deg"),
    "patch_rows": Dim(8, "representative patch; the real tile has many more passages", "", unit="count"),
    "patch_cols": Dim(6, "representative patch", "", unit="count"),
    "pitch": Dim(5.0, "est.", "+-2"),
}
R0 = d["hot_radius"].value
t = d["base_t"].value
a = d["arc_deg"].value
L = d["axial_len"].value
V = cq.Vector


def shell(r0, r1, a0, a1, z0, z1):
    """Sector of a cylindrical shell about Z (angles in degrees, centered on +X)."""
    prof = cq.Workplane("XY").workplane(offset=z0)
    pts0 = [(r0 * math.cos(math.radians(x)), r0 * math.sin(math.radians(x))) for x in (a0, (a0 + a1) / 2, a1)]
    pts1 = [(r1 * math.cos(math.radians(x)), r1 * math.sin(math.radians(x))) for x in (a1, (a0 + a1) / 2, a0)]
    return (prof.moveTo(*pts0[0]).threePointArc(pts0[1], pts0[2]).lineTo(*pts1[0])
            .threePointArc(pts1[1], pts1[2]).close().extrude(z1 - z0))


body = shell(R0, R0 + t, -a / 2, a / 2, 0, L)
rh, rw = d["rail_h"].value, d["rail_w"].value
dw = math.degrees(rw / R0)
for z0 in (0.0, L - rw):  # axial-end rails
    body = body.union(shell(R0 + t - 0.2, R0 + t + rh, -a / 2, a / 2, z0, z0 + rw))
for a0 in (-a / 2, a / 2 - dw):  # circumferential-edge rails
    body = body.union(shell(R0 + t - 0.2, R0 + t + rh, a0, a0 + dw, 0, L))
# studs on the cold side
for ang, z in ((-a / 4, L * 0.3), (a / 4, L * 0.3), (-a / 4, L * 0.7), (a / 4, L * 0.7)):
    c = math.radians(ang)
    p = V((R0 + t - 0.2) * math.cos(c), (R0 + t - 0.2) * math.sin(c), z)
    body = body.union(cq.Workplane().add(cq.Solid.makeCylinder(d["stud_dia"].value / 2, d["stud_len"].value, p,
                                                               V(math.cos(c), math.sin(c), 0))))
# representative patch of U-turn cooling passages: inlet normal to the cold side, a leg upstream inside the base,
# then an outlet running downstream at the exit angle to the hot side (the axial flow direction reverses: 180 deg)
rc = d["chan_dia"].value / 2
r_mid = R0 + t / 2 + 0.2
ea = math.radians(d["exit_angle"].value)
tools = []
nr, nc, pt = int(d["patch_rows"].value), int(d["patch_cols"].value), d["pitch"].value
for i in range(nr):
    for j in range(nc):
        z0 = L / 2 - (nr - 1) * pt / 2 + i * pt + 2.0
        ang = math.radians((j - (nc - 1) / 2 + 0.5 * (i % 2)) * pt / R0 * 180 / math.pi)
        er, et = V(math.cos(ang), math.sin(ang), 0), V(-math.sin(ang), math.cos(ang), 0)
        ez = V(0, 0, 1)
        p_in = er * (R0 + t + 0.3) + ez * z0
        p_a = er * r_mid + ez * z0
        p_b = p_a - ez * d["chan_leg"].value
        dr = r_mid - (R0 - 0.3)
        out_dir = (ez * math.cos(ea) - er * math.sin(ea))
        out_len = dr / math.sin(ea)
        ov = 0.35  # each leg runs past the joint so no two surfaces meet tangentially
        tools += [cq.Solid.makeCylinder(rc, (p_in - p_a).Length + ov, p_in, er * -1),
                  cq.Solid.makeCylinder(rc, d["chan_leg"].value + 2 * ov, p_a + ez * ov, ez * -1),
                  cq.Solid.makeCylinder(rc, out_len + ov, p_b - out_dir * ov, out_dir)]
body = body.cut(cq.Workplane().add(cq.Compound.makeCompound(tools)))

part = Part(
    slug="rr-pearl-10x-combustor-tiles",
    name="Rolls-Royce Pearl 10X combustor tile (LPBF, cooling passages turning the air through 180 deg)",
    catalog_id="rr-pearl-10x-combustor-tiles",
    material="Hastelloy X",
    process="LPBF (multi-laser SLM 500)",
    grade="D",
    grade_reason="no image or dimension of a Pearl 10X tile is public; the topology (curved tile, cold-side rails "
                 "and studs, cooling passages from the cold to the hot side that turn the air through 180 deg) comes "
                 "from S2-S4 and every size is an estimate.",
    sources=S,
    dims=d,
    plausible=["all sizes (radius, 18 deg arc, 75 mm length, 3 mm base, 5 mm rails, M6 studs)",
               "the passage shape: one reading of 'turn air through 180 degrees' (S2): in normal to the cold side, "
               "upstream inside the base, out downstream at 30 deg to the hot side",
               "a representative 8 x 6 patch of passages instead of the full field",
               "material Hastelloy X (not published)"],
    pins_down=["printed Pearl 10X combustor tiles, four tiles per build on four-laser machines at Rotherham (S1, S2)",
               "cooling passages that turn the air through 180 deg (S2), impossible by casting plus laser drilling (S1)",
               "tile layout per RR's patents: base with cold- and hot-side surfaces, passages through the base, "
               "rails on the cold side sealing a cavity to the liner, studs to the liner (S3, S4)"],
    still_guessed=["everything dimensional", "passage count, size and layout", "the coating (S4 mentions TBC over "
                   "0.3 mm)", "whether the edge rails are cambered (S3 allows +-80 deg)"],
    min_wall=0.6,
    min_hole=d["chan_dia"].value,
    section_axis="y",
    section_at=1.25,  # between passage columns (a plane along a passage axis breaks the boolean)
    view=(1.0, -0.6, 0.9),
    role="Hot-side wall tile of the Pearl 10X's annular combustor (Dassault Falcon 10X): the tiles line the "
         "combustor's cold outer skin, studs hold them to it, and their rails seal the cavity between; air fed "
         "through the skin passes through the tile's passages and leaves as a cooling film on the hot side.",
    method="""
1. The Pearl 10X tile has no published image or dimension. Rolls-Royce and trade press give only: printed tiles,
   four per build at Rotherham (S1), passages that turn the air through 180 deg (S2), about 20 % better cooling
   (S1, an estimate by RR).
2. Layout from RR's tile patents (S3, 2023 priority; S4): curved base, passages from cold to hot side, cold-side
   rails sealing the cavity to the liner, studs.
3. Sizes are estimates for a BR700-family-sized core: 280 mm hot radius, 18 deg arc (20 tiles a ring), 75 mm long,
   3 mm base, 5 mm rails, M6 studs.
4. A representative patch of 48 passages (0.8 mm): in normal to the cold side, a 3 mm upstream leg in the base,
   out downstream at 30 deg to the hot side.
""",
    section_suggestion="a 40 x 40 mm patch of the tile base with its passages and one rail, 11 mm tall, on the T3 plate",
    print_note="""
The tile (88 x 75 mm, 22 mm with studs) does not fit the T3 plate's 11 mm height whole, but its essence does: a
40 x 40 mm patch of the 3 mm base with the U-turn passages, plus a rail, prints full size on the T3 plate, cold
side up. The 0.8 mm passages are at FT-1's limit for powder removal and their 3 mm internal legs need checking by
CT or flow test.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.03, angtol=0.2)
