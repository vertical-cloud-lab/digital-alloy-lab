"""Proximity switch bracket for the helicopter hangar door of USS Halsey (DDG 97) and USS Spruance (DDG 111), designed,
tested and delivered in 19 days by NSWC Philadelphia Division and the Navy's Additive Manufacturing Center of Excellence
(lead time 18 days against 6-12 months, or 40 weeks quoted); the first metal part provisioned in the Navy's supply system with
the Nevada ventilation diffusers. Grade D: no photo or dimension is published, so this is a typical right-angle bracket for an
M18 inductive proximity switch. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "NSWCPD helo hangar door team earns NAVSEA Readiness Generation Award", "NSWC Philadelphia Division via DVIDS", "2026-07-20",
           "https://www.dvidshub.net/news/570334/nswcpd-helo-hangar-door-team-earns-navsea-readiness-generation-award", "US-gov public domain",
           "the proximity switch bracket failure on DDG 97 and DDG 111, 19-day delivery, provisioned in the Navy's supply system; no geometry"),
    Source("S2", "Interview: why 3D printing is poised to accelerate US Navy shipbuilding", "3D Printing Industry", "2025-06-19",
           "https://3dprintingindustry.com/news/interview-why-3d-printing-is-poised-to-accelerate-u-s-navy-shipbuilding-240965/", "copyrighted, cited only",
           "40-week quoted lead time; installed in just over two weeks; design file inventoried"),
    Source("S3", "NSWCPD honors employees at third quarter awards ceremony", "NAVSEA (NSWC Philadelphia Division)", "2025-06-11",
           "https://www.navsea.navy.mil/Media/News/Article-View/Article/4213160/nswcpd-honors-employees-at-third-quarter-awards-ceremony/", "US-gov public domain",
           "'Helo Hanger Door Bracket' provisioned as one of the first metal parts in the supply system"),
    Source("S4", "The Navy's Big 3-D Printing Bet", "USNI News", "2026-04",
           "https://news.usni.org/?p=123296", "copyrighted, cited only",
           "USS Halsey's hangar door bracket: a stainless steel replacement bracket, built and certified in 21 days on a laser powder bed printer; text only, no photo"),
]
d = {
    "base_w": Dim(70.0, "est.: foot plate of a switch bracket", "+-15 mm"),
    "base_d": Dim(45.0, "est.", "+-10 mm"),
    "arm_h": Dim(55.0, "est.: height of the switch arm", "+-15 mm"),
    "arm_w": Dim(40.0, "est.", "+-10 mm"),
    "t": Dim(5.0, "est.: sheet-like thickness for a failed stamped bracket's replacement", "+-1.5 mm"),
    "switch_hole": Dim(18.5, "est.: M18 inductive proximity switch clearance (standard M18 x 1 sensor)", "+-0.5 mm"),
    "slot_w": Dim(8.5, "est.: M8 mounting slots in the foot", "+-1 mm"),
    "slot_l": Dim(18.0, "est.", "+-4 mm"),
    "gusset": Dim(15.0, "est.: gusset leg length, kept below the M18 sensor's lock nut (24 mm across flats) under the hole", "+-5 mm"),
    "hole_z": Dim(35.0, "est.: sensor hole center 20 mm below the top of the upright", "+-8 mm"),
}
v = lambda k: float(d[k].value)
bw, bd, ah, aw, t = v("base_w"), v("base_d"), v("arm_h"), v("arm_w"), v("t")
foot = cq.Workplane("XY").box(bw, bd, t, centered=(True, False, False)).edges("|Z").fillet(4.0)
arm = cq.Workplane("XY").box(aw, t, ah, centered=(True, False, False)).translate((0, 0, 0))
arm = arm.faces(">Z").edges("|Y").fillet(min(aw / 2 - 1, 12.0))
body = foot.union(arm)
g = v("gusset")
gus = cq.Workplane("YZ").polyline([(t, t), (t + g, t), (t, t + g)]).close().extrude(t / 2, both=True)
body = body.union(gus)
# the sensor hole runs along Y through the upright (y = 0 to t); a cylinder from y = -2 to t + 2 cuts it cleanly
hole = cq.Solid.makeCylinder(v("switch_hole") / 2, t + 4.0, cq.Vector(0, -2.0, v("hole_z")), cq.Vector(0, 1, 0))
body = body.cut(cq.Workplane("XY").add(hole))
body = body.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints([(-bw / 2 + 14, bd / 2 + 8), (bw / 2 - 14, bd / 2 + 8)])
                .slot2D(v("slot_l"), v("slot_w"), 90).extrude(t + 2))
SHAPE = cq.Workplane("XY").add(body.val())
part = Part(
    slug="nswcpd-amcoe-ddg-hangar-door-prox-switch-bracket", sources=S, dims=d,
    name="Helicopter hangar door proximity switch bracket (DDG 97, DDG 111): typical right-angle bracket for an M18 sensor",
    catalog_id="nswcpd-amcoe-ddg-hangar-door-prox-switch-bracket",
    material="316L",
    process="Laser powder bed fusion (S4)",
    grade="D",
    grade_reason="S1-S4 name the part, its job and its lead times and the alloy family and process (S4) but publish no photo or dimension; the model is a typical L bracket with a gusset, an M18 sensor hole and two slots.",
    plausible=["70 x 45 mm foot with two slotted holes, a 40 x 55 mm upright with the M18 hole, a gusset", "5 mm thickness", "316L (S4: stainless steel; the grade is not stated)"],
    pins_down=["a bracket that mounts a proximity switch on the helicopter hangar door of DDG 97 and DDG 111, replaced in 19 days (S1)",
               "a metal part, provisioned in the Navy's supply system (S3)", "stainless steel, laser powder bed fusion, built and certified in 21 days (S4)"],
    still_guessed=["every dimension and the sensor size", "the stainless grade"],
    min_wall=5.0, min_hole=8.5,
    section_axis="x", section_at=0.0, view=(1, -1, 0.8),
    role="Mount for the proximity (door-position) switch of the helicopter hangar door on an Arleigh Burke-class destroyer (S1).",
    method="Nothing about the shape is published. A right-angle bracket stands in: a slotted foot, an upright with an 18.5 mm sensor hole and a triangular gusset, 5 mm thick.",
    section_suggestion="the whole bracket (70 x 50 x 55 mm) is too tall for T3's 11 mm build; print it at 0.33x on D40, or a full-size 11 mm slab through the foot and gusset base",
    print_note="70 x 50 x 55 mm: too tall at full size (11 mm on T3, 15 mm on D40). Laid flat on its side on T3 it is 70 x 55 mm by 50 mm, still too tall; "
               "print it at about 0.33x on D40, or a full-size slice of the foot (slots, 5 mm plate) and gusset base.",
    notes="A placeholder until a photo appears. Individuals named in the sources are omitted.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
