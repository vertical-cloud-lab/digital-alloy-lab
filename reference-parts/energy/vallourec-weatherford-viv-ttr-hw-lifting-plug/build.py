"""Vallourec WAAM riser lifting plug, VAM TTR HW connection, 100 t lift capacity, printed in Singapore for a Timor Sea
workover (delivered January 2022). Reconstruction for issue 578 (grade D): S1 gives the connection (VAM TTR HW), the
capacity (100 t), the process chain (WAAM, machining, testing, VAM threading) and that the diameters are non-standard,
15% larger than standard, to fit Weatherford's handling equipment; no dimensions. The model is a plausible lift plug
for a 9-5/8 in heavy-wall riser: a threaded pin (thread not drawn), a body, an 18 degree elevator shoulder 15% larger
than the body, a top collar and a through bore. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Vallourec delivers 3D-printed plugs for offshore Australia intervention", "Offshore Magazine", "2022-01-07",
           "https://www.offshore-mag.com/regional-reports/australia-new-zealand/article/14223264/vallourec-delivers-3dprinted-plugs-for-offshore-australia-intervention",
           "copyrighted, cited only",
           "VAM TTR HW riser lifting plugs, 100 metric ton lift capacity; WAAM (welding source on a robot arm) in Singapore, then machined, "
           "tested and VAM threaded; special non-standard diameters (15% higher) to fit Weatherford's existing equipment; delivered in under "
           "two months instead of three to four; Timor Sea workover"),
    Source("S2", "Vallourec 3D prints WAAM downhole part to American Petroleum Institute standards", "3DPrint.com", "2024",
           "https://3dprint.com/313061/vallourec-3d-prints-waam-downhole-part-to-american-petroleum-institute-standards/",
           "copyrighted, cited only", "the 100 t lifting plug among Vallourec's WAAM parts, made in one-third the time of a forged part; "
           "carbon steel in general (catalog row)"),
]
d = {
    "riser_od": Dim(244.5, "est.: 9-5/8 in heavy-wall riser (S1 gives VAM TTR HW, not the size)", "+-30"),
    "shoulder_ratio": Dim(1.15, "S1: special non-standard diameters, 15% higher", "+-0.02", unit="ratio"),
    "pin_len": Dim(125.0, "est.: VAM TTR pin with its seal and shoulder (thread not drawn)", "+-30"),
    "pin_od_base": Dim(232.0, "est.: pin OD at the shoulder", "+-10"),
    "pin_od_nose": Dim(220.0, "est.: pin OD at the nose (tapered thread envelope)", "+-10"),
    "body_len": Dim(260.0, "est.", "+-80"),
    "shoulder_angle": Dim(18.0, "est.: standard 18 degree elevator taper", "+-3", unit="deg"),
    "collar_len": Dim(45.0, "est.", "+-15"),
    "top_od": Dim(190.0, "est.: neck above the collar", "+-25"),
    "top_len": Dim(90.0, "est.", "+-30"),
    "bore": Dim(100.0, "est.: through bore", "+-30"),
}
v = {k: float(x.value) for k, x in d.items()}
RB = v["riser_od"] / 2
RS = RB * v["shoulder_ratio"]
z1 = v["pin_len"]
z2 = z1 + v["body_len"]
z3 = z2 + (RS - RB) / math.tan(math.radians(v["shoulder_angle"]))  # 18 deg taper up to the shoulder OD
z4 = z3 + v["collar_len"]
z5 = z4 + v["top_len"]
prof = [(v["bore"] / 2, 0.0), (v["pin_od_nose"] / 2, 0.0), (v["pin_od_base"] / 2, z1 - 8), (v["pin_od_base"] / 2, z1),
        (RB, z1), (RB, z2), (RS, z3), (RS, z4), (v["top_od"] / 2 + 8, z4), (v["top_od"] / 2, z4 + 8), (v["top_od"] / 2, z5),
        (v["bore"] / 2, z5)]
plug = cq.Workplane("XZ").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0))
# thread relief groove at the pin base and two handling grooves in the top neck (plausible)
plug = plug.cut(cq.Workplane("XY").workplane(offset=z1 - 14).circle(v["pin_od_base"] / 2 + 2).circle(v["pin_od_base"] / 2 - 3).extrude(6))
for zz in (z4 + 30, z4 + 55):
    plug = plug.cut(cq.Workplane("XY").workplane(offset=zz).circle(v["top_od"] / 2 + 2).circle(v["top_od"] / 2 - 4).extrude(8))

part = Part(
    slug="vallourec-weatherford-viv-ttr-hw-lifting-plug",
    name="Vallourec WAAM riser lifting plug, VAM TTR HW connection, 100 t (Timor Sea workover, 2022)",
    catalog_id="vallourec-weatherford-viv-ttr-hw-lifting-plug",
    material="Steel (grade not stated)",
    process="WAAM, then machining, testing and VAM threading",
    grade="D",
    grade_reason="S1 gives the connection, capacity, process chain and the 15% larger diameters, with one photo and no dimensions. The "
                 "riser size (9-5/8 in) is our estimate; the pin, body, elevator shoulder, collar and bore are a typical lift plug, with the "
                 "shoulder 15% larger than the body as S1 states. The VAM TTR thread is proprietary and not drawn.",
    sources=S,
    dims=d,
    plausible=["9-5/8 in (244.5 mm) riser size", "125 mm tapered pin envelope with a relief groove (thread not drawn)",
               "260 mm body, 18 degree elevator taper to a 281 mm shoulder and collar", "190 mm top neck with two handling grooves and a "
               "100 mm bore"],
    pins_down=["VAM TTR HW connection, 100 t lift capacity (S1)", "WAAM in Singapore, then machined, tested and VAM threaded; under two "
               "months instead of three to four (S1)", "diameters 15% above standard to fit the existing handling equipment (S1)"],
    still_guessed=["the riser size", "all lengths", "which diameters were enlarged (we enlarged the elevator shoulder)", "the steel grade"],
    min_wall=round((v["pin_od_nose"] - v["bore"]) / 2, 1),
    min_hole=v["bore"],
    section_axis="y",
    section_at=0.0,
    view=(0.6, -1.0, 0.7),
    role="Handling tool for a workover riser string: it screws into the top riser joint's VAM TTR box so the rig's elevator can lift the "
         "string (100 t). Printed by WAAM so a non-standard size could be delivered in under two months (S1).",
    method="""
1. S1 gives the connection (VAM TTR HW), the 100 t capacity, the WAAM-machine-thread chain and the 15% larger diameters; the photo shows a turned, stepped plug.
2. The model is revolved: a tapered pin envelope, a 244.5 mm body (9-5/8 in riser, our estimate), an 18 degree elevator taper up to a shoulder 15% larger (281 mm), a collar, a top neck and a 100 mm bore.
3. The thread is proprietary and not drawn; the lengths are plausible.
""",
    section_suggestion="not a resolution piece: a scale model (about 0.05x) fits D40; or a full-size 11 mm slab of the shoulder (WAAM wall plus "
                       "machined taper) on T3",
    print_note="""
The plug is about 281 mm across and 560 mm long, a WAAM part. On FT-1 it is only useful as a scale model (about 0.05x on D40) or a
full-size slab through the elevator shoulder; its point is the WAAM near-net shape plus machining route, which FT-1's LPBF
does not test.
""",
)

if __name__ == "__main__":
    # lay the plug along x so its whole length fits the render
    finish(part, cq.Workplane("XY").add(plug.val().rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), 90)), HERE, tol=0.1, angtol=0.2)
