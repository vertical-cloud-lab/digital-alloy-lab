"""Obsolete cast spare part of a BAE Systems Hägglunds tracked vehicle, redesigned and built in one piece by wire-arc
DED (WAAM, cold metal transfer) in a 2026 master's thesis. Reconstruction for digital-alloy-lab issue 575.

The thesis describes the part in words only (its figures were not readable here): a foundation plate shaped to the
outline of the seal it sits on, a curved pipe that rises from the plate, bends and ends in a circular section, a
supporting beam, and a wall carrying the mounting bosses, square in the WAAM version, with through-holes. It weighs
about 4 kg. No dimension is published, so the arrangement is a plausible one and the sizes are set so that the steel
part weighs the stated 4 kg: grade D.
Run with the CadQuery env: python build.py   (python build.py --vol prints the volume and mass only)
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import DENSITY, Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Evaluation of Additive Manufacturing Methods for Obsolete Components: A Comparison of WAAM, LPBF "
                 "and Casting (master's thesis)",
           "Luleå University of Technology, with BAE Systems Hägglunds AB", "2026",
           "https://www.diva-portal.org/smash/get/diva2:2074484/FULLTEXT01.pdf",
           "cited only (the repository copy sits behind a bot check; read through S3)",
           "the part's features and redesign (section 4.2.1: foundation plate trimmed to the seal outline, supporting "
           "beam, wall section with the mounting bosses, bosses and plate corners changed from cylindrical to square, "
           "holes machined later, 5 mm machining stock); the pipe's build (experiments 4-7: lower part with inward and "
           "outward overhangs, a bend built on stepped planes until an approximately perpendicular surface, a final "
           "circular section); the build (one continuous part, about 5 h of deposition, 4 kg of Elgamatic 135 wire); "
           "Table 2 (4 kg cast, 4 kg WAAM, 3.3 kg LPBF); section 4.3.4 (three parts in a 280 x 280 x 350 mm LPBF "
           "chamber)"),
    Source("S2", "Edison Scientific literature search: metal AM parts for non-US land forces "
                 "(edison/allied-land-forces/, run 2026-12-18)",
           "Edison Scientific (search output; e-mail addresses redacted)", "2026-12-18",
           "../edison/allied-land-forces/answer.md", "search output", "summary of the thesis (section 3)"),
    Source("S3", "Edison Scientific literature search: vehicle programs and depots not yet covered "
                 "(edison/vehicle-programs-gap/, run 2026-12-18)",
           "Edison Scientific (search output; e-mail addresses redacted)", "2026-12-18",
           "../edison/vehicle-programs-gap/task_verbose.json", "search output",
           "the thesis text the search retrieved (pages 1-46), from which S1 was read"),
]
d = {
    "mass": Dim(4.0, "S1 Table 2 (WAAM: 4 kg; the cast original also 4 kg) and section 4.2.4 (4 kg of wire used)",
                "+-10 %", unit="kg", note="sets the overall size: all lengths below are chosen together so the "
                                          "steel model weighs about 4 kg"),
    "plate_l": Dim(150.0, "est.: foundation plate length; S1 names the plate but gives no size", "+-30 %"),
    "plate_w": Dim(116.0, "est.: foundation plate width", "+-30 %"),
    "plate_t": Dim(10.0, "est.: plate thickness, about two WAAM layers of 5-8 mm beads (S1 Table 1)", "+-40 %"),
    "pipe_od": Dim(74.0, "est.: pipe outside diameter", "+-30 %"),
    "pipe_wall": Dim(7.5, "est.: between S1's single-bead walls (4-7 mm wide, Table 1) and its two-bead walls",
                     "+-40 %"),
    "rise": Dim(34.0, "est.: straight rise of the pipe from the plate's underside before the bend", "+-50 %"),
    "bend_r": Dim(64.0, "est.: centerline radius of the bend", "+-40 %"),
    "bend_angle": Dim(90.0, "S1 experiment 6: the bend was built 'forming an approximately perpendicular surface in a "
                            "different direction than the substrate', so the pipe turns about 90 degrees",
                      "+-20 deg", unit="deg"),
    "outlet_len": Dim(40.0, "est.: straight circular outlet after the bend (S1: 'the final circular section of the "
                            "pipe')", "+-50 %"),
    "beam_t": Dim(10.0, "est.: supporting beam thickness (S1 names the beam; WAAM removed some of its material)",
                  "+-40 %"),
    "wall_t": Dim(10.0, "est.: thickness of the wall section that carries the bosses (S1: material added there for "
                        "WAAM)", "+-40 %"),
    "wall_h": Dim(54.0, "est.: height of the boss wall", "+-40 %"),
    "boss_s": Dim(27.0, "est.: square boss side (S1: bosses changed from cylindrical to square for WAAM)", "+-30 %"),
    "boss_hole": Dim(13.0, "est.: through-hole drilled after the build (S1); clearance for an M12 bolt", "+-3 mm"),
}
v = lambda k: float(d[k].value)
L, W, T = v("plate_l"), v("plate_w"), v("plate_t")
OD, WALL = v("pipe_od"), v("pipe_wall")
ID = OD - 2 * WALL
RISE, RB, LOUT = v("rise"), v("bend_r"), v("outlet_len")
ANG = math.radians(v("bend_angle"))

# frame: plate underside at z = 0 (the sealing face), plate centered on y = 0; the pipe rises along +z from a port in
# the plate at x = XP and bends toward +x; the boss wall stands at the plate's -x end
XA, XB = -0.5 * L - 0.12 * L, 0.5 * L - 0.12 * L  # plate x range (the pipe port sits a little toward +x)
XP = XA + 0.42 * L  # pipe axis


def centerline(z0, extra_end):
    """Line (rise), arc (bend) and line (outlet), as one wire in world coordinates."""
    p0 = cq.Vector(XP, 0, z0)
    p1 = cq.Vector(XP, 0, RISE)
    c = cq.Vector(XP + RB, 0, RISE)  # bend center
    pm = c + cq.Vector(-RB * math.cos(ANG / 2), 0, RB * math.sin(ANG / 2))
    p2 = c + cq.Vector(-RB * math.cos(ANG), 0, RB * math.sin(ANG))
    tdir = cq.Vector(math.sin(ANG), 0, math.cos(ANG))
    p3 = p2 + tdir * (LOUT + extra_end)
    edges = [cq.Edge.makeLine(p0, p1), cq.Edge.makeThreePointArc(p1, pm, p2), cq.Edge.makeLine(p2, p3)]
    return cq.Wire.assembleEdges(edges), p2, p3


def tube(r, z0, extra_end):
    w, _, _ = centerline(z0, extra_end)
    return cq.Workplane("XY").workplane(offset=z0).center(XP, 0).circle(r).sweep(cq.Workplane("XY").add(w))


_, P2, P3 = centerline(0, 0)
ZC = P2.z  # outlet centerline height

plate = cq.Workplane("XY").box(XB - XA, W, T, centered=False).translate((XA, -W / 2, 0))
pipe = tube(OD / 2, 0.0, 0.0)
# supporting beam: a web on the plate's centerline under the outlet, from the inside of the bend to the plate's end
bx0, bx1 = XP + 0.45 * RB, XB
beam = cq.Workplane("XY").box(bx1 - bx0, v("beam_t"), ZC - T + 0.01, centered=False).translate(
    (bx0, -v("beam_t") / 2, T - 0.01))
# lightening window in the beam (S1: WAAM removed material from the beam); kept clear of the plate and the pipe
wz0, wz1 = T + 8, ZC - OD / 2 - 6
wx0, wx1 = bx0 + 14, bx1 - 10
if wz1 - wz0 > 8 and wx1 - wx0 > 8:
    beam = beam.cut(cq.Workplane("XY").box(wx1 - wx0, v("beam_t") + 2, wz1 - wz0, centered=False)
                    .translate((wx0, -v("beam_t") / 2 - 1, wz0)).edges("|Y").fillet(3.0))
# boss wall at the -x end, with two square bosses at its ends, each with a vertical through-hole
S_B, H_W, T_W = v("boss_s"), v("wall_h"), v("wall_t")
wall = cq.Workplane("XY").box(T_W, W, H_W, centered=False).translate((XA, -W / 2, 0))
bosses = None
for sy in (-1, 1):
    yc = sy * (W / 2 - S_B / 2)
    b = cq.Workplane("XY").box(S_B, S_B, H_W, centered=False).translate((XA - S_B + T_W, yc - S_B / 2, 0))
    bosses = b if bosses is None else bosses.union(b)
body = plate.union(pipe).union(beam).union(wall).union(bosses)
# web joining the wall to the pipe on the plate (a low rib), so the wall is not a free-standing fin
rib = cq.Workplane("XY").box(XP - XA, v("beam_t"), 0.55 * H_W, centered=False).translate(
    (XA + 0.5, -v("beam_t") / 2, T - 0.01))
body = body.union(rib)
# bore through the plate, rise, bend and outlet
body = body.cut(tube(ID / 2, -1.0, 1.0))
for sy in (-1, 1):
    yc = sy * (W / 2 - S_B / 2)
    hx = XA - S_B / 2 + T_W
    body = body.cut(cq.Workplane("XY").workplane(offset=-1).center(hx, yc).circle(v("boss_hole") / 2).extrude(H_W + 2))

if "--vol" in sys.argv:
    s = body.val()
    vol = s.Volume()
    bb = s.BoundingBox()
    print(f"volume {vol/1000:.1f} cm3, steel mass {vol/1000*DENSITY['Carbon steel']/1000:.2f} kg, valid {s.isValid()}, "
          f"bbox {bb.xlen:.0f} x {bb.ylen:.0f} x {bb.zlen:.0f} mm")
    sys.exit(0)

part = Part(
    slug="bae-hagglunds-waam-obsolete-cast-spare-pipe-bracket",
    name="Obsolete cast spare of a BAE Systems Hägglunds tracked vehicle (seal plate, curved pipe, beam and boss "
         "wall), rebuilt in one piece by WAAM",
    catalog_id="bae-hagglunds-waam-obsolete-cast-spare-pipe-bracket", material="Carbon steel",
    process="Wire-arc DED (WAAM, cold metal transfer), Elgamatic 135 steel wire; sandblasted",
    grade="D",
    grade_reason="the thesis (S1) describes the features in words and gives the mass (about 4 kg), but none of its "
                 "figures could be read here and it publishes no dimension; the layout is a plausible arrangement "
                 "of the described features, and every size is an estimate chosen so the steel model weighs 4 kg.",
    sources=S, dims=d,
    plausible=["the layout: where the pipe, the beam and the boss wall sit on the plate",
               "the pipe's diameter, wall, rise, bend radius and outlet length",
               "the plate's outline (a rectangle; S1 says it follows the seal's outline)",
               "the low rib joining the boss wall to the pipe, and the window in the beam",
               "two bosses (S1 does not give the number)"],
    pins_down=["a cast original no longer available, 3D-scanned and rebuilt in CAD (S1)",
               "features: foundation plate, curved pipe ending in a circular section, supporting beam, wall with "
               "mounting bosses and through-holes (S1)",
               "WAAM changes: bosses and plate corners square, 5 mm stock on contact faces and holes, holes machined "
               "later (S1)",
               "a bend of about 90 degrees (S1 experiment 6)",
               "mass about 4 kg (S1 Table 2)"],
    still_guessed=["every dimension", "which vehicle (CV90 or BvS10) and where on it", "what flows in the pipe"],
    min_wall=v("pipe_wall"), min_hole=v("boss_hole"), section_axis="y", view=(1.0, -1.25, 0.85),
    role="A cast spare of a BAE Systems Hägglunds tracked vehicle that its supplier no longer makes. In a 2026 "
         "master's thesis, the company's WAAM cell rebuilt it in one continuous piece: a plate that seats on a seal, "
         "a pipe that rises and bends through about 90 degrees, a supporting beam and a wall with square mounting "
         "bosses. It weighs about 4 kg; the thesis does not say which vehicle uses it (S1).",
    method="""
