"""Marotta MV286A chilled-water solenoid valve body, IN625 LPBF, installed on USS Sampson (DDG 102) in 2025. Grade C:
the body's outline is scaled from Marotta's product photo (union nuts and cable gland as the scale); bores, seat
and wall thickness are those of a pilot-type inline solenoid valve. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Marotta Reduces Lead Time 70% with First Additive Manufactured Valve Aboard a U.S. Navy Destroyer",
           "Marotta Controls", "2025-07-29",
           "https://marotta.com/marotta-reduces-lead-time-70-with-first-additive-manufactured-valve-aboard-a-u-s-navy-destroyer/",
           "copyrighted, cited only",
           "model MV286A, IN625 LPBF, MIL-S-901E shock and MIL-STD-167-1 vibration; graphic AM-Valve.png (the valve side-on, "
           "1600 x 900 px) used to scale the body outline"),
    Source("S2", "Marotta installs PBF-LB AM water valve aboard US Navy ship", "Metal AM", "2025-08-06",
           "https://www.metal-am.com/marotta-installs-pbf-lb-am-water-valve-aboard-us-navy-ship/", "copyrighted, cited only",
           "the same valve photo (courtesy Marotta Controls); PBF-LB in IN625"),
    Source("S3", "Navy's MIB Program Celebrates Year of Focused Effort to Strengthen Maritime Industrial Capability and Capacity",
           "Maritime Industrial Base Program via DVIDS", "2025-10-02",
           "https://www.dvidshub.net/news/549872/navys-mib-program-celebrates-year-focused-effort-strengthen-maritime-industrial-capability-and-capacity",
           "US-gov public domain", "USS Sampson (DDG 102) operated with three AM chilled-water valves; first AM parts with NSNs"),
    Source("S4", "Navy Expands 3D Printing to Frontline Fleet Operations in 2025", "NSWC Carderock / NAVSEA via DVIDS",
           "2026-01-21", "https://www.dvidshub.net/news/556479/navy-expands-3d-printing-frontline-fleet-operations-2025",
           "US-gov public domain", "the valve as a lead-time win for destroyers (no geometry)"),
]
# Scale (S1 graphic, valve crop at original resolution): the cable gland's nut is about 40 px across, taken as an
# M20 gland (24 mm across flats), so about 0.6 mm/px; the union nuts (about 88 px tall, across corners) then come out
# about 52 mm, the size of a 3/4 in bronze union nut (44 mm across flats), which agrees. +-20 % on every scaled length.
MMPX = 0.6
d = {
    "body_len": Dim(125.0, "S1 photo: about 167 px between the union nut faces plus the two threaded ends hidden in the nuts (est. 21 mm each) at 0.6 mm/px", "+-25 mm"),
    "end_od": Dim(44.0, "S1 photo: neck where the body enters the union nut, about 73 px", "+-9 mm"),
    "end_len": Dim(21.0, "est.: union thread engagement hidden in the nut", "+-6 mm"),
    "pipe_nps": Dim(0.75, "est.: union ends of a 3/4 in chilled-water branch (row: 1/2-1 in)", "1/2-1", unit="in"),
    "bore": Dim(20.0, "est.: 3/4 in tube ID", "+-5 mm"),
    "bowl_d": Dim(74.0, "S1 photo: lower body about 123 px wide", "+-15 mm"),
    "bowl_depth": Dim(37.0, "S1 photo: bottom of the body about 62 px below the flow axis", "+-8 mm"),
    "bowl_fillet": Dim(16.0, "S1 photo: rounded bottom outline", "+-6 mm"),
    "block_w": Dim(75.0, "S1 photo: square upper block, about 125 px wide, the same width as the brass bonnet ring", "+-15 mm"),
    "block_d": Dim(70.0, "est.: near-square block seen at an angle", "+-15 mm"),
    "block_h": Dim(46.0, "S1 photo: top face about 76 px above the flow axis", "+-9 mm"),
    "block_chamfer": Dim(10.0, "S1 photo: chamfered vertical corners", "+-4 mm"),
    "bonnet_bore": Dim(48.0, "est.: bore for the brass bonnet ring and the solenoid's plunger tube", "+-8 mm"),
    "bonnet_depth": Dim(26.0, "est.", "+-8 mm"),
    "chamber_d": Dim(40.0, "est.: valve chamber under the diaphragm", "+-8 mm"),
    "seat_d": Dim(18.0, "est.: seat orifice of a 3/4 in pilot-operated solenoid valve", "+-4 mm"),
    "seat_tube_od": Dim(26.0, "est.", "+-4 mm"),
    "lower_d": Dim(34.0, "est.: outlet chamber under the partition", "+-8 mm"),
    "wall": Dim(5.0, "est.: pressure wall of a cast-brass body replaced by IN625 (S1)", "+-2 mm"),
}
v = lambda k: float(d[k].value)
L, R_end = v("body_len"), v("end_od") / 2
# outer: through tube on X, lower bowl (vertical cylinder with a rounded bottom), upper block with chamfered corners
tube = cq.Workplane("YZ").workplane(offset=-L / 2).circle(R_end).extrude(L)
bowl = (cq.Workplane("XY").workplane(offset=-v("bowl_depth")).circle(v("bowl_d") / 2).extrude(v("bowl_depth"))
        .faces("<Z").edges().fillet(v("bowl_fillet")))
block = (cq.Workplane("XY").rect(v("block_w"), v("block_d")).extrude(v("block_h"))
         .edges("|Z").chamfer(v("block_chamfer")))
# collars where the threaded ends start (the union thread shoulders)
collars = (cq.Workplane("YZ").workplane(offset=-L / 2 + v("end_len")).circle(R_end + 3).extrude(4)
           .union(cq.Workplane("YZ").workplane(offset=L / 2 - v("end_len") - 4).circle(R_end + 3).extrude(4)))
body = tube.union(bowl).union(block).union(collars)
# inside: bonnet bore and valve chamber from the top, raised seat tube in the chamber, outlet chamber below
H = v("block_h")
top = cq.Workplane("XY").workplane(offset=H - v("bonnet_depth")).circle(v("bonnet_bore") / 2).extrude(v("bonnet_depth") + 1)
chamber = cq.Workplane("XY").workplane(offset=2.0).circle(v("chamber_d") / 2).extrude(H)
lower = cq.Workplane("XY").workplane(offset=-v("bowl_depth") + v("wall")).circle(v("lower_d") / 2).extrude(v("bowl_depth") - v("wall") - 6.0)
body = body.cut(top).cut(chamber).cut(lower)
seat_tube = cq.Workplane("XY").workplane(offset=-7.0).circle(v("seat_tube_od") / 2).extrude(7.0 + 14.0)
body = body.union(seat_tube)
body = body.cut(cq.Workplane("XY").workplane(offset=-8.0).circle(v("seat_d") / 2).extrude(8.0 + 15.0))
# inlet: on the axis from the -X end into the chamber beside the seat tube; outlet: inclined from the +X end down
# into the outlet chamber, under the partition (so flow must pass the seat)
inlet = cq.Solid.makeCylinder(v("bore") / 2, L / 2 - 14.0, cq.Vector(-L / 2 - 1, 0, 6.0), cq.Vector(1, 0, 0))
p0, p1 = cq.Vector(L / 2 + 1, 0, 0), cq.Vector(6.0, 0, -18.0)
outlet = cq.Solid.makeCylinder(v("bore") / 2, (p1 - p0).Length, p0, (p1 - p0).normalized())
end_bore = cq.Workplane("YZ").workplane(offset=L / 2 - v("end_len") - 6).circle(v("bore") / 2).extrude(v("end_len") + 7)
inlet_end = cq.Workplane("YZ").workplane(offset=-L / 2 - 1).circle(v("bore") / 2).extrude(v("end_len") + 7)
body = body.cut(cq.Workplane("XY").add(inlet)).cut(cq.Workplane("XY").add(outlet)).cut(end_bore).cut(inlet_end)
# four tapped holes for the bonnet ring (drawn as plain holes)
pts = [(x, y) for x in (-26.0, 26.0) for y in (-24.0, 24.0)]
body = body.cut(cq.Workplane("XY").workplane(offset=H - 12).pushPoints(pts).circle(2.5).extrude(13))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug="marotta-ddg102-mv286a-chilled-water-valve", sources=S, dims=d,
    name="Marotta MV286A chilled-water solenoid valve body (IN625 LPBF), USS Sampson (DDG 102)",
    catalog_id="marotta-ddg102-mv286a-chilled-water-valve",
    material="IN625",
    process="LPBF (PBF-LB), machined ends and bonnet seat",
    grade="C",
    grade_reason="the body outline (through tube with union ends, rounded lower bowl, square upper block) is scaled from "
                 "Marotta's photo (S1), with a standard cable gland and union nut as the scale; bores, seat and walls are "
                 "those of a 3/4 in pilot-type solenoid valve.",
    plausible=["3/4 in union ends with 20 mm bores", "globe-pattern inside: inlet chamber around a raised seat tube, outlet chamber under the partition",
               "four bonnet screw holes", "5 mm walls"],
    pins_down=["inline solenoid valve with union ends, gray AM body marked MAROTTA with a flow arrow, brass bonnet ring and "
               "solenoid box on top (S1, S2)", "IN625 LPBF, replaces a sand-cast brass body; shock and vibration qualified (S1)",
               "three installed on USS Sampson (DDG 102), April 2025 (S1, S3)"],
    still_guessed=["absolute size (no stated dimension; scale from a cable gland and union nut, +-20 %)",
                   "all internal passages, the seat and the bonnet interface"],
    min_wall=5.0, min_hole=5.0,
    section_axis="y", section_at=0.0, view=(0.9, -1.0, 0.55),
    role="Body of the solenoid valve that switches chilled water to a cooling load on an Arleigh Burke-class destroyer; "
         "the first AM parts to get Navy part numbers and NSNs (S3).",
    method="Scaled from Marotta's graphic (S1, AM-Valve.png, 1600 x 900 px): the valve is shown side-on at about 0.6 mm/px, "
           "taken from the cable gland (about 40 px for an M20 gland's 24 mm nut) and checked against the union nuts (about "
           "88 px, 52 mm across corners, a 3/4 in union). The gray AM body is about 167 px between the nut faces, 123 px wide "
           "at the lower bowl and 76 px from the flow axis to the top of the square block; the threaded ends inside the nuts "
           "are estimated. The body is drawn as a through tube on the flow axis, a vertical bowl with a rounded bottom, and a "
           "square block with chamfered corners that carries the bonnet bore. Inside, a pilot-type layout: the inlet bore "
           "enters a chamber around a raised seat tube, and the outlet bore drops at an angle into a chamber under the "
           "partition, so the flow passes the seat.",
    section_suggestion="an 11 mm slab through the flow axis and seat, trimmed to 108 x 47 mm (seat tube, partition and both bores) fits T3 at full size",
    print_note="The body is about 125 x 75 x 83 mm, too big for FT-1 at full size. Print the whole body at about 0.13x on "
               "T3, or a full-size 11 mm slab cut through the flow axis and trimmed to 108 x 47 mm: it holds the 5 mm walls, the "
               "seat tube and the bores that matter for IN625 porosity (the reason the cast brass bodies were rejected, S1).",
    notes="Only the gray AM body is modeled. The brass union nuts and tailpieces, the brass bonnet ring and the solenoid box "
          "are bought or legacy parts.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