1. S1's section 4.2.1 lists the features of the redesigned part: a foundation (bottom) plate trimmed to the outline
   of the seal it sits on, a supporting beam, a wall section where the mounting bosses are, bosses and plate corners
   changed from cylindrical to square for WAAM, and through-holes left to be machined. Experiments 4-7 show the
   pipe: a lower part with inward and outward overhangs, a bend built on stepped planes until its end face is about
   perpendicular to the plate, and a final circular section.
2. No figure or size could be read, so the model is one plausible arrangement: the pipe rises from a port in the
   plate, bends 90 degrees toward the plate's far end and ends in a short circular outlet; the beam supports the
   outlet; the boss wall stands at the plate's other end with a square boss at each corner.
3. The sizes are set together so that the steel model weighs about 4 kg (S1 Table 2), with walls in the range of
   S1's one- and two-bead WAAM walls. The model is the finished part: holes drilled, machining stock removed.
4. Check against S1's LPBF estimate: with the outlet stood upright (S1's LPBF orientation keeps the pipe
   perpendicular to the build plate), the model takes about 116 x 135 mm of floor and 184 mm of height, so three
   fit a 280 x 280 x 350 mm chamber, as S1 says.
""",
    section_suggestion="a full-size corner of the plate with one square boss, its hole and the foot of the wall: "
                       "an 11 mm slice about 47 x 47 mm, on T3",
    print_note="""
The part (about 184 x 116 x 135 mm) is far larger than FT-1's beds and FT-1 does not print plain carbon steel. A
full-size 11 mm slice of one plate corner with its square boss, hole and wall foot (`print/`) fits the T3 plate; it
tests the square boss and the thick-to-thin junctions that S1 changed for WAAM. In 316L or 17-4PH it is a geometry
and process proxy, not the part's alloy.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.2)
